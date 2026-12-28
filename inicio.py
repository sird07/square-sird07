# inicio.py - portero y memoria de la tarea "Square Sird07" (v8, 27-dic-2026)
# Uso: python3 inicio.py   -> escribe memoria.json e imprime el VEREDICTO.
#      SQUARE_AHORA=2026-12-21T12:45 python3 inicio.py   -> simula esa hora de Colombia (solo para pruebas).
# v2: suma likes, comentarios, citas y compartidos; interaccion por 1.000 vistas;
#     votos de las encuestas; invitaciones del dia; banda y etiqueta de cada post;
#     alerta si Square marca un post como dudoso.
# v3: reconoce las etiquetas de la voz Sird07 (Diagnóstico, Lo que veo, Balance, Estado, Señal).
# v4: parrilla 13, 15, 19, 21 y 23 h (la franja de las 17 h pasa a las 23 h); un post entre las 00:00 y
#     las 00:40 es la previa recuperada del dia anterior; disparadores de precio solo mayores, a cualquier hora;
#     aprendizaje por tipo (post o articulo) y % de posts con alguna interaccion; SQUARE_AHORA para pruebas.
# v5: turno de la invitacion a seguir (invitacion_toca: el cierre y otras dos franjas, que rotan por dia)
#     e invitaciones de las 5 publicaciones anteriores (invitaciones_recientes), para no repetirlas.
# v6: get() reintenta (3 intentos); referencias de interaccion de cuentas de 0 a 100 seguidores (25 % y 1,5 por 1.000);
#     alertas_hoy (el tope de alertas del prompt ya se puede contar); y codigo de salida 3 cuando el veredicto es
#     NO PUBLIQUES (0 en los demas veredictos; otro codigo = el script fallo y no hay veredicto).
# v7: si quien lee corta la salida despues de la linea del VEREDICTO (python3 inicio.py | head -3), el codigo de salida
#     sigue siendo el del veredicto (antes salia con 1 y un error de tuberia rota, aunque memoria.json y el veredicto
#     estuvieran bien). Si la salida se cierra antes de que salga esa linea, nadie leyo el veredicto: sale con 1
#     (con 3 si era NO PUBLIQUES). memoria.json se cierra antes de imprimir: si no se pudo escribir, el script falla.
# v8: interaccion real = comentarios + compartidos + citas + likes por encima del primero (27 de 37 posts tenian
#     exactamente 1 like, sin relacion con sus vistas): por post (interaccion_real, interaccion_real_1000) y en el
#     aprendizaje (pct_con_interaccion_real_7d, interaccion_real_7d; top_interaccion se ordena por ella). Las
#     publicaciones sin moneda ($BTC o, en la alerta de otra moneda, $ETH, $SOL o $XRP) las hace Samir a mano: llevan
#     manual=true y quedan fuera del aprendizaje. Invitacion en dias alternos, tambien en el cierre, hasta el
#     10-ene-2027 (dias pares del ano: cierre, noticia y futuros; impares: pulso y previa; despues vuelve la regla
#     de la v5). Mediana de vistas con y sin invitacion por franja (invitacion_por_franja). Y veredictos_recientes:
#     la linea de la lectura de las 5 publicaciones anteriores, para no repetir el veredicto.
import json, os, re, subprocess, sys, time, datetime as dt
from zoneinfo import ZoneInfo
B=ZoneInfo('America/Bogota'); U='https://www.binance.com/bapi/composite/'
now=dt.datetime.fromisoformat(os.environ['SQUARE_AHORA']) if os.environ.get('SQUARE_AHORA') else dt.datetime.now(B)
now=now.replace(tzinfo=B) if now.tzinfo is None else now.astimezone(B); h=now.hour
SR={12:'noticia',14:'pulso',18:'cierre',20:'futuros',22:'previa'}; G={k+1:v for k,v in SR.items()}
G0={13:'noticia',15:'pulso',17:'futuros',19:'cierre',21:'previa'}; CAMBIO=dt.datetime(2026,12,20,12,0,tzinfo=B)  # antes de CAMBIO regia la parrilla anterior
COLA=dt.timedelta(minutes=41)  # dia operativo: lo publicado entre las 00:00 y las 00:40 cuenta para el dia anterior
REF_PCT=25; META_INT=1.5  # v6: muestra del 21-dic-2026 (8.707 posts), cuentas de 0 a 100 seguidores: 25 % de posts con interaccion y 1,5 interacciones por 1.000 vistas
def franja(t,enc):
    if enc: return 'encuesta'
    for s,n in (G0 if t<CAMBIO else G).items():  # cada franja va de 20 minutos antes de su hora a 100 minutos despues
        b=t.replace(hour=s,minute=0,second=0,microsecond=0)
        if any(dt.timedelta(minutes=-20)<=t-x<dt.timedelta(minutes=100) for x in (b,b-dt.timedelta(days=1))): return n
    return 'alerta'
