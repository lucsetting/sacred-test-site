---
status: superseded by ADR-0004
---

# Library sem login, aberta por link

A Library antiga (myblessingslibrary.com) conferia e-mail e senha num servidor ao qual o dono perdeu o acesso. A nova, em `/app`, é feita de páginas paradas neste mesmo repositório e abre para quem tem o link, porque assim fica no ar sem servidor novo e sem ligar a KashPay a um cadastro de compradores (dono, 29/11/2026).

## Considered Options

- **Login de verdade por comprador** (e-mail e senha, como antes): recusado por ora. Pede servidor, cadastro automático a cada venda e tira o site do GitHub Pages. Pode entrar depois, na frente das mesmas páginas.
- **Repositório privado no Cloudflare Pages**: recusado por ora. Esconderia os arquivos, mas mexe no funil que já está no ar e não muda quem consegue entrar.

## Consequences

- Quem recebe o link de outra pessoa entra, e o Blueprint pode ser baixado do repositório.
- O primeiro nome, a Journey e o Journal ficam guardados só no aparelho do comprador: trocar de celular ou limpar o navegador apaga.
- Tudo o que dependia do servidor saiu ou mudou: mural de orações, sala do Circle, comentários do Blueprint, contadores, presente dos 30 dias (saíram); lembrete da manhã (virou evento do calendário); pedido de reembolso (termina num e-mail para o suporte).
- Um Locked product não abre sozinho depois da compra: a Library não sabe quem comprou o quê.
