"""marca.py: identidad visual de Sird07 para las gráficas de Binance Square (v1, 17-dic-2026).

Siempre igual: el papel, el sello Sird07, la serie, la fecha, el título, el pie de fuentes,
los marcadores de dirección y la revisión final. Cambia lo de adentro (formatos F1 a F13).

Uso (lienzo de 1600x900; x, y en píxeles desde la esquina superior izquierda; y = línea base):
    import marca as M
    fig = M.lienzo(serie="DRIVERS", fecha="DEC 17, 2026 · 17:55 UTC",
                   titulo="Price up, bets down, volume low",
                   fuentes="Sources: CoinGlass (liquidations); Binance BTCUSDT.")
    M.texto(fig, 58, 410, "57.5%", "cifra")                      # cifra protagonista
    M.marcado(fig, 64, 588, "Highest since Oct 31", "texto_b", "sube")
    ax = M.zona(fig, 830, 300, 1500, 740); M.estilo_eje(ax)       # zona de la gráfica
    ax.plot(x, y, **M.LINEA); M.punto(ax, x[-1], y[-1]); M.fuentes_eje(ax)
    M.guardar(fig, "grafica.png")   # no guarda si algo se encima, se corta o cae en la esquina de Square

Piezas:
- lienzo(serie, fecha, titulo, fuentes): cabecera (sello Sird07, serie, fecha UTC), título
  (frase normal, no mayúsculas) y pie de fuentes (se parte solo en dos líneas si hace falta).
- texto(fig, x, y, s, rol): roles cifra 170 pt, valor 112, valor_m 78, titulo 58, texto 34,
  texto_b 34, dato 38 (mono), etiqueta 26 (mono, MAYÚSCULAS), eje 26 (mono), pie 18 (mono).
- marcado(fig, x, y, s, rol, tipo) y marcador(fig, x, y, tipo): ▲ "sube", ◆ "rango", ▼ "baja".
  Son figuras: ▲ ◆ ▼ no existen en las fuentes y escribirlos como texto hace fallar guardar().
- zona(), estilo_eje(), fuentes_eje(), punto(), velas(), regla(), regla_v(), caja(),
  barra_segmentada(), leyenda_linea(), color_divergente(), usd(), pct().
Reglas:
- Colores con trabajo fijo: SUBE (verde) y BAJA (bermellón) para la dirección, AZUL para el
  rango, el precio actual (NOW) y la marca. Los textos van en TINTA o TINTA2 (o PAPEL sobre una
  caja de color): el color de dirección va en el marcador, nunca en las letras.
- Línea de datos: AZUL (M.LINEA). Referencias: punteadas (M.REFERENCIA o con SUBE/BAJA).
- Números en inglés: usd(46409) -> "$46,409"; pct(-1.7) -> "−1.7%". Horas en UTC.
- Deja libre la esquina inferior derecha (ZONA_SQUARE): ahí Square pone su marca de agua.
"""
from pathlib import Path
import re
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
from matplotlib.collections import LineCollection, PathCollection, PolyCollection  # noqa: E402
from matplotlib.patches import Patch, Polygon, Rectangle  # noqa: E402
from matplotlib.text import Text  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.backends.backend_agg import RendererAgg  # noqa: E402
from matplotlib.colors import to_hex, to_rgb  # noqa: E402
import numpy as np  # noqa: E402

VERSION = "marca v1"
W, H, DPI = 1600, 900, 100
MARGEN = 64
DERECHA = W - MARGEN

PAPEL = "#F2EDE3"
TINTA = "#161A22"
TINTA2 = "#5A6070"
REGLA = "#D8CFBD"
TARJETA = "#EAE3D5"
NEUTRO = "#E2DACB"
AZUL = "#3043B6"
SUBE = "#0C8A60"
BAJA = "#D9472F"
TONO = {"sube": SUBE, "rango": AZUL, "baja": BAJA, "neutro": TINTA2}

