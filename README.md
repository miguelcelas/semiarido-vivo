# Semiárido Vivo — Curadoria de Notícias

Dashboard interativo em Python/Streamlit para curadoria de notícias do Semiárido brasileiro, com coleta diária, filtros por data, estado/região, tema e fonte, e exportação no formato da newsletter.

## Rodar localmente

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## O que esta primeira versão faz

- Coleta conteúdos de fontes cadastradas em `config/sources.json`.
- Tenta descobrir RSS automaticamente; se não encontrar, lê links recentes da página inicial.
- Mantém apenas conteúdos de 01/01/2026 em diante quando a data estiver disponível.
- Calcula relevância por palavras-chave ligadas ao Semiárido.
- Categoriza por tema: clima e seca, água, agricultura familiar, meio ambiente, direitos humanos, políticas públicas, educação/ciência, dados/transparência e geral.
- Permite adicionar novas fontes por botão no painel lateral.
- Salva dados em SQLite (`data/noticias.db`).
- Exporta entradas no formato:

```text
✏️ título/manchete
👉🏾 resumo de até 180 caracteres.
📰 nome do veículo
🔗 link da matéria 🔒
```

## Fontes Adobe

O app já carrega o kit informado:

```html
<link rel="stylesheet" href="https://use.typekit.net/rjs6bjw.css">
```

No CSS, os títulos usam `field-gothic-compact` e os textos usam `pacaembu`. Ajuste os nomes exatos se o Adobe Fonts indicar outra família no seu kit.

## Hospedagem

### Opção simples: Streamlit Community Cloud

1. Suba este repositório no GitHub.
2. Conecte o repositório ao Streamlit Community Cloud.
3. Aponte o app para `streamlit_app.py`.
4. Configure o DNS de `semiáridovivo.com` conforme instruções do provedor de hospedagem.

### Coleta diária pelo GitHub Actions

O arquivo `.github/workflows/daily-collect.yml` roda a coleta todos os dias às 09:00 UTC e tenta commitar o banco atualizado. Em hospedagens efêmeras, prefira trocar SQLite por Supabase/Postgres.

## Próximos passos recomendados

1. Trocar a regra simples de relevância por embeddings ou modelo de classificação.
2. Adicionar conectores específicos para governos estaduais, municipais, universidades e dados.gov.br via APIs/RSS oficiais.
3. Criar uma tabela `municipios_semiárido` para filtro geográfico fino.
4. Salvar logs de coleta por fonte para monitorar erros.
5. Migrar SQLite para Postgres/Supabase antes de lançar publicamente.

## Observações

- Redes sociais sem site estável exigem APIs, embed manual ou coleta autorizada. A Central Popular de Comunicação ficou fora da coleta automática inicial por não ter site próprio estável.
- Paywall é controlado por fonte no cadastro. Caso uma fonte tenha apenas parte do conteúdo fechado, marque manualmente ao revisar.


## Para adicionar nova fonte
```text
git add .
git commit -m "Atualização de fontes"
git push
```
