# control_x.py - control del post para X antes de publicar (v2, 26-dic-2026). Uso: python3 control_x.py
# Lee post_x.txt, alt_x.txt (texto alternativo), cifras_x.json, fuente.json (inicio_x.py), datos.json (datos.py) y grafica.png.
# cifras_x.json: una entrada por cada cifra del post y del alt, con el sitio de donde sale:
#   [{"texto": "$49.965", "ruta": "hoy_utc.maximo"}, {"texto": "$46.133", "ruta": "square"}]
#   ruta = la clave en datos.json (con puntos; las listas, con su número) o "square" si está igual en el post de Square.
# Umbral ("◆ Umbral: …"): el mismo de Square. Si allá dice "fuera de ese rango", aquí vale "sobre $B o bajo $A" con los dos precios
#   de ese rango. Si no lleva precio, tiene que decir qué pasa si se cumple ("…, cambia mi lectura").
# Cifras: 5 distintas como máximo en el post, sin contar fechas, años, horas, plazos ("30 días") ni nombres ("S&P 500").
# Sale con 0 (PASA) o 2 (NO PASA, con la lista de fallas).
import datetime as dt, json, os, re, sys

LIMITE = 280
MAX_CIFRAS = 5
E, AV = [], []
lee = lambda f: open(f, encoding='utf-8').read()
try:
    t = lee('post_x.txt').strip(); alt = lee('alt_x.txt').strip(); fu = json.loads(lee('fuente.json'))
    d = json.loads(lee('datos.json')); cx = json.loads(lee('cifras_x.json'))
except Exception as e:
    print('CONTROL X: NO PASA\n- falta un archivo o no se puede leer:', repr(e)); sys.exit(2)
sq = fu['texto']


def peso(s):   # así cuenta X: 1 por letra latina, número o puntuación común; 2 por lo demás (▲ ◆ ▼ y el signo menos −)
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
raros = sorted({c for c in t if (0x1F000 <= ord(c) <= 0x1FAFF or 0x2190 <= ord(c) <= 0x2BFF) and c not in '▲◆▼−'})   # − (U+2212) es el signo menos
if raros: E.append('emojis o símbolos que no son ▲ ◆ ▼ ni el signo menos: ' + ' '.join(raros))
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
SESGO = r'sesgo (alcista|bajista|neutral)'
PRECIO = r'\$\d+(?:[.,]\d+)*(?:\s(?:mil )?millones)?'   # con "millones" es un monto, no un precio
LINEAS = r'^.*\bumbral(?:es)?\b.*$'                     # cada línea que habla de un umbral
MARCADOR = r'\bumbral\b[^:.\n]*(?:aguant|romp)'         # "El umbral del viernes aguantó: pedía no cerrar bajo $48.155": recuerda el anterior
DECLARA = r'\bumbral(?:es)?(?: (?:semanal|diario|alcista|bajista)| (?:para|del?)\b(?![^:\n]*(?:aguant|romp))[^:\n]*)?:.*$'   # "Umbral: …", "Umbral para sesgo alcista: …"
EFECTO = '|'.join((                                     # qué pasa si el umbral se cumple
    r'umbral(?:es)? para (?!(?:el|la|est[ea]|hoy|mañana)\b)',                            # "Umbral para hablar de rally: …"
    r'\b(?:mi|esta|de) lectura\b|\b(?:a|el|mi|de) sesgo\b|\bde idea\b|\bno aplica',      # "cambia mi lectura", "este historial ya no aplica"
    r'\bme har[ií]an?\b|\bpas(?:o|ar[ií]a) a\b',                                         # "me haría pasar a sesgo neutral"
    r'\b(?:cambia|invalida|anula|borra|descarta)(?:n|r[ií]an?)?\b(?! de )',              # "borra la ventaja"; "cambia de signo" no dice qué pasa
    r': si [^,]+, '))                                                                    # "si le gana la semana, …"


