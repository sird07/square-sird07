# vecinos.py - publicaciones ajenas para que Samir comente, en el aviso del cierre (v2, 22-dic-2026)
# Uso: python3 vecinos.py [minutos=360] [vistas=40]
# Lista hasta 6 publicaciones ajenas y recientes sobre Bitcoin, en español, con vistas suficientes.
# Solo lee el listado público por hashtag. No comenta ni publica: Samir escribe y publica sus comentarios a mano.
# v2: 6 horas y 40 vistas (con 90 minutos y 300 vistas casi nunca había candidatos), solo español (campo
#     detectedLanguage de Square; si falta, la heurística de antes) y hasta 8 páginas por hashtag.
import json, re, subprocess, sys, time
U='https://www.binance.com/bapi/composite/v4/friendly/pgc/content/queryByHashtag?hashtag={}&pageIndex={}&pageSize=100&orderBy=LATEST'
MIN=int(sys.argv[1]) if len(sys.argv)>1 else 360; VIS=int(sys.argv[2]) if len(sys.argv)>2 else 40
def get(url):
    try: return json.loads(subprocess.run(['curl','-s','-m','25','-H','clienttype: web','-H','lang: en','-H','content-type: application/json',url],capture_output=True,text=True).stdout)
    except Exception: return {}
ES=re.compile(r'\b(el|la|los|las|de|que|en|por|para|con|una|un|es|del|se|su|más|pero|como|ya)\b',re.I)
EN=re.compile(r'\b(the|and|of|to|is|in|for|that|with|this|it|are|as|on|at|be|has|not|but)\b',re.I)
def idioma(t):
    le=[c for c in t if c.isalpha()]
    if len(le)<60 or sum(c.isascii() or c in 'áéíóúñüÁÉÍÓÚÑÜ¿¡' for c in le)/len(le)<0.9: return None
    w=max(len(t.split()),1); e=len(ES.findall(t))/w; i=len(EN.findall(t))/w
    return 'es' if e>=0.12 and e>i else 'en' if i>=0.12 else None
ahora=time.time(); v={}
for tg in ('Bitcoin','BTC'):
    for pg in range(1,9):
        fd=(get(U.format(tg,pg)).get('data') or {}).get('feedData') or []
        viejo=False
        for x in fd:
            ts=int(x.get('date') or 0); ts=ts/1000 if ts>1e12 else ts; ed=(ahora-ts)/60
            if ed>MIN: viejo=True; continue
            t=' '.join(z for z in (x.get('title'),x.get('subTitle'),x.get('content')) if z); t=re.sub(r'\s+',' ',t).strip()
            if (x.get('username') or '').lower()=='sird07' or (x.get('viewCount') or 0)<VIS or x.get('isReplyPost') or not x.get('webLink'): continue
            if (x.get('authorRole') or 0)!=0 or x.get('partnerLabel') or x.get('redEnvelop') or x.get('isAssociateRedEnvelop'): continue  # cuentas oficiales, socios y sobres rojos
            if not re.search(r'bitcoin|\bBTC\b',t,re.I): continue
            dl=str(x.get('detectedLanguage') or '').lower(); lg=('es' if dl.startswith('es') else None) if dl else ('es' if idioma(t)=='es' else None)
            if lg: v[str(x['id'])]=dict(vistas=x['viewCount'],minutos=round(ed),idioma=lg,autor=x.get('authorName') or x.get('username'),comentarios=x.get('commentCount') or 0,enlace=x['webLink'],texto=t[:260])
        if len(fd)<100 or viejo: break
c=sorted(v.values(),key=lambda q:-q['vistas'])[:6]
json.dump(c,open('vecinos.json','w'),ensure_ascii=False,indent=1)
print('VECINOS:',len(c),f'publicaciones ajenas de los últimos {MIN} min con {VIS} vistas o más' if c else f'ninguno (nadie en español pasó de {VIS} vistas en los últimos {MIN} min): no agregues publicaciones para comentar')
for q in c: print(f"- {q['vistas']} vistas | hace {q['minutos']} min | {q['idioma']} | {q['autor']} | {q['comentarios']} comentarios | {q['enlace']}\n  {q['texto']}")
