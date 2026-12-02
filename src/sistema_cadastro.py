from animais import Animal


class SistemaDeCadastro:
    def __init__(self):
        self._animais: list[Animal] = []

    def cadastrarAnimal(self, animal: Animal) -> None:
        if any(item.codigo == animal.codigo for item in self._animais):
            raise ValueError("Já existe um animal com esse código.")
        self._animais.append(animal)

    def Listar(self) -> list[Animal]:
        return list(self._animais)

    def buscar(self, termo: str) -> list[Animal]:
        termo = termo.strip().casefold()
        return [
            animal
            for animal in self._animais
            if termo in animal.nome.casefold()
            or termo == animal.codigo.casefold()
        ]
