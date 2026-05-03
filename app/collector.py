import json, re
from datetime import datetime, timezone
from urllib.parse import urljoin
import requests, feedparser, trafilatura
from bs4 import BeautifulSoup
from dateutil import parser as dateparser
from .config import SOURCES_PATH, MIN_DATE, THEME_KEYWORDS, RELEVANCE_KEYWORDS
from .db import init_db, upsert_source, insert_news, connect

HEADERS = {'User-Agent':'Semiárido Vivo Curadoria/0.1 (+https://semiaridovivo.com)'}
FEED_CANDIDATES = ['/feed','/rss','/rss.xml','/feed.xml','/noticias/feed']
MIN_DT = datetime.fromisoformat(MIN_DATE).replace(tzinfo=timezone.utc)

def load_sources():
    with open(SOURCES_PATH, encoding='utf-8') as f:
        return json.load(f)

def seed_sources():
    init_db()
    for source in load_sources():
        upsert_source(source)

def active_sources():
    seed_sources()
    con = connect(); rows = con.execute('SELECT * FROM sources WHERE active=1').fetchall(); con.close()
    return [dict(r) for r in rows]

def clean(text):
    return re.sub(r'\s+', ' ', text or '').strip()

def short_summary(text, limit=180):
    text = clean(re.sub(r'<[^>]+>', '', text or ''))
    if len(text) <= limit: return text
    return text[:limit-1].rsplit(' ',1)[0] + '…'

def parse_date(value):
    if not value: return None
    try:
        dt = dateparser.parse(str(value))
        if not dt: return None
        if not dt.tzinfo: dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None

def score_and_theme(title, summary):
    hay = f'{title} {summary}'.lower()
    score = sum(2 if kw in hay else 0 for kw in RELEVANCE_KEYWORDS)
    theme_scores = {theme: sum(1 for kw in kws if kw in hay) for theme, kws in THEME_KEYWORDS.items()}
    theme = max(theme_scores, key=theme_scores.get) if max(theme_scores.values() or [0]) > 0 else 'Geral'
    return score, theme

def discover_feed(base_url):
    for suffix in FEED_CANDIDATES:
        url = urljoin(base_url.rstrip('/')+'/', suffix.lstrip('/'))
        try:
            feed = feedparser.parse(url)
            if feed.entries: return url
        except Exception:
            pass
    return None

def collect_feed(source, feed_url):
    feed = feedparser.parse(feed_url)
    items = []
    for entry in feed.entries[:30]:
        dt = parse_date(getattr(entry,'published',None) or getattr(entry,'updated',None))
        if dt and dt < MIN_DT: continue
        title = clean(getattr(entry,'title',''))
        link = getattr(entry,'link','')
        summary = short_summary(getattr(entry,'summary',''))
        score, theme = score_and_theme(title, summary)
        if score <= 0 and source.get('type') not in ['oficial','dados','universidade']: continue
        items.append({
            'title': title, 'summary': summary, 'source_name': source['name'], 'url': link,
            'published_at': dt.date().isoformat() if dt else None, 'state': source.get('state'),
            'theme': theme, 'relevance_score': score, 'paywall': source.get('paywall', False)
        })
    return items

def collect_homepage(source):
    try:
        html = requests.get(source['url'], headers=HEADERS, timeout=20).text
    except Exception:
        return []
    soup = BeautifulSoup(html, 'html.parser')
    links = []
    for a in soup.select('a[href]')[:250]:
        text = clean(a.get_text(' '))
        href = urljoin(source['url'], a['href'])
        if len(text) >= 18 and source['url'].split('//')[-1].split('/')[0].replace('www.','') in href:
            links.append((text, href))
    seen, items = set(), []
    for title, link in links:
        if link in seen: continue
        seen.add(link)
        score, theme = score_and_theme(title, '')
        if score <= 0: continue
        items.append({'title': title, 'summary': short_summary(title), 'source_name': source['name'], 'url': link,
                      'published_at': None, 'state': source.get('state'), 'theme': theme,
                      'relevance_score': score, 'paywall': source.get('paywall', False)})
        if len(items) >= 10: break
    return items

def collect_all():
    seed_sources()
    total = 0
    for source in active_sources():
        feed_url = discover_feed(source['url'])
        items = collect_feed(source, feed_url) if feed_url else collect_homepage(source)
        for item in items:
            if not item.get('title') or not item.get('url'): continue
            insert_news(item); total += 1
    return total

if __name__ == '__main__':
    print(f'Itens processados: {collect_all()}')