# Esquina inferior derecha que Square usa para su marca de agua (x0, y0, x1, y1).
ZONA_SQUARE = (1270, 808, W, H)

LINEA = dict(color=AZUL, lw=3.6, solid_capstyle="round", solid_joinstyle="round", zorder=3)
REFERENCIA = dict(color=TINTA2, lw=2.2, ls=(0, (5, 4)), zorder=2)

_ARCHIVOS = {
    "display": "BricolageSird07-Display-Bold.ttf",
    "display_c": "BricolageSird07-Display-Condensed.ttf",
    "texto": "BricolageSird07-Text-Regular.ttf",
    "texto_b": "BricolageSird07-Text-SemiBold.ttf",
    "mono": "IBMPlexMono-Medium.ttf",
    "mono_b": "IBMPlexMono-SemiBold.ttf",
}

# rol: (fuente, tamaño en pt)
ROLES = {
    "sello": ("display", 34),
    "serie": ("mono_b", 25),
    "fecha": ("mono", 25),
    "titulo": ("display", 58),
    "cifra": ("display", 170),
    "valor": ("display", 112),
    "valor_m": ("display", 78),
    "texto": ("texto", 34),
    "texto_b": ("texto_b", 34),
    "etiqueta": ("mono_b", 26),
    "eje": ("mono", 26),
    "dato": ("mono_b", 38),
    "pie": ("mono", 18),
}


def _carpetas():
    aqui = Path(__file__).resolve().parent
    return [aqui / "fuentes", aqui / "scripts" / "fuentes", Path.cwd() / "fuentes",
            Path.cwd() / "scripts" / "fuentes"]


def _cargar_fuentes():
    rutas = {}
    for clave, archivo in _ARCHIVOS.items():
        for carpeta in _carpetas():
            p = carpeta / archivo
            if p.exists():
                rutas[clave] = str(p)
                break
        else:
            raise SystemExit(f"marca.py: falta la fuente {archivo}. Clona el repositorio completo "
                             "(carpeta fuentes/) y deja marca.py junto a ella o junto a scripts/.")
    for p in rutas.values():
        fm.fontManager.addfont(p)
    return rutas


_FUENTES = _cargar_fuentes()
plt.rcParams["text.parse_math"] = False


def fuente(rol, tam=None):
    """FontProperties del rol (o de la fuente, si rol es una clave de _ARCHIVOS)."""
    clave, base = ROLES.get(rol, (rol, 26))
    return fm.FontProperties(fname=_FUENTES[clave], size=tam or base)


def _fx(x):
    return x / W


def _fy(y):
    return 1 - y / H


def usd(v, dec=0):
    s = f"{abs(v):,.{dec}f}"
    return ("\u2212$" if v < 0 else "$") + s


def pct(v, dec=1, signo=True):
    s = f"{abs(v):.{dec}f}%"
    if v < 0:
        return "\u2212" + s
    return ("+" if signo and v > 0 else "") + s


def texto(fig, x, y, s, rol="texto", color=TINTA, ha="left", va="baseline", tam=None, **kw):
    if ROLES.get(rol, ("",))[0].startswith("display") and s[:1] == "\u2212" and s[1:2] != "\u200a":
        s = "\u2212\u200a" + s[1:]  # el menos de Bricolage queda pegado a la cifra
    return fig.text(_fx(x), _fy(y), s, fontproperties=fuente(rol, tam), color=color,
                    ha=ha, va=va, **kw)


def _alto_mayus(rol, tam=None):
    pt = tam or ROLES.get(rol, (None, 26))[1]
    return 0.70 * pt * DPI / 72


