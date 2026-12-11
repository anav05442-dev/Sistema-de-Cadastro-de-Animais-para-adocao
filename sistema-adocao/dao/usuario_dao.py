"""Acesso a dados de usuários usando o padrão DAO."""

import sqlite3

from database.conexao import conectar
from models.usuario import Usuario


class UsuarioDuplicadoError(ValueError):
    """O nome de usuário ou e-mail já está cadastrado."""


class UsuarioDAO:
    @staticmethod
    def _converter(linha):
        if linha is None:
            return None
        return Usuario(
            id=linha["id"],
            nome_usuario=linha["nome_usuario"],
            email=linha["email"],
            senha_hash=linha["senha_hash"],
        )

    def criar(self, usuario):
        try:
            with conectar() as conexao:
                cursor = conexao.execute(
                    "INSERT INTO usuarios (nome_usuario, email, senha_hash) VALUES (?, ?, ?)",
                    (usuario.nome_usuario, usuario.email, usuario.senha_hash),
                )
                usuario.id = cursor.lastrowid
            return usuario
        except sqlite3.IntegrityError as erro:
            raise UsuarioDuplicadoError("Nome de usuário ou e-mail já cadastrado.") from erro
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao criar usuário: {erro}") from erro

    def buscar_por_id(self, usuario_id):
        try:
            with conectar() as conexao:
                linha = conexao.execute(
                    "SELECT id, nome_usuario, email, senha_hash FROM usuarios WHERE id = ?",
                    (usuario_id,),
                ).fetchone()
            return self._converter(linha)
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao buscar usuário: {erro}") from erro

    def buscar_por_login(self, identificador):
        try:
            with conectar() as conexao:
                linha = conexao.execute(
                    "SELECT id, nome_usuario, email, senha_hash FROM usuarios "
                    "WHERE nome_usuario = ? COLLATE NOCASE OR email = ? COLLATE NOCASE LIMIT 1",
                    (identificador.strip(), identificador.strip().lower()),
                ).fetchone()
            return self._converter(linha)
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao autenticar usuário: {erro}") from erro
