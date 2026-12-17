# radar.py - radar de noticias de BTC de Binance News (sin cambios desde el 13-dic-2026). Uso: python3 radar.py <horas>
import json, re, subprocess, sys, datetime as dt
H=int(sys.argv[1]); now=dt.datetime.now(dt.timezone.utc); out=[]; e=0; n=0
K=r'bitcoin|\bBTC\b|\bETFs?\b|Strategy|Saylor|miner|mining|hashrate|halving|satoshi|\bFed\b|FOMC|\bSEC\b|quantum|treasury|reserve|hack|exploit|withdrawal|\b(CPI|PPI|PCE|GDP)\b|inflation|payroll|jobs report|unemployment|Powell|rate (cut|hike|decision)|outage|halt|suspend|insolv|bankrupt|depeg|CFTC|lawsuit'
for pg in range(1,121):
    try: vos=json.loads(subprocess.run(['curl','-s','-m','20','-H','clienttype: web','-H','lang: en',f'https://www.binance.com/bapi/composite/v4/friendly/pgc/feed/news/list?pageIndex={pg}&pageSize=20&strategy=6&tagId=0&featured=false'],capture_output=True,text=True).stdout)['data']['vos']
    except Exception: break
    if not vos: break
    for x in vos:
        e=(now.timestamp()-int(x['date']))/3600; r=x.get('subTitle') or ''; n+=1
        if 0<=e<=H and re.search(K,x['title']+' '+r,re.I): out.append(dict(hace_h=round(e,1),hora=dt.datetime.fromtimestamp(int(x['date']),dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),titulo=x['title'],resumen=r[:500],vistas=int(x.get('viewCount') or 0),comentarios=int(x.get('commentCount') or 0),enlace=x.get('webLink')))
    if e>=H: break
out.sort(key=lambda o:-o['vistas']); json.dump(out,open('radar.json','w'),ensure_ascii=False,indent=1)
print(len(out),'notas de BTC de las ultimas',H,'h (de',n,'leidas; cubre',round(e,1),'h) | vistas coment hace titulo')
for o in out[:30]: print(str(o['vistas']).rjust(7),str(o['comentarios']).rjust(5),f"{o['hace_h']:5.1f}h",o['titulo'][:105])
