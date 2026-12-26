# prueba_x.py - prueba control_x.py con textos buenos y malos, y cómo lee inicio_x.py el umbral, sin red. No publica nada.
# Uso (desde cualquier carpeta): python3 x/prueba_x.py
import json, os, re, subprocess, sys, tempfile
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
# Trozos de posts reales de Square que dieron problemas (22 al 25-dic-2026)
RANGO = """Con bitcoin en $50.000, el precio promedio de los largos es $50.250 y el de los cortos, $49.550.
Lo que veo: sesgo neutral mientras bitcoin siga en el rango del viernes.
▲ Sobre $50.705: ese corto pierde 2,3 % o más.
◆ Entre $49.100 y $50.705: ninguno pierde más que eso.
▼ Bajo $49.100: ese largo pierde 2,3 % o más.
◆ Umbral: un cierre diario de $BTC fuera de ese rango."""
ALCISTA = "$BTC cruzó hoy $50.000 y volvió a caer debajo.\nBalance: sesgo neutral hasta el cierre.\n◆ Umbral para sesgo alcista: un cierre diario de $BTC sobre $50.000."
RALLY = "Señal: sesgo neutral antes del PCE.\n◆ Umbral para hablar de rally: un cierre diario de $BTC sobre $47.478 tras el PCE."
MEDIA = "Señal: sesgo neutral.\n◆ Umbral: cierre diario sobre esa media: $59.006 y bajando."
ORO = """Desde octubre, el oro tokenizado cayó 1 % o más en 18 días y $BTC cayó con él en 16. En 12 subidas del oro así, subió en 6.
Señal: sesgo neutral.
◆ Umbral: dos caídas fuertes seguidas del oro con $BTC en verde cambian mi lectura."""
FECHAS = """Desde agosto de 2017, según mis cuentas, 108 de 112 semanas así terminaron en verde. El jueves 24 de diciembre subía 5 %.
Señal: sesgo neutral. De las 112, 61 cerraron sobre el jueves.
◆ Umbral: un cierre semanal de $BTC bajo $46.443, el domingo 27 a las 23:59 UTC, borra esta lectura."""
X = "$BTC sigue en la misma zona y el volumen baja, según mis cuentas de esta semana.\n\nSesgo neutral.\n\n"
sq = lambda *c: {k: "square" for k in c}   # cifras que salen del post de Square
R = {"square": RANGO, "cifras": sq("$50.705", "$49.100", "$50.250", "$49.550")}
F5 = ("Desde agosto de 2017, 108 de 112 semanas de $BTC como esta terminaron en verde. El jueves 24 de diciembre subía 5 % en 30 días.\n\nSesgo neutral. De las 112, 61 cerraron arriba.\n\n"
      "◆ Umbral: un cierre semanal bajo $46.443 el domingo 27, 23:59 UTC.")
