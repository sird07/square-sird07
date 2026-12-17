# inicio.py - portero y memoria de la tarea "Square Sird07" (v3, 17-dic-2026)
# Uso: python3 inicio.py   -> escribe memoria.json e imprime el VEREDICTO.
# v2: suma likes, comentarios, citas y compartidos; interaccion por 1.000 vistas;
#     votos de las encuestas; invitaciones del dia; banda y etiqueta de cada post;
#     alerta si Square marca un post como dudoso.
# v3: reconoce las etiquetas de la voz Sird07 (Diagnóstico, Lo que veo, En limpio, Estado, Señal).
import json, re, subprocess, datetime as dt
from zoneinfo import ZoneInfo
B=ZoneInfo('America/Bogota'); now=dt.datetime.now(B); h=now.hour; U='https://www.binance.com/bapi/composite/'
SR={12:'noticia',14:'pulso',16:'futuros',18:'cierre',20:'previa'}; G={k+1:v for k,v in SR.items()}
INV=re.compile(r'sígueme|síganme|sigue la cuenta',re.I)
ETQ=re.compile(r'^(Diagnóstico|Lo que veo|En limpio|Estado|Señal|Mi lectura|Para mí|Mi conclusión|En corto)\b',re.M)
def get(url,post=None):
    c=['curl','-s','-m','25','-H','clienttype: web','-H','lang: en','-H','content-type: application/json']
    if post: c+=['-X','POST','-d',post]
    return json.loads(subprocess.run(c+[url],capture_output=True,text=True).stdout)
def palabras(t): return len(' '.join(l for l in t.split('\n') if l.strip() and not l.strip().startswith('#')).split())
def banda(t):
    w=palabras(t); return 'corta' if w<=130 else 'media' if w<=170 else 'larga'
def encuesta(p):
    if not p: return None
    ops=p.get('options') or []
    return dict(votos=p.get('voteCount') or sum((o.get('count') or 0) for o in ops),opciones=[dict(texto=o.get('desc'),votos=o.get('count') or 0) for o in ops])
u=get(U+'v3/friendly/pgc/user/client','{"username":"sird07","getFollowCount":true}')['data']
pubs=[]; off='-1'
for _ in range(8):
    d=get(U+'v2/friendly/pgc/content/queryUserProfilePageContentsWithFilter?targetSquareUid='+u['squareUid']+'&filterType=ALL&timeOffset='+str(off))['data']
    for x in (d.get('contents') or []):
        t=dt.datetime.fromtimestamp(int(x['firstReleaseTime'] or x['createTime'])/1000,B); y=(t+dt.timedelta(minutes=20)).hour
        txt=((x.get('title') or '')+'\n'+(x.get('bodyTextOnly') or '')).strip()
        vi=x.get('viewCount'); li=x.get('likeCount') or 0; co=x.get('commentCount') or 0; ci=x.get('quoteCount') or 0; cp=x.get('shareCount') or 0
        e=ETQ.search(txt)
        pubs.append(dict(hora_col=t.isoformat(timespec='minutes'),minutos_atras=round((now-t).total_seconds()/60),dias_atras=round((now-t).total_seconds()/86400,1),tipo='articulo' if x.get('contentType')==2 else 'post',franja='encuesta' if x.get('poll') else G.get(y) or G.get(y-1,'alerta'),primera_linea=txt.split('\n')[0][:140],texto=txt,hashtags=[z.strip() for z in (x.get('hashtagList') or [])],enlazados=len(re.findall('RichTextHashTag',x.get('body') or '')),vistas=vi,verificacion=x.get('factCheckStatus'),comentarios=co,likes=li,citas=ci,compartidos=cp,interaccion_1000=round(1000*(li+co+ci+cp)/vi,2) if vi else None,encuesta=encuesta(x.get('poll')),invitacion=bool(INV.search(txt)),etiqueta=e.group(1) if e else None,banda='articulo' if x.get('contentType')==2 else banda(txt),enlace=x.get('webLink')))
    off=d.get('timeOffset')
    if not d.get('contents') or not off or pubs[-1]['dias_atras']>14: break
