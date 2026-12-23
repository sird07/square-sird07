# Pruebas de los códigos de salida de inicio.py (v7) y datos.py (v2), de la salida recortada de inicio.py y de la comparación del ticker.
# Uso (en una carpeta vacía): cp ../*.py . && python3 ../pruebas/prueba_salidas.py
# No publica nada: solo lee datos públicos. Deja memoria.json, datos.json y velas.json en la carpeta de trabajo.
import datetime as dt, json, os, subprocess, sys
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
