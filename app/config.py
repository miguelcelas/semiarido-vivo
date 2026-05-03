from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / 'data'
DB_PATH = DATA_DIR / 'noticias.db'
SOURCES_PATH = ROOT / 'config' / 'sources.json'
MIN_DATE = '2026-01-01'

SEMIARIDO_STATES = ['AL','BA','CE','MA','MG','PB','PE','PI','RN','SE']

THEME_KEYWORDS = {
    'Clima e seca': ['seca','estiagem','chuva','clima','inmet','calor','temperatura','alerta meteorológico'],
    'Água e convivência': ['cisterna','água','adutora','saneamento','convivência com o semiárido','recursos hídricos'],
    'Agricultura familiar': ['agricultura familiar','agroecologia','produção rural','assentamento','pronaf','safra'],
    'Meio ambiente': ['caatinga','desmatamento','biodiversidade','energia','eólica','solar','licenciamento'],
    'Direitos humanos': ['direitos humanos','quilombola','indígena','violência','mulheres','racismo','território'],
    'Políticas públicas': ['governo','prefeitura','estado','ministério','sudene','programa','edital','investimento'],
    'Educação e ciência': ['universidade','pesquisa','uf','if','uva','univasf','unimontes','ciência'],
    'Dados e transparência': ['dados','mapa','levantamento','pesquisa','indicador','atlas','censo']
}

RELEVANCE_KEYWORDS = [
    'semiárido','sertão','agreste','caatinga','seca','estiagem','cisterna','sudene','convivência',
    'agricultura familiar','quilombola','indígena','clima','água','norte de minas',
    'alagoas','bahia','ceará','maranhão','minas gerais','paraíba','pernambuco','piauí','rio grande do norte','sergipe'
]
