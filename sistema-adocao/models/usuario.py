"""Modelo de usuário e validações de conta."""

import re

from werkzeug.security import check_password_hash, generate_password_hash


class ErroValidacaoUsuario(ValueError):
    """Indica que os dados da conta não passaram pela validação."""


class Usuario:
    def __init__(self, nome_usuario, email, senha=None, id=None, senha_hash=None):
        self.id = id
        self.nome_usuario = str(nome_usuario).strip()
        self.email = str(email).strip().lower()
        self.validar_identidade()

        if senha is not None:
            self.validar_senha(senha)
            self.senha_hash = generate_password_hash(senha)
        elif senha_hash:
            self.senha_hash = senha_hash
        else:
            raise ErroValidacaoUsuario("Informe uma senha válida.")

    def validar_identidade(self):
        if not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", self.nome_usuario):
            raise ErroValidacaoUsuario(
                "O nome de usuário deve ter de 3 a 30 caracteres: letras, números, ponto, hífen ou sublinhado."
            )
        if len(self.email) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", self.email):
            raise ErroValidacaoUsuario("Informe um endereço de e-mail válido.")

    @staticmethod
    def validar_senha(senha):
        if not isinstance(senha, str) or not 8 <= len(senha) <= 128:
            raise ErroValidacaoUsuario("A senha deve ter entre 8 e 128 caracteres.")

    def verificar_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)