INV=re.compile(r'sígueme|síganme|sigue la cuenta',re.I)
MON=re.compile(r'\$(?:BTC|ETH|SOL|XRP)\b',re.I)  # v8: toda publicacion de la tarea lleva su moneda; sin ella, la hizo Samir a mano
EXP=dt.date(2027,1,10)  # v8: hasta este dia (incluido), la invitacion va en dias alternos tambien en el cierre
ETQ=re.compile(r'^(Diagnóstico|Lo que veo|Balance|Estado|Señal|Mi lectura|Para mí|Mi conclusión|En corto)\b',re.M)
def get(url,post=None,intentos=3,espera=3):  # v6: reintenta si la respuesta no es JSON o llega sin datos
    c=['curl','-s','-m','25','-H','clienttype: web','-H','lang: en','-H','content-type: application/json']
    if post: c+=['-X','POST','-d',post]
    for i in range(intentos):
        try:
            d=json.loads(subprocess.run(c+[url],capture_output=True,text=True).stdout)
            if isinstance(d,dict) and 'data' in d and d['data'] is None: raise ValueError('respuesta sin datos: '+str(d.get('message') or d.get('code')))
            return d
        except Exception:
            if i+1>=intentos: raise
            time.sleep(espera)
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
        t=dt.datetime.fromtimestamp(int(x['firstReleaseTime'] or x['createTime'])/1000,B)
        txt=((x.get('title') or '')+'\n'+(x.get('bodyTextOnly') or '')).strip()
        vi=x.get('viewCount'); li=x.get('likeCount') or 0; co=x.get('commentCount') or 0; ci=x.get('quoteCount') or 0; cp=x.get('shareCount') or 0
        e=ETQ.search(txt); real=co+ci+cp+max(li-1,0)  # v8: el primer like no cuenta
        pubs.append(dict(hora_col=t.isoformat(timespec='minutes'),dia=(t-COLA).date().isoformat(),minutos_atras=round((now-t).total_seconds()/60),dias_atras=round((now-t).total_seconds()/86400,1),tipo='articulo' if x.get('contentType')==2 else 'post',franja=franja(t,x.get('poll')),primera_linea=txt.split('\n')[0][:140],texto=txt,hashtags=[z.strip() for z in (x.get('hashtagList') or [])],enlazados=len(re.findall('RichTextHashTag',x.get('body') or '')),vistas=vi,verificacion=x.get('factCheckStatus'),comentarios=co,likes=li,citas=ci,compartidos=cp,interaccion_1000=round(1000*(li+co+ci+cp)/vi,2) if vi else None,interaccion_real=real,interaccion_real_1000=round(1000*real/vi,2) if vi else None,manual=not MON.search(txt),encuesta=encuesta(x.get('poll')),invitacion=bool(INV.search(txt)),etiqueta=e.group(1) if e else None,veredicto=next((z.strip()[:160] for z in txt.split('\n') if ETQ.match(z.strip())),None),banda='articulo' if x.get('contentType')==2 else banda(txt),enlace=x.get('webLink')))
    off=d.get('timeOffset')
    if not d.get('contents') or not off or pubs[-1]['dias_atras']>14: break
