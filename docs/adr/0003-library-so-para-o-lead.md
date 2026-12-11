# A Library só vai para o Lead que paga com o mesmo e-mail

A Seed é cobrada no mesmo produto da Digistore24 que o Golden Tool (772944, com os mesmos quatro planos), então a compra sozinha não diz de qual oferta veio. Decisão do dono (10/12/2026): guardar o nome e o e-mail de quem passa pela `/thrive` (o Lead) e, quando a Digistore avisar a compra, mandar o E-mail da Library só se o e-mail da compra for igual ao de um Lead. Qualquer outra compra (outro e-mail no checkout, ou o "Buy Now" da página principal, que pula o funil) recebe o e-mail do Golden Tool, como antes. Para o e-mail quase sempre bater, a Seed abre o checkout já preenchido com o nome e o e-mail do Lead.

## Considered Options

- **Produto próprio do Sacred Test na Digistore.** Separa as compras na origem, mas a aprovação da Digistore leva dias e muda o funil de upsell.
- **Marca `custom` no link do checkout**, que a Digistore devolve no aviso da compra. Reconheceria quem troca o e-mail no checkout, mas o dono quer a regra do e-mail igual.

## Consequences

- Quem comprou antes disso ir ao ar não recebe o E-mail da Library: os e-mails do funil se perdiam e o dono decidiu não reenviar.
- O E-mail da Library sai do domínio thesacredtest.com, numa chave do Resend que só manda por ele, e não mostra nada do Nevian.