FC = {"square": FECHAS, "cifras": sq("2017", "108", "112", "5 %", "61", "$46.443", "27", "4")}   # el año y el día también dicen de dónde salen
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
    # signo menos
    ("signo menos", OK.replace("cayó 2 %", "va −2,0 %"), True, "", {"cifras": {"−2,0 %": "variaciones_pct.ayer"}}),
    ("signo menos en un dato que sube", OK.replace("cayó 2 %", "va −6,2 %"), False, "signo contrario", {}),
    ("signo más en un dato que baja", OK.replace("cayó 2 %", "va +2 %"), False, "signo contrario", {}),
    ("signo menos escrito con guion corto", OK.replace("cayó 2 %", "va –2,0 %"), True, "", {"cifras": {"–2,0 %": "variaciones_pct.ayer"}}),
    ("guion de un rango, sin signo", OK.replace("cerró en $47.068", "se movió en $47.068-$49.965"), True, "", {}),
    ("flecha", OK.replace("cerró en", "→"), False, "emojis", {}),
    # umbral "fuera de ese rango"
    ("rango con sus dos precios", X + "◆ Umbral: un cierre diario sobre $50.705 o bajo $49.100.", True, "", R),
    ("rango dicho de otra forma", X + "◆ Umbral: un cierre diario por debajo de $49.100 o por encima de $50.705.", True, "", R),
    ("rango con guion", X + "◆ Umbral: un cierre diario fuera de $49.100-$50.705.", True, "", R),
    ("rango dicho antes", X.replace("neutral.", "neutral entre $49.100 y $50.705.") + "◆ Umbral: un cierre diario fuera de ese rango.", True, "", R),
    ("rango que Square no escribe con \"entre\"", X + "◆ Umbral: un cierre diario sobre $50.705 o bajo $49.100.", True, "comprueba que sea", {**R, "square": RANGO.replace("Entre $49.100 y $50.705", "En medio")}),
    ("rango y, después, montos entre dos cifras", X + "◆ Umbral: un cierre diario sobre $50.705 o bajo $49.100.", True, "", {**R, "square": RANGO.replace("▼", "Se liquidaron entre $80 millones y $90 millones.\n▼")}),
    ("rango volteado", X + "◆ Umbral: un cierre diario bajo $50.705 o sobre $49.100.", False, "no es el vigente", R),
    ("rango volteado que Square no escribe con \"entre\"", X + "◆ Umbral: un cierre diario bajo $50.705 o sobre $49.100.", False, "no es el vigente", {**R, "square": RANGO.replace("Entre $49.100 y $50.705", "En medio")}),
    ("rango con otros precios del post", X + "◆ Umbral: un cierre diario sobre $50.250 o bajo $49.550.", False, "no es el vigente", R),
    ("rango a medias", X + "◆ Umbral: un cierre diario sobre $50.705.", False, "no es el vigente", R),
    ("rango con guion y otro precio", X + "◆ Umbral: un cierre diario fuera de $49.550-$50.705.", False, "no es el vigente", R),
    ("otro precio, con \"por debajo de\"", OK.replace("bajo $46.133", "por debajo de $47.068"), False, "no es el vigente", {}),
    # umbral con etiqueta, y el sesgo al que llevaría
    ("umbral con etiqueta, copiada", X + "◆ Umbral para sesgo alcista: un cierre diario sobre $50.000.", True, "", {"square": ALCISTA}),
    ("umbral con etiqueta, sin ella", X + "◆ Umbral: un cierre diario sobre $50.000.", True, "", {"square": ALCISTA}),
    ("umbral que lleva a otro sesgo", OK.replace("bajo $46.133.", "bajo $46.133 me haría pasar a sesgo alcista."), False, "no nombra", {}),
    ("otro sesgo y umbral con etiqueta", X.replace("neutral", "alcista") + "◆ Umbral para sesgo alcista: un cierre diario sobre $50.000.", False, "sesgo no es", {"square": ALCISTA}),
    ("umbral superado no cambia el sesgo", X + "Umbral superado: sesgo alcista.", False, "sesgo no es", {"square": ALCISTA}),
    ("umbrales, en plural", OK.replace("Umbral: cierre diario bajo", "Umbrales: cierre diario sobre"), False, "no es el vigente", {}),
    ("el umbral de ayer, dicho como el de hoy", OK.replace("Umbral: cierre diario bajo $46.133", "Umbral: cierre diario sobre $50.000"), False, "no es el vigente", {}),
    ("Square da el precio aparte", X + "◆ Umbral: un cierre diario sobre $59.006.", True, "", {"square": MEDIA, "cifras": sq("$59.006")}),
    ("Square da el precio aparte, volteado", X + "◆ Umbral: un cierre diario bajo $59.006.", False, "no es el vigente", {"square": MEDIA, "cifras": sq("$59.006")}),
    ("marcador de ayer", OK.replace("Señal", "El umbral del miércoles aguantó: pedía no cerrar sobre $50.000.\n\nSeñal"), True, "", {}),
    ("marcador de ayer volteado", OK.replace("Señal", "El umbral del miércoles aguantó: pedía no cerrar bajo $50.000.\n\nSeñal"), False, "no está en el post", {}),
    # umbral sin precio: qué pasa si se cumple
    ("sin precio, dice qué pasa", X + "◆ Umbral: dos caídas fuertes seguidas del oro con Bitcoin en verde cambian mi lectura.", True, "", {"square": ORO}),
    ("sin precio, no dice qué pasa", X + "◆ Umbral: dos caídas fuertes seguidas del oro con Bitcoin en verde.", False, "qué pasa si se cumple", {"square": ORO}),
    ("sin precio, el de la semana con ether", X + "◆ Umbral: que le gane la semana que cierra el domingo.", False, "qué pasa si se cumple", {"square": ORO}),
    ("sin precio, si pasa esto, aquello", X + "◆ Umbral: si el oro cae dos veces y Bitcoin sube, este historial ya no aplica.", True, "", {"square": ORO}),
    ("sin precio, la etiqueta dice para qué", X + "◆ Umbral para hablar de rally: que le gane a ether esta semana.", True, "", {"square": RALLY}),
    ("sin precio, la etiqueta solo da el plazo", X + "◆ Umbral para el domingo: que le gane a ether.", False, "qué pasa si se cumple", {"square": ORO}),
    ("un monto no es un precio", X + "◆ Umbral: más de $80 millones liquidados en un día.", False, "qué pasa si se cumple", {}),
    ("fuera de un rango que no se dice", X + "◆ Umbral: un cierre diario fuera de ese rango.", False, "qué pasa si se cumple", R),
    # máximo de cifras
    ("5 cifras, con fechas, año, hora y plazo", F5, True, "5 de 5 cifras", FC),
    ("5 cifras, una repetida", F5.replace("Sesgo", "Solo pasó en 112. Sesgo"), True, "5 de 5 cifras", FC),
    ("6 cifras", F5.replace("Sesgo", "Van 4. Sesgo"), False, "6 cifras distintas", {**FC, "square": FECHAS + "\nVan 4."}),
]
# (nombre, texto de Square, umbral que debe leer inicio_x.py)
umbrales = [
    ("umbral de siempre, con el marcador de ayer", SQ, "◆ Umbral: si $BTC cierra el día bajo $46.133, cambio de lectura."),
    ("umbral para sesgo alcista", ALCISTA, "◆ Umbral para sesgo alcista: un cierre diario de $BTC sobre $50.000."),
    ("umbral para hablar de rally", RALLY, "◆ Umbral para hablar de rally: un cierre diario de $BTC sobre $47.478 tras el PCE."),
    ("umbral de un rango", RANGO, "◆ Umbral: un cierre diario de $BTC fuera de ese rango."),
    ("post sin umbral", "Feliz Navidad. Hoy $BTC descansa.", None),
]


