# Checklist de entrega — contas e adoção

Verificado em 11/12/2026. A bateria funcional usou um banco temporário. A migração de atualização foi aplicada ao banco do projeto após gerar backup e comparar os registros antes/depois.

- [x] Cadastro/login/logout de usuários; nome e e-mail únicos, sem distinção de caixa no SQLite.
- [x] Senhas armazenadas com hash Werkzeug e nunca enviadas aos templates.
- [x] Sessão Flask guarda ID do usuário; rotas privadas exigem autenticação.
- [x] Token CSRF verificado em todo POST; POST sem token retorna HTTP 400.
- [x] Anúncios novos ligados ao usuário publicador e nome do publicador exibido.
- [x] Adoção salva conta adotante, data/hora e situação.
- [x] Autoadoção impedida na rota e na atualização condicional do DAO.
- [x] Duplicidade/concorrência impedidas por um único `UPDATE` condicional no SQLite.
- [x] Edição e remoção verificam o proprietário na rota e no DAO.
- [x] Minha Conta mostra nome, e-mail, anúncios publicados e animais adotados.
- [x] Visitantes podem navegar, pesquisar e filtrar; publicação e adoção exigem login.
- [x] SQLite, `schema.sql`, chaves estrangeiras e SQL parametrizado.
- [x] Migração aditiva com backup; nenhuma tabela removida.
- [x] Dois registros antigos preservados com seus valores originais e referências novas nulas.
- [x] README, documentação técnica, roteiro e UML atualizados.
- [x] `.gitignore` ignora banco local e backups (`*.db`), ambientes virtuais, bytecode e arquivos locais.
- [x] Testes temporários passaram: criação de usuário, login válido/inválido, e-mail/nome duplicados, publicação autenticada, publicador visível, autoadoção, adoção normal/repetida/simultânea, edição/exclusão não autorizadas, CSRF, logout, listas da conta, persistência e migração de dados legados.
- [x] Páginas públicas de listagem, login e cadastro renderizadas; módulos Python compilados.
- [x] Banco real íntegro após migração: dois animais, zero contas, FKs válidas; conteúdo dos registros confere com o backup.
- [x] Nenhum push realizado.

## Limite de publicação

O Git não está disponível neste ambiente e a pasta não contém `.git`, portanto não foi possível verificar ou preparar o histórico/remoto. Para publicar, instale Git, inicialize o repositório nessa pasta, revise `git status` e confirme que nenhum `*.db` foi adicionado ao índice antes de commit/push. O push continua a cargo dos integrantes.