def marcador(fig, x, y, tipo, tam=24, color=None):
    """Dibuja ▲ (sube), ◆ (rango) o ▼ (baja) centrado en (x, y), en píxeles."""
    w, h = tam, tam * 0.88
    if tipo == "sube":
        pts = [(x, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
    elif tipo == "baja":
        pts = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x, y + h / 2)]
    elif tipo == "rango":
        d = tam * 0.62
        pts = [(x, y - d), (x + d * 0.82, y), (x, y + d), (x - d * 0.82, y)]
    else:
        raise ValueError("tipo: sube, rango o baja")
    poly = Polygon([(_fx(a), _fy(b)) for a, b in pts], closed=True, transform=fig.transFigure,
                   facecolor=color or TONO[tipo], edgecolor="none", zorder=5)
    fig.add_artist(poly)
    return poly


def marcado(fig, x, y, s, rol, tipo, color=TINTA, tam=None, **kw):
    """Marcador de dirección + texto en la misma línea base. Devuelve el Text."""
    cap = _alto_mayus(rol, tam)
    m = max(16, min(cap * 0.78, 34 + (cap - 44) * 0.35))
    marcador(fig, x + m / 2, y - cap / 2, tipo, tam=m)
    return texto(fig, x + m + cap * 0.42, y, s, rol, color=color, tam=tam, **kw)


def regla(fig, x0, y, x1, color=REGLA, grosor=2.0):
    fig.add_artist(Line2D([_fx(x0), _fx(x1)], [_fy(y), _fy(y)], transform=fig.transFigure,
                          color=color, lw=grosor, solid_capstyle="butt", zorder=1))


def regla_v(fig, x, y0, y1, color=REGLA, grosor=2.0):
    fig.add_artist(Line2D([_fx(x), _fx(x)], [_fy(y0), _fy(y1)], transform=fig.transFigure,
                          color=color, lw=grosor, solid_capstyle="butt", zorder=1))


def leyenda_linea(fig, x, y, s, estilo=None, largo=48):
    """Muestra corta de una línea (por defecto, la de referencia punteada) seguida de su rótulo."""
    e = dict(REFERENCIA if estilo is None else estilo)
    e.pop("zorder", None)
    cap = _alto_mayus("eje", 22)
    fig.add_artist(Line2D([_fx(x), _fx(x + largo)], [_fy(y - cap / 2)] * 2, transform=fig.transFigure, **e))
    return texto(fig, x + largo + 14, y, s, "eje", color=TINTA2, tam=22)


def caja(fig, x0, y0, x1, y1, color=TARJETA, alpha=1.0, z=0):
    """Rectángulo en píxeles. z=0: fondo (puede llevar texto encima); z>=1: marca (el texto no la toca)."""
    r = Rectangle((_fx(x0), _fy(y1)), _fx(x1) - _fx(x0), _fy(y0) - _fy(y1),
                  transform=fig.transFigure, facecolor=color, edgecolor="none", alpha=alpha, zorder=z)
    fig.add_artist(r)
    return r


def barra_segmentada(fig, x0, y, x1, partes, alto=12, hueco=6):
    """partes = [("baja", 2), ("sube", 1)]: un segmento por unidad, con huecos de papel."""
    n = sum(k for _, k in partes)
    ancho = (x1 - x0 - hueco * (n - 1)) / n
    x = x0
    for tipo, k in partes:
        for _ in range(k):
            caja(fig, x, y, x + ancho, y + alto, color=TONO[tipo], z=2)
            x += ancho + hueco


def zona(fig, x0, y0, x1, y1):
    """Ejes de matplotlib ocupando el rectángulo en píxeles (x0, y0)-(x1, y1)."""
    return fig.add_axes([_fx(x0), _fy(y1), (x1 - x0) / W, (y1 - y0) / H])


def estilo_eje(ax, lado="izquierda", reglas=True, tam_eje=None):
    """Sin marco, reglas finas tipo cuaderno en las marcas de y, números en mono."""
    ax.set_facecolor("none")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0, pad=12, colors=TINTA2)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(fuente("eje", tam_eje))
    if lado == "derecha":
        ax.yaxis.tick_right()
    if reglas:
        ax.grid(axis="y", color=REGLA, lw=2.0, zorder=0)
        ax.set_axisbelow(True)
    ax.grid(axis="x", visible=False)


