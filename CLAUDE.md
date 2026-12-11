# The Sacred Test

Funil de venda do Time To Flourish (`/thrive`, `/up1` a `/up5`) e a Library do comprador (`/app`). É um site de páginas paradas no GitHub Pages: o que está no ramo `main` é o que está no ar. As palavras do projeto estão em `GLOSSARY.md` e as decisões em `docs/adr/`.

O repositório é público. Nunca entram aqui dados de compradores (nomes, e-mails, pedidos de oração, comentários), senhas nem cookies de sessão.

## Library

A Library do comprador mora em `app/`: páginas paradas, sem etapa de build e sem dependência. Só abre com a sessão do Supabase Auth do projeto Supabase compartilhado (ADR 0004): o Comprador da Library cria a senha pelo Link de senha do E-mail da Library (`/app/welcome/#link=…`) e o nome vem da compra. `app/assets/library.js` é o único lugar que toca o armazenamento e fala com o Supabase (sessão por `fetch`, chave pública no código). O que o comprador faz (Mornings, Journal, linhas e dias marcados nos produtos) fica na Conta (`library_accounts`, no schema do projeto Supabase compartilhado): a Library baixa ao abrir, grava em segundo plano a cada mudança (a última gravação vence) e guarda uma cópia no aparelho para usar sem internet. No rodapé, "Your name" corrige o primeiro nome (vai para a Conta e vale em todos os Scripts) e "Sign out" apaga as cópias do aparelho.

- **Bateria de testes**, da raiz do repositório (uns 2 minutos):
  - `python3 tests/library/run.py` roda tudo, num servidor local.
  - `python3 tests/library/run.py --only journal` roda só `tests/library/test_journal.py`.
  - `python3 tests/library/run.py --base-url https://thesacredtest.com` roda a mesma bateria contra o site no ar.
  - Nenhum teste fala com o Supabase de verdade: `tests/library/support.py` tem um Supabase de mentira no navegador (`self.supabase`), e `named_page` entra por ele.
- **Prévia à mão:** `python3 tests/library/preview.py` serve o site numa porta local com o mesmo Supabase de mentira e compradores de demonstração @example.com (mostra os endereços, o Link de senha e a senha; para com Ctrl-C).
- **Produtos.** Todos abertos para todos (ADR 0002): cada um em `app/p/<produto>/`, cada item numa página que se imprime. O que o comprador escreve e marca neles vai para a Conta, por `app/assets/practice.js`. Os roteiros dos áudios guiados ficam em `tools/audio/`, e os MP3 em `app/assets/audio/`.
- **Cópia bruta.** A captura da Library antiga traz dados da conta usada e textos de compradores: fica fora do Git, numa pasta ao lado do repositório. As ferramentas de `tools/library-import/` leem dela.
- **Mudança na Library** entra por um ramo e só vai ao `main` com a bateria inteira passando.

## Agent skills

### Issue tracker

As tarefas e especificações ficam nas Issues do GitHub deste repositório (CLI `gh`). See `docs/agents/issue-tracker.md`.

### Triage labels

As cinco etiquetas padrão, com os nomes padrão: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: um `GLOSSARY.md` e `docs/adr/` na raiz. See `docs/agents/domain.md`.
