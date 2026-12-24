# control_x.py - control del post para X antes de publicar (v1, 24-dic-2026). Uso: python3 control_x.py
# Lee post_x.txt, alt_x.txt (texto alternativo), cifras_x.json, fuente.json (inicio_x.py), datos.json (datos.py) y grafica.png.
# cifras_x.json: una entrada por cada cifra del post y del alt, con el sitio de donde sale:
#   [{"texto": "$49.965", "ruta": "hoy_utc.maximo"}, {"texto": "$46.133", "ruta": "square"}]
#   ruta = la clave en datos.json (con puntos; las listas, con su número) o "square" si está igual en el post de Square.
# Sale con 0 (PASA) o 2 (NO PASA, con la lista de fallas).
import datetime as dt, json, os, re, sys

LIMITE = 280
E, AV = [], []
lee = lambda f: open(f, encoding='utf-8').read()
try:
    t = lee('post_x.txt').strip(); alt = lee('alt_x.txt').strip(); fu = json.loads(lee('fuente.json'))
    d = json.loads(lee('datos.json')); cx = json.loads(lee('cifras_x.json'))
except Exception as e:
    print('CONTROL X: NO PASA\n- falta un archivo o no se puede leer:', repr(e)); sys.exit(2)
sq = fu['texto']


def peso(s):   # así cuenta X: 1 por letra latina, número o puntuación común; 2 por lo demás (▲ ◆ ▼)
    return sum(1 if (o := ord(c)) <= 4351 or 8192 <= o <= 8205 or 8208 <= o <= 8223 or 8242 <= o <= 8247 else 2 for c in s)


# ---------- forma
p = peso(t)
if not 60 <= p <= LIMITE: E.append(f'largo: {p} (entre 60 y {LIMITE}, como cuenta X)')
tags = re.findall(r'\$[A-Za-z][A-Za-z0-9]*', t)
if tags != ['$BTC']: E.append(f'debe llevar un solo $BTC y ninguna otra moneda con $: {tags}')
if re.search(r'https?:|www\.|\b[a-z0-9-]+\.(?:com|co|io|org|net|me|gov|xyz|news|vision)\b', t, re.I): E.append('lleva un enlace o un dominio')
if re.search(r'(?<!\w)@\w', t): E.append('menciona una cuenta (@)')
if '#' in t: E.append('lleva hashtags')
if re.search(r'\bsquare\b', t + ' ' + alt, re.I): E.append('menciona Binance Square')
if not alt or len(alt) > 1000: E.append('alt_x.txt vacío o de más de 1.000 caracteres')
raros = sorted({c for c in t if (0x1F000 <= ord(c) <= 0x1FAFF or 0x2190 <= ord(c) <= 0x2BFF) and c not in '▲◆▼'})
if raros: E.append('emojis o símbolos que no son ▲ ◆ ▼: ' + ' '.join(raros))
if re.search(r'\*\*|__|`', t): E.append('lleva formato markdown')

# ---------- políticas y voz (las de control.py que valen en X)
a = t.lower()
BAN = ['asesor financiero', 'compra ya', 'garantizad', 'sígueme', 'síganme', 'sigue la cuenta', 'comenta', 'dale like', 'me gusta', 'retuit', 'comparte',
       'momento de comprar', 'momento de vender', 'compra ahora', 'vende ahora', 'vende ya', 'stop loss', 'take profit', 't.me/', 'wa.me', 'referido', 'como dije', 'como anticipé']
x = [b for b in BAN if b in a] + re.findall(r'\b(?:compré|vendí|estoy en largo|estoy en corto|mi posición)\b', a)
if x: E.append('frases prohibidas: ' + ', '.join(x))
CONSEJO = r'\b(deber[ií]as?|debes|conviene|recomiendo|aprovecha|mant[eé]n|acumula|aguanta|no vendas|no compres|compra|vende|espera a|sal de|entra en)\b'
z = [m.group(0) for m in re.finditer(CONSEJO, a)]
if z: E.append('suena a consejo financiero (dilo de otra forma): ' + ', '.join(z))
VOZ = [(r'importa porque', 'Importa porque'), (r'para quien tiene', 'Para quien tiene'), (r'qu[eé] vigilar', 'Qué vigilar'), (r'esta lectura cambia si', 'Esta lectura cambia si'),
       (r'la prueba es', 'La prueba es'), (r'^\s*(mi lectura|para mí|mi conclusión|en corto)\s*:', 'etiqueta vieja'), (r'c[aá]lculo propio', 'cálculo propio')]
