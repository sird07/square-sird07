# datos.py - PASOS 1 y 2 de la tarea "Square Sird07": descargas, frescura, indicadores y temas (v2, 22-dic-2026)
# Uso: python3 datos.py [ETH|SOL|XRP]
#      python3 datos.py --ticker [precio del post]   -> compuerta 1 al publicar: compara el precio de ahora con el de
#        datos.json (o con el que le pases) y con su día UTC. Sale con 0 si está a ±0,5 % y es el mismo día; con 2 si no.
#   Escribe datos.json (valores con fuente y hora), velas.json (velas para las gráficas) e imprime el resumen.
#   Solo lee datos públicos. No publica ni usa claves. Códigos de salida: 0 = se puede seguir; 1 = Binance no respondió;
#   2 = NO PUBLIQUES (falló la frescura, la segunda fuente, la segunda pasada o la comparación del ticker).
#   Si lo corres dos veces (en el cierre), actualiza sus valores y conserva las claves que le hayas agregado a datos.json.
# Qué calcula: precio, segunda fuente (compuerta 2), frescura (compuerta 1), variaciones, RSI14, MA50, MA200, media de
#   200 semanas, ATR14, máximos y mínimos, volumen, rachas, ciclo, DESDE CUÁNDO, futuros, Fear & Greed y la elegibilidad
#   de los temas que salen solo de datos (T2, T4, T5, T9, T10 d y T11). Todo se recalcula en una segunda pasada.
import json, os, re, signal, subprocess, sys, time, statistics as st, datetime as dt
try:
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)   # si cortan la salida (| head), termina sin error
except Exception:
    pass
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
UTC = dt.timezone.utc; COL = ZoneInfo('America/Bogota')
B = 'https://data-api.binance.vision/api/v3/'; F = 'https://www.binance.com'
ATH = 126199.63; ATH_FECHA = '2025-10-06'; MIN_CICLO = 40832.87; MIN_FECHA = '2026-12-05'   # referencias del prompt (intradía)
MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
DIAS = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']


def get(url, intentos=1, espera=20):
    for i in range(intentos):
        try:
            r = subprocess.run(['curl', '-s', '-m', '25', url], capture_output=True, text=True).stdout
            d = json.loads(r)
            if isinstance(d, dict) and d.get('code') not in (None, 0, '000000') and 'msg' in d:
                raise ValueError(d['msg'])
            return d
        except Exception:
            if i + 1 < intentos:
                time.sleep(espera)
    return None


def fecha(ms):
    return dt.datetime.fromtimestamp(ms / 1000, UTC)


def corta(d):
    return f'{d.day}-{MESES[d.month - 1]}-{d.year}'


def velas(k):   # [apertura_ms, o, h, l, c, volumen, cierre_ms]
    return [[int(x[0]), float(x[1]), float(x[2]), float(x[3]), float(x[4]), float(x[5]), int(x[6])] for x in k]


def rsi(c, n=14):   # Wilder
    g = sum(max(c[i] - c[i - 1], 0) for i in range(1, n + 1)) / n
    p = sum(max(c[i - 1] - c[i], 0) for i in range(1, n + 1)) / n
    for i in range(n + 1, len(c)):
        d = c[i] - c[i - 1]; g = (g * (n - 1) + max(d, 0)) / n; p = (p * (n - 1) + max(-d, 0)) / n
    return 100.0 if p == 0 else 100 - 100 / (1 + g / p)


def atr(v, n=14):   # Wilder, en precio
    tr = [max(v[i][2] - v[i][3], abs(v[i][2] - v[i - 1][4]), abs(v[i][3] - v[i - 1][4])) for i in range(1, len(v))]
    a = sum(tr[:n]) / n
    for x in tr[n:]:
        a = (a * (n - 1) + x) / n
    return a


def racha(signos):   # largo de la racha final y su signo
    n = 0
    for s in reversed(signos):
        if s == signos[-1] and s != 0:
            n += 1
        else:
            break
    return n, signos[-1]


def desde(valores, fechas, mayor):   # última fecha anterior con un valor igual o más extremo que el último
    x = valores[-1]
    for i in range(len(valores) - 2, -1, -1):
        if (valores[i] >= x) if mayor else (valores[i] <= x):
            return fechas[i]
    return None


ahora = dt.datetime.now(UTC); hoy_col = ahora.astimezone(COL)
if '--ticker' in sys.argv:   # compuerta 1 al publicar: el precio sigue a ±0,5 % del de la descarga y es el mismo día UTC
    t = get(B + 'ticker/price?symbol=BTCUSDT', 3, 5); cuando = ahora.strftime('%Y-%m-%d %H:%M UTC')
    if not t:
        print('TICKER: FALLA |', cuando, '| Binance no respondió -> NO PUBLIQUES (compuerta 1).'); sys.exit(1)
    px = float(t['price']); arg = sys.argv[sys.argv.index('--ticker') + 1:]; dj = None
    for carpeta in ('.', os.path.dirname(os.path.abspath(__file__))):   # datos.json de esta corrida
        try:
            dj = json.load(open(os.path.join(carpeta, 'datos.json'), encoding='utf-8'))['precio']; ref = float(dj['valor']); dia_dj = str(dj['hora'])[:10]
            if ref <= 0:
                raise ValueError(ref)
            break
        except Exception:
            dj = None
    if dj is None:
        print(f'TICKER: {px} | {cuando} | no encuentro datos.json con su precio y su hora en esta carpeta -> NO PUBLIQUES sin comparar (compuerta 1): corre datos.py aquí.'); sys.exit(2)
    origen = 'datos.json'
    if arg:   # el precio que cita el post, si no es el de datos.json: 88012.5 o 88.012 (sin el signo $)
        s = arg[0].replace('$', '').replace(' ', '')
        if re.fullmatch(r'\d{1,3}(\.\d{3})+(,\d+)?', s):
            s = s.replace('.', '').replace(',', '.')
        elif re.fullmatch(r'\d{1,3}(,\d{3})+(\.\d+)?', s):
            s = s.replace(',', '')
        try:
            ref = float(s.replace(',', '.')); origen = 'argumento'
            if ref <= 0:
                raise ValueError(s)
        except ValueError:
            print(f'TICKER: {px} | {cuando} | no entiendo el precio "{arg[0]}" (escríbelo así: 88012.5) -> NO PUBLIQUES sin comparar (compuerta 1).'); sys.exit(2)
    dif = (px / ref - 1) * 100; mismo = dia_dj == ahora.strftime('%Y-%m-%d'); ok = abs(dif) <= 0.5 and mismo
    print(f"TICKER: {px} | {cuando} | precio del post {ref} ({origen}; datos de {dj['hora']}) | diferencia {dif:+.2f} % | día UTC {'igual' if mismo else 'DISTINTO'} | COMPUERTA 1 al publicar: "
          + ('OK (solo de BTC y solo de esta compuerta)' if ok else 'FALLA -> NO PUBLIQUES: esta compuerta falló (el precio se movió más de 0,5 % desde la descarga o los datos son de otro día UTC).'))
    sys.exit(0 if ok else 2)