def fuentes_eje(ax, tam=None):
    """Repite la fuente mono en las etiquetas de los ejes (llamar después de fijar ticks)."""
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(fuente("eje", tam))
        lab.set_color(TINTA2)


def punto(ax, x, y, color=AZUL, tam=15, anillo=3, z=6):
    """Punto con anillo de papel (para el precio actual o un máximo)."""
    ax.plot([x], [y], "o", ms=tam, color=color, mec=PAPEL, mew=anillo, zorder=z, clip_on=False)


def velas(ax, x, o, h, l, c, ancho):
    """Velas japonesas: cuerpo y mecha en SUBE si cierra arriba, en BAJA si cierra abajo.
    x en números de matplotlib (mdates.date2num) o enteros; ancho en las mismas unidades."""
    x, o, h, l, c = map(np.asarray, (x, o, h, l, c))
    col = np.where(c >= o, SUBE, BAJA)
    ax.vlines(x, l, h, colors=col, lw=2.2, zorder=3)
    base = np.minimum(o, c)
    alto = np.maximum(np.abs(c - o), (h.max() - l.min()) * 0.002)
    ax.bar(x, alto, ancho, bottom=base, color=col, edgecolor="none", zorder=4)


def color_divergente(v, vmax):
    """Color para un valor con signo (mapa de calor): BAJA <- NEUTRO -> SUBE, saturado en +-vmax."""
    k = max(-1.0, min(1.0, v / vmax if vmax else 0.0))
    a, b = (np.array(to_rgb(NEUTRO)), np.array(to_rgb(SUBE if k >= 0 else BAJA)))
    return to_hex(a + (b - a) * abs(k))


def lienzo(serie, fecha, titulo, fuentes, tam_titulo=None):
    """Lienzo de 1600x900 con la cabecera y el pie de la marca."""
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=PAPEL)
    # Sello: pestaña azul arriba a la izquierda con el nombre en papel.
    caja(fig, 0, 0, 232, 92, color=AZUL, z=2)
    texto(fig, 116, 58, "Sird07", "sello", color=PAPEL, ha="center")
    texto(fig, 262, 57, serie.upper(), "serie", color=AZUL)
    texto(fig, DERECHA, 57, fecha.upper(), "fecha", color=TINTA2, ha="right")
    _titulo(fig, titulo, tam_titulo)
    # Pie: fuentes a la izquierda; la esquina derecha queda libre para Square.
    _pie(fig, fuentes)
    return fig


def _titulo(fig, s, tam=None):
    """Título en una línea; baja de tamaño hasta 48 pt si no cabe entre márgenes."""
    r = fig.canvas.get_renderer()
    for pt in ([tam] if tam else [58, 54, 50, 48]):
        t = texto(fig, MARGEN, 182, s, "titulo", tam=pt)
        t._sird07_titulo = True
        if t.get_window_extent(r).x1 <= DERECHA:
            return t
        t.remove()
    raise SystemExit("marca.py: el título no cabe en una línea; acórtalo (8 palabras o menos).")


def _cortes(s):
    """Puntos de corte del pie, de mejor a peor: fin de frase, punto y coma, coma, espacio."""
    prio, nivel = [], 0
    for i, ch in enumerate(s):
        if ch == "(":
            nivel += 1
        elif ch == ")":
            nivel = max(0, nivel - 1)
        elif ch == " " and i > 0:
            ant = s[i - 1]
            p = 4 if nivel else {".": 0, ";": 1, ",": 2, ":": 2}.get(ant, 3)
            prio.append((p, abs(i - len(s) / 2), i + 1))
    return [k for _, _, k in sorted(prio)]


