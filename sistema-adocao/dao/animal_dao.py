"""Acesso a dados de animais usando o padrão DAO."""

import sqlite3

from database.conexao import conectar
from models.animal import Animal


class AnimalDAO:
    """Executa operações de animais e anúncios no SQLite."""

    @staticmethod
    def _converter(linha):
        return Animal(
            id=linha["id"],
            nome=linha["nome"],
            especie=linha["especie"],
            idade=linha["idade"],
            porte=linha["porte"],
            descricao=linha["descricao"],
            adotado=bool(linha["adotado"]),
            usuario_publicador_id=linha["usuario_publicador_id"],
            usuario_adotante_id=linha["usuario_adotante_id"],
            data_adocao=linha["data_adocao"],
            publicador_nome=linha["publicador_nome"],
        )

    @staticmethod
    def _consulta_animal():
        return (
            "SELECT a.*, u.nome_usuario AS publicador_nome "
            "FROM animais AS a LEFT JOIN usuarios AS u ON u.id = a.usuario_publicador_id "
        )

    def criar(self, animal, usuario_publicador_id):
        try:
            with conectar() as conexao:
                cursor = conexao.execute(
                    "INSERT INTO animais (nome, especie, idade, porte, descricao, usuario_publicador_id) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (animal.nome, animal.especie, animal.idade, animal.porte,
                     animal.descricao, usuario_publicador_id),
                )
                animal.id = cursor.lastrowid
                animal.usuario_publicador_id = usuario_publicador_id
            return animal
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao cadastrar animal: {erro}") from erro

    def buscar_por_id(self, animal_id):
        try:
            with conectar() as conexao:
                linha = conexao.execute(
                    self._consulta_animal() + "WHERE a.id = ?", (animal_id,)
                ).fetchone()
            return self._converter(linha) if linha else None
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao buscar animal: {erro}") from erro

    def listar(self, busca="", especie="", situacao="todos"):
        consultas = [self._consulta_animal(), "WHERE 1 = 1"]
        parametros = []
        if busca:
            consultas.append("AND a.nome LIKE ? COLLATE NOCASE")
            parametros.append(f"%{busca}%")
        if especie in Animal.ESPECIES:
            consultas.append("AND a.especie = ?")
            parametros.append(especie)
        if situacao == "disponiveis":
            consultas.append("AND a.adotado = 0")
        elif situacao == "adotados":
            consultas.append("AND a.adotado = 1")
        consultas.append("ORDER BY a.criado_em DESC, a.id DESC")
        try:
            with conectar() as conexao:
                linhas = conexao.execute(" ".join(consultas), parametros).fetchall()
            return [self._converter(linha) for linha in linhas]
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao listar animais: {erro}") from erro

    def atualizar(self, animal, usuario_publicador_id):
        try:
            with conectar() as conexao:
                cursor = conexao.execute(
                    "UPDATE animais SET nome = ?, especie = ?, idade = ?, porte = ?, descricao = ? "
                    "WHERE id = ? AND usuario_publicador_id = ?",
                    (animal.nome, animal.especie, animal.idade, animal.porte,
                     animal.descricao, animal.id, usuario_publicador_id),
                )
            return cursor.rowcount > 0
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao atualizar animal: {erro}") from erro

    def marcar_como_adotado(self, animal_id, usuario_adotante_id):
        """Adota com uma única atualização condicional, segura contra concorrência."""
        try:
            with conectar() as conexao:
                cursor = conexao.execute(
                    "UPDATE animais SET adotado = 1, usuario_adotante_id = ?, "
                    "data_adocao = CURRENT_TIMESTAMP "
                    "WHERE id = ? AND adotado = 0 AND usuario_adotante_id IS NULL "
                    "AND (usuario_publicador_id IS NULL OR usuario_publicador_id <> ?)",
                    (usuario_adotante_id, animal_id, usuario_adotante_id),
                )
            return cursor.rowcount > 0
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao registrar adoção: {erro}") from erro

    def remover(self, animal_id, usuario_publicador_id):
        try:
            with conectar() as conexao:
                cursor = conexao.execute(
                    "DELETE FROM animais WHERE id = ? AND usuario_publicador_id = ?",
                    (animal_id, usuario_publicador_id),
                )
            return cursor.rowcount > 0
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao remover animal: {erro}") from erro

    def listar_publicados_por_usuario(self, usuario_id):
        try:
            with conectar() as conexao:
                linhas = conexao.execute(
                    self._consulta_animal() +
                    "WHERE a.usuario_publicador_id = ? ORDER BY a.criado_em DESC, a.id DESC",
                    (usuario_id,),
                ).fetchall()
            return [self._converter(linha) for linha in linhas]
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao buscar anúncios do usuário: {erro}") from erro

    def listar_adotados_por_usuario(self, usuario_id):
        try:
            with conectar() as conexao:
                linhas = conexao.execute(
                    self._consulta_animal() +
                    "WHERE a.usuario_adotante_id = ? ORDER BY a.data_adocao DESC, a.id DESC",
                    (usuario_id,),
                ).fetchall()
            return [self._converter(linha) for linha in linhas]
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao buscar adoções do usuário: {erro}") from erro

    def contadores(self):
        try:
            with conectar() as conexao:
                linha = conexao.execute(
                    "SELECT COUNT(*) AS total, "
                    "COALESCE(SUM(CASE WHEN adotado = 0 THEN 1 ELSE 0 END), 0) AS disponiveis, "
                    "COALESCE(SUM(CASE WHEN adotado = 1 THEN 1 ELSE 0 END), 0) AS adotados "
                    "FROM animais"
                ).fetchone()
            return dict(linha)
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao contar animais: {erro}") from erro
