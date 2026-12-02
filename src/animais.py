from abc import ABC


class Animal(ABC):
    def __init__(self, codigo: str, nome: str, idade: int, porte: str):
        self._codigo = codigo
        self._nome = nome
        self._idade = idade
        self._porte = porte

    @property
    def codigo(self):
        return self._codigo

    @property
    def nome(self):
        return self._nome

    def SeApresentar(self) -> str:
        return f"{self.nome} ({self._idade} anos, porte {self._porte})"
