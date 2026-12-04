# The Sacred Test

Funil de venda do Time To Flourish (`/thrive`, `/up1` a `/up5`) e a Library do comprador (`/app`). É um site de páginas paradas no GitHub Pages: o que está no ramo `main` é o que está no ar. As palavras do projeto estão em `GLOSSARY.md` e as decisões em `docs/adr/`.

O repositório é público. Nunca entram aqui dados de compradores (nomes, e-mails, pedidos de oração, comentários), senhas nem cookies de sessão.

## Library

A Library do comprador mora em `app/`: páginas paradas, sem etapa de build e sem dependência. O que o comprador faz (nome, Mornings, Journal, linhas e dias marcados nos produtos) fica guardado só no aparelho dele, por `app/assets/library.js`. Cada e-mail é uma Conta (qualquer e-mail entra desde 04/12/2026, até a compra ser conferida).

- **Bateria de testes**, da raiz do repositório (uns 2 minutos):
  - `python3 tests/library/run.py` roda tudo, num servidor local.
  - `python3 tests/library/run.py --only journal` roda só `tests/library/test_journal.py`.
  - `python3 tests/library/run.py --base-url https://thesacredtest.com` roda a mesma bateria contra o site no ar.
- **Produtos.** Todos abertos para todos (ADR 0002): cada um em `app/p/<produto>/`, cada item numa página que se imprime. O que o comprador escreve e marca neles fica no aparelho, por `app/assets/practice.js`. Os roteiros dos áudios guiados ficam em `tools/audio/`, e os MP3 em `app/assets/audio/`.
- **Cópia bruta.** A captura da Library antiga traz dados da conta usada e textos de compradores: fica fora do Git, numa pasta ao lado do repositório. As ferramentas de `tools/library-import/` leem dela.
- **Mudança na Library** entra por um ramo e só vai ao `main` com a bateria inteira passando.

## Agent skills

### Issue tracker

As tarefas e especificações ficam nas Issues do GitHub deste repositório (CLI `gh`). See `docs/agents/issue-tracker.md`.

### Triage labels

As cinco etiquetas padrão, com os nomes padrão: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: um `GLOSSARY.md` e `docs/adr/` na raiz. See `docs/agents/domain.md`.