def _pie(fig, s):
    """Fuentes abajo a la izquierda, en una o dos líneas, sin entrar en la esquina de Square."""
    limite = ZONA_SQUARE[0] - MARGEN - 24
    r = fig.canvas.get_renderer()

    def ancho(txt, tam):
        t = texto(fig, MARGEN, 870, txt, "pie", color=TINTA2, tam=tam)
        a = t.get_window_extent(r).width
        t.remove()
        return a

    for tam in (18, 17, 16):
        if ancho(s, tam) <= limite:
            texto(fig, MARGEN, 870, s, "pie", color=TINTA2, tam=tam)
            return
        for k in _cortes(s):
            a, b = s[:k].rstrip(), s[k:].lstrip()
            if ancho(a, tam) <= limite and ancho(b, tam) <= limite:
                texto(fig, MARGEN, 840, a, "pie", color=TINTA2, tam=tam)
                texto(fig, MARGEN, 870, b, "pie", color=TINTA2, tam=tam)
                return
    raise SystemExit("marca.py: el pie de fuentes no cabe en dos líneas; acórtalo.")


def _cajas_texto(fig, r):
    out = []
    for t in fig.findobj(Text):
        if not t.get_visible() or not t.get_text().strip():
            continue
        if t.get_alpha() == 0:
            continue
        bb = t.get_window_extent(r)
        if bb.width < 1 or bb.height < 1:
            continue
        out.append((t, bb))
    return out


def _cruza(a, b, tol=2):
    return not (a.x1 - tol <= b.x0 or b.x1 - tol <= a.x0 or a.y1 - tol <= b.y0 or b.y1 - tol <= a.y0)


def _tinta(artista):
    """Máscara de los píxeles que pinta un artista (mismo tamaño que el lienzo)."""
    rr = RendererAgg(W, H, DPI)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # los avisos ya se recogieron en el primer dibujo
        artista.draw(rr)
    return np.asarray(rr.buffer_rgba())[:, :, 3] > 70


def _engordar(m, px):
    out = m.copy()
    for dx in range(-px, px + 1):
        for dy in range(-px, px + 1):
            if dx * dx + dy * dy <= px * px and (dx or dy):
                out |= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
    return out


def _corte(bb, pad=6):
    """Ventana (filas, columnas) de la caja, en coordenadas de imagen (y hacia abajo)."""
    y0 = max(0, int(H - bb.y1) - pad)
    y1 = min(H, int(H - bb.y0) + pad + 1)
    x0 = max(0, int(bb.x0) - pad)
    x1 = min(W, int(bb.x1) + pad + 1)
    return slice(y0, y1), slice(x0, x1)


def _opaco(a):
    al = a.get_alpha()
    return al is None or al >= 0.5


def _marcas(fig):
    """Todo lo que no es texto y que un texto no debe tocar."""
    out = []
    for ax in fig.axes:
        for ln in ax.get_lines():
            if not ln.get_visible():
                continue
            if ln.get_linestyle() in ("None", "none", "", " "):
                out.append((ln, "punto"))
            elif ln.get_linestyle() in ("-", "solid") and len(ln.get_xydata()) > 2:
                out.append((ln, "línea de datos"))
            else:
                out.append((ln, "línea de referencia"))
        out += [(g, "cuadrícula") for g in ax.get_ygridlines() + ax.get_xgridlines() if g.get_visible()]
        for c in ax.collections:
            if not c.get_visible():
                continue
            if isinstance(c, LineCollection):
                out.append((c, "línea"))
            elif isinstance(c, PathCollection):
                out.append((c, "punto"))
            elif isinstance(c, PolyCollection) and _opaco(c):
                out.append((c, "barra"))
        out += [(p, "barra") for p in ax.patches if p.get_visible() and p.get_zorder() >= 1 and _opaco(p)]
    for a in fig.artists:
        if isinstance(a, Polygon):
            out.append((a, "marcador"))
        elif isinstance(a, Line2D):
            out.append((a, "regla"))
        elif isinstance(a, Patch) and a.get_zorder() >= 1 and _opaco(a):
            out.append((a, "barra"))
    return out


