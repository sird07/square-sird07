# vigia.py - avisa si una franja de la parrilla de Sird07 no salio (v1, 20-dic-2026).
# Corre fuera de Claude, en GitHub Actions (.github/workflows/vigia.yml). Solo lee el perfil publico de
# Binance Square; no publica nada y no usa claves. Si una franja lleva 80 minutos sin publicacion, abre el
# issue "Franja perdida: <franja> <fecha>" (uno por franja) y menciona al dueno del repositorio; si la franja
# aparece despues, lo cierra.
# Uso local: python3 vigia/vigia.py --seco   (no toca issues; VIGIA_AHORA=2026-12-21T21:30 simula la hora de Colombia)
import datetime as dt, json, os, subprocess, sys, urllib.request
from zoneinfo import ZoneInfo

B = ZoneInfo('America/Bogota')
U = 'https://www.binance.com/bapi/composite/'
PARRILLA = {13: 'noticia', 15: 'pulso', 19: 'cierre', 21: 'futuros', 23: 'previa'}  # hora Colombia, igual que inicio.py
DESDE = dt.datetime(2026, 12, 20, 12, 0, tzinfo=B)  # la parrilla nueva rige desde aqui
ESPERA = dt.timedelta(minutes=80)   # margen antes de avisar (la corrida de recuperacion sale una hora despues)
ANTES, DESPUES = dt.timedelta(minutes=-20), dt.timedelta(minutes=100)  # ventana de cada franja, igual que inicio.py
SECO = '--seco' in sys.argv
REPO = os.environ.get('GITHUB_REPOSITORY', 'sird07/square-sird07')
DUENO = REPO.split('/')[0]


def get(url, cuerpo=None):
    h = {'clienttype': 'web', 'lang': 'en', 'content-type': 'application/json', 'user-agent': 'Mozilla/5.0 (vigia square-sird07)'}
    req = urllib.request.Request(url, data=cuerpo.encode() if cuerpo else None, headers=h, method='POST' if cuerpo else 'GET')
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def publicaciones():
    u = get(U + 'v3/friendly/pgc/user/client', '{"username":"sird07","getFollowCount":true}')['data']
    d = get(U + 'v2/friendly/pgc/content/queryUserProfilePageContentsWithFilter?targetSquareUid=' + u['squareUid'] + '&filterType=ALL&timeOffset=-1')['data']
    out = []
    for x in d.get('contents') or []:
        if x.get('poll'):
            continue  # las encuestas las publica Samir a mano y no cuentan como franja
        out.append(dt.datetime.fromtimestamp(int(x.get('firstReleaseTime') or x['createTime']) / 1000, B))
    return out


def gh(*args):
    r = subprocess.run(['gh', *args], capture_output=True, text=True)
    if r.returncode:
        print('gh', ' '.join(args[:3]), '->', r.stderr.strip()[:300])
    return r.stdout


def main():
    ahora = dt.datetime.fromisoformat(os.environ['VIGIA_AHORA']).replace(tzinfo=B) if os.environ.get('VIGIA_AHORA') else dt.datetime.now(B)
    try:
        pubs = publicaciones()
    except Exception as e:  # sin perfil no se puede afirmar nada: el workflow queda en rojo y no se abre ningun issue
        print('No pude leer el perfil de Binance Square desde aqui:', repr(e))
        sys.exit(2)
    print('ahora', ahora.strftime('%Y-%m-%d %H:%M'), 'COL | publicaciones leidas', len(pubs), '| ultima', max(pubs).strftime('%Y-%m-%d %H:%M') if pubs else '-')
    if os.environ.get('VIGIA_PRUEBA') == 'true' and not SECO:  # ejecucion manual con "prueba": comprueba que el aviso llega
        titulo = f'Prueba del vigía {ahora.strftime("%Y-%m-%d %H:%M")}'
        url = gh('issue', 'create', '--repo', REPO, '--title', titulo, '--body',
                 f'@{DUENO} esto es una prueba del aviso. Si te llegó este correo de GitHub, el vigía puede avisarte cuando falte una franja. Se cierra sola.').strip()
        print('issue de prueba:', url or 'NO SE PUDO CREAR')
        if url:
            gh('issue', 'close', url.rstrip('/').split('/')[-1], '--repo', REPO)
        sys.exit(0 if url else 3)
    estado = {}
    for dias in (1, 0):  # ayer y hoy
        dia = (ahora - dt.timedelta(days=dias)).date()
        for hora, nombre in PARRILLA.items():
            cita = dt.datetime(dia.year, dia.month, dia.day, hora, 0, tzinfo=B)
            if cita < DESDE or ahora < cita + ESPERA or ahora - cita > dt.timedelta(hours=20):
                continue
            salio = any(ANTES <= t - cita < DESPUES for t in pubs)
            estado[f'Franja perdida: {nombre} {dia.isoformat()}'] = (salio, cita)
            print(('OK   ' if salio else 'FALTA'), nombre, dia.isoformat(), f'({hora}:00 COL)')
    faltan = [k for k, (s, _) in estado.items() if not s]
    if SECO:
        print('modo seco: no toco issues. Faltan:', faltan or 'ninguna')
        return
    abiertos = {i['title']: i['number'] for i in json.loads(gh('issue', 'list', '--repo', REPO, '--state', 'open', '--search', 'Franja perdida in:title', '--json', 'number,title', '--limit', '50') or '[]')}
    cerrados = {i['title'] for i in json.loads(gh('issue', 'list', '--repo', REPO, '--state', 'closed', '--search', 'Franja perdida in:title', '--json', 'number,title', '--limit', '100') or '[]')}
    for titulo, (salio, cita) in estado.items():
        if not salio and titulo not in abiertos and titulo not in cerrados:
            cuerpo = (f'@{DUENO} la franja de las {cita.strftime("%H:%M")} (hora Colombia) del {cita.date().isoformat()} no tiene publicacion en el perfil de Sird07 '
                      f'80 minutos despues de su hora.\n\nQue revisar: (1) el aviso de la tarea "Square Sird07 · radar y posts ES/EN": si pide "Responde publica", '
                      'fallo una compuerta y dice cual; (2) Ajustes > Uso en claude.ai, por si se agoto un limite; (3) la ultima linea de esa corrida en claude.ai/code.\n\n'
                      'Este aviso lo abre el vigia (vigia/vigia.py); se cierra solo si la franja aparece despues.')
            gh('issue', 'create', '--repo', REPO, '--title', titulo, '--body', cuerpo)
            print('issue abierto:', titulo)
        elif salio and titulo in abiertos:
            gh('issue', 'close', str(abiertos[titulo]), '--repo', REPO, '--comment', 'La franja ya tiene publicacion en el perfil. Cierro el aviso.')
            print('issue cerrado:', titulo)


if __name__ == '__main__':
    main()
