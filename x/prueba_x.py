# prueba_x.py - prueba control_x.py con textos buenos y malos, sin red. No publica nada.
# Uso (desde cualquier carpeta): python3 x/prueba_x.py
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
AQUI = Path(__file__).resolve().parent
SQ = """¿El PCE tumbó a $BTC el miércoles? Cayó 2 % y casi tres cuartos fueron antes.
El umbral del miércoles aguantó: pedía no cerrar sobre $50.000 y cerró en $47.068.
El PCE de noviembre marcó 3,8 % anual, según la BEA. Bitcoin cayó hasta $46.133.
Se liquidaron unos $80 millones en apuestas al alza, según CoinGlass.
Señal: sesgo neutral. Bitcoin recibió el golpe.
◆ Jueves, 14:30 UTC: abre Wall Street.
◆ Umbral: si $BTC cierra el día bajo $46.133, cambio de lectura."""
D = {"generado": "2026-12-24 17:28 UTC", "precio": {"valor": 49747.31}, "compuerta_1_frescura": {"ok": True}, "compuerta_2_segunda_fuente": {"ok": True}, "segunda_pasada": "ok",
     "variaciones_pct": {"h24": 6.18, "ayer": -2.01}, "hoy_utc": {"maximo": 49964.84}, "ayer_utc": {"cierre": 47067.71}, "miedo_y_codicia": {"valor": 13, "racha_dias": 42}}
C = {"6,2 %": "variaciones_pct.h24", "2 %": "variaciones_pct.ayer", "$49.965": "hoy_utc.maximo", "$47.068": "ayer_utc.cierre", "$49.700": "precio.valor", "13": "miedo_y_codicia.valor",
     "42": "miedo_y_codicia.racha_dias", "$46.133": "square", "$80 millones": "square", "3,8 %": "square", "$50.000": "square"}
OK = "$BTC cayó 2 % el miércoles y cerró en $47.068.\n\nEl PCE de noviembre marcó 3,8 % anual, según la BEA.\n\nSeñal: sesgo neutral.\n\n◆ Umbral: cierre diario bajo $46.133."
ALT = "Línea del precio de Bitcoin con el cierre en $47.068."
casos = [   # (nombre, texto, debe pasar, trozo del mensaje esperado, cambios)
    ("texto bueno", OK, True, "", {}),
    ("precio actual desde datos.json", "$BTC cotiza cerca de $49.700 y sube 6,2 % en 24 horas.\n\nEl miedo sigue: el índice marca 13, día 42.", True, "", {}),
    ("liquidaciones con su fuente", "Se liquidaron unos $80 millones en apuestas al alza de $BTC, según CoinGlass.\n\nSeñal: sesgo neutral.", True, "", {}),
    ("hora de la agenda", OK + "\n14:30 UTC: abre Wall Street.", True, "", {}),
    ("dos $BTC", OK + " $BTC", False, "un solo $BTC", {}),
    ("otra moneda", OK.replace("Señal", "$ETH. Señal"), False, "un solo $BTC", {}),
    ("sin $BTC", OK.replace("$BTC", "Bitcoin"), False, "un solo $BTC", {}),
    ("enlace", OK + "\nhttps://ejemplo.com", False, "enlace", {}),
    ("dominio", OK + "\nejemplo.com", False, "enlace", {}),
    ("hashtag", OK + "\n#Bitcoin", False, "hashtags", {}),
    ("cuenta", OK + "\n@alguien", False, "cuenta", {}),
    ("menciona Square", OK + "\nMás en Binance Square.", False, "Binance Square", {}),
    ("alt menciona Square", OK, False, "Binance Square", {"alt": "Gráfica de mi Square."}),
    ("emoji", OK + " 📈", False, "emojis", {}),
    ("muy largo", OK + "\n" + "Bitcoin sigue igual. " * 8, False, "largo", {}),
    ("consejo", OK + "\nConviene esperar.", False, "consejo", {}),
    ("invitación", OK + "\nSígueme.", False, "prohibidas", {}),
    ("cifra sin origen", OK.replace("$47.068", "$47.100"), False, "no tiene origen", {}),
    ("cifra inventada como de Square", OK.replace("3,8 %", "3,9 %"), False, "no está en el post", {"cifras": {"3,9 %": "square"}}),
    ("cifra que no coincide", OK.replace("$47.068", "$47.168"), False, "no coincide", {"cifras": {"$47.168": "ayer_utc.cierre"}}),
    ("ruta que no existe", OK, False, "no sirve", {"cifras": {"$47.068": "ayer_utc.nada"}}),
    ("dirección al revés", OK.replace("cayó 2 %", "subió 2 %"), False, "dirección contraria", {}),
    ("precio actual tomado de Square", "$BTC cotiza en $46.133 tras el dato de inflación.\n\nSeñal: sesgo neutral por ahora.", False, "precio de ahora", {}),
    ("otro sesgo", OK.replace("neutral", "alcista"), False, "sesgo no es", {}),
    ("otro umbral", OK.replace("bajo $46.133", "sobre $50.000"), False, "umbral", {}),
    ("umbral volteado", OK.replace("bajo $46.133", "sobre $46.133"), False, "umbral", {}),
    ("hora inventada", OK + "\n15:00 UTC: abre Wall Street.", False, "la hora 15:00", {}),
    ("hora sin UTC", OK + "\n14:30: abre Wall Street.", False, "UTC", {}),
    ("número a la inglesa", OK.replace("$47.068", "$47,068.5"), False, "", {}),
    ("termina en pregunta", OK + "\n¿Aguanta?", False, "pregunta", {}),
    ("datos sin compuerta", OK, False, "compuertas", {"datos": {"compuerta_2_segunda_fuente": {"ok": False}}}),
    ("imagen de otro tamaño", OK, False, "1600x900", {"tam": (1200, 675)}),
    ("sin imagen", OK, False, "no se puede leer", {"tam": None}),
]


def corre(caso):
    n, txt, pasa, trozo, k = caso
    with tempfile.TemporaryDirectory() as w:
        w = Path(w); esc = lambda f, s: (w / f).write_text(s, encoding='utf-8')
        esc('post_x.txt', txt); esc('alt_x.txt', k.get('alt', ALT)); esc('datos.json', json.dumps({**D, **k.get('datos', {})}))
        esc('fuente.json', json.dumps(dict(texto=SQ, sesgo='neutral', umbral=SQ.split('\n')[-1])))
        esc('cifras_x.json', json.dumps([dict(texto=a, ruta=b) for a, b in {**C, **k.get('cifras', {})}.items()]))
        if k.get('tam', 1): Image.new('RGB', k.get('tam', (1600, 900))).save(w / 'grafica.png')
        r = subprocess.run([sys.executable, str(AQUI / 'control_x.py')], cwd=w, capture_output=True, text=True, env=dict(os.environ, X_PRUEBA='1'))
    bien = r.returncode == (0 if pasa else 2) and trozo in r.stdout
    return bien, ('ok ' if bien else 'MAL ') + n + ('' if bien else '\n' + r.stdout + r.stderr[-400:])


with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(corre, casos))
print('\n'.join(m for _, m in res))
mal = sum(not b for b, _ in res)
print(f'CONTROL X: {len(casos) - mal} de {len(casos)} casos')
sys.exit(1 if mal else 0)
