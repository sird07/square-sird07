# Pruebas de los códigos de salida de inicio.py (v8) y datos.py (v2), de la salida recortada de inicio.py y de la comparación del ticker.
# v8 (27-dic-2026): interacción real, publicaciones a mano fuera del aprendizaje, invitación en días alternos y veredicto a las 24 horas.
# Uso (en una carpeta vacía): cp ../*.py . && python3 ../pruebas/prueba_salidas.py
# No publica nada: solo lee datos públicos. Deja memoria.json, datos.json y velas.json en la carpeta de trabajo.
import datetime as dt, json, os, re, subprocess, sys
from zoneinfo import ZoneInfo
R = []


def corre(*a, **env):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True, env={**os.environ, **env})
    return r.returncode, (r.stdout.strip().split('\n') or [''])[0]


def caso(nombre, ok, detalle=''):
    R.append(bool(ok)); print('OK ' if ok else 'MAL', nombre, '->', detalle[:230])


# 1. inicio.py: sale con 3 si y solo si el veredicto es NO PUBLIQUES; con 0 en los demás veredictos
ahora = dt.datetime.now(ZoneInfo('America/Bogota'))
VISTOS = []   # (hora simulada, código, veredicto) de cada corrida completa: sirven de referencia para la salida recortada
for h in [None] + [(ahora + dt.timedelta(minutes=m)).strftime('%Y-%m-%dT%H:%M') for m in (5, 30, 60, 120, 180, 300, 600, 900, 1200)]:
    rc, l = corre('inicio.py', **({'SQUARE_AHORA': h} if h else {})); v = l.split('|')[0]
    if h: VISTOS.append((h, rc, v))
    caso(f'inicio.py {h or "ahora"}', l.startswith('VEREDICTO:') and rc == (3 if 'NO PUBLIQUES' in v else 0), f'código {rc} | {v}')
m = json.load(open('memoria.json', encoding='utf-8')); ap = m.get('aprendizaje', {})
caso('memoria.json: alertas_hoy y referencias de interacción', isinstance(m.get('alertas_hoy'), int) and ap.get('referencia_pct_con_interaccion') == 25 and ap.get('meta_interaccion') == 1.5,
     f"alertas_hoy {m.get('alertas_hoy')} | referencia {ap.get('referencia_pct_con_interaccion')} | meta {ap.get('meta_interaccion')}")

# 1a. inicio.py v8: interacción real, publicaciones a mano fuera del aprendizaje, veredictos recientes e invitación con y sin, por franja
P = m.get('publicaciones', []); o7 = [q for q in P if 1 <= q['dias_atras'] <= 7 and q['vistas'] and q['franja'] != 'encuesta' and not q.get('manual')]
caso('v8: interacción real de cada publicación (sin el primer like)', P and all(q.get('interaccion_real') == q['comentarios'] + q['citas'] + q['compartidos'] + max(q['likes'] - 1, 0) for q in P),
     f"{sum(1 for q in P if q['likes'] == 1)} de {len(P)} con exactamente 1 like")
caso('v8: a mano = sin moneda ($BTC, o $ETH, $SOL, $XRP)', all(q.get('manual') == (not re.search(r'\$(BTC|ETH|SOL|XRP)\b', q['texto'], re.I)) for q in P), f"{sum(1 for q in P if q.get('manual'))} a mano")
caso('v8: el aprendizaje deja fuera las publicaciones a mano', ap.get('con_mas_de_24h') == sum(1 for q in P if 1 <= q['dias_atras'] <= 14 and q['vistas'] is not None and not q.get('manual'))
     and ap.get('sin_moneda_fuera') == sum(1 for q in P if q.get('manual') and 1 <= q['dias_atras'] <= 14), f"con más de 24 h {ap.get('con_mas_de_24h')} | fuera {ap.get('sin_moneda_fuera')}")
pr = round(100 * sum(1 for q in o7 if q['interaccion_real'] > 0) / len(o7), 1) if o7 else None
caso('v8: % de posts con interacción real en 7 días', ap.get('pct_con_interaccion_real_7d') == pr and (pr or 0) <= (ap.get('pct_con_interaccion_7d') or 0),
     f"real {ap.get('pct_con_interaccion_real_7d')} % | con cualquier like {ap.get('pct_con_interaccion_7d')} % | n {len(o7)}")
