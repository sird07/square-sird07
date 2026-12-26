# Dibuja los 13 formatos con datos reales para revisar que todos pasan la revisión de marca.py. F11 va en sus dos modos
# (f11.png, cantidades; f11p.png, proporciones), y además mide sus barras en la imagen guardada.
# Uso (en una carpeta vacía): cp ../*.py . && ln -s .. scripts && python3 datos.py >/dev/null && python3 ../pruebas/prueba_formatos.py
# No publica nada. Deja f1.png ... f13.png en la carpeta de trabajo. Los textos son de ejemplo. Sale con 1 si algo falla.
import json, os, sys, time
sys.path.insert(0, os.getcwd())   # los scripts están en la carpeta de trabajo
import formatos as F, marca as M
from PIL import Image
d = json.load(open('datos.json')); p = d['precio']['valor']; I = d['indicadores']; T = d['temas']; mi = d['miedo_y_codicia']
t5 = T['T5']; v = json.load(open('velas.json'))['1h']
a = [c for c in t5['comportamientos'] if c['tipo'].startswith('a)')]; fr = a[0]['franja'] if a else None
ms = [z[0] for z in v[-24:] if fr and z[2] >= fr[0]]
ev = int((time.time() - 5 * 3600) // 900 * 900 * 1000)
B = "Source: Binance BTCUSDT."
casos = {
 'f1': lambda: F.f1("DAILY CHECK", "Bitcoin gave back part of the bounce", B, M.pct(d['variaciones_pct']['h24']), "in the last 24 hours", f"{M.usd(v[-25][4])} → {M.usd(p)}", niveles=[45000], ruta='f1.png'),
 'f2': lambda: F.f2("NEWS", "What the price did after the news", B, ev, v[-6][4], "Liquidated in 1 hour", "$100M", "mostly longs, per reports", ruta='f2.png'),
 'f3': lambda: F.f3("00:00 UTC MAP", "The levels that matter this week", B, [(50000, "Round number"), (I['max_7d'], "7-day high"), (45000, "Round number"), (I['min_7d'], "7-day low"), (d['ciclo']['minimo_ciclo'], "Cycle low")], p, ruta='f3.png'),
 'f4': lambda: F.f4("WHAT'S NEXT", "Three paths from here", B + " Scenarios: own analysis.", (f"Daily close above {M.usd(t5['techo_hoy'])}", f"Next ceiling: {M.usd(t5['siguiente_techo'])}"), ("In between", "A range, no direction"), (f"Daily close below {M.usd(t5['piso_hoy'])}", f"Next floor: {M.usd(t5['siguiente_piso'])}"), ruta='f4.png'),
 'f5': lambda: F.f5("DRIVERS", "Price up, bets down, volume low", B, [("Open interest", M.pct(d['futuros']['interes_abierto_var_24h_pct']), "baja", "in 24 hours"), ("Volume", f"{I['vol_ayer_vs_media20']:.0f}%", "baja", "of its 20-day average"), ("Fear & Greed", str(mi['valor']), "rango", f"{mi['racha_dias']} days in fear"), ("Longs", f"{d['futuros']['cuentas_en_largo_pct']:.0f}%", "sube", "of accounts")], ruta='f5.png'),
 'f6': lambda: F.f6("BIG PICTURE", "Where bitcoin stands in the cycle", B + " Weekly closes.", p, d['ciclo']['maximo_historico'], I['ma200s'], ruta='f6.png'),
 'f7': lambda: F.f7("SENTIMENT", f"{mi['racha_dias']} days of extreme fear", "Sources: alternative.me (Fear & Greed); Binance BTCUSDT.", mi['valor'], "Extreme fear", mi['ultimos_30'], f"{mi['racha_dias']} days at 20 or below", ruta='f7.png'),
 'f8': lambda: F.f8("DAILY CHECK", "How far a normal day moves now", B + " ATR14 on daily candles.", p, I['atr14_pct'], d['ayer_utc']['minimo'], d['ayer_utc']['maximo'], niveles=[45000, 50000, I['min_7d']], ruta='f8.png'),
 'f9': lambda: F.f9("BTC VS", "Bitcoin against ether, 30 days", "Source: Binance, daily closes (BTCUSDT, ETHUSDT).", otra="eth", nombre="ETH", dias=30, ruta='f9.png'),
 'f10': lambda: F.f10("CALENDAR", "Bitcoin, month by month", B + " Monthly candles since 2017.", ruta='f10.png'),
 'f11': lambda: F.f11("LEVERAGE", "Who paid for this move", "Sources: CoinGlass; Binance BTCUSDT.", "$192M", "in shorts liquidated in 24 hours", [("Shorts", 192, "$192M"), ("Longs", 32, "$32M")], ["Mon 13:30 UTC: US retail sales", "Wed 19:00 UTC: Fed minutes", "Fri 08:00 UTC: options expiry"], ruta='f11.png'),
 'f11p': lambda: F.f11("BTC VS", "When gold drops hard, bitcoin drops too", "Source: Binance, daily closes (BTCUSDT, PAXGUSDT).", "16 of 18", "days gold fell 1% or more", [("Both down", (16, 18), "16 of 18"), ("Closed above", (72, 100), "72%")], ["Mon 13:30 UTC: US retail sales", "Wed 19:00 UTC: Fed minutes"], ruta='f11p.png', proporcion=True),
 'f12': lambda: F.f12("DAILY CHECK", "The ceiling and the floor of the day", B + " 1-hour candles. Scenarios: own analysis.", t5['techo_hoy'], t5['piso_hoy'], t5['siguiente_techo'], t5['siguiente_piso'], franja=fr, toques=ms, ruta='f12.png'),
 'f13': lambda: F.f13("BIG PICTURE", "This bear market vs 2018 and 2022", B + " Daily closes since Aug 2017.", ruta='f13.png'),
}
ok = 0
for n, f in casos.items():
    try:
        f(); ok += 1
    except SystemExit as e:
        print(n, 'NO PASA:', e)
    except Exception as e:
        print(n, 'ERROR', repr(e)[:200])
print('FORMATOS:', ok, 'de', len(casos), 'pasan la revisión de marca.py')


def largo(png, fila, color):   # píxeles de ese color en el centro de la barra: la pista completa va de x = 860 a 1536 (676 px)
    rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    with Image.open(png) as im:
        im = im.convert('RGB'); return sum(im.getpixel((x, 347 + 96 * fila)) == rgb for x in range(850, 1546))


def rechaza(valor):   # con proporcion=True, un valor que no es (parte, total) no se dibuja
    try: F.f11("NEWS", "Test", B, "72%", "test", [("A", valor, "72%"), ("B", (1, 2), "1 of 2")], ["Test"], ruta='no.png', proporcion=True)
    except AssertionError as e: return '(parte, total)' in str(e) and not os.path.exists('no.png')
    except Exception: pass
    return False


mide = [   # (qué, imagen, barra, color, píxeles esperados)
 ('cantidades: la mayor ($192M) llena el ancho', 'f11.png', 0, M.AZUL, 676),
 ('cantidades: la otra ($32M) se mide contra ella', 'f11.png', 1, M.NEUTRO, 676 * 32 / 192),
 ('cantidades: sin pista', 'f11.png', 1, M.REGLA, 0),
 ('proporciones: 16 de 18', 'f11p.png', 0, M.AZUL, 676 * 16 / 18),
 ('proporciones: el resto de la pista de 16 de 18', 'f11p.png', 0, M.REGLA, 676 * 2 / 18),
 ('proporciones: 72 %', 'f11p.png', 1, M.TINTA2, 676 * 0.72),
 ('proporciones: el resto de la pista de 72 %', 'f11p.png', 1, M.REGLA, 676 * 0.28),
]
f11 = []
for que, png, fila, color, espera in mide:
    n = largo(png, fila, color) if os.path.exists(png) else -99
    f11.append(abs(n - espera) <= 1)
    if not f11[-1]: print('F11 MAL', que, '| mide', n, 'px y debía medir', round(espera))
for v in ((18, 16), (1, 0), (-1, 10), 72, 0.72):
    f11.append(rechaza(v))
    if not f11[-1]: print('F11 MAL: con proporcion=True dejó pasar el valor', v)
print('F11:', sum(f11), 'de', len(f11), 'comprobaciones de las barras')
sys.exit(0 if ok == len(casos) and all(f11) else 1)