v = [n for r, n in VOZ if re.search(r, t, re.I | re.M)]
dos = '\n'.join([l for l in t.split('\n') if l.strip()][:2])
if re.search(r',\s+no\s+(?:con|un|una|unos|unas|el|la|los|las|en|de|del|al|por|para|es|son|solo|sólo)\b|\bno es\b[^.\n]{1,60},\s*es\b|\bno\b[^.\n]{1,60},\s*sino\b', dos, re.I): v.append('antítesis de plantilla al inicio')
if len(re.findall(r'\([^)]*\)', t)) > 1: v.append('más de un paréntesis')
if len(re.findall(r'todavía no|aún no|sin confirmar|no confirma', a)) > 1: v.append('más de una expresión de duda')
if v: E.append('voz Sird07: ' + '; '.join(v))
if t.rstrip().endswith('?'): E.append('termina con una pregunta')

# ---------- coherencia con el post de Square: mismo sesgo y mismo umbral
s = re.findall(r'sesgo (alcista|bajista|neutral)', a)
if set(s) - {fu.get('sesgo')}: E.append(f"el sesgo no es el del post de Square ({fu.get('sesgo')}): {s}")
for l in re.findall(r'^.*umbral.*$', t, re.I | re.M):
    for lado, n in re.findall(r'\b(bajo|sobre) (\$\d[\d.]*\d)', l):
        if not re.search(rf'\b{lado} {re.escape(n)}(?![\d.]*\d)', fu.get('umbral') or ''): E.append(f'el umbral "{lado} {n}" no es el vigente en Square ({fu.get("umbral")})')

# ---------- cifras: cada una con su origen
FIJAS = r'\b(?:24|48|72) horas\b|\b(?:7|20|30|90) días\b|\b200 semanas\b|\b1 hora\b|\b4 horas\b'
MESES = 'enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre'
NUM = re.compile(r'\$?\d+(?:[.,]\d+)*(?:\s?%)?(?:\s(?:mil millones|millones))?')


def limpia(s):
    s = re.sub(rf'\b\d{{1,2}} de (?:{MESES})(?: de \d{{4}})?', ' ', s, flags=re.I)
    s = re.sub(r'\b\d{1,2}:\d{2}\b', ' ', s)
    return re.sub(FIJAS, lambda m: ' ' * len(m.group(0)), s)


def valor(tok):   # '$49.965' -> (49965.0, 0 decimales, '$')
    u = '$' if '$' in tok else '%' if '%' in tok else ''
    n = re.search(r'\d+(?:[.,]\d+)*', tok).group(0)
    ent, _, dec = n.partition(',')
    if '.' in ent and not re.fullmatch(r'\d{1,3}(\.\d{3})+', ent):
        raise ValueError(f'"{tok}": en español el punto separa miles y la coma, decimales')
    f = 1e9 if 'mil millones' in tok else 1e6 if 'millones' in tok else 1
    return float(ent.replace('.', '') + ('.' + dec if dec else '')), len(dec), u, f


def busca(ruta):
    o = d
    for k in ruta.split('.'):
        o = o[int(k)] if isinstance(o, list) else o[k]
    if isinstance(o, bool) or not isinstance(o, (int, float)): raise ValueError('no es un número')
    return float(o)


def igual(v, n, dec):   # el valor redondeado como se escribió, o un precio redondeado a centenas
    return abs(round(abs(v), dec) - n) < 1e-9 or (n >= 10000 and n % 100 == 0 and abs(abs(v) - n) <= 50)


SQ = set()
for m in NUM.finditer(sq):
    try: SQ.add(valor(m.group(0)))
    except ValueError: pass
SQn = {(n, u, f) for n, _, u, f in SQ}
mapa = {}
for c in cx if isinstance(cx, list) else []:
    mapa[re.sub(r'\s', ' ', str(c.get('texto', '')).strip())] = str(c.get('ruta', '')).strip()
