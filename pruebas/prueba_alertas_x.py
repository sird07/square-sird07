# prueba_alertas_x.py - con la tarea de Square corriendo las 24 horas y el sesgo solo en el cierre y en las alertas (27-dic-2026),
# comprueba, sin red, que la tarea de X (x/inicio_x.py y x/control_x.py, que no cambian) sigue leyendo bien a Square:
#   1. Etiquetas: una alerta que sale de una corrida de las horas nuevas (00:45 a 11:45, 16:45 y 17:45) se publica fuera de la
#      ventana de toda franja, así que inicio.py la guarda como 'alerta'.
#   2. x/inicio_x.py, con el mismo parche que le pone la tarea de X, no toma una alerta como el post de una franja: sin post de la
#      franja dice NADA y, si hay los dos, se queda con el de la franja.
#   3. Un post de Square con veredicto (sin "sesgo …") da sesgo None en fuente.json; x/control_x.py pasa la versión corta que no
#      nombra un sesgo y rechaza la que lo inventa.
# Uso (desde cualquier carpeta): python3 pruebas/prueba_alertas_x.py   -> sale con 1 si algo no da lo esperado. No publica nada.
import datetime as dt, json, os, re, subprocess, sys, tempfile
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image
RAIZ = Path(__file__).resolve().parent.parent
B = ZoneInfo('America/Bogota')
R = []


def caso(nombre, ok, detalle=''):
    R.append(bool(ok)); print('OK ' if ok else 'MAL', nombre, ('-> ' + str(detalle)[:200]) if detalle else '')


# ---------- 1. la función franja() de inicio.py, tal como está en el archivo (el script completo necesita red)
src = (RAIZ / 'inicio.py').read_text(encoding='utf-8')
trozos = [re.search(p, src, re.M).group(0) for p in (r'^SR=.*$', r'^G0=.*$', r'^COLA=.*$', r'^def franja\(t,enc\):\n(?:    .*\n)+')]
E = {'dt': dt, 'B': B}; exec('\n'.join(trozos), E); franja = E['franja']
DIA = dt.datetime(2026, 12, 29, tzinfo=B)   # un martes cualquiera
hora = lambda h, m, d=0: DIA + dt.timedelta(days=d, hours=h, minutes=m)
PARRILLA = {12: 'noticia', 14: 'pulso', 18: 'cierre', 20: 'futuros', 22: 'previa'}   # hora de la corrida -> franja que publica
NUEVAS = [h for h in range(24) if h not in PARRILLA and h - 1 not in PARRILLA]         # 00 a 11, 16 y 17
mal = [(h, m) for h in NUEVAS for m in range(46, 46 + 54) if franja(hora(h, m), None) != 'alerta']   # de 1 a 54 minutos después de arrancar
caso(f'una alerta de las corridas nuevas ({NUEVAS[0]:02d}:45 a {NUEVAS[-1]:02d}:45) queda como "alerta" si sale en menos de 55 minutos', not mal, mal[:5])
tras = {h + 1: f for h, f in PARRILLA.items()}   # corridas de recuperación: su alerta cae en la ventana de la franja que ya salió
mal = [(h, m) for h, f in tras.items() for m in range(46, 46 + 54) if franja(hora(h, m), None) != f]
caso('una alerta de la corrida siguiente a una franja queda dentro de esa franja, después de su post', not mal, mal[:5])
caso('límite conocido: una alerta publicada 55 minutos después de arrancar (12:40) ya cae en la franja siguiente',
     franja(hora(11, 99), None) == 'alerta' and franja(hora(11, 100), None) == 'noticia' and franja(hora(17, 100), None) == 'cierre')

