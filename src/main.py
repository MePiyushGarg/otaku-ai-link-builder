import os, sys, json, csv
from pathlib import Path
from urllib.parse import urlparse
from .utils import read_json, write_json, write_csv, domain_of
from .site_crawler import get_sitemap_urls, extract_page
from .gemini_engine import GeminiEngine
from .prospect_finder import find_prospects
from .quality import score_prospect
from .link_checker import check_link
from .auto_submit import submit_approved_directories

ROOT=Path(__file__).resolve().parents[1]

def main():
    settings=read_json('config/settings.json')
    site=settings['site_url'].rstrip('/')
    brand={k:settings[k] for k in ('site_url','brand_name','brand_description')}
    urls=get_sitemap_urls(site, settings['request_timeout_seconds'])
    manual=(ROOT/'config/product_urls.txt').read_text(encoding='utf-8').splitlines()
    urls=list(dict.fromkeys(urls+[u.strip() for u in manual if u.strip() and not u.strip().startswith('#')]))
    products=[]
    for u in urls:
        if len(products)>=settings['max_products']: break
        try:
            page=extract_page(u,settings['request_timeout_seconds'],settings['user_agent'])
            if page['is_product']:
                page['title']=page['title'] or page['url'].rstrip('/').split('/')[-1]
                products.append(page)
        except Exception as e: print(f'WARN page {u}: {e}')
    if not products:
        products=[{'url':site,'title':brand['brand_name'],'description':brand['brand_description'],'content_excerpt':brand['brand_description']}]
    ai=GeminiEngine(settings['gemini_model'])
    plan=ai.build_plan(brand,settings['niche_terms'],products,settings['max_search_queries'])
    prospects=find_prospects(plan.get('search_queries',[]),domain_of(site),settings['max_prospects_per_query'])
    for p in prospects: p['score']=score_prospect(p,domain_of(site))
    prospects=sorted(prospects,key=lambda x:x['score'],reverse=True)
    outreach=[]
    for p in prospects[:30]:
        product=products[0]
        try:
            draft=ai.personalize_outreach(brand,p,product)
            outreach.append({'prospect_url':p['url'],'domain':p['domain'],'score':p['score'],
                             'subject':draft.get('subject',''),'body':draft.get('body',''),'status':'draft_only'})
        except Exception as e: print(f'WARN outreach {p.get("url")}: {e}')
    old=[]
    backfile=ROOT/'reports/backlinks.csv'
    if backfile.exists():
        with backfile.open(encoding='utf-8-sig',newline='') as f: old=list(csv.DictReader(f))
    check_urls=list(dict.fromkeys([p['url'] for p in prospects if p.get('url')][:60]+[x.get('source_url','') for x in old if x.get('source_url')]))
    backlinks=[check_link(u,site,settings['request_timeout_seconds'],settings['user_agent']) for u in check_urls if u]
    submissions=[]
    if products: submissions=submit_approved_directories(settings,brand,products[0])
    write_csv('reports/prospects.csv',prospects,['url','domain','title','snippet','query','intent','score'])
    write_csv('reports/outreach.csv',outreach,['prospect_url','domain','score','subject','body','status'])
    write_csv('reports/backlinks.csv',backlinks,['source_url','target_url','status','http_status','link_found','rel','anchor_text','error'])
    run={'site':site,'products_found':len(products),'prospects_found':len(prospects),'outreach_drafts':len(outreach),
         'live_backlinks':sum(1 for x in backlinks if x['status']=='live'),'backlinks_checked':len(backlinks),
         'directory_submissions':submissions,'content_angles':plan.get('content_angles',[]),
         'notes':['Prospect scores are heuristic, not Google metrics.','Outreach is drafted only; no email is sent.',
                  'A live link is not a guarantee of ranking value.']}
    write_json('reports/run.json',run)
    summary=os.getenv('GITHUB_STEP_SUMMARY')
    md=f"## OtakuOriginals Backlink Builder\n\n- Product pages found: **{run['products_found']}**\n- Prospects found: **{run['prospects_found']}**\n- Outreach drafts: **{run['outreach_drafts']}**\n- Live backlinks verified: **{run['live_backlinks']} / {run['backlinks_checked']}**\n\n### Top prospects\n"
    for p in prospects[:10]: md+=f"- [{p['title'] or p['domain']}]({p['url']}) — score {p['score']}\n"
    md+='\n### Content angles\n'
    for a in plan.get('content_angles',[])[:8]: md+=f"- **{a.get('title','')}** — {a.get('angle','')}\n"
    if summary:
        with open(summary,'a',encoding='utf-8') as f: f.write(md)
    print(json.dumps(run,indent=2))

if __name__=='__main__': main()
