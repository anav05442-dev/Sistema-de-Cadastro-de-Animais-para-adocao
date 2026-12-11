# Diagrama UML de classes

O diagrama descreve as classes reais e os módulos funcionais do projeto. `AppModule` e `ConexaoModule` representam módulos Python, não classes instanciadas. As funções de rota estão aninhadas em `criar_app()`.

```mermaid
classDiagram
    class Animal {
        +id
        +nome
        +especie
        +idade
        +porte
        +descricao
        +adotado
        +usuario_publicador_id
        +usuario_adotante_id
        +data_adocao
        +publicador_nome
        +situacao
        +validar()
    }

    class Usuario {
        +id
        +nome_usuario
        +email
        +senha_hash
        +validar_identidade()
        +validar_senha(senha)$
        +verificar_senha(senha)
    }

    class ErroValidacao
    class ErroValidacaoUsuario

    class AnimalDAO {
        +_converter(linha)$
        +_consulta_animal()$
        +criar(animal, usuario_publicador_id)
        +buscar_por_id(animal_id)
        +listar(busca, especie, situacao)
        +atualizar(animal, usuario_publicador_id)
        +marcar_como_adotado(animal_id, usuario_adotante_id)
        +remover(animal_id, usuario_publicador_id)
        +listar_publicados_por_usuario(usuario_id)
        +listar_adotados_por_usuario(usuario_id)
        +contadores()
    }

    class UsuarioDAO {
        +_converter(linha)$
        +criar(usuario)
        +buscar_por_id(usuario_id)
        +buscar_por_login(identificador)
    }

    class AppModule {
        <<module app.py>>
        +criar_app()
        +login_required(view)$
        +index() GET/POST
        +criar_conta() GET/POST
        +entrar() GET/POST
        +sair() POST
        +minha_conta() GET
        +adotar(animal_id) POST
        +editar(animal_id) POST
        +remover(animal_id) POST
    }

    class ConexaoModule {
        <<module database.conexao>>
        +conectar()
        +inicializar_banco()
        +_criar_backup_se_necessario()$
    }

    class SQLite {
        <<sqlite3>>
    }

    ErroValidacao --|> ValueError
    ErroValidacaoUsuario --|> ValueError
    AnimalDAO ..> Animal : converte e persiste
    UsuarioDAO ..> Usuario : converte e persiste
    AnimalDAO ..> ConexaoModule : usa conectar()
    UsuarioDAO ..> ConexaoModule : usa conectar()
    AppModule ..> Animal : cria e valida
    AppModule ..> Usuario : cria e verifica hash
    AppModule ..> AnimalDAO : coordena anúncios e adoções
    AppModule ..> UsuarioDAO : autentica e carrega conta
    ConexaoModule ..> SQLite : conecta e migra

    Usuario "0..1" <-- "0..*" Animal : publicador
    Usuario "0..1" <-- "0..*" Animal : adotante
```

Os relacionamentos indicam as chaves estrangeiras `animais.usuario_publicador_id` e `animais.usuario_adotante_id`. As referências são nulas em animais antigos preservados pela migração. `$` identifica método estático no Mermaid. A senha original não é atributo persistido de `Usuario`; somente `senha_hash` é armazenado.
