---
status: accepted
---

# Todos os produtos abertos para todos

Até 04/12/2026 a Library mostrava seis produtos em "Not in your library yet", cada um só com a página "see what's inside" (Showcase) e um botão de compra que nunca recebeu link. O conteúdo deles não existia: a conta usada na captura da Library antiga só tinha o Time To Flourish. O dono decidiu que todo mundo que entra na Library recebe todos os produtos (04/12/2026).

## Considered Options

- **Abrir cada produto só para quem comprou o upsell**: recusado. A Library não sabe quem comprou o quê (ADR 0001), e o dono quer todos os produtos para todos.

## Consequences

- O conteúdo dos seis produtos foi escrito do zero, item por item, como cada Showcase prometia; os quatro áudios guiados foram gerados com voz de IA a partir dos roteiros em `tools/audio/`.
- Os Showcases, a lista de links de checkout (`checkout.js`) e o `showcase.js` saíram. Os endereços antigos (`/app/unlock/<produto>/`, `/app/family/`) levam à página do produto.
- Os upsells do funil (`/up1` a `/up5`) continuam vendendo os mesmos produtos; quem não compra também os recebe na Library.
- O que o comprador escreve e marca nos produtos fica só no aparelho, como o Journal.