def revisar(fig):
    """Devuelve (errores, avisos) de la imagen ya armada, mirando los píxeles de cada texto."""
    errores, avisos = [], []
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        fig.canvas.draw()
    for w in ws:
        msg = str(w.message)
        if "missing from font" in msg:
            errores.append("signo sin fuente (" + msg.split(" missing")[0] + "): ▲ ◆ ▼ se dibujan con "
                           "M.marcador() o M.marcado(), no como texto")
    r = fig.canvas.get_renderer()
    cajas = _cajas_texto(fig, r)
    propias = set(_FUENTES.values())
    prohibidos = {to_hex(SUBE), to_hex(BAJA)}
    tintas = {}
    zx0, zy0, zx1, zy1 = ZONA_SQUARE
    for t, bb in cajas:
        s = t.get_text().strip().replace("\n", " ")[:40]
        archivo = t.get_fontproperties().get_file()
        if not archivo or str(archivo) not in propias:
            errores.append(f"texto sin la fuente de la marca: '{s}' (usa M.texto, M.fuente o M.fuentes_eje)")
        if to_hex(t.get_color()) in prohibidos:
            errores.append(f"texto en color de dirección: '{s}' (las letras van en TINTA o TINTA2; el color va en el marcador)")
        if getattr(t, "_sird07_titulo", False) and re.search(r"[A-Za-z]{3}", s) and s.isupper():
            errores.append(f"título en mayúsculas: '{s}' (va en frase normal)")
        m = _tinta(t)
        tintas[id(t)] = m
        filas, cols = np.nonzero(m)
        if not len(filas):
            continue
        if cols.min() < 8 or cols.max() > W - 9 or filas.min() < 6 or filas.max() > H - 7:
            errores.append(f"cortado o pegado al borde: '{s}'")
        if m[zy0:zy1, zx0:zx1].any():
            errores.append(f"en la esquina de Square (marca de agua): '{s}'")
    for i in range(len(cajas)):
        for j in range(i + 1, len(cajas)):
            (t1, b1), (t2, b2) = cajas[i], cajas[j]
            if not _cruza(b1, b2, tol=-8):
                continue
            fy, fx = _corte(b1)
            a = _engordar(tintas[id(t1)][fy, fx], 5)
            if (a & tintas[id(t2)][fy, fx]).any():
                errores.append("encimados o a menos de 5 px: '" + t1.get_text().strip()[:30] + "' y '"
                               + t2.get_text().strip()[:30] + "'")
    # Textos que tocan una línea, una regla, un punto, un marcador o una barra (los fondos z=0 no cuentan).
    for art, tipo in _marcas(fig):
        try:
            bb_a = art.get_window_extent(r)
        except Exception:
            continue
        mt = None
        for t, bb in cajas:
            if tipo == "barra" and bb.x0 >= bb_a.x0 and bb.x1 <= bb_a.x1 and bb.y0 >= bb_a.y0 and bb.y1 <= bb_a.y1:
                continue  # texto dentro de su propia caja (el sello, una píldora, una celda)
            if not _cruza(bb, bb_a, tol=-8):
                continue
            if mt is None:
                mt = _tinta(art)
            fy, fx = _corte(bb)
            if (_engordar(tintas[id(t)][fy, fx], 3) & mt[fy, fx]).any():
                errores.append(f"el texto '{t.get_text().strip()[:30]}' toca {tipo}")
    return errores, avisos


def guardar(fig, ruta="grafica.png"):
    """Revisa y guarda. Si hay errores, no guarda y termina con la lista."""
    errores, avisos = revisar(fig)
    for a in avisos:
        print("AVISO:", a)
    if errores:
        for e in dict.fromkeys(errores):
            print("ERROR:", e)
        raise SystemExit(f"{VERSION}: la imagen no pasa ({len(set(errores))} errores). Corrígela y vuelve a guardar.")
    fig.savefig(ruta, dpi=DPI, facecolor=PAPEL)
    plt.close(fig)
    print(f"{VERSION}: OK -> {ruta}")
    return ruta