otra = sys.argv[1].upper() if len(sys.argv) > 1 and sys.argv[1].upper() in ('ETH', 'SOL', 'XRP') else None
H0 = 1502928000000; D = 86400000
pedidos = {
    '15m': B + 'klines?symbol=BTCUSDT&interval=15m&limit=200', '1h': B + 'klines?symbol=BTCUSDT&interval=1h&limit=500',
    '4h': B + 'klines?symbol=BTCUSDT&interval=4h&limit=200', '1w': B + 'klines?symbol=BTCUSDT&interval=1w&limit=1000',   # v2: 1.000 semanas (con 500, la serie dejaba de empezar en 2017 desde marzo de 2027)
    '1M': B + 'klines?symbol=BTCUSDT&interval=1M&limit=200', 'ticker': B + 'ticker/price?symbol=BTCUSDT',
    'paxg': B + 'klines?symbol=PAXGUSDT&interval=1d&limit=100', 'ethbtc': B + 'klines?symbol=ETHBTC&interval=1d&limit=100',
    'eth': B + 'klines?symbol=ETHUSDT&interval=1d&limit=100', 'sol': B + 'klines?symbol=SOLUSDT&interval=1d&limit=100',
    'premium': F + '/fapi/v1/premiumIndex?symbol=BTCUSDT', 'funding': F + '/fapi/v1/fundingRate?symbol=BTCUSDT&limit=21',
    'oi': F + '/futures/data/openInterestHist?symbol=BTCUSDT&period=1h&limit=25',
    'ls': F + '/futures/data/globalLongShortAccountRatio?symbol=BTCUSDT&period=1h&limit=25',
    'fng': 'https://api.alternative.me/fng/?limit=0',
    'coinbase': 'https://api.exchange.coinbase.com/products/BTC-USD/ticker',
    'coingecko': 'https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd',
    'global': 'https://api.coingecko.com/api/v3/global',
}
for i in range(4):
    pedidos[f'd{i}'] = B + f'klines?symbol=BTCUSDT&interval=1d&limit=1000&startTime={H0 + i * 1000 * D}'
if otra:
    pedidos['otra_15m'] = B + f'klines?symbol={otra}USDT&interval=15m&limit=200'; pedidos['otra_1d'] = B + f'klines?symbol={otra}USDT&interval=1d&limit=100'
CRIT = ('15m', '1h', '4h', '1w', 'ticker', 'd0', 'd1', 'd2', 'd3')
with ThreadPoolExecutor(12) as ex:
    r = dict(zip(pedidos, ex.map(lambda k: get(pedidos[k], 3 if k in CRIT else 1), pedidos)))
falta = [k for k in CRIT if not r.get(k)]
if falta:
    print('DATOS: FALLA. Binance (data-api) no respondió tras 3 intentos:', falta, '-> no publiques (compuerta 1).'); sys.exit(1)
hora = ahora.strftime('%Y-%m-%d %H:%M UTC'); FB = 'Binance BTCUSDT'
q15, q1h, q4h, q1w = (velas(r[k]) for k in ('15m', '1h', '4h', '1w'))
dia = {}
for i in range(4):
    for x in velas(r[f'd{i}']):
        dia[x[0]] = x
dia = [dia[k] for k in sorted(dia)]
precio = float(r['ticker']['price'])
ms = ahora.timestamp() * 1000
dc = [x for x in dia if x[6] < ms]; sc = [x for x in q1w if x[6] < ms]; hc = [x for x in q1h if x[6] < ms]; c4 = [x for x in q4h if x[6] < ms]   # velas cerradas
hoy = dia[-1] if dia[-1][6] >= ms else [dia[-1][6] + 1, precio, precio, precio, precio, 0.0, dia[-1][6] + D]   # justo tras el cierre puede no existir aún la vela nueva
ayer = dc[-1]; recien_semana = ms - sc[-1][6] < D
# ---------- compuerta 1: frescura ----------
edad = (ms - q1h[-1][0]) / 60000; dif_vela = abs(precio / q1h[-1][4] - 1) * 100
fresco = edad < 60 and dif_vela <= 0.3
# ---------- compuerta 2: segunda fuente ----------
seg = None
try:
    seg = ('Coinbase', float(r['coinbase']['price']))
except Exception:
    try:
        seg = ('CoinGecko', float(r['coingecko']['bitcoin']['usd']))
    except Exception:
        try:
            seg = ('índice de Binance', float(r['premium']['indexPrice']))
        except Exception:
            pass