ipf = ap.get('invitacion_por_franja', {})
caso('v8: mediana de vistas con y sin invitación, por franja', set(ipf) == {'noticia', 'pulso', 'cierre', 'futuros', 'previa'} and all(len(v.get(k, [])) == 2 for v in ipf.values() for k in ('con', 'sin')), json.dumps(ipf)[:200])
caso('v8: top_interaccion usa la interacción real', all('/1000 real' in x for x in ap.get('top_interaccion', [])), ' || '.join(ap.get('top_interaccion', []))[:200])
caso('v8: veredictos_recientes', isinstance(m.get('veredictos_recientes'), list) and len(m['veredictos_recientes']) <= 5, f"{len(m.get('veredictos_recientes') or [])} líneas")

# 1a-bis. invitación en días alternos hasta el 10-ene-2027 (también en el cierre) y, después, la regla anterior (el cierre siempre)
PAR, IMPAR = ['cierre', 'noticia', 'futuros'], ['pulso', 'previa']
for cuando, espera in [('2026-12-28T12:45', PAR), ('2026-12-29T12:45', IMPAR), ('2026-12-29T00:20', PAR), ('2026-12-31T18:45', IMPAR), ('2027-01-01T18:45', IMPAR), ('2027-01-06T20:45', PAR),
                       ('2027-01-10T18:45', PAR), ('2027-01-11T18:45', ['cierre'] + IMPAR), ('2027-01-12T18:45', PAR), ('2027-01-13T20:45', PAR)]:
    rc, l = corre('inicio.py', SQUARE_AHORA=cuando); toca = json.load(open('memoria.json', encoding='utf-8')).get('invitacion_toca')
    caso(f'v8: invitación del {cuando}', toca == espera, f'{toca}')

# 1a-ter. la tarea corre a las :45 de las 24 horas: siempre hay veredicto; fuera de la parrilla y de su recuperación, REVISAR o SILENCIO
SR = {12: 'noticia', 14: 'pulso', 18: 'cierre', 20: 'futuros', 22: 'previa'}; libre = (ahora + dt.timedelta(days=2)).strftime('%Y-%m-%d')   # un día todavía sin publicaciones
for h in range(24):
    rc, l = corre('inicio.py', SQUARE_AHORA=f'{libre}T{h:02d}:45'); v = l.split('|')[0].replace('VEREDICTO:', '').strip()
    espera = 'PARRILLA ' + SR[h] if h in SR else 'RECUPERAR ' + SR[h - 1] if h - 1 in SR else None
    caso(f'v8: veredicto a las {h:02d}:45', l.startswith('VEREDICTO:') and rc == 0 and (v == espera if espera else v in ('REVISAR', 'SILENCIO')), f'código {rc} | {v}')
rc, l = corre('inicio.py')   # deja memoria.json con la hora real para lo que sigue

# 1b. inicio.py con la salida recortada (v7), como en `python3 inicio.py | head -3`: quien lee cierra la tubería antes de tiempo.
#     Si alcanzó a leer la línea del VEREDICTO, el código debe ser el de ese veredicto (0, o 3 con NO PUBLIQUES), sin error de
#     tubería rota. Si no leyó nada, no hay código 0: sale con 1 (con 3 si era NO PUBLIQUES). Se prueba sin búfer (-u, que es
#     como corre la tarea: su entorno trae PYTHONUNBUFFERED=1) y con búfer (-I ignora esa variable).
ult = next((q for q in m.get('publicaciones', []) if q.get('franja') != 'encuesta'), None)
if ult:   # 5 minutos después de la última publicación propia el veredicto es NO PUBLIQUES: así el código 3 siempre entra en la prueba
    hnp = (dt.datetime.fromisoformat(ult['hora_col']) + dt.timedelta(minutes=5)).strftime('%Y-%m-%dT%H:%M')
    rc, l = corre('inicio.py', SQUARE_AHORA=hnp); v = l.split('|')[0]
    caso(f'inicio.py {hnp} (5 min después de la última publicación)', rc == 3 and 'NO PUBLIQUES' in v, f'código {rc} | {v}')
    if rc == 3: VISTOS.append((hnp, rc, v))


