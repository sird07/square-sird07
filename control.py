# control.py - control del PASO 8 (v3, 17-dic-2026). Uso: python3 control.py post | articulo
# v2: invitacion a seguir (solo las de la lista, en su lugar y con su tope), largo por bandas,
#     etiqueta de la lectura sin repetir, y en el cierre el MARCADOR y la condicion en formato fijo.
# v3: voz Sird07 (VOZ.md): frases de plantilla prohibidas, sin emojis (marcadores ▲ ◆ ▼),
#     un parentesis como maximo, etiquetas nuevas y el umbral del cierre en formato fijo.
import re, json, sys
A=sys.argv[1:]==['articulo']
r=open('post.txt',encoding='utf-8').read(); t=r.strip()
ti=open('titulo.txt',encoding='utf-8').read().strip() if A else ''
h=json.load(open('historia.json',encoding='utf-8'))
try: m=json.load(open('memoria.json',encoding='utf-8'))
except Exception: m={}
try: mj=json.load(open('marcador.json',encoding='utf-8'))
except Exception: mj={}
a=ti+'\n'+t if A else t
L=[l for l in t.split('\n') if l.strip()]
b=len(t.encode()); w=len(t.split())
cu=[l.strip() for l in L if not l.lstrip().startswith('#')]
w2=len(' '.join(cu).split()); banda='corta' if w2<=130 else 'media' if w2<=170 else 'larga'
c=re.findall(r'\$[A-Za-z][A-Za-z0-9]{1,9}\b',a)
ht=re.findall(r'(?<!\S)#\S+',t); tp=h.get('tema_popular'); tp=tp and '#'+tp.lstrip('#')
ho=L[-1].split()==ht and r.rstrip('\n').endswith(' #BTC ') and all(re.fullmatch('#[A-Za-z0-9]+',z) for z in ht) and len(ht)==2+bool(tp) and (not tp or ht[0]==tp and tp[1:] in open('datos.json',encoding='utf-8').read())
ban=['asesor financiero','me equivoqué','esta mañana escribí','ayer dije','ayer publiqué','como dije','como anticipé','compra ya','garantizad','síganme','sigue la cuenta','comenta 🟢','comenta 🔴','deja tu comentario','dale like','dale me gusta','comparte este','momento de comprar','momento de vender','compra ahora','vende ahora','vende ya','stop loss','take profit','http','www.','t.me/','wa.me','referido']
x=[p for p in ban if p in a.lower()]+re.findall(r'\b(?:compré|vendí|estoy en largo|estoy en corto|mi posición)\b',a.lower())
md=re.findall(r'\*\*|^#{1,6}\s|^\s*\|',t,re.M) if A else []
emo=[ch for ch in a if 0x1F000<=ord(ch)<=0x1FAFF or 0x2600<=ord(ch)<=0x27BF or 0x2B00<=ord(ch)<=0x2BFF]
mk_raros=[ch for ch in a if 0x25A0<=ord(ch)<=0x25FF and ch not in '▲◆▼']
# --- v3: voz Sird07 ---
VOZ=[(r'importa porque','«Importa porque»'),(r'para quien tiene','«Para quien tiene…»'),(r'qu[eé] vigilar','«Qué vigilar»'),
     (r'esta lectura cambia si','«Esta lectura cambia si»'),(r'la prueba es','«La prueba es»'),
     (r'^\s*(mi lectura|para mí|mi conclusión|en corto)\s*:','etiqueta vieja («Mi lectura:», «Para mí:», «Mi conclusión:», «En corto:»)'),
     (r'c[aá]lculo propio','«cálculo propio» (escribe «según mis cuentas»)')]
voz=[n for p,n in VOZ if re.search(p,a,re.I|re.M)]
dos='\n'.join(cu[:2]) if not A else ti+'\n'+'\n'.join(cu[:2])
if re.search(r',\s+no\s+(?:con|un|una|unos|unas|el|la|los|las|en|de|del|al|por|para|es|son|solo|sólo)\b|\bno es\b[^.\n]{1,60},\s*es\b|\bno\b[^.\n]{1,60},\s*sino\b',dos,re.I): voz.append('antítesis de plantilla en las dos primeras líneas («X, no Y»)')
if not A and len(re.findall(r'\([^)]*\)',' '.join(cu)))>1: voz.append('más de un paréntesis')
if mk_raros: voz.append('marcadores que no son ▲ ◆ ▼: '+''.join(sorted(set(mk_raros))))
caps=[] if A else [p for p in re.findall(r'\b[A-ZÁÉÍÓÚÑ]{4,}\b',t) if p not in ('FOMC','USDT','USDC','NASDAQ','TFTC','IBIT','FBTC','GBTC','CNBC','MVRV','PAXG','VIGILAR')]
hz=re.findall(r'\b(?:COL|ET|EST|EDT)\b|hora (?:de )?Colombia|hora del Este',a)
q='?' in ''.join([l for l in L if l.lstrip()[:1]!='#'][-2:])
sp=re.findall(r'\$[A-Za-z]{2,9}\b(?! )',a)
ev=h['evidencias']; falta=[e['valor'] for e in ev if e['valor'] not in a]; sinf=[e['dato'] for e in ev if not e.get('fuente')]
# --- v2 ---
fr=h.get('franja',''); D='(lunes|martes|miércoles|jueves|viernes|sábado|domingo)'
INV=[(rf'El {D} a las 00:00 UTC reviso si (?:este umbral|esta lectura) aguantó\. Si quieres verlo, sígueme\.',1),
     (rf'El resultado de este mapa sale en el cierre del {D} a las 00:00 UTC\. Para verlo, sígueme\.',1),
     (r'Cada día a las 00:00 UTC publico el mapa del día\. Si te sirve, sígueme\.',0),
     (r'El domingo hago el balance de la semana con estos niveles\. Si te interesa, sígueme\.',0)]