def corre(caso):
    n, txt, pasa, trozo, k = caso
    with tempfile.TemporaryDirectory() as w:
        w = Path(w); esc = lambda f, s: (w / f).write_text(s, encoding='utf-8')
        esc('post_x.txt', txt); esc('alt_x.txt', k.get('alt', ALT)); esc('datos.json', json.dumps({**D, **k.get('datos', {})}))
        txt_sq = k.get('square', SQ); esc('fuente.json', json.dumps(dict(texto=txt_sq, sesgo='neutral', umbral=re.findall(r'^◆ Umbral.*$', txt_sq, re.M)[-1])))
        esc('cifras_x.json', json.dumps([dict(texto=a, ruta=b) for a, b in {**C, **k.get('cifras', {})}.items()]))
        if k.get('tam', 1): Image.new('RGB', k.get('tam', (1600, 900))).save(w / 'grafica.png')
        r = subprocess.run([sys.executable, str(AQUI / 'control_x.py')], cwd=w, capture_output=True, text=True, env=dict(os.environ, X_PRUEBA='1'))
    bien = r.returncode == (0 if pasa else 2) and trozo in r.stdout
    return bien, ('ok ' if bien else 'MAL ') + n + ('' if bien else '\n' + r.stdout + r.stderr[-400:])


def lee_umbral(caso):   # inicio_x.py con un inicio.py de mentira, que deja en memoria.json un solo post
    n, txt, espera = caso
    q = dict(franja='cierre', dia='2026-12-23', hora_col='2026-12-23T19:04-05:00', minutos_atras=21, tipo='post', verificacion=None, enlace='', texto=txt)
    with tempfile.TemporaryDirectory() as w:
        w = Path(w); (w / 'post.json').write_text(json.dumps(dict(publicaciones=[q])), encoding='utf-8')
        (w / 'inicio.py').write_text("import shutil; shutil.copy('post.json', 'memoria.json')", encoding='utf-8')
        r = subprocess.run([sys.executable, str(AQUI / 'inicio_x.py')], cwd=w, capture_output=True, text=True, env=dict(os.environ, X_AHORA='2026-12-23T19:25'))
        lee = json.loads((w / 'fuente.json').read_text(encoding='utf-8'))['umbral'] if r.returncode == 0 else r.stderr[-400:]
    bien = r.returncode == 0 and lee == espera and f'UMBRAL: {espera or "ese post no trae umbral"}\n' in r.stdout
    return bien, ('ok ' if bien else 'MAL ') + n + ('' if bien else f'\n{lee}\n{r.stdout}')


mal = 0
for nombre, prueba, lista in (('CONTROL X', corre, casos), ('UMBRAL EN INICIO X', lee_umbral, umbrales)):
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(prueba, lista))
    print('\n'.join(m for _, m in res))
    k = sum(not b for b, _ in res); mal += k
    print(f'{nombre}: {len(lista) - k} de {len(lista)} casos')
sys.exit(1 if mal else 0)
