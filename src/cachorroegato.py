class Cachorro(Animal):
    def __init__(
        self, codigo: str, nome: str, idade: int, porte: str, nivel_energia: str
    ):
        super().__init__(codigo, nome, idade, porte)
        self.nivel_energia = nivel_energia

    def SeApresentar(self) -> str:
        return f"Cachorro: {super().SeApresentar()} | energia: {self.nivel_energia}"


class Gato(Animal):
    def __init__(
        self, codigo: str, nome: str, idade: int, porte: str, personalidade: str
    ):
        super().__init__(codigo, nome, idade, porte)
        self.personalidade = personalidade

    def SeApresentar(self) -> str:
        return f"Gato: {super().SeApresentar()} | personalidade: {self.personalidade}"
