        if opcao == "1":
            animal = Cachorro(
                input("Código: "),
                input("Nome: "),
                int(input("Idade: ")),
                input("Porte: "),
                input("Nível de energia: "),
            )
            sistema.cadastrarAnimal(animal)
            print("Cachorro cadastrado.")

        elif opcao == "2":
            animal = Gato(
                input("Código: "),
                input("Nome: "),
                int(input("Idade: ")),
                input("Porte: "),
                input("Personalidade: "),
            )
            sistema.cadastrarAnimal(animal)
            print("Gato cadastrado.")

        elif opcao == "0":
            break

        else:
            print("Opção inválida.")