dif2 = abs(precio / seg[1] - 1) * 100 if seg else None
# ---------- variaciones ----------
c15 = [x[4] for x in q15]


def var(minutos):
    ref = [x for x in q15 if x[6] <= ms - minutos * 60000]
    return (precio / ref[-1][4] - 1) * 100 if ref else None


cd = [x[4] for x in dc]; fd = [fecha(x[0]).date() for x in dc]
vd = [(dc[i][4] / dc[i - 1][4] - 1) * 100 for i in range(1, len(dc))]; fvd = fd[1:]
cs = [x[4] for x in sc]; vs = [(sc[i][4] / sc[i - 1][4] - 1) * 100 for i in range(1, len(sc))]; fs = [fecha(x[0]).date() for x in sc][1:]
v = dict(h1=var(60), h4=var(240), h24=var(1440), dia_utc=(precio / hoy[1] - 1) * 100, semana_en_curso=(precio / q1w[-1][1] - 1) * 100,
         d7=(precio / cd[-7] - 1) * 100, d30=(precio / cd[-30] - 1) * 100, ayer=vd[-1], semana_cerrada=vs[-1])
# ---------- indicadores ----------
ma = lambda c, n: sum(c[-n:]) / n
atr14 = atr(dc[-300:]); atr_pct = atr14 / cd[-1] * 100
vol = [x[5] for x in dc]; volh = [x[5] for x in hc]
ind = dict(rsi14=rsi(cd[-300:]), ma50=ma(cd, 50), ma200=ma(cd, 200), ma200s=ma(cs, 200) if len(cs) >= 200 else None, semanas_cerradas=len(cs),
           atr14=atr14, atr14_pct=atr_pct, max_7d=max(x[2] for x in dc[-7:]), min_7d=min(x[3] for x in dc[-7:]),
           max_30d=max(x[2] for x in dc[-30:]), min_30d=min(x[3] for x in dc[-30:]),
           vol_ayer_vs_media20=vol[-1] / (sum(vol[-21:-1]) / 20) * 100, vol_hora_vs_media20=volh[-1] / (sum(volh[-21:-1]) / 20) * 100)
rs, ss = racha([1 if x[4] > x[1] else -1 if x[4] < x[1] else 0 for x in sc]); rd, sd = racha([1 if x[4] > x[1] else -1 if x[4] < x[1] else 0 for x in dc])
# segunda pasada independiente (otra forma de hacer la misma cuenta)
import numpy as np
a = np.array(cd[-300:]); dlt = np.diff(a); up = np.where(dlt > 0, dlt, 0.0); dn = np.where(dlt < 0, -dlt, 0.0)
g2 = up[:14].mean(); p2 = dn[:14].mean()
for i in range(14, len(dlt)):
    g2 = g2 + (up[i] - g2) / 14; p2 = p2 + (dn[i] - p2) / 14
rsi2 = 100 - 100 / (1 + g2 / p2) if p2 else 100.0
hh = np.array([x[2] for x in dc[-300:]]); ll = np.array([x[3] for x in dc[-300:]]); pc = a[:-1]
tr2 = np.maximum.reduce([hh[1:] - ll[1:], np.abs(hh[1:] - pc), np.abs(ll[1:] - pc)]); a2 = tr2[:14].mean()
for x in tr2[14:]:
    a2 = a2 + (x - a2) / 14
chk = {'rsi14': (ind['rsi14'], float(rsi2)), 'atr14': (atr14, float(a2)), 'ma50': (ind['ma50'], float(np.mean(cd[-50:]))), 'ma200': (ind['ma200'], float(np.cumsum(cd[-200:])[-1] / 200)),
       'ma200s': (ind['ma200s'] or 0, float(np.mean(cs[-200:])) if len(cs) >= 200 else 0), 'var_ayer': (vd[-1], float((a[-1] - a[-2]) / a[-2] * 100)),
       'max_30d': (ind['max_30d'], float(hh[-30:].max())), 'min_30d': (ind['min_30d'], float(ll[-30:].min()))}
malos = [k for k, (x, y) in chk.items() if abs(x - y) > 1e-6 * max(1, abs(x))]
# ---------- ciclo ----------
min_ciclo = min([MIN_CICLO] + [x[3] for x in dia if fecha(x[0]).date() > dt.date.fromisoformat(ATH_FECHA)])
min_dia = next((corta(fecha(x[0])) for x in dia if x[3] == min_ciclo), corta(dt.date.fromisoformat(MIN_FECHA)))
nuevo = max(dia, key=lambda x: x[2])
if nuevo[2] > ATH:   # si hay un máximo histórico nuevo, manda el de los datos
    ATH = nuevo[2]; ATH_FECHA = str(fecha(nuevo[0]).date())
ciclo = dict(maximo_historico=ATH, fecha_maximo=ATH_FECHA, minimo_ciclo=min_ciclo, fecha_minimo=min_dia, desde_maximo_pct=(precio / ATH - 1) * 100, sobre_minimo_pct=(precio / min_ciclo - 1) * 100)
# ---------- DESDE CUÁNDO (con las velas cerradas; el gancho vale si pasa de 90 días) ----------
dq = []


def anota(que, valor, f, texto, base, pre='el '):
    if f is None:
        dq.append(dict(que=que, valor=round(valor, 2), desde=None, dias=None, texto=texto + ' desde que hay datos (ago-2017)', gancho=True))
    else:
        n = (base - f).days
        dq.append(dict(que=que, valor=round(valor, 2), desde=str(f), dias=n, texto=f'{texto} desde {pre}{corta(f)}', gancho=n >= 90))