def num(q):
    ent, _, dec = q.partition(',')
    return float(re.sub(r'\D', '', ent) + '.' + (re.sub(r'\D', '', dec) or '0'))


def rango(txt):   # [menor, mayor] del último "entre $A y $B" del texto; también "rango de $A a $B" y "fuera de $A-$B"
    r = re.findall(rf'\bentre ({PRECIO})(?:,[^$\n]*,)? y ({PRECIO})'
                   rf'|\b(?:rango|franja|fuera)\b[^$\n]{{0,25}}({PRECIO})(?: a | y |\s?[-–]\s?)({PRECIO})', txt, re.I)
    r = [sorted(filter(None, x), key=num) for x in r if 'millones' not in ''.join(x)]
    return r[-1] if r else []


def pide(l, txt):   # lo que pide un umbral: {('sobre', '$50.705'), ('bajo', '$49.100')}
    x = re.findall(rf'\b(bajo|sobre|debajo de|encima de) (?:los )?({PRECIO})', l, re.I)
    if not x and re.search(r'\bfuera de', l, re.I):   # "fuera de ese rango": los dos lados del rango que da el texto
        x = zip(('bajo', 'sobre'), rango(l) or rango(txt))
    return {('bajo' if 'bajo' in lado.lower() else 'sobre', q) for lado, q in x}


dicho = lambda x: ' o '.join(f'{lado} {q}' for lado, q in sorted(x, reverse=True))   # "sobre $50.705 o bajo $49.100"
vig = fu.get('umbral') or ''; en_sq = vig or 'ese post no trae umbral'
suyo = pide(vig, sq); es_rango = bool(re.search(r'\bfuera de', vig, re.I))
if not suyo and len(q := re.findall(PRECIO, vig)) == 1:   # Square da el precio aparte: "sobre esa media: $59.006", "$45.000. Un cierre de 1 h arriba…"
    arriba, abajo = (bool(re.search(r, vig, re.I)) for r in (r'\b(?:sobre|arriba|encima)\b', r'\b(?:bajo|abajo|debajo)\b'))
    if arriba != abajo: suyo = {('sobre' if arriba else 'bajo', q[0])}
s = re.findall(SESGO, re.sub(DECLARA, '', t, flags=re.I | re.M).lower())   # el del post; el que nombra el umbral es al que llevaría si se cumple
if set(s) - {fu.get('sesgo')}: E.append(f"el sesgo no es el del post de Square ({fu.get('sesgo')}): {s}")
for l in re.findall(LINEAS, t, re.I | re.M):
    mio = pide(l, t); lados = dict(mio); u = re.search(DECLARA, l, re.I)
    if re.search(MARCADOR, l, re.I):   # se compara con el marcador de Square, no con el umbral vigente
        if mio - {x for q in re.findall(LINEAS, sq, re.I | re.M) for x in pide(q, sq)}: E.append(f'el umbral "{dicho(mio)}" no está en el post de Square')
        continue
    if u and es_rango and not suyo and len(mio) == len(lados) == 2 and num(lados['bajo']) < num(lados['sobre']):
        AV.append(f'el post de Square no escribe el rango de su umbral como "entre $A y $B": comprueba que sea {dicho(mio)}')
    elif mio - suyo or (u and es_rango and mio and mio != suyo):   # de un rango van los dos lados
        E.append(f'el umbral "{dicho(mio)}" no es el vigente en Square ({en_sq}{" Es decir: " + dicho(suyo) + "." if es_rango and suyo else ""})')
    if not u: continue
    otro = set(re.findall(SESGO, u.group(0).lower())) - set(re.findall(SESGO, vig.lower())) - {fu.get('sesgo')}
    if otro: E.append(f'el umbral lleva a un sesgo que el de Square no nombra ({en_sq}): {sorted(otro)}')
    if all('millones' in q for q in re.findall(PRECIO, u.group(0)) + list(lados.values())) and not re.search(EFECTO, u.group(0), re.I):
        E.append('el umbral no lleva precio ni dice qué pasa si se cumple: dilo en esa misma línea ("…, cambia mi lectura")')

