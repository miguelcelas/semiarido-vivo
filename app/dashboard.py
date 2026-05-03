import pandas as pd
import streamlit as st
from .collector import collect_all, seed_sources
from .db import connect, upsert_source

st.set_page_config(page_title='Semiárido Vivo | Curadoria', layout='wide')
st.markdown('''
<link rel="stylesheet" href="https://use.typekit.net/rjs6bjw.css">
<style>
:root { --sv-verde:#24483f; --sv-areia:#f4ead8; --sv-laranja:#c86b36; }
.stApp { background: var(--sv-areia); }
h1,h2,h3,.stMetric label { font-family: field-gothic-compact, Field Gothic, sans-serif !important; color: var(--sv-verde); }
html, body, [class*="css"] { font-family: pacaembu, system-ui, sans-serif !important; }
.news-card { background:#fffaf0; border:1px solid #e8dcc4; border-radius:18px; padding:18px; margin-bottom:14px; }
.news-title { font-size:1.2rem; font-weight:800; color:var(--sv-verde); }
.news-meta { color:#765; font-size:.9rem; margin-top:6px; }
</style>
''', unsafe_allow_html=True)

seed_sources()

st.title('Semiárido Vivo — Curadoria de Notícias')
st.caption('Conteúdos coletados a partir de 01/01/2026, com filtros por data, estado, tema e fonte.')

with st.sidebar:
    st.header('Atualização')
    if st.button('🔄 Atualizar agora'):
        with st.spinner('Coletando notícias...'):
            total = collect_all()
        st.success(f'Coleta concluída. {total} itens processados.')

    st.header('➕ Nova fonte')
    with st.form('nova_fonte'):
        name = st.text_input('Nome do veículo/fonte')
        url = st.text_input('URL')
        state = st.text_input('Estado/região', placeholder='PE, BA, NE, BR...')
        tipo = st.selectbox('Tipo', ['site','oficial','universidade','dados','agregador','redes'])
        paywall = st.checkbox('Tem paywall?')
        submitted = st.form_submit_button('Adicionar fonte')
        if submitted and name and url:
            upsert_source({'name':name,'url':url,'state':state,'region':state,'type':tipo,'paywall':paywall})
            st.success('Fonte adicionada. Clique em Atualizar agora para coletar.')

con = connect()
df = pd.read_sql_query('SELECT * FROM news WHERE COALESCE(published_at, "2026-01-01") >= "2026-01-01" ORDER BY COALESCE(published_at,collected_at) DESC, relevance_score DESC', con)
sources = pd.read_sql_query('SELECT * FROM sources ORDER BY name', con)
con.close()

if df.empty:
    st.info('Ainda não há notícias. Clique em “Atualizar agora” para iniciar a coleta.')
else:
    c1,c2,c3,c4 = st.columns(4)
    c1.metric('Notícias', len(df))
    c2.metric('Fontes ativas', len(sources))
    c3.metric('Estados/regiões', df['state'].nunique())
    c4.metric('Temas', df['theme'].nunique())

    with st.expander('Filtros', expanded=True):
        cols = st.columns(4)
        estados = cols[0].multiselect('Estado/região', sorted(df['state'].dropna().unique()))
        temas = cols[1].multiselect('Tema', sorted(df['theme'].dropna().unique()))
        veiculos = cols[2].multiselect('Veículo', sorted(df['source_name'].dropna().unique()))
        termo = cols[3].text_input('Busca')

    view = df.copy()
    if estados: view = view[view['state'].isin(estados)]
    if temas: view = view[view['theme'].isin(temas)]
    if veiculos: view = view[view['source_name'].isin(veiculos)]
    if termo:
        t = termo.lower(); view = view[view.apply(lambda r: t in f"{r['title']} {r['summary']}".lower(), axis=1)]

    st.subheader('Entradas para newsletter')
    newsletter = []
    for _, r in view.iterrows():
        lock = ' 🔒' if r['paywall'] else ''
        block = f"✏️ {r['title']}\n👉🏾 {r['summary']}\n📰 {r['source_name']}\n🔗 {r['url']}{lock}"
        newsletter.append(block)
        st.markdown(f'''<div class="news-card"><div class="news-title">✏️ {r['title']}</div>
        <p>👉🏾 {r['summary']}</p><div class="news-meta">📰 {r['source_name']} · {r['state']} · {r['theme']} · score {r['relevance_score']}</div>
        <div>🔗 <a href="{r['url']}" target="_blank">abrir matéria</a>{lock}</div></div>''', unsafe_allow_html=True)

    st.download_button('⬇️ Baixar seleção em TXT', '\n\n'.join(newsletter), 'newsletter-semiarido-vivo.txt')
    st.download_button('⬇️ Baixar banco filtrado em CSV', view.to_csv(index=False).encode('utf-8'), 'curadoria-semiarido-vivo.csv', 'text/csv')
