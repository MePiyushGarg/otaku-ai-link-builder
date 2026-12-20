from urllib.parse import urlparse
from .utils import domain_of

GOOD_HINTS=('anime','manga','figure','collect','otaku','japan','comic','hobby','toy','review','gift','blog','culture')
BAD_HINTS=('casino','crypto','adult','essay','coupon','betting','loan','pharma','viagra','gambling')

def score_prospect(row, brand_domain):
    text=(row.get('domain','')+' '+row.get('title','')+' '+row.get('snippet','')).lower()
    score=20
    score += min(45, sum(9 for k in GOOD_HINTS if k in text))
    score -= min(60, sum(20 for k in BAD_HINTS if k in text))
    try:
        p=urlparse(row.get('url',''))
        if p.scheme=='https': score+=8
        if len(p.netloc.split('.'))>=2: score+=4
    except Exception: pass
    if not row.get('url','').startswith('http'): score=0
    return max(0,min(100,score))