def recortada(lineas, opcion, h):   # devuelve el código, stderr, la primera línea leída y el veredicto que esa misma corrida dejó en memoria.json
    p = subprocess.Popen([sys.executable, opcion, 'inicio.py'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**os.environ, 'SQUARE_AHORA': h})
    leidas = [p.stdout.readline() for _ in range(lineas)]; p.stdout.close(); err = p.stderr.read().decode('utf-8', 'replace'); p.stderr.close(); rc = p.wait()
    return rc, err, (leidas[0].decode('utf-8', 'replace').strip() if leidas else ''), str(json.load(open('memoria.json', encoding='utf-8')).get('veredicto'))


varias = lambda v: v.replace('VEREDICTO:', '').strip()[:1] in ('P', 'R')   # PARRILLA, RECUPERAR y REVISAR imprimen el detalle; los demás, una sola línea
largos = [x for x in VISTOS if varias(x[2])][:2]; nopub = [x for x in VISTOS if x[1] == 3][-1:]; resto = [x for x in VISTOS if not varias(x[2]) and x[1] != 3][:1]
caso('hay para recortar un veredicto de varias líneas (PARRILLA, RECUPERAR o REVISAR) y un NO PUBLIQUES', bool(largos) and bool(nopub), ' | '.join(sorted({x[2].strip() for x in VISTOS})))
for h, rc0, v0 in largos + nopub + resto:
    for lineas in (0, 1, 3):
        for opcion, nombre in (('-u', 'sin búfer'), ('-I', 'con búfer')):
            rc, err, l1, ver = recortada(lineas, opcion, h); nopublica = ver.startswith('NO PUBLIQUES')
            espera = 3 if nopublica else (0 if lineas else 1)   # se compara con el veredicto de esta misma corrida: los datos en vivo pueden cambiar entre dos corridas
            caso(f'inicio.py recortado tras {lineas} línea(s), {nombre}, {h}',
                 rc == espera and 'BrokenPipe' not in err and 'Traceback' not in err and (lineas == 0 or l1.split('|')[0].replace('VEREDICTO:', '').strip() == ver.strip()),
                 f'código {rc} (esperado {espera}) | veredicto de la corrida: {ver} | primera línea leída: {l1[:60] or "ninguna"} | stderr: {err.strip()[-90:] or "vacío"}')

# 2. datos.py completo: 0 si se puede seguir; 2 si dice NO PUBLIQUES
r = subprocess.run([sys.executable, 'datos.py'], capture_output=True, text=True)
caso('datos.py completo', r.stdout.startswith('DATOS') and r.returncode == (2 if 'DATOS: NO PUBLIQUES' in r.stdout else 0), f'código {r.returncode} | {r.stdout[:90]}')

# 3. datos.py --ticker: compara con datos.json (o con el precio que se le pase) y con su día UTC
D = json.load(open('datos.json', encoding='utf-8')); p = D['precio']['valor']
for nombre, arg, espera in [('sin argumento (precio de datos.json)', [], 0), ('mismo precio', [str(p)], 0), ('precio con punto de miles', ['$' + f'{p:,.0f}'.replace(',', '.')], 0),
                            ('precio con coma de miles', [f'{p:,.2f}'], 0), ('a +0,3 %', [f'{p / 1.003:.2f}'], 0), ('a +2 %', [f'{p / 1.02:.2f}'], 2), ('a -2 %', [f'{p / 0.98:.2f}'], 2),
                            ('precio ilegible', ['45K'], 2), ('precio cero', ['0'], 2)]:
    rc, l = corre('datos.py', '--ticker', *arg); caso('ticker ' + nombre, rc == espera, f'código {rc} (esperado {espera}) | {l[-150:]}')
otro = json.loads(json.dumps(D)); otro['precio']['hora'] = '2020-01-01 00:00 UTC'; json.dump(otro, open('datos.json', 'w', encoding='utf-8'), ensure_ascii=False)
rc, l = corre('datos.py', '--ticker'); caso('ticker con datos de otro día UTC', rc == 2 and 'DISTINTO' in l, f'código {rc} | {l[-150:]}')
os.rename('datos.json', 'datos.aparte')
rc, l = corre('datos.py', '--ticker'); caso('ticker sin datos.json', rc == 2 and 'no encuentro datos.json' in l, f'código {rc} | {l[-150:]}')
os.remove('datos.aparte'); json.dump(D, open('datos.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(f'RESULTADO: {sum(R)} de {len(R)} como se esperaba'); sys.exit(0 if all(R) else 1)
