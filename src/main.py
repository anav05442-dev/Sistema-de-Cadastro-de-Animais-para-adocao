from animais import Cachorro, Gato
from sistema_cadastro import SistemaDeCadastro


def main():
    sistema = SistemaDeCadastro()

    while True:
        print("\n=== Animais para adoção ===")
        print("1. Cadastrar cachorro")
        print("2. Cadastrar gato")
        print("3. Listar animais")
        print("4. Buscar por nome/código")
        print("0. Sair")

        opcao = input("Escolha: ").strip()

        if opcao == "0":
            break