# ---------- 2. x/inicio_x.py con el parche de la tarea de X y un inicio.py de mentira que deja la memoria que arma la prueba
IX = (RAIZ / 'x' / 'inicio_x.py').read_text(encoding='utf-8')
LINEA = 'franja = FRANJAS.get(ahora.hour)\n'
assert IX.count('\n' + LINEA) == 1, 'cambió la línea que parcha la tarea de X'
IX = IX.replace('\n' + LINEA, '\nfranja = FRANJAS.get(ahora.hour) or FRANJAS.get((ahora.hour - 1) % 24)\n')
VER = ('$BTC cae 3 % en 4 horas y vuelve a $48.000.\nSi compraste arriba de $49.000, hoy estás abajo.\n\n'
       'Señal: fue un susto, no una ruptura: en 2 velas de 1 hora volvió sobre $48.000.\n\n◆ Umbral: un cierre de 1 hora bajo $47.500 cambia mi lectura.\n\n#Bitcoin #BTC ')
SES = VER.replace('fue un susto, no una ruptura: en 2 velas de 1 hora volvió sobre $48.000.', 'sesgo neutral mientras $48.000 aguante.')


def post(h, m, nombre, texto=VER, d=0):
    t = hora(h, m, d)
    return dict(t=t, franja=franja(t, None), dia=(t - dt.timedelta(minutes=41)).date().isoformat(), hora_col=t.isoformat(timespec='minutes'), tipo='post',
                verificacion=None, enlace=nombre, texto=texto)


def porton(ahora, posts):   # devuelve (código, enlace que eligió o None, fuente.json o {})
    with tempfile.TemporaryDirectory() as w:
        w = Path(w); a = dt.datetime.fromisoformat(ahora).replace(tzinfo=B)
        pubs = [dict({k: v for k, v in p.items() if k != 't'}, minutos_atras=round((a - p['t']).total_seconds() / 60)) for p in posts]
        (w / 'post.json').write_text(json.dumps(dict(publicaciones=pubs)), encoding='utf-8')
        (w / 'inicio.py').write_text("import shutil; shutil.copy('post.json', 'memoria.json')", encoding='utf-8')
        (w / 'inicio_x.py').write_text(IX, encoding='utf-8')
        r = subprocess.run([sys.executable, 'inicio_x.py'], cwd=w, capture_output=True, text=True, env=dict(os.environ, X_AHORA=ahora))
        fu = json.loads((w / 'fuente.json').read_text(encoding='utf-8')) if (w / 'fuente.json').exists() else {}
    return r.returncode, fu.get('enlace'), fu


D = DIA.date().isoformat()
for nombre, ahora, posts, espera in [
    ('13:25, solo una alerta de las 11:55', f'{D}T13:25', [post(11, 55, 'alerta')], (3, None)),
    ('13:25, alerta de las 11:55 y noticia de las 12:56', f'{D}T13:25', [post(11, 55, 'alerta'), post(12, 56, 'noticia')], (0, 'noticia')),
    ('14:12 (X esperando), noticia de las 12:56 y alerta de las 13:57', f'{D}T14:12', [post(12, 56, 'noticia'), post(13, 57, 'alerta')], (0, 'noticia')),
    ('13:25, solo una alerta de la madrugada (03:55)', f'{D}T13:25', [post(3, 55, 'alerta')], (3, None)),
    ('15:25, solo una alerta de las 13:57 (cae en la franja de la noticia)', f'{D}T15:25', [post(13, 57, 'alerta')], (3, None)),
    ('19:25, solo una alerta de las 17:58', f'{D}T19:25', [post(17, 58, 'alerta')], (3, None)),
    ('19:25, alerta de las 17:58 y cierre de las 19:06', f'{D}T19:25', [post(17, 58, 'alerta'), post(19, 6, 'cierre')], (0, 'cierre')),
    ('21:25, solo una alerta de las 19:58', f'{D}T21:25', [post(19, 58, 'alerta')], (3, None)),
    ('23:25, solo una alerta de las 22:05', f'{D}T23:25', [post(22, 5, 'alerta')], (3, None)),
    ('00:10 (X esperando la previa), solo una alerta de las 16:55', f'{(DIA + dt.timedelta(days=1)).date().isoformat()}T00:10', [post(16, 55, 'alerta')], (3, None)),
]:
    rc, enlace, _ = porton(ahora, posts); caso('X ' + nombre, (rc, enlace) == espera, f'código {rc}, eligió {enlace}')