anota('variación de ayer', vd[-1], desde(vd, fvd, vd[-1] > 0), 'la mayor subida diaria' if vd[-1] > 0 else 'la mayor caída diaria', fvd[-1])
anota('variación de la última semana cerrada' + ('' if recien_semana else ' (cerró hace más de un día)'), vs[-1], desde(vs, fs, vs[-1] > 0), 'la mejor semana' if vs[-1] > 0 else 'la peor semana', fs[-1], 'la semana del ')
fa = desde(vol, fd, True); fb = desde(vol, fd, False)
alto = fb is not None and (fa is None or (fd[-1] - fa).days >= (fd[-1] - fb).days)
anota('volumen de ayer (BTC)', vol[-1], fa if alto else fb, 'el mayor volumen diario' if alto else 'el menor volumen diario', fd[-1])
tr_all = [max(dc[i][2] - dc[i][3], abs(dc[i][2] - dc[i - 1][4]), abs(dc[i][3] - dc[i - 1][4])) for i in range(1, len(dc))]
aa = sum(tr_all[:14]) / 14; atrs = [aa / dc[14][4] * 100]
for i in range(14, len(tr_all)):
    aa = (aa * 13 + tr_all[i]) / 14; atrs.append(aa / dc[i + 1][4] * 100)
fat = fd[14:]; fa = desde(atrs, fat, True); fb = desde(atrs, fat, False)
alto = fb is not None and (fa is None or (fat[-1] - fa).days >= (fat[-1] - fb).days)
anota('ATR14 diario (%)', atrs[-1], fa if alto else fb, 'el ATR14 más alto' if alto else 'el ATR14 más bajo', fat[-1])
sg = [1 if x[4] > x[1] else -1 if x[4] < x[1] else 0 for x in dc]; largo = []; n = 0
for i, s in enumerate(sg):
    n = n + 1 if i and s == sg[i - 1] and s != 0 else 1; largo.append(n if s == sd else 0)
f = next((fd[i] for i in range(len(largo) - rd - 1, -1, -1) if largo[i] >= rd), None)
anota(f"racha de {rd} día{'s' if rd != 1 else ''} {'verde' if sd > 0 else 'rojo'}{'s' if rd != 1 else ''}", rd, f, 'la racha diaria más larga de ese color', fd[-1])
sgw = [1 if x[4] > x[1] else -1 if x[4] < x[1] else 0 for x in sc]; largo = []; n = 0; fsw = [fecha(x[0]).date() for x in sc]
for i, s in enumerate(sgw):
    n = n + 1 if i and s == sgw[i - 1] and s != 0 else 1; largo.append(n if s == ss else 0)
