# Dibuja los 13 formatos con datos reales para revisar que todos pasan la revisión de marca.py.
# Uso (en una carpeta vacía): cp ../*.py . && ln -s .. scripts && python3 datos.py >/dev/null && python3 ../pruebas/prueba_formatos.py
# No publica nada. Deja f1.png ... f13.png en la carpeta de trabajo. Los textos son de ejemplo.
import json, os, sys, time
sys.path.insert(0, os.getcwd())   # los scripts están en la carpeta de trabajo
import formatos as F, marca as M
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
