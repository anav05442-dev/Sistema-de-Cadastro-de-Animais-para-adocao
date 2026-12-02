from animais import Animal


class SistemaDeCadastro:
    def __init__(self):
        self._animais: list[Animal] = []

    def cadastrarAnimal(self, animal: Animal) -> None:
        self._animais.append(animal)

    def Listar(self) -> list[Animal]:
        return list(self._animais)
