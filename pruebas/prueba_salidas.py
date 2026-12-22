# Pruebas de los códigos de salida de inicio.py (v6) y datos.py (v2), y de la comparación del ticker.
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
for h in [None] + [(ahora + dt.timedelta(minutes=m)).strftime('%Y-%m-%dT%H:%M') for m in (5, 30, 60, 120, 180, 300, 600, 900, 1200)]:
    rc, l = corre('inicio.py', **({'SQUARE_AHORA': h} if h else {})); v = l.split('|')[0]
    caso(f'inicio.py {h or "ahora"}', l.startswith('VEREDICTO:') and rc == (3 if 'NO PUBLIQUES' in v else 0), f'código {rc} | {v}')
m = json.load(open('memoria.json', encoding='utf-8')); ap = m.get('aprendizaje', {})
caso('memoria.json: alertas_hoy y referencias de interacción', isinstance(m.get('alertas_hoy'), int) and ap.get('referencia_pct_con_interaccion') == 25 and ap.get('meta_interaccion') == 1.5,
     f"alertas_hoy {m.get('alertas_hoy')} | referencia {ap.get('referencia_pct_con_interaccion')} | meta {ap.get('meta_interaccion')}")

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