f = next((fsw[i] for i in range(len(largo) - rs - 1, -1, -1) if largo[i] >= rs), None)
anota(f"racha de {rs} semana{'s' if rs != 1 else ''} {'verde' if ss > 0 else 'roja'}{'s' if rs != 1 else ''}", rs, f, 'la racha semanal más larga de ese color', fsw[-1], 'la semana del ')
# ---------- niveles clave (5.1) ----------
paso = 5000; bajo = int(precio // paso) * paso
niv = {f'múltiplo de $5.000 ({bajo + paso})': bajo + paso, f'múltiplo de $5.000 ({bajo})': bajo, 'máximo de 30 días': ind['max_30d'], 'mínimo de 30 días': ind['min_30d'],
       'MA50': ind['ma50'], 'MA200': ind['ma200'], 'mínimo del ciclo': min_ciclo}
if ind['ma200s']:
    niv['media de 200 semanas'] = ind['ma200s']
niveles = sorted([dict(nivel=k, precio=round(x, 2), distancia_pct=round((x / precio - 1) * 100, 2)) for k, x in niv.items()], key=lambda z: -z['precio'])
# ---------- futuros ----------
fut = {}
try:
    pm = r['premium']; fr = [float(x['fundingRate']) * 100 for x in r['funding']]; oi = [float(x['sumOpenInterest']) for x in r['oi']]; ls = r['ls']
    fut = dict(indice=float(pm['indexPrice']), marca=float(pm['markPrice']), funding_actual_pct=float(pm['lastFundingRate']) * 100, funding_ultimos_21=[round(x, 4) for x in fr],
               funding_media_7d_pct=sum(fr) / len(fr), interes_abierto_btc=oi[-1], interes_abierto_var_24h_pct=(oi[-1] / oi[0] - 1) * 100,
               cuentas_en_largo_pct=float(ls[-1]['longAccount']) * 100, cuentas_en_largo_hace_24h_pct=float(ls[0]['longAccount']) * 100, fuente='Binance Futures BTCUSDT', hora=hora)
except Exception as e:
    fut = dict(error=repr(e))
# ---------- Fear & Greed ----------
mi = {}
try:
    fg = [(dt.datetime.fromtimestamp(int(x['timestamp']), UTC).date(), int(x['value'])) for x in r['fng']['data']]   # del más reciente al más viejo
    val = fg[0][1]; ext = 'miedo' if val <= 20 else 'codicia' if val >= 80 else None; es = (lambda z: z <= 20) if val <= 20 else (lambda z: z >= 80)
    n = 0
    for _, z in fg:
        if ext and es(z):
            n += 1
        else:
            break
    prev = 0
    if not ext:   # ¿terminó hoy una racha?
        for _, z in fg[1:]:
            if z <= 20:
                prev += 1
            else:
                break
        if prev == 0:
            for _, z in fg[1:]:
                if z >= 80:
                    prev += 1
                else:
                    break
    mi = dict(valor=val, fecha=str(fg[0][0]), ayer=fg[1][1], hace_7d=fg[7][1], extremo=ext, racha_dias=n, racha_que_termino_hoy=prev, ultimos_30=[z for _, z in fg[:30]][::-1],
              mas_extremo_de_la_racha=bool(ext and n > 1 and (val < min(z for _, z in fg[1:n]) if val <= 20 else val > max(z for _, z in fg[1:n]))), fuente='alternative.me', hora=hora)
except Exception as e:
    mi = dict(error=repr(e))
# ---------- temas ----------
T = {}
# T2 sentimiento extremo
try:
    n = mi['racha_dias']; el = bool(mi['extremo'] and (n == 1 or n % 7 == 0 or mi['mas_extremo_de_la_racha'])) or mi['racha_que_termino_hoy'] >= 7
    cierre_en = {fecha(x[0]).date(): x[4] for x in dia}; ini = fg[n - 1][0] if n else None
    ep = []; i = len(fg) - 1; pares = fg[::-1]   # episodios históricos: primer día de cada racha de miedo (<= 20) de 7 días o más
    j = 0
    while j < len(pares):
        if pares[j][1] <= 20:
            k = j
            while k < len(pares) and pares[k][1] <= 20:
                k += 1
            if k - j >= 7 and pares[j][0] >= dt.date(2018, 2, 1):
                d0 = pares[j + 6][0]; d1 = d0 + dt.timedelta(days=90)
                if d0 in cierre_en and d1 in cierre_en:
                    ep.append(dict(dia_7=str(d0), dias_de_racha=k - j, retorno_90d_pct=round((cierre_en[d1] / cierre_en[d0] - 1) * 100, 1)))
            j = k
        else:
            j += 1
    rr = [e['retorno_90d_pct'] for e in ep]
    T['T2'] = dict(elegible=el, motivo=(f"día {n} de la racha de {mi['extremo']}" if mi['extremo'] else f"terminó una racha de {mi['racha_que_termino_hoy']} días" if mi['racha_que_termino_hoy'] >= 7 else 'sin valor extremo'),
                   valor=mi['valor'], racha_dias=n, btc_durante_la_racha_pct=round((precio / cierre_en[ini] - 1) * 100, 1) if ini in cierre_en else None,
                   historia=dict(nota='según mis cuentas: rachas de miedo (20 o menos) de 7 días o más desde feb-2018; retorno de BTC 90 días después del día 7', episodios=len(ep),
                                 mediana_90d_pct=round(st.median(rr), 1) if rr else None, positivos=sum(1 for z in rr if z > 0), detalle=ep))
except Exception as e:
    T['T2'] = dict(elegible=False, error=repr(e))
# T4 el ciclo en la historia (por cierre diario)
try:
    def ciclo_de(a, b):
        tr = [x for x in dia if a <= fecha(x[0]).date() <= b]; mx = max(tr, key=lambda x: x[4]); post = [x for x in tr if x[0] >= mx[0]]; mn = min(post, key=lambda x: x[4])
        sem = [x for x in sc if mx[0] <= x[0] <= mn[0]]; n = m = 0
        for x in sem:
            n = n + 1 if x[4] < x[1] else 0; m = max(m, n)
        return dict(maximo=mx[4], fecha_maximo=corta(fecha(mx[0])), minimo=mn[4], fecha_minimo=corta(fecha(mn[0])), caida_pct=round((mn[4] / mx[4] - 1) * 100, 1), dias=(fecha(mn[0]) - fecha(mx[0])).days, semanas_rojas_seguidas_max=m), mx, mn
    c18, _, _ = ciclo_de(dt.date(2017, 8, 17), dt.date(2019, 6, 30)); c22, _, _ = ciclo_de(dt.date(2021, 1, 1), dt.date(2023, 6, 30))
    act, mx, mn = ciclo_de(dt.date(2025, 1, 1), fd[-1])
    dias_hoy = (hoy_col.date() - fecha(mx[0]).date()).days; caida_ayer = (cd[-1] / mx[4] - 1) * 100
    antes = min(x[4] for x in dc[:-1] if x[0] >= mx[0]); esc = int(-((cd[-1] / mx[4] - 1) * 100) // 5) > int(-((antes / mx[4] - 1) * 100) // 5) and cd[-1] < antes
    ani = hoy_col.day == fecha(mx[0]).day
    marcas = dict(caida_2018=c18['caida_pct'], caida_2022=c22['caida_pct'], rojas_2018=c18['semanas_rojas_seguidas_max'], rojas_2022=c22['semanas_rojas_seguidas_max'])
    caida_antes = (antes / mx[4] - 1) * 100
    rec = [k for k, z in (('caída de 2022', c22['caida_pct']), ('caída de 2018', c18['caida_pct'])) if caida_ayer < z <= caida_antes]
    if ss < 0 and recien_semana:
        rec += [k for k, z in (('semanas rojas seguidas de 2022', c22['semanas_rojas_seguidas_max']), ('semanas rojas seguidas de 2018', c18['semanas_rojas_seguidas_max'])) if rs == z + 1]
    T['T4'] = dict(elegible=bool(ani or esc or rec), motivo='; '.join(z for z in (f"a) aniversario: {(hoy_col.year - fecha(mx[0]).year) * 12 + hoy_col.month - fecha(mx[0]).month} meses desde el máximo" if ani else '',
                                                                          f"b) escalón: el cierre de ayer llevó la caída a {caida_ayer:.1f} %" if esc else '', ('c) récord: supera ' + ', '.join(rec)) if rec else '') if z) or 'ninguno de a, b, c',
                   ciclo_2018=c18, ciclo_2022=c22, ciclo_actual=dict(act, dias_hasta_hoy=dias_hoy, caida_al_cierre_de_ayer_pct=round(caida_ayer, 1), nota='hasta ahora'), fuente='Binance BTCUSDT, cierres diarios desde 17-ago-2017')
except Exception as e:
    T['T4'] = dict(elegible=False, error=repr(e))
# T5 lectura del precio (velas de 1 h; comportamientos completados desde las 00:00 hora Colombia)
try:
    ini_col = hoy_col.replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000
    u24 = hc[-24:]; hoyh = [x for x in hc if x[0] >= ini_col]; comp = []
    hf = lambda x: f"{fecha(x[0]).day}-{MESES[fecha(x[0]).month - 1]} {fecha(x[0]).strftime('%H:%M')} UTC"
    if hoyh:
        te = max(x[2] for x in u24); tq = [x for x in u24 if x[2] >= te * 0.997]
        if len(tq) >= 3 and any(x[0] >= ini_col for x in tq) and all(x[4] <= te for x in u24):
            comp.append(dict(tipo='a) techo probado', franja=[round(te * 0.997, 2), te], toques=len(tq), horas=[hf(x) for x in tq]))
        pi = min(x[3] for x in u24); pq = [x for x in u24 if x[3] <= pi * 1.003]
        if len(pq) >= 3 and any(x[0] >= ini_col for x in pq):
            comp.append(dict(tipo='b) piso defendido', franja=[pi, round(pi * 1.003, 2)], toques=len(pq), horas=[hf(x) for x in pq]))
        for i, x in enumerate(hc):
            if x[0] < ini_col or i < 24:
                continue
            pmin = min(z[3] for z in hc[i - 24:i]); pmax = max(z[2] for z in hc[i - 24:i]); sig = hc[i:i + 3]
            if x[3] < pmin and any(z[4] > pmin for z in sig):
                comp.append(dict(tipo='c) rechazo rápido abajo', hora=hf(x), perforo=pmin, minimo=x[3], volvio_a_cerrar_sobre=pmin))
            if x[2] > pmax and any(z[4] < pmax for z in sig):
                comp.append(dict(tipo='c) rechazo rápido arriba', hora=hf(x), perforo=pmax, maximo=x[2], volvio_a_cerrar_bajo=pmax))
        rg = lambda z: (max(x[2] for x in z) / min(x[3] for x in z) - 1) * 100
        r12 = rg(hc[-12:]); prev = [rg(hc[-12 - 24 * k:len(hc) - 24 * k]) for k in range(1, 8)]
        if r12 < min(prev):
            comp.append(dict(tipo='d) compresión', rango_12h_pct=round(r12, 2), el_mas_estrecho_en_7_dias=True, rangos_previos_pct=[round(z, 2) for z in prev]))
        l3 = [x[3] for x in c4[-3:]]; h3 = [x[2] for x in c4[-3:]]
        if l3[0] < l3[1] < l3[2]:
            comp.append(dict(tipo='e) escalera de mínimos crecientes (4 h)', minimos=l3))
        if h3[0] > h3[1] > h3[2]:
            comp.append(dict(tipo='e) escalera de máximos decrecientes (4 h)', maximos=h3))
        cerca = [z for z in niveles if abs(z['distancia_pct']) < 1]
        if cerca:
            comp.append(dict(tipo='f) nivel a la vista', niveles=cerca))
    tch = max([x[2] for x in hoyh] + [q1h[-1][2]]) if hoyh else q1h[-1][2]; pso = min([x[3] for x in hoyh] + [q1h[-1][3]]) if hoyh else q1h[-1][3]
    cand = sorted(set([round(x[2], 2) for x in dc[-7:]] + [round(x[3], 2) for x in dc[-7:]] + [bajo + paso * k for k in range(-3, 5)] + [round(z['precio'], 2) for z in niveles]))
    T['T5'] = dict(elegible=bool(comp), comportamientos=comp, roto_o_rechazo=any(z['tipo'][0] == 'c' for z in comp), techo_hoy=tch, piso_hoy=pso,
                   siguiente_techo=next((z for z in cand if z > tch * 1.01), None), siguiente_piso=next((z for z in reversed(cand) if z < pso * 0.99), None),
                   nota='techo y piso = máximo y mínimo desde las 00:00 hora Colombia; siguiente = nivel más cercano a más de 1 %')
except Exception as e:
    T['T5'] = dict(elegible=False, error=repr(e))
# T9 BTC frente a otros (cierres diarios, velas cerradas)
try:
    def cierres(k):
        return [x[4] for x in velas(r[k]) if x[6] < ms]
    px, eb, et, so = cierres('paxg'), cierres('ethbtc'), cierres('eth'), cierres('sol'); r30 = lambda c: (c[-1] / c[-31] - 1) * 100; r90 = lambda c: (c[-1] / c[-91] - 1) * 100
    b30, b90 = r30(cd), r90(cd); comp9 = {}
    for nom, c in (('oro tokenizado (PAXG)', px), ('ETH', et), ('SOL', so)):
        rel = [cd[-91 + i] / c[-91 + i] for i in range(91)]
        comp9[nom] = dict(btc_30d_pct=round(b30, 1), otro_30d_pct=round(r30(c), 1), diferencia_30d_puntos=round(b30 - r30(c), 1), btc_90d_pct=round(b90, 1), otro_90d_pct=round(r90(c), 1),
                          relacion_en_maximo_90d=rel[-1] >= max(rel), relacion_en_minimo_90d=rel[-1] <= min(rel))
    comp9['ETH']['ethbtc'] = eb[-1]; comp9['ETH']['ethbtc_30d_pct'] = round(r30(eb), 1)
    dom = None
    try:
        dom = round(r['global']['data']['market_cap_percentage']['btc'], 2)
    except Exception:
        pass
    mot = [f"{k}: {abs(z['diferencia_30d_puntos'])} puntos de diferencia a 30 días" for k, z in comp9.items() if abs(z['diferencia_30d_puntos']) >= 10] + \
          [f"{k}: la relación marca su {'máximo' if z['relacion_en_maximo_90d'] else 'mínimo'} de 90 días" for k, z in comp9.items() if z['relacion_en_maximo_90d'] or z['relacion_en_minimo_90d']]
    T['T9'] = dict(elegible=bool(mot), motivo='; '.join(mot) or 'sin diferencia de 10 puntos ni extremo de 90 días (elegible también si la memoria no muestra una comparación en 6 días)', comparaciones=comp9,
                   dominancia_btc_pct=dom, nota_dominancia=None if dom else 'CoinGecko fuera de la red: sin dominancia', corte='cierres diarios hasta ayer (UTC)', fuente='Binance, cierres diarios (PAXGUSDT, ETHUSDT, SOLUSDT, ETHBTC)')
except Exception as e:
    T['T9'] = dict(elegible=False, error=repr(e))
# T10 d funding e interés abierto
try:
    fa_ = fut['funding_actual_pct']; ov = fut['interes_abierto_var_24h_pct']; mot = []
    if fa_ < 0:
        mot.append(f'funding negativo ({fa_:.4f} %)')
    if fa_ > 0.03:
        mot.append(f'funding sobre 0,03 % ({fa_:.4f} %)')
    if abs(ov) >= 5:
        mot.append(f'interés abierto {ov:+.1f} % en 24 horas')
    T['T10d'] = dict(elegible=bool(mot), motivo='; '.join(mot) or 'funding entre 0 y 0,03 % e interés abierto con cambio menor de 5 %')
except Exception as e:
    T['T10d'] = dict(elegible=False, error=repr(e))
# T11 el calendario (siempre elegible): ángulos ya calculados
try:
    qm = velas(r['1M']); mes = hoy_col.month; anio = hoy_col.year
    mismos = [(fecha(x[0]).year, round((x[4] / x[1] - 1) * 100, 1)) for x in qm if fecha(x[0]).month == mes and fecha(x[0]).year < anio and x[6] < ms]
    abre_mes = next((x[1] for x in qm if fecha(x[0]).year == fecha(ms).year and fecha(x[0]).month == fecha(ms).month), None)
    anual = {}
    for x in dia:
        y = fecha(x[0]).year; anual.setdefault(y, [x[1], x[4]]); anual[y][1] = x[4]
    u = fecha(ms); fin_mes = (dt.datetime(u.year + (u.month == 12), u.month % 12 + 1, 1, tzinfo=UTC) - u); fin_anio = dt.datetime(u.year + 1, 1, 1, tzinfo=UTC) - u
    d90 = dc[-90:]; pds = {}
    for x in d90:
        pds.setdefault(DIAS[fecha(x[0]).weekday()], []).append((x[4] / x[1] - 1) * 100)
    T['T11'] = dict(elegible=True, mes=MESES[mes - 1], mes_en_curso_pct=round((precio / abre_mes - 1) * 100, 1) if abre_mes else None, apertura_del_mes=abre_mes,
                    mismo_mes_en_anios_anteriores=mismos, mismo_mes_positivos=sum(1 for _, z in mismos if z > 0), mismo_mes_mediana_pct=round(st.median([z for _, z in mismos]), 1) if mismos else None,
                    horas_para_el_cierre_mensual=round(fin_mes.total_seconds() / 3600, 1), dias_para_el_cierre_anual=round(fin_anio.total_seconds() / 86400, 1),
                    anio_en_curso_pct=round((precio / anual[u.year][0] - 1) * 100, 1), apertura_del_anio=anual[u.year][0],
                    anios_anteriores_pct={y: round((z[1] / z[0] - 1) * 100, 1) for y, z in anual.items() if y < u.year},
                    racha_diaria=dict(dias=rd, color='verde' if sd > 0 else 'rojo'), racha_semanal=dict(semanas=rs, color='verde' if ss > 0 else 'rojo'),
                    rendimiento_medio_por_dia_de_la_semana_90d_pct={k: round(sum(z) / len(z), 2) for k, z in pds.items()}, dias_desde_el_maximo_del_ciclo=(u.date() - dt.date.fromisoformat(ATH_FECHA)).days,
                    muestra='velas de Binance desde ago-2017', nota='según mis cuentas; no es un pronóstico')
except Exception as e:
    T['T11'] = dict(elegible=True, error=repr(e))
# ---------- salida ----------
R2 = lambda x, n=2: None if x is None else round(x, n)
datos = dict(
    generado=hora, hora_colombia=hoy_col.strftime('%Y-%m-%d %H:%M'), dia_semana_colombia=DIAS[hoy_col.weekday()], dia_del_anio_colombia=hoy_col.timetuple().tm_yday,
    precio=dict(valor=precio, fuente=FB + ' (ticker)', hora=hora),
    compuerta_1_frescura=dict(ok=fresco, vela_1h_abrio_hace_min=R2(edad, 1), ticker_vs_cierre_provisional_pct=R2(dif_vela, 3)),
    compuerta_2_segunda_fuente=dict(ok=bool(seg and dif2 <= 0.5), fuente=seg[0] if seg else None, valor=seg[1] if seg else None, diferencia_pct=R2(dif2, 3),
                                    aviso='segunda fuente: índice de Binance' if seg and seg[0].startswith('índice') else None),
    variaciones_pct={k: R2(x) for k, x in v.items()},
    hoy_utc=dict(apertura=hoy[1], maximo=hoy[2], minimo=hoy[3], fecha=str(fecha(hoy[0]).date())),
    ayer_utc=dict(apertura=ayer[1], maximo=ayer[2], minimo=ayer[3], cierre=ayer[4], volumen_btc=R2(ayer[5], 0), fecha=str(fecha(ayer[0]).date()), dia=DIAS[fecha(ayer[0]).weekday()]),
    semana_cerrada=dict(apertura=sc[-1][1], maximo=sc[-1][2], minimo=sc[-1][3], cierre=sc[-1][4], desde=str(fecha(sc[-1][0]).date())),
    indicadores={k: R2(x) for k, x in ind.items()}, racha_semanal=dict(semanas=rs, color='verde' if ss > 0 else 'roja'), racha_diaria=dict(dias=rd, color='verde' if sd > 0 else 'rojo'),
    ciclo={k: (R2(x) if isinstance(x, float) else x) for k, x in ciclo.items()}, niveles_clave=niveles, desde_cuando=dq, mejor_gancho=max([z for z in dq if z['gancho']], key=lambda z: z['dias'] or 99999, default=None),
    futuros={k: (R2(x, 4) if isinstance(x, float) else x) for k, x in fut.items()}, miedo_y_codicia=mi, temas=T,
    segunda_pasada='ok' if not malos else 'NO COINCIDE: ' + ', '.join(malos), fuente_general=FB + ' (data-api.binance.vision); futuros: www.binance.com; Fear & Greed: alternative.me',
    otra_moneda=None)
if otra and r.get('otra_15m'):
    o15 = velas(r['otra_15m']); po = o15[-1][4]
    datos['otra_moneda'] = dict(simbolo=otra, precio=po, h1_pct=R2((po / o15[-5][4] - 1) * 100), h4_pct=R2((po / o15[-17][4] - 1) * 100), h24_pct=R2((po / o15[-97][4] - 1) * 100), fuente=f'Binance {otra}USDT', hora=hora)
try:   # si ya había un datos.json de esta corrida, conserva lo que se le agregó a mano (noticias, tendencias, ETF, agenda)
    viejo = json.load(open('datos.json', encoding='utf-8'))
    datos.update({k: x for k, x in viejo.items() if k not in datos})
except Exception:
    pass
json.dump(datos, open('datos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
json.dump({'15m': q15, '1h': q1h, '4h': q4h, '1d': dia, '1w': q1w, '1M': velas(r['1M']) if r.get('1M') else [], 'paxg_1d': velas(r['paxg']) if r.get('paxg') else [], 'ethbtc_1d': velas(r['ethbtc']) if r.get('ethbtc') else [],
           'eth_1d': velas(r['eth']) if r.get('eth') else [], 'sol_1d': velas(r['sol']) if r.get('sol') else [], 'formato': '[apertura_ms, apertura, maximo, minimo, cierre, volumen, cierre_ms]'},
          open('velas.json', 'w'))
u = lambda x: f'${x:,.0f}'.replace(',', '.')
print(f"DATOS {hora} | BTC {u(precio)} | 1 h {v['h1']:+.2f} % | 4 h {v['h4']:+.2f} % | 24 h {v['h24']:+.2f} % | día UTC {v['dia_utc']:+.2f} % | ayer {v['ayer']:+.2f} % | 7 d {v['d7']:+.1f} % | 30 d {v['d30']:+.1f} %")
print(f"COMPUERTA 1 (frescura): {'OK' if fresco else 'FALLA'} (vela de 1 h de hace {edad:.0f} min; ticker a {dif_vela:.2f} % de su cierre) | COMPUERTA 2 (segunda fuente): "
      + (f"{'OK' if dif2 <= 0.5 else 'FALLA'} ({seg[0]} {u(seg[1])}, {dif2:.2f} %)" if seg else 'FALLA (ninguna respondió)') + f" | segunda pasada: {datos['segunda_pasada']}")
print(f"RSI14 {ind['rsi14']:.1f} | MA50 {u(ind['ma50'])} | MA200 {u(ind['ma200'])} | 200 semanas {u(ind['ma200s']) if ind['ma200s'] else 'n/d'} | ATR14 {atr_pct:.1f} % | máx/mín 7 d {u(ind['max_7d'])}/{u(ind['min_7d'])} | 30 d {u(ind['max_30d'])}/{u(ind['min_30d'])}"
      f" | volumen de ayer {ind['vol_ayer_vs_media20']:.0f} % de su media | racha: {rs} sem {'verde' if ss > 0 else 'roja'}, {rd} d {'verde' if sd > 0 else 'rojo'}")
print(f"CICLO: {ciclo['desde_maximo_pct']:.1f} % desde el máximo ({u(ATH)}) | {ciclo['sobre_minimo_pct']:+.1f} % sobre el mínimo ({u(min_ciclo)}, {min_dia})")
for z in dq:
    print(f"DESDE CUÁNDO{' [GANCHO]' if z['gancho'] else ''}: {z['que']} = {z['valor']}: {z['texto']}" + (f" ({z['dias']} días)" if z['dias'] is not None else ''))
if 'error' not in fut:
    print(f"FUTUROS: funding {fut['funding_actual_pct']:.4f} % | interés abierto {fut['interes_abierto_var_24h_pct']:+.1f} % en 24 h | cuentas en largo {fut['cuentas_en_largo_pct']:.1f} % (hace 24 h: {fut['cuentas_en_largo_hace_24h_pct']:.1f} %)")
if 'error' not in mi:
    print(f"FEAR & GREED: {mi['valor']} (ayer {mi['ayer']}; hace 7 días {mi['hace_7d']})" + (f" | racha de {mi['extremo']}: {mi['racha_dias']} días" if mi['extremo'] else ''))
for k, z in T.items():
    print(f"TEMA {k}: {'ELEGIBLE' if z.get('elegible') else 'no'} | " + str(z.get('error') or z.get('motivo') or ('; '.join(c['tipo'] for c in z.get('comportamientos', [])) or 'sin comportamientos') if k == 'T5' else z.get('error') or z.get('motivo') or 'siempre elegible: ángulos en datos.json'))
if not fresco or not seg or dif2 > 0.5 or malos:
    print('DATOS: NO PUBLIQUES sin resolver lo que falla arriba (compuertas 1 y 2 o segunda pasada).'); sys.exit(2)   # v2: sale con error
