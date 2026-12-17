# marcador.py - lineas del MARCADOR para el cierre de las 19 h (v2, 17-dic-2026)
# Uso: python3 marcador.py   (despues de inicio.py, en el cierre, desde las 19:00:30 COL)
# Lee en memoria.json el umbral del cierre anterior ("◆ Umbral: si $BTC cierra el dia bajo/sobre
# $X, cambio de lectura."; tambien el formato viejo "Cambio de lectura si $BTC cierra el dia
# bajo/sobre $X.") y lo compara con la vela diaria de Binance que ya cerro (00:00 UTC).
# v2: frases de la voz Sird07 ("El umbral del <dia> aguanto / se rompio").
# Escribe marcador.json: linea (cierre anterior), semana (domingo), encuesta (votos >= 10).
import json, re, os, subprocess, datetime as dt
UTC=dt.timezone.utc
now=dt.datetime.fromisoformat(os.environ['MARCADOR_AHORA']) if os.environ.get('MARCADOR_AHORA') else dt.datetime.now(UTC)
DIAS=['lunes','martes','miércoles','jueves','viernes','sábado','domingo']
R=re.compile(r'(?:Cambio de lectura si|Umbral: si) \$BTC cierra el día (bajo|sobre) \$(\d{1,3}(?:\.\d{3})*)\b')
m=json.load(open('memoria.json',encoding='utf-8'))
fmt=lambda v:'$'+f'{v:,.0f}'.replace(',','.')
k=[]
for _ in range(3):
    try:
        k=json.loads(subprocess.run(['curl','-s','-m','25','https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=15'],capture_output=True,text=True).stdout); break
    except Exception: pass
assert k, 'sin velas diarias de Binance'
cierres={dt.datetime.fromtimestamp(x[0]/1000,UTC).date():float(x[4]) for x in k if x[6]/1000<now.timestamp()}
evals=[]
for q in m['publicaciones']:
    if q.get('franja')!='cierre': continue
    s=R.search(q.get('texto') or '')
    if not s: continue
    D=dt.datetime.fromisoformat(q['hora_col']).astimezone(UTC).date()
    if D not in cierres: continue
    lado=s.group(1); X=float(s.group(2).replace('.','')); c=cierres[D]; dia=DIAS[D.weekday()]
    fallo=(c<X) if lado=='bajo' else (c>X)
    linea=f'El umbral del {dia} se rompió: cerró en {fmt(c)}, {lado} {fmt(X)}.' if fallo else f'El umbral del {dia} aguantó: pedía no cerrar {lado} {fmt(X)} y cerró en {fmt(c)}.'
    if all(e['fecha']!=str(D) for e in evals): evals.append(dict(fecha=str(D),dia=dia,lado=lado,nivel=X,cierre=c,resultado='se rompió' if fallo else 'aguantó',linea=linea,enlace=q.get('enlace')))
en_hora=0<=now.hour<4
ayer=str((now-dt.timedelta(days=1)).date())
linea=next((e['linea'] for e in evals if e['fecha']==ayer),None) if en_hora else None
sem=[e for e in evals if 1<=(now.date()-dt.date.fromisoformat(e['fecha'])).days<=7]
semana=None
if sem and en_hora:
    ok=sum(e['resultado']=='aguantó' for e in sem)
    n=len(sem); f_=n-ok
    semana=f"Esta semana, de {n} umbral{'es' if n!=1 else ''}, {ok} {'aguantó' if ok==1 else 'aguantaron'} y {f_} {'se rompió' if f_==1 else 'se rompieron'}."
enc=None
pol=[q for q in m['publicaciones'] if q.get('encuesta') and q['minutos_atras']<=30*60 and (q['encuesta'].get('votos') or 0)>=10]
if pol and en_hora and cierres:
    p=max(pol,key=lambda q:q['encuesta']['votos']); o=max(p['encuesta']['opciones'],key=lambda o:o['votos'])
    enc=f"En la encuesta, el {round(100*o['votos']/p['encuesta']['votos'])} % eligió «{o['texto']}»; el cierre fue {fmt(cierres[max(cierres)])}."
json.dump(dict(linea=linea,semana=semana,encuesta=enc,en_hora=en_hora,evaluadas=evals),open('marcador.json','w'),ensure_ascii=False,indent=1)
if not en_hora: print('FUERA DE HORA: el marcador solo se calcula entre las 00:00 y las 04:00 UTC (19:00-23:00 COL); no va linea.')
print('MARCADOR:',linea or 'no va (el cierre anterior no tiene el umbral en formato fijo o su vela no ha cerrado)')
print('SEMANA:',semana or '-')
print('ENCUESTA:',enc or 'no va (sin encuesta de las últimas 30 horas con 10 votos o más)')
