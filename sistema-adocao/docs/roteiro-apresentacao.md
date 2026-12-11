# Roteiro de apresentação — 13 a 15 minutos

## Apresentação técnica — 5 minutos

### Problema e objetivo — 45 segundos

Explicar que informações de animais para adoção podem ficar dispersas e que também é importante registrar quem publicou e quem adotou. O sistema organiza anúncios e associa as ações a contas de usuário.

### Tecnologias e arquitetura — 1 minuto

Apresentar Flask e Python na aplicação, HTML/CSS na interface e SQLite na persistência. Mostrar as camadas: modelos validam e representam entidades; DAOs acessam dados; `app.py` coordena as requisições; templates exibem os resultados.

### POO — 1 minuto

Mostrar `Animal` e `Usuario`: cada classe agrupa estado e regras relacionadas à entidade. `Animal.validar()` verifica dados do anúncio; `Usuario` valida nome, e-mail e senha e verifica o hash. `ErroValidacao` e `ErroValidacaoUsuario` comunicam dados inválidos. O domínio não precisa de hierarquia de herança nem polimorfismo.

### DAO, relações e segurança — 1 minuto e 15 segundos

Explicar `AnimalDAO` e `UsuarioDAO`, SQL parametrizado e chaves estrangeiras. Contas guardam senha em hash Werkzeug. Sessão Flask armazena o ID do usuário. Formulários POST carregam token CSRF. O DAO confere propriedade no SQL; a adoção atualiza situação, adotante e data numa única operação condicional.

### Migração e transição — 1 minuto

Mostrar `database/schema.sql` e `inicializar_banco()`. Antes da alteração de um banco antigo, o sistema cria backup; anúncios legados continuam visíveis com referências de usuário nulas. Passar para a demonstração.

## Demonstração prática — 5 minutos

1. Mostrar que um visitante pode navegar, pesquisar e filtrar anúncios (30 s).
2. Criar uma conta e mostrar que o login é criado sem gravar a senha em texto puro (45 s).
3. Publicar um animal e conferir o nome de quem publicou no cartão (45 s).
4. Mostrar que o próprio publicador não pode adotar e que só ele vê os controles de edição/remoção (45 s).
5. Entrar com outra conta, adotar o animal e conferir situação, contadores e data (1 min).
6. Abrir Minha Conta para mostrar dados, anúncios e adoções (30 s).
7. Editar e remover um anúncio próprio; sair da conta (45 s).

Use contas e animais fictícios e remova os anúncios de demonstração ao terminar.

## Arguição técnica — 3 a 5 minutos

Distribuir as perguntas entre integrantes. Consultar `models/`, `dao/`, `database/` e `app.py` para apontar a implementação correspondente.

## Conclusão — 20 segundos

Retomar a finalidade: publicar animais, atribuir responsabilidade e registrar adoções com persistência, autorização e validação. Agradecer e abrir para perguntas.

## Perguntas prováveis e respostas

1. **Qual problema o sistema trata?** Organiza anúncios de animais e registra quem publicou e quem adotou.
2. **Um visitante precisa criar conta para pesquisar?** Não. A página pública permite listar, pesquisar e filtrar; publicar e adotar exige autenticação.
3. **O que a classe `Animal` representa?** Os dados do anúncio, incluindo publicador, adotante, situação e data, além das validações dos campos.
4. **O que a classe `Usuario` representa?** Nome de usuário, e-mail e hash da senha, com métodos de validação e verificação da senha.
5. **A senha fica em texto puro?** Não. `generate_password_hash` do Werkzeug gera o hash; `check_password_hash` verifica no login.
6. **Que algoritmo de hash é utilizado?** A aplicação delega a escolha ao padrão de `generate_password_hash` da versão instalada do Werkzeug; o projeto não implementa o algoritmo manualmente.
7. **Que dados ficam na sessão?** Somente o ID do usuário autenticado; o conteúdo é assinado pela chave secreta do Flask.
8. **Por que há token CSRF?** Para rejeitar POST sem o token imprevisível guardado na sessão; a comparação usa `hmac.compare_digest`.
9. **Qual é o papel de `UsuarioDAO`?** Criar contas e buscar uma conta por ID ou nome/e-mail para autenticação.
10. **Qual é o papel de `AnimalDAO`?** Executar CRUD, pesquisa, filtros, contadores, consultas da Minha Conta e adoções sem SQL nas rotas.
11. **Como se impede SQL injection?** Valores de usuário são enviados como parâmetros `?`, separados das instruções SQL.
12. **Como o banco relaciona publicador e adotante?** `animais.usuario_publicador_id` e `usuario_adotante_id` referenciam `usuarios.id`; são nulos para anúncios antigos sem conta associada.
13. **O publicador pode adotar o próprio animal?** Não. A rota informa o caso e a condição atômica do DAO exclui o ID do publicador.
14. **Como são impedidas duas adoções simultâneas?** Uma instrução condicional `UPDATE` só altera se o animal ainda está disponível e sem adotante; apenas uma chamada pode atualizar a linha.
15. **O que é gravado quando ocorre uma adoção?** Situação adotada, ID do adotante e `CURRENT_TIMESTAMP` em `data_adocao`.
16. **Como impedir edição de anúncio alheio?** A rota verifica o publicador e o `UPDATE` do DAO também inclui `usuario_publicador_id` na cláusula `WHERE`.
17. **Como impedir exclusão de anúncio alheio?** A rota confere a conta, e o `DELETE` inclui o ID do publicador como condição.
18. **O que há em Minha Conta?** Nome de usuário, e-mail, animais publicados pela conta e animais adotados por ela.
19. **Como um banco antigo é migrado?** O inicializador cria backup antes de alterar, cria a tabela de usuários e adiciona as três colunas com `ALTER TABLE ADD COLUMN`.
20. **Os animais antigos desaparecem?** Não. IDs e campos são preservados; os novos campos de usuário e data ficam nulos.
21. **Por que as relações são opcionais?** Para conservar registros antigos que foram criados antes do sistema de contas.
22. **Como a conexão é fechada?** `conectar()` é um gerenciador de contexto que confirma em sucesso, reverte exceções e fecha a conexão no `finally`.
23. **Qual é a responsabilidade de `schema.sql`?** Definir tabelas, unicidade, restrições e chaves estrangeiras para novas instalações.
24. **Como definir uma chave secreta estável?** Definir `FLASK_SECRET_KEY` no ambiente antes de iniciar a aplicação; sem ela, a execução local usa uma chave aleatória.
25. **O que não foi implementado?** Não há recuperação de senha, confirmação de e-mail, papéis administrativos, upload de fotos nem exclusão de contas.
