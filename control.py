# control.py - control del PASO 8 (v6, 27-dic-2026). Uso: python3 control.py post | articulo
# v2: invitacion a seguir (solo las de la lista, en su lugar y con su tope), largo por bandas,
#     etiqueta de la lectura sin repetir, y en el cierre el MARCADOR y la condicion en formato fijo.
# v3: voz Sird07 (VOZ.md): frases de plantilla prohibidas, sin emojis (marcadores ▲ ◆ ▼),
#     un parentesis como maximo, etiquetas nuevas y el umbral del cierre en formato fijo.
# v4: voz v2: tope de cifras y de niveles de precio, frase al lector (al_lector), sesgo en la respuesta,
#     una sola expresion de duda, lente declarada (lente, frase_lente), gancho con cifra o DESDE CUANDO,
#     e invitacion por turno (memoria.json: invitacion_toca) con una variante por franja.
# v5: el sesgo, una vez al dia. "sesgo alcista|bajista|neutral" se exige en el cierre y en las alertas (franja cierre o
#     alerta de historia.json) y se rechaza en las demas, donde la respuesta es un VEREDICTO: una sola frase, con su
#     etiqueta, sin la palabra "sesgo", que dice que es lo que paso y que no es ("es un freno, no un giro"), con una
#     cifra, y que no repite el de las 5 publicaciones anteriores (se compara el "que es"). El titulo del articulo no
#     reporta un nivel de precio.
# v6: el veredicto ya no tiene molde. Sigue siendo una sola frase, con etiqueta, sin "sesgo" y con una cifra, pero con
#     cualquier construccion: el contraste ("es X, no Y") vale como una forma mas y no puede ir en dos publicaciones
#     seguidas; el veredicto no arranca con la misma palabra clave que alguno de los 5 anteriores. Y la frase al lector
#     no lleva "Si compraste…" si ya salio en alguna de las 2 publicaciones anteriores. (La v5 exigia la forma
#     "es X, no Y" en 4 de cada 5 publicaciones: cambiaba una muletilla por otra.)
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
INV=[(rf'El {D} a las 00:00 UTC reviso si (?:este umbral|esta lectura) aguantó\. Si quieres verlo, sígueme\.','cierre'),
     (rf'El resultado de este mapa sale en el cierre del {D} a las 00:00 UTC\. Para verlo, sígueme\.','cierre'),
     (r'Cada día explico la noticia de Bitcoin que más pesa, con sus cifras\. Si te sirve, sígueme\.','noticia'),
     (r'Cada día leo el pulso del precio con velas de 1 hora\. Para verlo, sígueme\.','pulso'),
     (r'Cada día reviso quién quedó atrapado en los futuros de Bitcoin\. Para verlo, sígueme\.','futuros'),
     (r'Cada día dejo la agenda de las próximas 24 horas en UTC\. Si te sirve, sígueme\.','previa'),
     (r'Cada día a las 00:00 UTC publico el mapa del día\. Si te sirve, sígueme\.',''),
     (r'El lunes a las 00:00 UTC hago el balance de la semana con estos niveles\. Si te interesa, sígueme\.',''),  # el cierre semanal sale el domingo a las 19 h de Colombia: en UTC ya es lunes
     (r'Cada jueves a las 02:00 UTC publico un artículo sobre la mente del trader\. Si te interesa, sígueme\.','')]
def cual(s):
    return next((i for i,(p,_) in enumerate(INV) if re.search(p,s or '')),None)
pubs=[p for p in m.get('publicaciones',[]) if p.get('franja')!='encuesta']
li=[l for l in cu if re.search(r'sígueme|follow me',l,re.I)]
toca=m.get('invitacion_toca') or ['cierre']  # v4: la invitacion va por turno (inicio.py v5)
inv=''
if fr in toca:
    k=cual(li[0]) if len(li)==1 else None
    if len(li)!=1 or k is None or not re.fullmatch(INV[k][0],li[0]): inv='hoy esta franja lleva UNA invitación de la lista de VOZ.md, copiada tal cual (memoria.json: invitacion_toca)'
    elif cu[-1]!=li[0]: inv='la invitación no es la última línea antes de los hashtags'
    elif not h.get('invitacion'): inv='falta invitacion: true en historia.json'
    elif INV[k][1] and fr!=INV[k][1]: inv='esa invitación es de la franja '+INV[k][1]
    elif k in [cual(p.get('texto')) for p in pubs[:5]]: inv='repite la invitación de una de las 5 publicaciones anteriores (memoria.json: invitaciones_recientes)'
