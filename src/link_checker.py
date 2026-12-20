import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from .utils import domain_of

def check_link(page_url, site_url, timeout=15, user_agent='OtakuOriginalsBacklinkResearch/1.0'):
    result={'source_url':page_url,'target_url':site_url,'status':'unreachable','http_status':'','link_found':False,'rel':'','anchor_text':'','error':''}
    try:
        r=requests.get(page_url,headers={'User-Agent':user_agent},timeout=timeout,allow_redirects=True)
        result['http_status']=r.status_code
        if r.status_code>=400: result['status']='http_error'; return result
        soup=BeautifulSoup(r.text,'html.parser')
        wanted=domain_of(site_url)
        for a in soup.find_all('a',href=True):
            href=urljoin(r.url,a['href'])
            if domain_of(href)==wanted:
                result.update({'status':'live','link_found':True,'rel':' '.join(a.get('rel',[])) if isinstance(a.get('rel'),list) else str(a.get('rel','')),
                               'anchor_text':a.get_text(' ',strip=True)[:200]})
                return result
        result['status']='not_found'
    except Exception as e: result['error']=str(e)[:300]
    return result
