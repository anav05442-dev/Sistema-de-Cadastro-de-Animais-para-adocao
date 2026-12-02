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

            elif opcao == "3":
            animais = sistema.Listar()

            if not animais:
                print("Nenhum animal cadastrado.")
            else:
                for animal in animais:
                    print(animal.SeApresentar())

        elif opcao == "4":
            encontrados = sistema.buscar(input("Nome ou código: "))

            if not encontrados:
                print("Nenhum resultado encontrado.")
            else:
                for animal in encontrados:
                    print(animal.SeApresentar())

        else:
            print("Opção inválida.")

if __name__ == "__main__":
    main()
