"""Conexões SQLite, backup e migração compatível do esquema."""

import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path

PASTA_DATABASE = Path(__file__).resolve().parent
CAMINHO_BANCO = PASTA_DATABASE / "animais.db"
CAMINHO_SCHEMA = PASTA_DATABASE / "schema.sql"
COLUNAS_ANIMAIS = {
    "usuario_publicador_id": "INTEGER REFERENCES usuarios(id) ON DELETE SET NULL",
    "usuario_adotante_id": "INTEGER REFERENCES usuarios(id) ON DELETE SET NULL",
    "data_adocao": "TEXT",
}


@contextmanager
def conectar():
    """Fornece uma conexão SQLite e garante commit/rollback e fechamento."""
    conexao = None
    try:
        conexao = sqlite3.connect(CAMINHO_BANCO, timeout=10)
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")
    except sqlite3.Error as erro:
        if conexao is not None:
            conexao.close()
        raise RuntimeError(f"Não foi possível conectar ao banco de dados: {erro}") from erro

    try:
        yield conexao
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()


def inicializar_banco():
    """Cria o esquema e migra versões antigas sem remover registros."""
    try:
        backup = _criar_backup_se_necessario()
        if backup:
            print(f"Backup criado antes da migração SQLite: {backup}")
        with conectar() as conexao:
            conexao.executescript(CAMINHO_SCHEMA.read_text(encoding="utf-8"))
            conexao.execute("BEGIN IMMEDIATE")
            colunas_existentes = {
                linha["name"] for linha in conexao.execute("PRAGMA table_info(animais)")
            }
            for nome, definicao in COLUNAS_ANIMAIS.items():
                if nome not in colunas_existentes:
                    conexao.execute(
                        f"ALTER TABLE animais ADD COLUMN {nome} {definicao}"
                    )
    except (sqlite3.Error, OSError, RuntimeError) as erro:
        raise RuntimeError(f"Não foi possível inicializar ou migrar o banco de dados: {erro}") from erro


def _criar_backup_se_necessario():
    """Salva uma cópia consistente antes de qualquer mudança de esquema."""
    if not CAMINHO_BANCO.exists():
        return None

    uri = CAMINHO_BANCO.resolve().as_uri() + "?mode=ro"
    try:
        with closing(sqlite3.connect(uri, uri=True)) as leitura:
            tabelas = {
                linha[0]
                for linha in leitura.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                )
            }
            precisa_migrar = "usuarios" not in tabelas or "animais" not in tabelas
            if "animais" in tabelas:
                existentes = {
                    linha[1] for linha in leitura.execute("PRAGMA table_info(animais)")
                }
                precisa_migrar = precisa_migrar or not set(COLUNAS_ANIMAIS).issubset(existentes)
            if not precisa_migrar:
                return None

        marca_tempo = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        destino = CAMINHO_BANCO.with_name(
            f"{CAMINHO_BANCO.stem}.backup-{marca_tempo}{CAMINHO_BANCO.suffix}"
        )
        with closing(sqlite3.connect(CAMINHO_BANCO)) as origem:
            with closing(sqlite3.connect(destino)) as copia:
                origem.backup(copia)
        return destino
    except sqlite3.Error as erro:
        raise RuntimeError(f"Não foi possível criar o backup do banco: {erro}") from erro