assert pubs, 'perfil vacio'
hoy=[q for q in pubs if q['dia']==(now-COLA).date().isoformat()]; fh=[q['franja'] for q in hoy]
nh=[f for f in fh if f!='encuesta']; ah=nh.count('alerta')+sum(nh.count(f)-1 for f in set(nh)-{'alerta'})  # v6: alertas de hoy = las de fuera de toda franja mas las publicaciones de mas dentro de una misma franja
D0=(now-COLA).date(); par=D0.timetuple().tm_yday%2==0
toca=(['cierre','noticia','futuros'] if par else ['pulso','previa']) if D0<=EXP else ['cierre']+(['noticia','futuros'] if par or D0.weekday()==2 else ['pulso','previa'])  # v8: dias alternos hasta EXP; despues, la v5 (el cierre siempre; el miercoles la lleva el articulo de las 21 h)
rec=[l for l in (next((z.strip() for z in q['texto'].split('\n') if INV.search(z)),None) for q in [q for q in pubs if q['franja']!='encuesta'][:5]) if l]
vr=[q['veredicto'] for q in [q for q in pubs if q['franja']!='encuesta'][:5] if q['veredicto']]  # v8
ul=min([q['minutos_atras'] for q in pubs if q['franja']!='encuesta'] or [9999])
old=[q for q in pubs if 1<=q['dias_atras']<=14 and q['vistas'] is not None and not q['manual']]  # v8: sin las que Samir publica a mano
md=lambda v:[sorted(v)[len(v)//2],len(v)] if v else [0,0]
gr={'con_tema':lambda q:q['enlazados']>2 and q['hashtags'][:1]!=['#Bitcoin'],'sin_tema':lambda q:q['enlazados']<3}
for q in old: gr.setdefault(q['franja'],lambda z,f=q['franja']:z['franja']==f)
gr.update({'tipo_post':lambda q:q['tipo']=='post' and q['franja']!='encuesta','tipo_articulo':lambda q:q['tipo']=='articulo'})
bs=md([q['vistas'] for q in old])[0]
def tasa(v,real=False):
    V=sum(q['vistas'] or 0 for q in v); I=sum(q['interaccion_real'] if real else q['likes']+q['comentarios']+q['citas']+q['compartidos'] for q in v)
    return round(1000*I/V,2) if V else None
o7=[q for q in pubs if 1<=q['dias_atras']<=7 and q['vistas'] and q['franja']!='encuesta' and not q['manual']]
pi=round(100*sum(1 for q in o7 if q['likes']+q['comentarios']+q['citas']+q['compartidos']>0)/len(o7),1) if o7 else None
pr=round(100*sum(1 for q in o7 if q['interaccion_real']>0)/len(o7),1) if o7 else None  # v8: % de posts con interaccion real
ipf={f:{k:md([q['vistas'] for q in old if q['franja']==f and q['invitacion']==c]) for k,c in (('con',True),('sin',False))} for f in G.values()}  # v8: [mediana de vistas, n]
ap=dict(con_mas_de_24h=len(old),sin_moneda_fuera=sum(1 for q in pubs if q['manual'] and 1<=q['dias_atras']<=14),base=bs,pct_con_interaccion_7d=pi,pct_con_interaccion_real_7d=pr,referencia_pct_con_interaccion=REF_PCT,despegues=[q['hora_col'][5:16]+' '+q['franja'] for q in old if bs and q['vistas']>=3*bs],mediana_y_n={n:md([q['vistas'] for q in old if f(q)]) for n,f in gr.items()},interaccion_7d=tasa(o7),interaccion_real_7d=tasa(o7,True),meta_interaccion=META_INT,invitacion_por_franja=ipf,top_interaccion=[f"{q['hora_col'][5:16]} {q['franja']} {q['interaccion_real_1000']}/1000 real ({q['interaccion_real']}) | {q['primera_linea'][:60]}" for q in sorted([q for q in old if (q['vistas'] or 0)>=50 and q['franja']!='encuesta'],key=lambda q:-(q['interaccion_real_1000'] or 0))[:3] if q['interaccion_real']])
al=[]; nt=[]  # v4: solo disparadores mayores, a cualquier hora (4 % en 1 h o 6 % en 4 h; 12 % en ETH, SOL o XRP)
try:
    k=lambda s,i,n:[[float(v) for v in x[2:5]] for x in get(f'https://data-api.binance.vision/api/v3/klines?symbol={s}USDT&interval={i}&limit={n}')]
    for s,a,b in [('BTC',4,6)]+[(s,12,99) for s in ('ETH','SOL','XRP')]:
        c=[x[2] for x in k(s,'15m',21)]; f=lambda i,n:c[i]/c[i-n]*100-100
        if any(abs(f(i,4))>=a or abs(f(i,16))>=b for i in (-1,-2,-3,-4)): al.append(f'{s} {f(-1,4):+.1f} % en 1 h y {f(-1,16):+.1f} % en 4 h')
    a,b=[x[2] for x in k('BTC','1h',3)][:2]; d=k('BTC','1d',201)[:-1]; P=10000
    nv={'máximo de 30 días':max(x[0] for x in d[-30:]),'mínimo de 30 días':min(x[1] for x in d[-30:]),'mínimo del ciclo':min([40832.87]+[x[1] for x in d]),f'múltiplo de {P}':max(a,b)//P*P}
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
m=dict(leido_col=now.isoformat(timespec='minutes'),veredicto=V,precio=al,titulares=nt,seguidores=u.get('totalFollowerCount'),publicaciones_hoy=len(hoy),franjas_hoy=fh,alertas_hoy=ah,minutos_desde_la_ultima=ul,interaccion_hoy=tasa([q for q in hoy if q['franja']!='encuesta']),invitaciones_hoy=[q['franja'] for q in hoy if q['invitacion']],invitacion_toca=toca,invitaciones_recientes=rec,veredictos_recientes=vr,bandas_hoy=[q['banda'] for q in hoy if q['franja']!='encuesta' and q['tipo']=='post'],ultima=ult,alerta_verificacion=va,aprendizaje=ap,publicaciones=pubs)
with open('memoria.json','w') as arch: json.dump(m,arch,ensure_ascii=False,indent=1)  # v7: cierre explicito: si el disco se llena, falla aqui y no hay veredicto
dicho=False  # v7: pasa a True cuando la linea del VEREDICTO ya salio completa
try:  # v7: memoria.json ya esta escrito y cerrado; si quien lee corta la salida despues del VEREDICTO (| head -3), lo que falte por imprimir se descarta
    print('VEREDICTO:',V,'| hora',now.strftime('%H:%M'),'| franjas de hoy',fh,'| precio:',al or 'sin disparador','| titulares:',nt or 'ninguno','| alertas de hoy:',ah)
    if sys.stdout is not None: sys.stdout.flush()
    dicho=True
    if V[0] in 'PR':
        print('v='+dt.datetime.now(dt.timezone.utc).strftime('%H%M'),'| seguidores',m['seguidores'],'| ultima hace',ul,'min')
        print('posts con alguna interaccion en 7 dias:',ap['pct_con_interaccion_7d'],f'% (referencia {REF_PCT} %) | con interaccion real:',ap['pct_con_interaccion_real_7d'],'% | interaccion por 1.000 vistas: hoy',m['interaccion_hoy'],'| 7 dias',ap['interaccion_7d'],'(real',ap['interaccion_real_7d'],') | meta',ap['meta_interaccion'],'| invitaciones hoy',m['invitaciones_hoy'],'| invitacion: hoy toca en',toca,'| recientes (no repetir)',rec,'| ultima: banda',ult.get('banda'),'etiqueta',ult.get('etiqueta'),'| bandas hoy',m['bandas_hoy'])
        print('veredictos recientes (no repetir):',vr or 'ninguno')
        if va: print('ALERTA DE VERIFICACION (Square marco como dudoso):',' || '.join(va))
        print('aprendizaje',json.dumps(ap,ensure_ascii=False))
        for q in pubs: print(q['hora_col'][5:16],q['tipo'][:4],q['franja'][:7].ljust(7),str(q['vistas']).rjust(6),'| L',q['likes'],'C',q['comentarios'],'I',q['interaccion_1000'],'R',q['interaccion_real'],'|',q['banda'],q['etiqueta'] or '-','|',q['primera_linea'][:80],'|',' '.join(q['hashtags']),'| enlazados',q['enlazados'],q['verificacion'] or '',('| encuesta '+str(q['encuesta']['votos'])+' votos') if q['encuesta'] else '','| A MANO (sin moneda)' if q['manual'] else '')
    if sys.stdout is not None: sys.stdout.flush()
except BrokenPipeError:
    def a_nulo(s):  # lo que falte por escribir va a /dev/null, para que el vaciado final de Python no falle ni cambie el codigo de salida
        try: os.dup2(os.open(os.devnull,os.O_WRONLY),s.fileno())
        except Exception: pass
    a_nulo(sys.stdout)
    if not dicho and not V.startswith('NO PUBLIQUES'):  # la salida se cerro antes del VEREDICTO: nadie lo leyo, asi que no hay codigo 0
        try: print('inicio.py: la salida se cerro antes de la linea del VEREDICTO; sale con codigo 1 (corre de nuevo y lee la primera linea)',file=sys.stderr); sys.stderr.flush()
        except Exception: a_nulo(sys.stderr)
        sys.exit(1)
sys.exit(3 if V.startswith('NO PUBLIQUES') else 0)  # v6: 3 = no publicar (duplicado o franja ya publicada); no es una falla del script
