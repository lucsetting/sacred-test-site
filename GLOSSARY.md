# The Sacred Test / Time To Flourish

O funil de venda do Time To Flourish e a Library que o comprador recebe depois da compra.

## Language

### Oferta

**Seed**:
O pagamento do Time To Flourish, no valor que o comprador escolhe.
_Avoid_: preço, compra, ticket

**Lead**:
Quem deixou o primeiro nome e o e-mail na `/thrive`. Só o Lead que paga a Seed com esse mesmo e-mail recebe a Library (ADR 0003).
_Avoid_: cadastro, contato, inscrito

**Family Blessing**:
Oração com o primeiro nome de alguém que o comprador ama, uma para cada nome (até 3). Era uma segunda Seed; desde 04/12/2026 abre para todos na Library.
_Avoid_: segunda semente, upsell da família

**Circle**:
O clube mensal (World's Largest Manifestation Club): guia, áudio diário de 7 minutos e ensino.
_Avoid_: clube, Manifestation Club, comunidade

### Library

**Library**:
O lugar onde o comprador abre tudo o que recebeu, em `/app`.
_Avoid_: entregável, área de membros, app, My Blessings Library antigo

**Conta**:
O que um Comprador da Library guarda: primeiro nome, Mornings, Journal e o que foi escrito ou marcado nos produtos. Fica no servidor e abre em qualquer aparelho com o e-mail e a senha (ADR 0004).
_Avoid_: login, cadastro, usuário

**E-mail da Library**:
O e-mail que o Comprador da Library recebe de "The Sacred Test", com o Link de senha para criar a senha da Conta.
_Avoid_: entregável, e-mail de acesso, e-mail do Golden Tool

**Comprador da Library**:
O Lead que pagou a Seed com o mesmo e-mail, ou um dos que compraram antes de 10/12/2026 e foram incluídos. Só ele cria senha e entra na Library; quem pede reembolso ou chargeback deixa de entrar.
_Avoid_: cliente, assinante, membro

**Link de senha**:
O link pessoal, no E-mail da Library ou pedido na entrada, que deixa o Comprador da Library criar a senha sem digitar mais nada. Vale até a senha ser criada; "Forgot password?" manda outro para trocar a senha.
_Avoid_: magic link, link de acesso, convite

**Página de obrigado**:
Onde a KashPay deixa o comprador depois da compra (`/thank-you/`). Um botão abre a Library já com o e-mail e o primeiro nome dele, sem passar pelas caixas da entrada.
_Avoid_: thank you page, página de sucesso, login

**Script**:
A oração do Time To Flourish escrita com o primeiro nome do comprador (Divine Manifestation Script).
_Avoid_: oração, roteiro

**Blueprint**:
O guia em PDF de 290 páginas (Faith & Abundance Blueprint), com um caminho de 30 dias.
_Avoid_: e-book, PDF, guia

**Product**:
Cada coisa que a Library entrega, com página própria em `/app/p/<produto>/`: Time To Flourish, Family Blessing, The Key to Prosperity, o Circle, The Miracle Moment, The Gnosis Code e The Abundance Rituals. Desde 04/12/2026 todos abrem para todos (ADR 0002).
_Avoid_: upsell, Locked product, produto bloqueado

**Item**:
Uma parte de um Product (guia, áudio, diário, livro de rituais), numa página que se lê no celular e se imprime, em `/app/p/<produto>/<item>/`.
_Avoid_: módulo, aula, PDF

**Showcase**:
A antiga página "see what's inside" de um produto trancado. Saiu em 04/12/2026; o endereço dela leva ao Product.
_Avoid_: página de venda, unlock

### Journey

**Journey**:
O progresso do comprador na Library: Mornings, Seal, Promises, dias do Blueprint e Journal.
_Avoid_: progresso, trilha

**Morning**:
Um dia em que o comprador rezou o Script e tocou em Amen.
_Avoid_: dia, vela, check-in

**Seal**:
A marca que o comprador recebe ao completar 7 Mornings.
_Avoid_: selo, badge, conquista

**Promise**:
Um versículo da Bíblia King James revelado a cada Morning e guardado no álbum de 40.
_Avoid_: versículo, carta

**Journal**:
As linhas que o comprador escreve de manhã e à noite, que só ele lê.
_Avoid_: diário, notas
