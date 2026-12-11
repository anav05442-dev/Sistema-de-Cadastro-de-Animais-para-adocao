# Documentação técnica

## Arquitetura

Flask recebe as requisições, carrega o usuário da sessão e encaminha o trabalho para os modelos e DAOs. Os templates Jinja apresentam os dados; o CSS mantém a identidade visual do painel. A persistência fica em `database/animais.db`.

## Responsabilidades

- `app.py`: fábrica Flask, rotas HTTP, autenticação, sessão, validação CSRF, mensagens e coordenação entre camadas.
- `models/animal.py`: classe `Animal`, atributos do anúncio, situação derivada e validação.
- `models/usuario.py`: classe `Usuario`, validação de nome/e-mail/senha, geração e verificação do hash com Werkzeug.
- `dao/animal_dao.py`: CRUD parametrizado, filtros, contadores, autorização por publicador e adoção atômica.
- `dao/usuario_dao.py`: criação de usuário com unicidade garantida pelo banco e consultas para login/sessão.
- `database/conexao.py`: conexão, transação, fechamento, cópia de segurança e migração aditiva.
- `database/schema.sql`: tabelas e chaves estrangeiras para bancos novos.
- `templates/`: página pública, login, cadastro de conta e Minha Conta.
- `static/style.css`: estilos e regras responsivas.

## Autenticação e proteção

O formulário de conta cria `Usuario`, que transforma a senha em hash com `generate_password_hash`; a senha original não é persistida. O login consulta o nome de usuário ou e-mail e usa `check_password_hash`. A sessão Flask guarda apenas o ID do usuário e é assinada com `FLASK_SECRET_KEY` (ou uma chave aleatória de desenvolvimento). Os cookies usam `HttpOnly` e `SameSite=Lax`.

Um token imprevisível é guardado na sessão e incluído em cada formulário POST. `before_request` compara o token submetido com `hmac.compare_digest`; requisições POST sem token válido recebem HTTP 400. Rotas privadas usam `login_required`. Rotas de edição/remoção verificam o publicador, e os próprios `UPDATE`/`DELETE` incluem `usuario_publicador_id` na condição.

## Fluxos principais

### Cadastro de usuário

1. `POST /criar-conta` recebe nome de usuário, e-mail e senha.
2. `Usuario` valida os campos e armazena em memória apenas o hash gerado.
3. `UsuarioDAO.criar()` insere os dados parametrizados; restrições `UNIQUE COLLATE NOCASE` rejeitam nome ou e-mail repetido.
4. A sessão é autenticada e a pessoa é encaminhada a Minha Conta.

### Login e logout

`POST /entrar` consulta pelo identificador, compara a senha com o hash e guarda somente o ID na sessão. `POST /sair` exige login e CSRF, limpa a sessão e redireciona para a página pública.

### Publicação

1. Usuário autenticado envia o formulário `POST /` com token CSRF.
2. `Animal` valida os dados do anúncio.
3. `AnimalDAO.criar(animal, usuario_id)` grava o anúncio e o publicador com parâmetros SQL.
4. A página exibe o nome de usuário que publicou.

### Leitura e pesquisa

Visitantes e usuários autenticados podem usar `GET /`. `AnimalDAO.listar()` combina pesquisa por nome, espécie e situação. Um `LEFT JOIN` recupera o nome do publicador sem ocultar anúncios legados que não têm usuário associado. `contadores()` consulta os totais no banco.

### Adoção

1. Usuário autenticado envia `POST /animais/<id>/adotar` com token CSRF.
2. `AnimalDAO.marcar_como_adotado(id, usuario_id)` executa um único `UPDATE ... WHERE adotado = 0 AND usuario_adotante_id IS NULL AND (usuario_publicador_id IS NULL OR usuario_publicador_id <> ?)`. Se a atualização alterar uma linha, grava adotante, situação e `CURRENT_TIMESTAMP`.
3. Se outra requisição já adotou o animal, ou se é anúncio próprio, a condição não altera linha; a rota informa a causa adequada.

Como a condição e a alteração são a mesma instrução SQLite, requisições simultâneas não podem adotar duas vezes o mesmo animal.

### Atualização e exclusão

Os formulários só aparecem ao proprietário do anúncio. A rota também confere o publicador e os métodos `AnimalDAO.atualizar(animal, usuario_id)` e `remover(id, usuario_id)` repetem a autorização no SQL. Assim, esconder um botão não é a única proteção.

### Minha Conta

`GET /minha-conta` exige autenticação. `AnimalDAO.listar_publicados_por_usuario()` e `listar_adotados_por_usuario()` carregam as duas listas associadas ao ID da sessão. A página mostra apenas nome de usuário e e-mail da conta; hashes não são enviados ao template.

## SQLite, chaves estrangeiras e migração

Para bancos novos, `schema.sql` cria `usuarios` e `animais` com relações opcionais para publicador e adotante. `inicializar_banco()` inspeciona o esquema existente antes de modificá-lo. Se faltar alguma tabela/coluna da versão nova, cria primeiro uma cópia consistente com a API `backup` do SQLite. Depois usa `CREATE TABLE IF NOT EXISTS` e `ALTER TABLE ADD COLUMN`; não remove tabelas nem registros.

Os animais antigos ficam com `usuario_publicador_id`, `usuario_adotante_id` e `data_adocao` nulos, conservando campos, IDs e situação anterior. Ações do DAO usam `?` para valores. `conectar()` habilita chaves estrangeiras, confirma transações bem-sucedidas, faz rollback em exceções e fecha todas as conexões.
