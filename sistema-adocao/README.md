# Sistema de Cadastro de Animais para Adoção

Aplicação web acadêmica para que pessoas publiquem animais que precisam de um lar e outros usuários possam adotá-los. O sistema mantém os anúncios e as contas em SQLite e apresenta uma interface web simples.

## Objetivo e problema

O projeto organiza os dados de animais para adoção e registra quem publicou cada anúncio e quem concluiu uma adoção. Isso evita que a disponibilidade e a responsabilidade pelo anúncio dependam de listas ou anotações dispersas. Visitantes podem consultar os anúncios; publicar e adotar exige uma conta autenticada.

## Tecnologias

- Python 3.9 ou superior
- Flask e Werkzeug (Werkzeug vem como dependência do Flask)
- SQLite, pela biblioteca padrão do Python
- HTML5 e CSS3

## Funcionalidades

- Criar conta com nome de usuário e e-mail únicos e senha armazenada com hash Werkzeug.
- Entrar e sair; a sessão Flask identifica o usuário autenticado.
- Navegar, pesquisar por nome e filtrar anúncios sem entrar.
- Publicar animal para adoção, associado à conta que publicou.
- Adotar um animal disponível com registro da conta adotante e data/hora.
- Impedir autoadoção, adoção duplicada e adoção concorrente do mesmo animal.
- Permitir edição e remoção somente ao proprietário do anúncio.
- Consultar em Minha Conta os dados da conta, anúncios publicados e animais adotados.
- Exibir situação e contadores de disponíveis e adotados.
- Proteger formulários POST com token CSRF validado no servidor.

## Estrutura do projeto

```text
sistema-adocao/
├── app.py
├── models/
│   ├── animal.py
│   └── usuario.py
├── dao/
│   ├── animal_dao.py
│   └── usuario_dao.py
├── database/
│   ├── conexao.py
│   ├── schema.sql
│   ├── animais.db                 # local, ignorado pelo Git
│   └── animais.backup-*.db        # backup de migração, ignorado pelo Git
├── templates/
│   ├── index.html
│   ├── entrar.html
│   ├── criar_conta.html
│   └── minha_conta.html
├── static/style.css
├── docs/
├── requirements.txt
├── .gitignore
└── README.md
```

## Arquitetura, POO e DAO

- **Interface:** templates Jinja exibem formulários, anúncios e mensagens; `static/style.css` mantém o painel responsivo.
- **Aplicação Flask:** `app.py` valida a sessão e o CSRF, recebe formulários, coordena regras e chama os DAOs. As rotas não executam SQL.
- **Modelos:** `Animal` guarda os dados do anúncio e valida nome, espécie, idade, porte e descrição. `Usuario` valida identificador/e-mail/senha e usa Werkzeug para gerar e verificar o hash. `ErroValidacao` e `ErroValidacaoUsuario` representam dados inválidos.
- **DAO:** `AnimalDAO` concentra CRUD, propriedade dos anúncios, adoções e listas da conta; `UsuarioDAO` concentra criação e leitura das contas. Os DAOs convertem linhas SQLite em objetos de modelo.
- **Banco:** `database/conexao.py` fornece conexões com commit/rollback e fechamento, faz backup antes da migração e inicializa o esquema descrito em `database/schema.sql`.

POO aparece nas classes `Animal`, `Usuario`, `AnimalDAO` e `UsuarioDAO`, que organizam estado e comportamento por responsabilidade. Os modelos validam os próprios dados. Não há hierarquia de herança entre modelos nem polimorfismo de domínio, pois não são necessários neste escopo.

## Relações e adoção

Cada animal tem `usuario_publicador_id` e, se adotado, `usuario_adotante_id` e `data_adocao`. As duas referências são chaves estrangeiras para `usuarios`. Adoção é feita por um único `UPDATE` condicional no SQLite, que só altera um animal ainda disponível e cujo publicador não seja o usuário atual; isso impede duas adoções concorrentes. Edição e remoção também conferem o ID do proprietário na rota e na condição SQL.

## Migração e preservação do banco

O arquivo existente `database/animais.db` não é apagado. Antes de alterar um banco sem o novo esquema, `inicializar_banco()` cria uma cópia SQLite chamada `animais.backup-<data>.db`. A migração cria `usuarios` e acrescenta as colunas de relação com `ALTER TABLE`; anúncios antigos permanecem e recebem proprietário, adotante e data nulos. Registros antigos adotados continuam marcados como adotados. Os arquivos `.db`, inclusive backups, são ignorados pelo Git.

## Instalação e execução no Windows PowerShell

### 1. Instalar Python

Instale Python 3.9 ou superior pelo instalador oficial em [python.org/downloads](https://www.python.org/downloads/). No instalador do Windows, habilite **Add Python to PATH**. Confira:

```powershell
python --version
```

### 2. Abrir a pasta e criar ambiente virtual

```powershell
cd "CAMINHO\PARA\sistema-adocao"
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Instalar dependências

```powershell
python -m pip install -r requirements.txt
```

### 4. Definir chave de sessão e executar

Para manter sessões assinadas com uma chave estável durante sua execução local, defina-a no terminal antes de iniciar:

```powershell
$env:FLASK_SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
python app.py
```

Abra <http://127.0.0.1:5000>. Na primeira inicialização após a atualização, a migração e o backup são feitos automaticamente. Para encerrar, pressione `Ctrl+C`. Para invalidar sessões anteriores, gere uma nova chave.

## Integrantes e instituição

- **Integrantes:** ______________________________________________
- **Instituição:** Instituto Federal do Maranhão (IFMA)
- **Curso:** ____________________________________________________
- **Turma:** ____________________________________________________

## Documentação

- [`docs/documentacao-tecnica.md`](docs/documentacao-tecnica.md)
- [`docs/roteiro-apresentacao.md`](docs/roteiro-apresentacao.md)
- [`docs/checklist-final.md`](docs/checklist-final.md)
- [`docs/diagrama-uml.md`](docs/diagrama-uml.md)