elif li or h.get('invitacion'): inv='hoy esta franja no lleva invitación (memoria.json: invitacion_toca)'
ETQ=re.compile(r'^(Diagnóstico|Lo que veo|Balance|Estado|Señal)\b',re.M)
e1=ETQ.search(t); e1=e1.group(1) if e1 else None
ul=m.get('ultima') or {}
var='' if A else ('misma banda que la publicación anterior ('+banda+')' if ul.get('banda')==banda else 'misma etiqueta que la publicación anterior ('+str(e1)+')' if e1 and e1==ul.get('etiqueta') else 'la previa debe ser corta: hoy no salió ninguna' if fr=='previa' and banda!='corta' and 'corta' not in m.get('bandas_hoy',[]) else '')
# --- v4: voz v2 (VOZ.md) ---
MES='enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre'
def cifras(s):  # numeros del texto, sin fechas, horas ni numeracion de listas
    s=re.sub(rf'\b\d{{1,2}} de (?:{MES})(?: de \d{{4}})?','',s,flags=re.I); s=re.sub(r'\b\d{1,2}:\d{2}\b','',s); s=re.sub(r'^\s*\d\.\s','',s,flags=re.M)
    return re.findall(r'\$?\d[\d.,]*',s)
fijas=[mj.get(k) for k in ('linea','encuesta','semana') if mj.get(k)]+li  # el marcador y la invitacion no cuentan
cuerpo=[l for l in cu if l not in fijas]; prosa=[l for l in cuerpo if l[:1] not in '▲◆▼']
nc=len(cifras('\n'.join(prosa))); nn=len(set(re.findall(r'\$\d{2,3}\.\d{3}','\n'.join(cuerpo)))); tope=6 if fr=='cierre' else 5
dudas=re.findall(r'todavía no|aún no|sin confirmar|no confirma',' '.join(cu),re.I)
g=ti if A else L[0]; al=(h.get('al_lector') or '').strip(); le=h.get('lente'); fl=(h.get('frase_lente') or '').strip()
TU=r'\b(tú|tu|tus|te|ti|contigo|estás|tienes|puedes|quieres|ves|miras|vas|llevas|sabes|eres|operas|esperas|sientes|crees|piensas|compras|vendes|entras|sigues|buscas|necesitas|usas|guardas|pagas|pierdes)\b|\b(?!triste|existe|resiste|insiste|consiste|persiste|asiste|desiste|contraste|desgaste)\w{2,}(?:aste|iste)\b'
CONSEJO=r'\b(deber[ií]as?|debes|conviene|recomiendo|aprovecha|mant[eé]n|acumula|aguanta|no vendas|no compres|compra|vende|espera a|sal de|entra en)\b'
v2=[]
if not A and nc>12: v2.append(f'{nc} cifras en el texto corrido (máximo 12, sin contar el mapa ▲ ◆ ▼, el marcador, la invitación, fechas ni horas)')
if not A and nn>tope: v2.append(f'{nn} niveles de precio distintos (máximo {tope})')
if not A and len(dudas)>1: v2.append('más de una expresión de duda: '+', '.join(dudas))
# --- v5 y v6: sesgo en el cierre y las alertas; veredicto libre en las demas ---
SESGO=r'sesgo (?:alcista|bajista|neutral)'; rs=h['respuesta'].strip(); pv=None
NP=r'(?:[^,;:.\n]|(?<=\d)[.,](?=\d))'; SER=r'(?:es|son|fue|fueron|era|eran|sigue siendo|siguen siendo|parece|parecen)'
V1=re.compile(rf'\b{SER}\s+(?P<x>{NP}+?)\s*[,;]\s*(?:pero\s+|y\s+)?no\s+(?:{SER}\s+)?(?P<y>{NP}+)',re.I)   # "es un freno, no un giro"
V2=re.compile(rf'\bno\s+{SER}\s+(?P<y>{NP}+?)\s*[,;:]\s*(?:sino\s+)?(?:{SER}\s+)?(?P<x>{NP}+)',re.I)       # "no es un giro: es un freno"
CON=re.compile(rf'[,;:]\s+(?:pero\s+|y\s+)?no\s+\w+|\bno\s+{SER}\b|\bsino\b',re.I)   # v6: el contraste, en cualquiera de sus formas
VACIAS=set('un una unos unas el la los las lo de del al su sus mi mis que y o e a en con sin por para más muy solo sólo todavía aún ya otro otra este esta ese esa esto eso puro pura mero mera simple apenas tan algo cada como tras ante hoy ayer pero si ni no se le les me te nos hay es son fue fueron era eran sigue siguen siendo parece parecen bitcoin btc precio mercado'.split())
def primera(z): return re.split(r'(?<=[.!?…])\s',z.strip(),maxsplit=1)[0]
def cabeza(z):  # la primera palabra con contenido: "un rebote de cortos" -> "rebote"
    w=[p for p in re.findall(r'[a-záéíóúñü]+',z.lower()) if p not in VACIAS]
    return w[0].rstrip('s') if w else ''