# ---------- cifras: cada una con su origen, y pocas
FIJAS = r'\b(?:24|48|72) horas\b|\b(?:7|20|30|90) días\b|\b200 semanas\b|\b1 hora\b|\b4 horas\b'
MESES = 'enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre'
NUM = re.compile(r'\$?\d+(?:[.,]\d+)*(?:\s?%)?(?:\s(?:mil millones|millones))?')
TIEMPO = r'segundos?|min(?:utos?)?|h(?:oras?)?|días?|semanas?|mes(?:es)?|trimestres?|semestres?|años?'
NO_CUENTA = re.compile('|'.join((   # lo que no es una cifra para el máximo
    rf'(?<![\d$.,])\d{{1,2}}(?:(?: al? | y |[-–])\d{{1,2}})? de (?:{MESES})\b',                                          # 24 de diciembre; 21 al 27 de diciembre
    r'(?<![\d$.,])\d{1,2}[- ](?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic)\b',                                  # 24-dic
    r'\b(?:lunes|martes|miércoles|jueves|viernes|sábado|domingo) \d{1,2}\b(?![.,]\d|\s?%| de \d| (?:mil|millones|veces|puntos)\b)',   # jueves 31
    r'(?<![\d$.,])(?:19|20)\d\d\b(?![.,]\d|\s?%| (?:mil|millones|BTC)\b)',                                             # 2017
    r'\b\d{1,2}:\d{2}\b|(?<![\d$.,])\d{1,2}(?= UTC\b)',                                                                # 13:30
    rf'(?<![\d$.,])\d+(?:[.,]\d+)*(?:(?:, \d+)* (?:y|o|a) \d+|[-–]\d+)?[ -]?(?:{TIEMPO})\b',                          # 24 horas; 7 y 30 días; 1 h
    r'\b[a-z]+-?\d+\b|\b(?:S&P|Nasdaq) \d+')), re.I)                                                                 # K33; S&P 500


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


def distintas(s):   # las cifras que cuentan para el máximo; repetir una no suma
    r = {}
    for m in NUM.finditer(NO_CUENTA.sub(' ', s)):
        tok = m.group(0).strip()
        try: n, _, u, f = valor(tok); r.setdefault((round(n * f, 6), u), tok)
        except ValueError: r.setdefault(tok, tok)
    return list(r.values())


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
    mapa[re.sub(r'\s', ' ', str(c.get('texto', '')).strip()).lstrip('−–-+ ')] = str(c.get('ruta', '')).strip()   # "−2 %" es la cifra "2 %"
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
        signo = re.search(r'(?<![\w%])[−–+-]$', lt[:m.start()])   # pegado a la cifra; el guion de "$49.100-$50.705" no es un signo
        if signo and val and (signo.group(0) == '+') != (val > 0): E.append(f'{nombre}: "{signo.group(0)}{tok}" lleva el signo contrario a datos.json ({val})')
        if u == '%':
            vb = re.findall(r'\b(sube|subió|gana|ganó|avanza|avanzó|cae|cayó|baja|bajó|pierde|perdió|retrocede)\b', antes)
            if vb and (vb[-1][:3] in ('sub', 'gan', 'ava')) != (val > 0): E.append(f'{nombre}: "{vb[-1]} {tok}" va en la dirección contraria a datos.json ({val})')
cs = distintas(t)
if len(cs) > MAX_CIFRAS: E.append(f'{len(cs)} cifras distintas y el máximo es {MAX_CIFRAS} (sin contar fechas, años, horas ni plazos): {" · ".join(cs)}')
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
print(f'CONTROL X: {"NO PASA" if E else "PASA"} | {p} de {LIMITE} | {len(cs)} de {MAX_CIFRAS} cifras | {len(mapa)} con origen | sesgo {s or "sin decir"} (Square: {fu.get("sesgo")})')
for e in dict.fromkeys(E): print('-', e)
sys.exit(2 if E else 0)