def cual(s):
    return next((i for i,(p,_) in enumerate(INV) if re.search(p,s or '')),None)
pubs=[p for p in m.get('publicaciones',[]) if p.get('franja')!='encuesta']
li=[l for l in cu if re.search(r'sígueme|follow me',l,re.I)]
inv=''
if li or h.get('invitacion'):
    k=cual(li[0]) if len(li)==1 else None; hoy=m.get('invitaciones_hoy',[])
    if len(li)!=1 or k is None or not re.fullmatch(INV[k][0],li[0]): inv='no es una invitación de la lista P2'
    elif cu[-1]!=li[0]: inv='la invitación no es la última línea antes de los hashtags'
    elif not h.get('invitacion'): inv='falta invitacion: true en historia.json'
    elif fr=='alerta' or fr not in ('noticia','pulso','futuros','cierre','previa'): inv='solo va en el cierre o en otra franja de la parrilla, nunca en alertas'
    elif INV[k][1] and fr!='cierre': inv='esa invitación es solo para el cierre'
    elif fr=='cierre' and 'cierre' in hoy: inv='el cierre de hoy ya la llevó'
    elif fr!='cierre' and [f for f in hoy if f!='cierre']: inv='hoy ya salió la invitación fuera del cierre'
    elif k in [cual(p.get('texto')) for p in pubs[:5]]: inv='repite la invitación de una de las 5 publicaciones anteriores'
ETQ=re.compile(r'^(Diagnóstico|Lo que veo|En limpio|Estado|Señal)\b',re.M)
e1=ETQ.search(t); e1=e1.group(1) if e1 else None
ul=m.get('ultima') or {}
var='' if A else ('misma banda que la publicación anterior ('+banda+')' if ul.get('banda')==banda else 'misma etiqueta que la publicación anterior ('+str(e1)+')' if e1 and e1==ul.get('etiqueta') else 'la previa debe ser corta: hoy no salió ninguna' if fr=='previa' and banda!='corta' and 'corta' not in m.get('bandas_hoy',[]) else '')
mk=''
if fr=='cierre':
    if not any(re.fullmatch(r'◆ Umbral: si \$BTC cierra el día (bajo|sobre) \$\d{1,3}(\.\d{3})*, cambio de lectura\.',l) for l in cu): mk='falta el umbral en formato fijo ("◆ Umbral: si $BTC cierra el día bajo $X, cambio de lectura.")'
    elif mj.get('linea') and (h.get('marcador')!=mj['linea'] or mj['linea'] not in t): mk='la línea del marcador no es la de marcador.json'
    elif mj.get('encuesta') and mj['encuesta'] not in t: mk='falta la línea de la encuesta de marcador.json'
    elif A and mj.get('semana') and mj['semana'] not in t: mk='falta la línea de la semana de marcador.json'
if re.search(rf'(La lectura del {D} (se mantiene|falló)|El umbral del {D} (aguantó|se rompió))',t) and not (mj.get('linea') and mj['linea'] in t): mk=mk or 'marcador sin respaldo en marcador.json'
F={'monedas':1<=len(c)<=3 and not sp,'hashtags':ho,'moneda en la línea 1':re.search(r'\$[A-Za-z]',L[0]),'frases prohibidas':not x,'voz: '+'; '.join(voz):not voz,'markdown':not md,'emojis: '+''.join(sorted(set(emo))):not emo,'mayúsculas':len(caps)<=2,'hora no UTC':not hz,'pregunta al final':not q,
 'tamaño':(0<len(ti)<=70 and '\n' not in ti and 3500<=b<=9000) if A else (b<=1950 and 90<=w2<=210 and len(L[0])<=90 and len(L)>1 and 'ÚLTIMA HORA' not in t),
 'gancho':(ti if A else L[0])==h['gancho'].strip(),'respuesta':h['respuesta'].strip() in t,'evidencias':2<=len(ev)<=(6 if A else 4) and not sinf and not falta,'historia.json':h['hipotesis'].strip() and h['que_sigue'] and 0<len(h['titulo_imagen'].split())<=8,
 'invitación: '+inv:not inv,'variedad: '+var:not var,'marcador: '+mk:not mk}
F=[n.rstrip(': ') for n,v in F.items() if not v]
print('bytes',b,'| palabras',w2,'(',banda,') | línea 1:',len(L[0]),'| voz',voz or 'ok','| monedas',c,sp,'| hashtags',ht,'| prohibidas',x,'| mayúsculas',caps,'| hora no UTC',hz,'| valores que faltan',falta,'| etiqueta',e1,'| anterior',ul.get('banda'),ul.get('etiqueta'),'| franja',fr)
print('FALLAS:',F or 'ninguna'); assert not F