def nucleo(z):  # v6: la palabra clave con la que arranca el veredicto (en un contraste, lo que "es")
    z=primera(z); k=V1.search(z) or V2.search(z)
    return cabeza(k['x']) if k else cabeza(z)
lect=[re.sub(r'^[^:\n]{1,12}:\s*','',l) for l in (next((z.strip() for z in (p.get('texto') or '').split('\n') if ETQ.match(z.strip())),'') for p in pubs[:5])]   # la lectura de las 5 publicaciones anteriores, sin su etiqueta
if fr in ('cierre','alerta'):
    if not re.search(SESGO,rs,re.I): v2.append('la respuesta de historia.json no dice "sesgo alcista", "sesgo bajista" o "sesgo neutral" (va en el cierre y en las alertas)')
else:
    pv=(nucleo(rs),bool(CON.search(primera(rs))))   # (palabra clave, ¿es un contraste?)
    if re.search(SESGO,a,re.I): v2.append('"sesgo alcista", "sesgo bajista" o "sesgo neutral" va solo en el cierre y en las alertas: aquí la postura es el veredicto (VOZ.md, regla 3)')
    elif re.search(r'\bsesgo',rs,re.I): v2.append('el veredicto (la respuesta de historia.json) no lleva la palabra "sesgo"')
    if not re.search(r'^(?:Diagnóstico|Lo que veo|Balance|Estado|Señal): '+re.escape(rs),t,re.M): v2.append('el veredicto va con su etiqueta ("Diagnóstico:", "Lo que veo:", "Balance:", "Estado:" o "Señal:") y, enseguida, la respuesta tal cual')
    if len(re.findall(r'[.!?…](?=\s|$)',rs))>1 or '\n' in rs: v2.append('el veredicto es UNA sola frase')
    if not re.search(r'\d',rs): v2.append('el veredicto lleva una cifra de datos')
    if pv[1] and lect and CON.search(primera(lect[0])): v2.append('dos publicaciones seguidas con el contraste ("es X, no Y"): di este veredicto con otra construcción (VOZ.md, regla 3)')
    if pv[0] and pv[0] in [nucleo(x) for x in lect if x]: v2.append(f'el veredicto repite el de una de las 5 publicaciones anteriores (otra vez "{pv[0]}"): mira veredictos_recientes en memoria.json')
COMP=r'\bsi (?:compraste|entraste)\b'   # v6: la frase al lector no es una fórmula
if re.search(COMP,al,re.I) and any(re.search(COMP,p.get('texto') or '',re.I) for p in pubs[:2]): v2.append('"Si compraste…" ya salió en una de las 2 publicaciones anteriores: háblale al lector con otro condicional cierto (VOZ.md, regla 2)')
if A and re.search(r'\$\s?\d',ti): v2.append('el título del artículo reporta un nivel de precio: toma postura contra lo que la mayoría espera, sin precios')
if not al or al not in t or al in li: v2.append('falta al_lector en historia.json (la frase que le habla de tú al lector) o no está tal cual en el post')
elif not re.search(TU,al,re.I): v2.append('al_lector no le habla de tú al lector')
elif re.search(CONSEJO,al,re.I): v2.append('al_lector aconseja (P1): di qué pasa, no qué hacer')
if le not in (None,'psicologia','operaciones'): v2.append('lente debe ser "psicologia", "operaciones" o null')
elif fr in ('pulso','cierre','futuros') and le!='psicologia': v2.append('en el pulso, el cierre y los futuros la lente es la de psicología (lente y frase_lente en historia.json)')
elif le=='operaciones' and fr!='noticia': v2.append('la lente de operaciones solo va en la noticia')
elif le and (not fl or fl not in t): v2.append('frase_lente no está tal cual en el post')
if not re.search(r'\d|\bdesde\b|primera vez',g,re.I): v2.append('el gancho no trae una cifra ni un DESDE CUÁNDO')
elif len(cifras(g))>3: v2.append('más de 3 cifras en el gancho')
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
 'invitación: '+inv:not inv,'variedad: '+var:not var,'marcador: '+mk:not mk,'voz v2: '+'; '.join(v2):not v2}
F=[n.rstrip(': ') for n,v in F.items() if not v]
print('bytes',b,'| palabras',w2,'(',banda,') | línea 1:',len(L[0]),'| voz',voz or 'ok','| monedas',c,sp,'| hashtags',ht,'| prohibidas',x,'| mayúsculas',caps,'| hora no UTC',hz,'| valores que faltan',falta,'| etiqueta',e1,'| anterior',ul.get('banda'),ul.get('etiqueta'),'| franja',fr,'| cifras',nc,'| niveles',nn,'| dudas',len(dudas),'| lente',le,'| invitación toca',fr in toca,'| postura','sesgo' if fr in ('cierre','alerta') else ('veredicto',pv))
print('FALLAS:',F or 'ninguna'); assert not F