rc, enlace, fu = porton(f'{D}T15:25', [post(14, 56, 'pulso')])
caso('X lee un post con veredicto: ADAPTAR, sesgo None y el umbral', rc == 0 and fu.get('sesgo') is None and (fu.get('umbral') or '').startswith('◆ Umbral: un cierre de 1 hora bajo $47.500'), f"código {rc}, sesgo {fu.get('sesgo')}, umbral {fu.get('umbral')}")
rc, enlace, fu = porton(f'{D}T19:25', [post(19, 6, 'cierre', SES)])
caso('X lee un cierre con sesgo: ADAPTAR y sesgo neutral', rc == 0 and fu.get('sesgo') == 'neutral', f"código {rc}, sesgo {fu.get('sesgo')}")

# ---------- 3. x/control_x.py con un post de Square sin sesgo
DATOS = {"generado": "2026-12-24 17:28 UTC", "precio": {"valor": 49747.31}, "compuerta_1_frescura": {"ok": True}, "compuerta_2_segunda_fuente": {"ok": True}, "segunda_pasada": "ok",
         "variaciones_pct": {"h24": 6.18, "ayer": -2.01}, "hoy_utc": {"maximo": 49964.84}, "ayer_utc": {"cierre": 47067.71}}
CIFRAS = {"2 %": "variaciones_pct.ayer", "$47.068": "ayer_utc.cierre", "$46.133": "square", "3,8 %": "square"}
SQV = """¿El PCE tumbó a $BTC el miércoles? Cayó 2 % y casi tres cuartos fueron antes.
El PCE de noviembre marcó 3,8 % anual, según la BEA. Bitcoin cayó hasta $46.133.
Señal: fue un susto, no una ruptura: cayó 2 % y cerró en $47.068.
◆ Umbral: si $BTC cierra el día bajo $46.133, cambio de lectura."""
BASE = "$BTC cayó 2 % el miércoles y cerró en $47.068.\n\nEl PCE de noviembre marcó 3,8 % anual, según la BEA.\n\n{}◆ Umbral: cierre diario bajo $46.133."


def control(texto):
    with tempfile.TemporaryDirectory() as w:
        w = Path(w); esc = lambda f, s: (w / f).write_text(s, encoding='utf-8')
        esc('post_x.txt', texto); esc('alt_x.txt', 'Línea del precio de Bitcoin con el cierre en $47.068.'); esc('datos.json', json.dumps(DATOS))
        esc('fuente.json', json.dumps(dict(texto=SQV, sesgo=None, umbral=re.findall(r'^◆ Umbral.*$', SQV, re.M)[-1])))
        esc('cifras_x.json', json.dumps([dict(texto=a, ruta=b) for a, b in CIFRAS.items()])); Image.new('RGB', (1600, 900)).save(w / 'grafica.png')
        r = subprocess.run([sys.executable, str(RAIZ / 'x' / 'control_x.py')], cwd=w, capture_output=True, text=True, env=dict(os.environ, X_PRUEBA='1'))
    return r.returncode, r.stdout


for nombre, texto, pasa, trozo in [
    ('versión corta sin sesgo', BASE.format(''), True, 'CONTROL X: PASA'),
    ('versión corta con el veredicto de Square', BASE.format('Fue un susto, no una ruptura.\n\n'), True, 'CONTROL X: PASA'),
    ('versión corta que inventa un sesgo', BASE.format('Señal: sesgo neutral.\n\n'), False, 'el sesgo no es el del post de Square (None)'),
]:
    rc, out = control(texto); caso('control_x, Square sin sesgo: ' + nombre, rc == (0 if pasa else 2) and trozo in out, out.strip().replace('\n', ' | ')[:200])
print(f'RESULTADO: {sum(R)} de {len(R)} como se esperaba'); sys.exit(0 if all(R) else 1)