for nombre, txt in (('post', t), ('alt', alt)):
    lt = limpia(txt)
    for m in NUM.finditer(lt):
        tok = re.sub(r'\s', ' ', m.group(0).strip()); antes = lt[max(0, m.start() - 45):m.start()].lower()
        try: n, dec, u, f = valor(tok)
        except ValueError as e: E.append(str(e)); continue
        ruta = mapa.get(tok)
        if not ruta: E.append(f'{nombre}: la cifra "{tok}" no tiene origen en cifras_x.json'); continue
        if ruta == 'square':
            if (n, u, f) not in SQn: E.append(f'{nombre}: "{tok}" no está en el post de Square')
            if u == '$' and f == 1 and re.search(r'(cotiza|está|ronda|vale|va por|precio actual|ahora)[^.\n$]{0,18}$', antes):
                E.append(f'{nombre}: "{tok}" parece el precio de ahora: debe salir de datos.json')
            if u == '%' and re.search(r'\b(hoy|ahora|en 24 horas)\b', txt[m.start():m.end() + 25].lower()):
                AV.append(f'"{tok}" habla de hoy o de 24 horas y viene de Square: comprueba que siga vigente')
            continue
        try: val = busca(ruta) / f
        except Exception as e: E.append(f'{nombre}: la ruta "{ruta}" de "{tok}" no sirve ({e!r})'); continue
        if not igual(val, n, dec): E.append(f'{nombre}: "{tok}" no coincide con datos.json {ruta} = {val}')
        if u == '%':
            vb = re.findall(r'\b(sube|subió|gana|ganó|avanza|avanzó|cae|cayó|baja|bajó|pierde|perdió|retrocede)\b', antes)
            if vb and (vb[-1][:3] in ('sub', 'gan', 'ava')) != (val > 0): E.append(f'{nombre}: "{vb[-1]} {tok}" va en la dirección contraria a datos.json ({val})')
for h in re.findall(r'\b\d{1,2}:\d{2}\b', t):
    if h not in sq: E.append(f'la hora {h} no está en el post de Square')
if re.search(r'\b\d{1,2}:\d{2}\b(?! UTC)', t): E.append('las horas van en UTC ("13:30 UTC")')
if re.search(r'\d{1,2} de (?:' + MESES + ')', t, re.I):
    for f_ in re.findall(rf'\d{{1,2}} de (?:{MESES})', t, re.I):
        if f_.lower() not in sq.lower(): E.append(f'la fecha "{f_}" no está en el post de Square')

# ---------- datos e imagen de esta corrida
if not (d['compuerta_1_frescura']['ok'] and d['compuerta_2_segunda_fuente']['ok'] and d['segunda_pasada'] == 'ok'): E.append('datos.json no pasó sus compuertas')
edad = (dt.datetime.now(dt.timezone.utc) - dt.datetime.strptime(d['generado'], '%Y-%m-%d %H:%M UTC').replace(tzinfo=dt.timezone.utc)).total_seconds() / 60
if not os.environ.get('X_PRUEBA') and not -2 <= edad <= 20: E.append(f'datos.json tiene {edad:.0f} minutos (máximo 20): corre datos.py otra vez')
try:
    from PIL import Image
    with Image.open('grafica.png') as im: tam = im.size
    if tam != (1600, 900): E.append(f'grafica.png mide {tam}, no 1600x900')
    if os.path.getsize('grafica.png') > 5_000_000: E.append('grafica.png pesa más de 5 MB')
    if not os.environ.get('X_PRUEBA') and os.path.getmtime('grafica.png') < os.path.getmtime('datos.json'): E.append('grafica.png es anterior a datos.json: vuelve a dibujarla')
except Exception as e:
    E.append(f'grafica.png no se puede leer: {e!r}')

for w in AV: print('AVISO:', w)
print(f'CONTROL X: {"NO PASA" if E else "PASA"} | {p} de {LIMITE} | {len(mapa)} cifras con origen | sesgo {s or "sin decir"} (Square: {fu.get("sesgo")})')
for e in dict.fromkeys(E): print('-', e)
sys.exit(2 if E else 0)
