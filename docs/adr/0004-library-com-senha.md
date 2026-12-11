---
status: accepted
---

# Library com conta e senha, só para o Comprador da Library

Decisão do dono (10/12/2026), no lugar do ADR 0001: a Library só abre para o Comprador da Library, com e-mail e senha. Na primeira entrada a pessoa não digita o nome (ele vem do Lead guardado) e só cria a senha, pelo Link de senha que chega no E-mail da Library. Nas próximas, entra com e-mail e senha. A Conta (nome, Mornings, Journal e o que foi marcado) passa a ficar no servidor e abre em qualquer aparelho. O nome pode ser corrigido na Library e vale em todos os Scripts.

## Considered Options

- **Só o e-mail, sem senha** (primeira ideia do dono): trocada por e-mail e senha.
- **Criar a senha só digitando o e-mail, sem prova**: recusado. Quem soubesse o e-mail de um comprador criaria a senha antes dele e leria o Journal. A prova é o Link de senha, que só chega na caixa do comprador.
- **Projeto separado no Supabase para o Sacred Test**: recusado. Os Leads e as compras já estão no projeto do Golden Tool, e o plano grátis tem só 2 projetos.

## Consequences

- As Contas ficam no mesmo cadastro do app do Golden Tool: quem comprou os dois com o mesmo e-mail usa a mesma senha nos dois (7 dos primeiros compradores já tinham senha lá).
- Os e-mails de conta do próprio Supabase dizem "Golden Tool" e saem no máximo 2 por hora, então nenhum e-mail do Sacred Test sai por ele: o E-mail da Library e o "Forgot password?" saem pelo Resend do Sacred Test.
- Os 22 que compraram entre 28/11 e 06/12 (antes de o Lead ser guardado) entram como Comprador da Library com o primeiro nome registrado na venda e recebem um E-mail da Library. O que tinham no aparelho sobe para a Conta na primeira entrada.
- Reembolso ou chargeback avisado pela Digistore bloqueia a entrada.