assert pubs, 'perfil vacio'
hoy=[q for q in pubs if q['hora_col'][:10]==now.date().isoformat()]; fh=[q['franja'] for q in hoy]
ul=min([q['minutos_atras'] for q in pubs if q['franja']!='encuesta'] or [9999])
old=[q for q in pubs if 1<=q['dias_atras']<=14 and q['vistas'] is not None]
md=lambda v:[sorted(v)[len(v)//2],len(v)] if v else [0,0]
gr={'con_tema':lambda q:q['enlazados']>2 and q['hashtags'][:1]!=['#Bitcoin'],'sin_tema':lambda q:q['enlazados']<3}
for q in old: gr.setdefault(q['franja'],lambda z,f=q['franja']:z['franja']==f)
bs=md([q['vistas'] for q in old])[0]
def tasa(v):
    V=sum(q['vistas'] or 0 for q in v); I=sum(q['likes']+q['comentarios']+q['citas']+q['compartidos'] for q in v)
    return round(1000*I/V,2) if V else None
o7=[q for q in pubs if 1<=q['dias_atras']<=7 and q['vistas'] and q['franja']!='encuesta']
ap=dict(con_mas_de_24h=len(old),base=bs,despegues=[q['hora_col'][5:16]+' '+q['franja'] for q in old if bs and q['vistas']>=3*bs],mediana_y_n={n:md([q['vistas'] for q in old if f(q)]) for n,f in gr.items()},interaccion_7d=tasa(o7),meta_interaccion=4.6,top_interaccion=[f"{q['hora_col'][5:16]} {q['franja']} {q['interaccion_1000']}/1000 | {q['primera_linea'][:60]}" for q in sorted([q for q in old if (q['vistas'] or 0)>=50 and q['franja']!='encuesta'],key=lambda q:-(q['interaccion_1000'] or 0))[:3]])
N=h>=23 or h<7; al=[]; nt=[]
try:
    k=lambda s,i,n:[[float(v) for v in x[2:5]] for x in get(f'https://data-api.binance.vision/api/v3/klines?symbol={s}USDT&interval={i}&limit={n}')]
    for s,a,b in [('BTC',4,6) if N else ('BTC',2.5,4)]+[(s,12 if N else 8,99) for s in ('ETH','SOL','XRP')]:
        c=[x[2] for x in k(s,'15m',21)]; f=lambda i,n:c[i]/c[i-n]*100-100
        if any(abs(f(i,4))>=a or abs(f(i,16))>=b for i in (-1,-2,-3,-4)): al.append(f'{s} {f(-1,4):+.1f} % en 1 h y {f(-1,16):+.1f} % en 4 h')
    a,b=[x[2] for x in k('BTC','1h',3)][:2]; d=k('BTC','1d',201)[:-1]; w=k('BTC','1w',201)[:-1]; P=10000 if N else 5000
    av=lambda v,n:sum(x[2] for x in v[-n:])/n
    nv={'máximo de 30 días':max(x[0] for x in d[-30:]),'mínimo de 30 días':min(x[1] for x in d[-30:]),'mínimo del ciclo':min([40832.87]+[x[1] for x in d]),f'múltiplo de {P}':max(a,b)//P*P}
    if not N: nv.update({'MA50':av(d,50),'MA200':av(d,200),'media de 200 semanas':av(w,200)})
    al+=[f'cierre de 1 h cruzó {n} {v:.0f}: de {a:.0f} a {b:.0f}' for n,v in nv.items() if (a-v)*(b-v)<0]
    A=r'\b(CPI|PPI|PCE|GDP)\b|payrolls|jobs report|unemployment rate|\bU\.?S\.? (\w+ )?inflation|FOMC|Powell|\bFed (cut|hik|rais|hold|keep|lower)|hack|exploit|stolen|drained|depeg|insolv|bankrupt|outage|halt|suspend|paus|freez|frozen|\b([5-9]|\d{2,3}),\d{3} (BTC|bitcoin)|illion (in|of) (bitcoin|BTC)|bitcoin reserve|^(?=.*(coin|crypto|\bBTC|\bETF|Binance|exchange)).*(\bSEC\b|CFTC|Senate|\bbans?\b|approv|reject|court|lawsuit)'
    for p in range(1,6):
        if h in SR: break
        for x in get(U+f'v4/friendly/pgc/feed/news/list?pageIndex={p}&pageSize=20&strategy=6&tagId=0&featured=false')['data']['vos']:
            e=(now.timestamp()-int(x['date']))/60
            if e<70 and re.search(A,x['title'],re.I): nt.append(f"hace {abs(e):.0f} min: {x['title'][:120]}")
        if e>=70: break
except Exception as e: al.append(f'portero falló: {e!r}')
V=f'NO PUBLIQUES (publicado hace {ul} min)' if ul<25 else (f'NO PUBLIQUES (la franja {SR[h]} ya salió hoy)' if SR[h] in fh else 'PARRILLA '+SR[h]) if h in SR else 'RECUPERAR '+SR[h-1] if h-1 in SR and SR[h-1] not in fh else 'REVISAR' if al or nt else 'SILENCIO'
pp=[q for q in pubs if q['franja']!='encuesta' and q['tipo']=='post']
ult=dict(banda=pp[0]['banda'],etiqueta=pp[0]['etiqueta'],hora_col=pp[0]['hora_col']) if pp else {}
va=[f"{q['hora_col'][5:16]} {q['franja']} {q['verificacion']} {q['enlace']}" for q in pubs if q['dias_atras']<=1 and str(q['verificacion'] or '').upper() in ('UNSURE','FAIL','FAILED','REJECT','REJECTED')]
m=dict(leido_col=now.isoformat(timespec='minutes'),veredicto=V,precio=al,titulares=nt,seguidores=u.get('totalFollowerCount'),publicaciones_hoy=len(hoy),franjas_hoy=fh,minutos_desde_la_ultima=ul,interaccion_hoy=tasa([q for q in hoy if q['franja']!='encuesta']),invitaciones_hoy=[q['franja'] for q in hoy if q['invitacion']],bandas_hoy=[q['banda'] for q in hoy if q['franja']!='encuesta' and q['tipo']=='post'],ultima=ult,alerta_verificacion=va,aprendizaje=ap,publicaciones=pubs)
json.dump(m,open('memoria.json','w'),ensure_ascii=False,indent=1)
print('VEREDICTO:',V,'| hora',now.strftime('%H:%M'),'| franjas de hoy',fh,'| precio:',al or 'sin disparador','| titulares:',nt or 'ninguno')
if V[0] in 'PR':
    print('v='+dt.datetime.now(dt.timezone.utc).strftime('%H%M'),'| seguidores',m['seguidores'],'| ultima hace',ul,'min')
    print('interaccion por 1.000 vistas: hoy',m['interaccion_hoy'],'| 7 dias',ap['interaccion_7d'],'| meta',ap['meta_interaccion'],'| invitaciones hoy',m['invitaciones_hoy'],'| ultima: banda',ult.get('banda'),'etiqueta',ult.get('etiqueta'),'| bandas hoy',m['bandas_hoy'])
    if va: print('ALERTA DE VERIFICACION (Square marco como dudoso):',' || '.join(va))
    print('aprendizaje',json.dumps(ap,ensure_ascii=False))
    for q in pubs: print(q['hora_col'][5:16],q['tipo'][:4],q['franja'][:7].ljust(7),str(q['vistas']).rjust(6),'| L',q['likes'],'C',q['comentarios'],'I',q['interaccion_1000'],'|',q['banda'],q['etiqueta'] or '-','|',q['primera_linea'][:80],'|',' '.join(q['hashtags']),'| enlazados',q['enlazados'],q['verificacion'] or '',('| encuesta '+str(q['encuesta']['votos'])+' votos') if q['encuesta'] else '')
