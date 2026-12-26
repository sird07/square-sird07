"""formatos.py: los formatos F1 a F13 de las gráficas de Sird07, sobre marca.py (v2, 26-dic-2026).

Cada función arma la imagen completa (cabecera, contenido y pie) y la guarda con M.guardar, que no deja
pasar textos encimados, cortados o en la esquina de Square. Lee las velas de velas.json (lo deja datos.py).
Todos los textos van en inglés simple y los números con M.usd y M.pct. Si un texto no cabe, la función
lo dice: acórtalo. Si un formato no cuenta bien la historia de hoy, arma la gráfica a mano con marca.py.

Uso:
    import formatos as F, marca as M
    F.f1(serie="DAILY CHECK", titulo="Bitcoin gave back two thirds of the rally", fuentes="Source: Binance BTCUSDT.",
         cifra=M.pct(-2.1), linea1="in the last hour", linea2="$46,493 → $44,843", niveles=[45000])
Comunes a todas: serie, titulo, fuentes, fecha=None (por defecto, la hora UTC de ahora) y ruta="grafica.png".
"""
import datetime as dt
import json

import matplotlib.dates as mdates
from matplotlib.lines import Line2D
from matplotlib.patches import Wedge

import marca as M

UTC = dt.timezone.utc


def ahora_utc():
    return dt.datetime.now(UTC).strftime("%b %d, %Y · %H:%M UTC").upper()


def velas(clave):
    """Velas de velas.json: [apertura_ms, apertura, maximo, minimo, cierre, volumen, cierre_ms]."""
    return json.load(open("velas.json"))[clave]


def _x(v):
    return mdates.date2num([dt.datetime.fromtimestamp(z[0] / 1000, UTC) for z in v])


def _t(fig, x, y, s, rol="texto", ancho=None, minimo=0.62, tam=None, **kw):
    """Texto que baja de tamaño hasta caber en `ancho` píxeles; si ni así cabe, pide acortarlo."""
    base = tam or M.ROLES[rol][1]
    r = fig.canvas.get_renderer()
    for k in (1, 0.92, 0.85, 0.78, 0.7, 0.62):
        if k < minimo:
            break
        t = M.texto(fig, x, y, s, rol, tam=base * k, **kw)
        if not ancho or t.get_window_extent(r).width <= ancho:
            return t
        t.remove()
    raise SystemExit(f"formatos.py: no cabe en {ancho} px, acórtalo: {s!r}")


def _t2(fig, x, y, s, rol="texto", ancho=None, tam=None, **kw):
    """Como _t, pero si el texto no cabe en una línea a buen tamaño lo parte en dos por el espacio del medio."""
    try:
        return [_t(fig, x, y, s, rol, ancho, minimo=0.78, tam=tam, **kw)]
    except SystemExit:
        pass
    cortes = sorted((i for i, ch in enumerate(s) if ch == " "), key=lambda i: abs(i - len(s) / 2))
    for i in cortes[:3]:
        try:
            a = _t(fig, x, y, s[:i], rol, ancho, minimo=0.7, tam=tam, **kw)
        except SystemExit:
            continue
        alto = a.get_fontsize() * M.DPI / 72 * 1.22   # interlínea según el tamaño que quedó
        a.set_y(M._fy(y - alto * 0.45))
        try:
            return [a, _t(fig, x, y + alto * 0.55, s[i + 1:], rol, ancho, minimo=0.7, tam=a.get_fontsize(), **kw)]
        except SystemExit:
            a.remove()
    raise SystemExit(f"formatos.py: no cabe en dos líneas de {ancho} px, acórtalo: {s!r}")


def _leyenda(fig, x, y, s, estilo=None, ancho=None, largo=48):
    """Muestra de línea y rótulo que se encoge hasta caber antes del margen derecho."""
    e = dict(M.REFERENCIA if estilo is None else estilo)
    e.pop("zorder", None)
    cap = M._alto_mayus("eje", 22)
    fig.add_artist(Line2D([M._fx(x), M._fx(x + largo)], [M._fy(y - cap / 2)] * 2, transform=fig.transFigure, **e))
    return _t(fig, x + largo + 14, y, s, "eje", ancho=ancho or (M.DERECHA - x - largo - 14), color=M.TINTA2, tam=22)


def _fechas(ax, v, n=3, fmt="%b %d"):
    x = _x(v)
    idx = [0, len(v) // 2, len(v) - 1] if n == 3 else [0, len(v) - 1]
    ax.set_xticks([x[i] for i in idx])
    ax.set_xticklabels([dt.datetime.fromtimestamp(v[i][0] / 1000, UTC).strftime(fmt).upper() for i in idx])
    _bordes(ax)


def _bordes(ax):
    """La primera fecha se alinea a la izquierda y la última a la derecha, para que no se corten."""
    labs = ax.get_xticklabels()
    if labs:
        labs[0].set_ha("left")
        labs[-1].set_ha("right")


def _niveles(ax, valores, lo, hi, formato=M.usd, sep=0.085):
    """Marcas del eje Y solo en los niveles pedidos, quitando los que quedarían encimados."""
    puestos = []
    for y in valores:
        if lo <= y <= hi and all(abs(y - z) >= (hi - lo) * sep for z in puestos):
            puestos.append(y)
    ax.set_yticks(puestos)
    ax.set_yticklabels([formato(y) for y in puestos])
    return puestos


def _linea_precio(fig, caja_px, v, niveles=(), n_fechas=3, fmt="%b %d", lado="derecha", punto=True, precio_en_eje=True):
    """Línea de cierres con el punto NOW y los niveles punteados (rotulados en el eje)."""
    ax = M.zona(fig, *caja_px)
    M.estilo_eje(ax, lado=lado, reglas=False)
    x = _x(v)
    c = [z[4] for z in v]
    ax.plot(x, c, **M.LINEA)
    lo, hi = min(c + list(niveles)), max(c + list(niveles))
    pad = (hi - lo) * 0.12 or 1
    lo, hi = lo - pad, hi + pad
    for y in niveles:
        ax.axhline(y, **M.REFERENCIA)
    if punto:
        M.punto(ax, x[-1], c[-1])
    ax.set_xlim(x[0], x[-1] + (x[-1] - x[0]) * 0.04)
    ax.set_ylim(lo, hi)
    _niveles(ax, list(niveles) + ([c[-1]] if precio_en_eje else []), lo, hi)
    _fechas(ax, v, n_fechas, fmt)
    M.fuentes_eje(ax)
    return ax


def _fin(fig, ruta):
    return M.guardar(fig, ruta)


# ------------------------------------------------------------------ F1
def f1(serie, titulo, fuentes, cifra, linea1, linea2, niveles=(), horas=72, fecha=None, ruta="grafica.png"):
    """F1 CIFRA GIGANTE. cifra: M.pct(-6.1) o M.usd(47868); linea1 y linea2: su contexto
    ("since yesterday's close"; "$50,433 → $47,868"). A la derecha, el precio de las últimas `horas`
    (velas de 1 h) con el punto NOW y hasta 2 niveles punteados (lista de precios)."""
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    _t(fig, 58, 480, cifra, "cifra", ancho=720, minimo=0.7)
    _t(fig, 64, 566, linea1, "texto_b", ancho=700)
    _t(fig, 64, 628, linea2, "dato", ancho=700, color=M.TINTA2)
    v = velas("1h")[-horas:]
    _linea_precio(fig, (860, 300, 1390, 730), v, list(niveles)[:2], fmt="%b %d" if horas > 30 else "%H:%M")
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F3
def f3(serie, titulo, fuentes, filas, precio, fecha=None, ruta="grafica.png"):
    """F3 MAPA DE NIVELES. filas: de 4 a 5 pares (precio, "NOMBRE CORTO") de niveles; `precio` es el actual.
    A la izquierda, la línea de 7 días; a la derecha, la escalera ordenada por precio con la fila NOW."""
    assert 3 <= len(filas) <= 5, "F3: de 3 a 5 niveles, más la fila NOW"
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    v = velas("1h")[-168:]
    _linea_precio(fig, (64, 300, 420, 730), v, [], n_fechas=2)
    orden = sorted(list(filas) + [(precio, "NOW")], key=lambda z: -z[0])
    paso = min(92, 470 // len(orden))
    y = 330
    dmax = max(abs(p / precio - 1) for p, _ in filas) or 1
    for p, nombre in orden:
        ahora = nombre == "NOW"
        tipo = "rango" if ahora else "sube" if p > precio else "baja"
        if ahora:
            M.caja(fig, 640, y - 46, 1536, y + 20, color=M.AZUL)
            M.marcador(fig, 668, y - 13, "rango", tam=22, color=M.PAPEL)
            _t(fig, 700, y, M.usd(p), "dato", color=M.PAPEL)
            _t(fig, 950, y - 2, "NOW", "etiqueta", color=M.PAPEL)
        else:
            M.marcador(fig, 668, y - 13, tipo, tam=22)
            _t(fig, 700, y, M.usd(p), "dato")
            _t(fig, 950, y - 2, nombre.upper(), "etiqueta", ancho=270, color=M.TINTA2)
            d = (p / precio - 1) * 100
            largo = max(6, 120 * abs(p / precio - 1) / dmax)
            M.caja(fig, 1240, y - 22, 1240 + largo, y - 8, color=M.TONO[tipo], z=2)
            _t(fig, 1536, y - 2, M.pct(d), "etiqueta", ha="right")
        y += paso
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F4
def f4(serie, titulo, fuentes, arriba, medio, abajo, horas=72, fecha=None, ruta="grafica.png"):
    """F4 TRES CAMINOS. arriba, medio y abajo: pares (detonante, destino), por ejemplo
    ("Daily close above $46,409", "Next ceiling: $47,400"). La línea de las últimas `horas` termina en NOW."""
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    v = velas("1h")[-horas:]
    ax = _linea_precio(fig, (64, 330, 600, 730), v, [], n_fechas=2, precio_en_eje=False)
    _t(fig, 64, 296, "NOW " + M.usd(v[-1][4]), "etiqueta", color=M.TINTA2)
    fig.canvas.draw()
    px, py = ax.transData.transform((_x(v)[-1], v[-1][4]))
    px, py = px, M.H - py
    for (tipo, par), y0 in zip((("sube", arriba), ("rango", medio), ("baja", abajo)), (300, 452, 604)):
        M.caja(fig, 800, y0, 1536, y0 + 128)
        yc = y0 + 64
        fig.add_artist(Line2D([M._fx(px + 22), M._fx(772)], [M._fy(py), M._fy(yc)], transform=fig.transFigure,
                              color=M.TONO[tipo], lw=3.2, solid_capstyle="round", zorder=4))
        M.marcador(fig, 782, yc, tipo, tam=20)
        _t(fig, 826, y0 + 54, par[0], "texto_b", ancho=690)
        _t(fig, 826, y0 + 102, par[1], "texto", ancho=690, color=M.TINTA2)
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F5
def f5(serie, titulo, fuentes, tarjetas, rotulo=None, fecha=None, ruta="grafica.png"):
    """F5 TABLERO. tarjetas: 3 o 4 tuplas (nombre, valor, tipo, lectura) con tipo "sube", "baja" o "rango":
    ("OPEN INTEREST", "−1.7%", "baja", "bets are closing"). Arriba, la barra con el conteo; abajo, la línea de 7 días."""
    n = len(tarjetas)
    assert n in (3, 4), "F5: 3 o 4 tarjetas"
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    cuenta = {k: sum(1 for t in tarjetas if t[2] == k) for k in ("baja", "rango", "sube")}
    M.barra_segmentada(fig, 64, 236, 1536, [(k, c) for k, c in cuenta.items() if c])
    rotulo = rotulo or " · ".join(f"{c} {e}" for (k, e), c in zip((("baja", "AGAINST"), ("rango", "NEUTRAL"), ("sube", "FOR")), cuenta.values()) if c)
    _t(fig, 64, 292, rotulo, "etiqueta", color=M.TINTA2)
    hueco = 24
    ancho = (1472 - hueco * (n - 1)) / n
    for i, (nombre, valor, tipo, lectura) in enumerate(tarjetas):
        x0 = 64 + i * (ancho + hueco)
        M.caja(fig, x0, 320, x0 + ancho, 610)
        _t(fig, x0 + 24, 368, nombre.upper(), "etiqueta", ancho=ancho - 48, color=M.TINTA2)
        r = fig.canvas.get_renderer()
        for k in (1, 0.88, 0.76, 0.66, 0.56):
            t = M.marcado(fig, x0 + 24, 490, valor, "valor_m", tipo, tam=M.ROLES["valor_m"][1] * k)
            if t.get_window_extent(r).x1 <= x0 + ancho - 20:
                break
            t.remove()
            fig.artists.pop()
        else:
            raise SystemExit(f"formatos.py: el valor no cabe en la tarjeta, acórtalo: {valor!r}")
        _t2(fig, x0 + 24, 566, lectura, "texto", ancho=ancho - 48, color=M.TINTA2, tam=30 if n == 4 else None)
    v = velas("1h")[-168:]
    ax = M.zona(fig, 64, 640, 1180, 800)
    M.estilo_eje(ax, lado="derecha", reglas=False)
    x = _x(v)
    c = [z[4] for z in v]
    ax.plot(x, c, **dict(M.LINEA, lw=3.0))
    M.punto(ax, x[-1], c[-1], tam=12)
    ax.set_xlim(x[0], x[-1] + (x[-1] - x[0]) * 0.02)
    ax.set_xticks([])
    ax.set_yticks([c[-1]])
    ax.set_yticklabels([M.usd(c[-1])])
    M.fuentes_eje(ax)
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F6
def f6(serie, titulo, fuentes, precio, maximo, media200, semanas=190, fecha=None, ruta="grafica.png"):
    """F6 PANORAMA. Cierres semanales de unos 3,5 años con el máximo histórico y la media de 200 semanas
    punteados, el punto NOW y, a la derecha, el % desde el máximo."""
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    v = velas("1w")[-semanas:]
    ax = M.zona(fig, 64, 300, 980, 740)
    M.estilo_eje(ax, lado="derecha", reglas=False)
    x = _x(v)
    c = [z[4] for z in v[:-1]] + [precio]
    ax.plot(x, c, **M.LINEA)
    ax.axhline(maximo, **M.REFERENCIA)
    ax.axhline(media200, **dict(M.REFERENCIA, color=M.AZUL))
    M.punto(ax, x[-1], c[-1])
    lo, hi = min(c) * 0.9, maximo * 1.06
    ax.set_xlim(x[0], x[-1] + (x[-1] - x[0]) * 0.03)
    ax.set_ylim(lo, hi)
    _niveles(ax, [maximo, media200, precio], lo, hi)
    ax.set_xticks([x[0], x[len(x) // 2], x[-1]])
    ax.set_xticklabels([dt.datetime.fromtimestamp(v[i][0] / 1000, UTC).strftime("%b %Y").upper() for i in (0, len(v) // 2, len(v) - 1)])
    _bordes(ax)
    M.fuentes_eje(ax)
    _t(fig, 1536, 330, "FROM THE HIGH", "etiqueta", color=M.TINTA2, ha="right")
    _t(fig, 1536, 420, M.pct((precio / maximo - 1) * 100), "valor_m", ha="right", ancho=250)
    M.leyenda_linea(fig, 1290, 520, "ALL-TIME HIGH")
    M.leyenda_linea(fig, 1290, 566, "200-WEEK AVG", estilo=dict(M.REFERENCIA, color=M.AZUL))
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F11
def f11(serie, titulo, fuentes, cifra, rotulo, barras, hitos, mini=None, rotulo_mini=None, fecha=None, ruta="grafica.png", proporcion=False):
    """F11 DATO CLAVE (historias que no son de precio). cifra: "$192M"; rotulo: qué es, en 5 palabras;
    barras: 2 tuplas (nombre, valor numérico, texto del valor) para comparar; hitos: 2 o 3 frases con fecha (WHAT TO WATCH);
    mini: lista de números para la minigráfica (por defecto, el precio de 7 días) y rotulo_mini: su nombre.
    Las barras tienen dos modos:
    - CANTIDADES (por defecto): la mayor llena el ancho y la otra se mide contra ella. Para $125M frente a $18M.
    - PROPORCIONES (proporcion=True): cada barra se llena sobre una pista visible, que es el 100 %. Úsalo siempre que el valor sea
      una parte de un total ("16 of 18", "72%"); en el otro modo, 16 de 18 se vería como 100 %. El valor va como (parte, total):
      barras=[("Gold down days", (16, 18), "16 of 18"), ("Gold up days", (6, 12), "6 of 12")], proporcion=True; 72 % es (72, 100)."""
    assert len(barras) == 2 and 1 <= len(hitos) <= 3, "F11: 2 barras y de 1 a 3 hitos"
    assert not proporcion or all(isinstance(v, (tuple, list)) and len(v) == 2 and 0 <= v[0] <= v[1] and v[1] > 0 for _, v, _ in barras), \
        "F11 con proporcion=True: el valor de cada barra es (parte, total), con 0 <= parte <= total. Ejemplos: (16, 18); 72 % es (72, 100)"
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    _t(fig, 58, 440, cifra, "cifra", ancho=700, minimo=0.62)
    _t(fig, 64, 506, rotulo, "texto_b", ancho=700)
    vmax = 1 if proporcion else max(abs(b[1]) for b in barras) or 1
    for i, (nombre, valor, txt) in enumerate(barras):
        y = 318 + i * 96
        _t(fig, 860, y, nombre.upper(), "etiqueta", ancho=440, color=M.TINTA2)
        _t(fig, 1536, y, txt, "etiqueta", ha="right")
        if proporcion:
            M.caja(fig, 860, y + 16, 1536, y + 42, color=M.REGLA, z=1)   # la pista, el 100 %: en REGLA, que se nota más que NEUTRO en un celular
            M.caja(fig, 860, y + 16, 860 + 676 * valor[0] / valor[1], y + 42, color=M.AZUL if i == 0 else M.TINTA2, z=2)
        else:
            M.caja(fig, 860, y + 16, 860 + max(8, 676 * abs(valor) / vmax), y + 42, color=M.AZUL if i == 0 else M.NEUTRO, z=2)
    if mini is None:
        mini = [z[4] for z in velas("1h")[-168:]]
        rotulo_mini = rotulo_mini or "BTC, 7 DAYS"
    ax = M.zona(fig, 860, 520, 1420, 610)
    ax.set_facecolor("none")
    ax.axis("off")
    ax.plot(range(len(mini)), mini, **dict(M.LINEA, lw=3.0))
    M.punto(ax, len(mini) - 1, mini[-1], tam=12)
    ax.set_xlim(0, (len(mini) - 1) * 1.03)
    if rotulo_mini:
        _t(fig, 1536, 500, rotulo_mini.upper(), "eje", ha="right", color=M.TINTA2, tam=20)
    M.regla(fig, 64, 632, 1536)
    _t(fig, 64, 672, "WHAT TO WATCH", "etiqueta", color=M.TINTA2)
    for i, h in enumerate(hitos):
        _t(fig, 64, 722 + i * 43, h, "texto", ancho=1180 if i == 2 else 1460, tam=30)
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F12
def f12(serie, titulo, fuentes, techo, piso, sobre, bajo, franja=None, toques=(), horas=36, fecha=None, ruta="grafica.png"):
    """F12 LECTURA DE VELAS. Velas de 1 h de las últimas `horas` (24 a 48). techo y piso: los dos niveles que mandan;
    sobre y bajo: el destino de cada lado (precio); franja: (y0, y1) para sombrear el techo o el piso probado;
    toques: lista de apertura_ms de las velas que tocaron la franja (se marcan con un punto)."""
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    v = velas("1h")[-horas:]
    ax = M.zona(fig, 64, 300, 930, 730)
    M.estilo_eje(ax, lado="derecha", reglas=False)
    x = _x(v)
    M.velas(ax, x, [z[1] for z in v], [z[2] for z in v], [z[3] for z in v], [z[4] for z in v], (x[1] - x[0]) * 0.62)
    ax.axhline(techo, **dict(M.REFERENCIA, color=M.SUBE))
    ax.axhline(piso, **dict(M.REFERENCIA, color=M.BAJA))
    lo, hi = min(min(z[3] for z in v), piso), max(max(z[2] for z in v), techo)
    pad = (hi - lo) * 0.1
    lo, hi = lo - pad, hi + pad
    if franja:
        ax.axhspan(franja[0], franja[1], color=M.AZUL, alpha=0.14, lw=0, zorder=1)
    for ms in toques:
        z = next((q for q in v if q[0] == ms), None)
        if z:
            cerca_techo = abs(z[2] - techo) <= abs(z[3] - piso)
            M.punto(ax, mdates.date2num(dt.datetime.fromtimestamp(ms / 1000, UTC)), z[2] + pad * 0.35 if cerca_techo else z[3] - pad * 0.35, tam=9, anillo=2)
    ax.set_xlim(x[0] - (x[1] - x[0]), x[-1] + (x[1] - x[0]) * 1.5)
    ax.set_ylim(lo, hi)
    _niveles(ax, [techo, piso], lo, hi, sep=0.07)
    _fechas(ax, v, 2, "%b %d %H:%M")
    M.fuentes_eje(ax)
    for (tipo, etiqueta, nivel, destino), y0 in zip((("sube", "ABOVE", techo, sobre), ("baja", "BELOW", piso, bajo)), (300, 500)):
        M.caja(fig, 1130, y0, 1536, y0 + 170)
        M.marcado(fig, 1154, y0 + 52, f"{etiqueta} {M.usd(nivel)}", "etiqueta", tipo)
        _t(fig, 1154, y0 + 132, "→ " + M.usd(destino), "valor_m", ancho=360, tam=None)
    if toques:
        _t(fig, 1130, 722, f"{len(toques)} TOUCHES MARKED", "eje", color=M.TINTA2, tam=20)
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F2
def f2(serie, titulo, fuentes, evento_ms, antes, rotulo2, valor2, nota2, horas_antes=3, fecha=None, ruta="grafica.png"):
    """F2 ANTES Y DESPUÉS. Velas de 15 min desde `horas_antes` del evento hasta ahora. evento_ms: hora del dato o la
    noticia (ms UTC); antes: precio justo antes; segunda tarjeta: rotulo2 ("US CPI, NOVEMBER"), valor2 ("3.1%")
    y nota2 ("3.0% expected" o el titular en 6 palabras)."""
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    v = [z for z in velas("15m") if z[0] >= evento_ms - horas_antes * 3600000]
    assert len(v) >= 4, "F2: el evento es demasiado antiguo para las velas de 15 minutos (50 horas)"
    ahora = v[-1][4]
    ax = M.zona(fig, 64, 300, 930, 730)
    M.estilo_eje(ax, lado="derecha", reglas=False)
    x = _x(v)
    M.velas(ax, x, [z[1] for z in v], [z[2] for z in v], [z[3] for z in v], [z[4] for z in v], (x[1] - x[0]) * 0.62)
    ax.axvline(mdates.date2num(dt.datetime.fromtimestamp(evento_ms / 1000, UTC)), color=M.AZUL, lw=2.6, zorder=2)
    ax.axhline(antes, **M.REFERENCIA)
    lo, hi = min(min(z[3] for z in v), antes), max(max(z[2] for z in v), antes)
    pad = (hi - lo) * 0.1
    ax.set_xlim(x[0] - (x[1] - x[0]), x[-1] + (x[1] - x[0]) * 1.5)
    ax.set_ylim(lo - pad, hi + pad)
    _niveles(ax, [antes, ahora], lo - pad, hi + pad, sep=0.07)
    _fechas(ax, v, 2, "%b %d %H:%M")
    M.fuentes_eje(ax)
    d = (ahora / antes - 1) * 100
    M.caja(fig, 1130, 300, 1536, 500)
    _t(fig, 1154, 348, "BEFORE → NOW", "etiqueta", color=M.TINTA2)
    M.marcado(fig, 1154, 420, M.pct(d), "valor_m", "sube" if d > 0 else "baja" if d < 0 else "rango", tam=58)
    _t(fig, 1154, 474, f"{M.usd(antes)} → {M.usd(ahora)}", "etiqueta", ancho=360)
    M.caja(fig, 1130, 530, 1536, 730)
    _t(fig, 1154, 578, rotulo2.upper(), "etiqueta", ancho=360, color=M.TINTA2)
    _t(fig, 1154, 652, valor2, "valor_m", ancho=360, tam=58)
    _t(fig, 1154, 704, nota2, "texto", ancho=360, color=M.TINTA2, tam=28)
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F7
def f7(serie, titulo, fuentes, valor, rotulo, ultimos, nota, umbral=20, fecha=None, ruta="grafica.png"):
    """F7 TERMÓMETRO (solo con un valor extremo). valor: 0 a 100 (Fear & Greed o RSI); rotulo: "EXTREME FEAR";
    ultimos: los valores de los últimos 30 días, del más viejo al de hoy; nota: "38 days at 20 or below";
    umbral: 20 (miedo) u 80 (codicia), o 30 y 70 para el RSI."""
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    ax = M.zona(fig, 64, 290, 700, 610)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-0.02, 1.05)
    ax.add_patch(Wedge((0, 0), 1, 0, 180, width=0.26, facecolor=M.NEUTRO, edgecolor="none"))
    ang = 180 - 180 * max(0, min(100, valor)) / 100
    ax.add_patch(Wedge((0, 0), 1, ang, 180, width=0.26, facecolor=M.AZUL, edgecolor="none"))
    _t(fig, 382, 600, f"{valor:.0f}", "valor", ha="center")
    _t(fig, 382, 660, rotulo.upper(), "etiqueta", ha="center", color=M.TINTA2, ancho=600)
    _t(fig, 100, 660, "0", "eje", color=M.TINTA2, tam=22)
    _t(fig, 664, 660, "100", "eje", color=M.TINTA2, tam=22, ha="right")
    bx = M.zona(fig, 860, 300, 1400, 610)
    M.estilo_eje(bx, lado="derecha", reglas=False)
    extremo = (lambda z: z <= umbral) if umbral <= 50 else (lambda z: z >= umbral)
    bx.bar(range(len(ultimos)), ultimos, width=0.72, color=[M.AZUL if extremo(z) else M.NEUTRO for z in ultimos], zorder=3)
    bx.axhline(umbral, **M.REFERENCIA)
    bx.set_ylim(*((0, max(umbral * 2, max(ultimos) * 1.25)) if umbral <= 50 else (min(umbral * 0.6, min(ultimos) * 0.8), 100)))
    bx.set_xlim(-0.8, len(ultimos) - 0.2)
    bx.set_yticks([umbral])
    bx.set_yticklabels([f"{umbral}"])
    bx.set_xticks([0, len(ultimos) - 1])
    bx.set_xticklabels([f"{len(ultimos)} DAYS AGO", "TODAY"])
    _bordes(bx)
    M.fuentes_eje(bx)
    _t(fig, 860, 722, nota, "texto_b", ancho=670)
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F8
def f8(serie, titulo, fuentes, precio, atr_pct, ayer_min, ayer_max, niveles=(), fecha=None, ruta="grafica.png"):
    """F8 RANGO ESPERADO. Barra con el rango probable del día (precio ± ATR14 diario en %), el precio actual,
    el rango de ayer en gris y hasta 3 niveles clave (lista de precios) como marcas punteadas."""
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    lo, hi = precio * (1 - atr_pct / 100), precio * (1 + atr_pct / 100)
    _t(fig, 64, 372, "±" + M.pct(atr_pct, signo=False), "valor_m")
    _t(fig, 64, 424, "EXPECTED DAILY RANGE (ATR14)", "etiqueta", color=M.TINTA2)
    ax = M.zona(fig, 110, 450, 1490, 660)
    ax.set_facecolor("none")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0, pad=14, colors=M.TINTA2)
    todo = [lo, hi, ayer_min, ayer_max] + list(niveles)[:3]
    a, b = min(todo), max(todo)
    pad = (b - a) * 0.06
    ax.set_xlim(a - pad, b + pad)
    ax.set_ylim(0, 1)
    ax.barh(0.66, hi - lo, left=lo, height=0.26, color=M.AZUL, alpha=0.22, zorder=2)
    ax.barh(0.24, ayer_max - ayer_min, left=ayer_min, height=0.14, color=M.NEUTRO, zorder=2)
    for n in list(niveles)[:3]:
        ax.axvline(n, **M.REFERENCIA)
    ax.plot([precio, precio], [0.5, 0.82], color=M.AZUL, lw=4.5, solid_capstyle="round", zorder=4)
    M.punto(ax, precio, 0.66)
    ax.set_yticks([])
    marcas = []
    for y in [lo, hi, precio] + list(niveles)[:3]:
        if all(abs(y - z) >= (b - a) * 0.15 for z in marcas):
            marcas.append(y)
    ax.set_xticks(marcas)
    ax.set_xticklabels([M.usd(y) for y in marcas])
    M.fuentes_eje(ax)
    M.caja(fig, 64, 772, 104, 790, color=M.AZUL, alpha=0.22, z=2)
    _t(fig, 124, 790, "TODAY: PRICE ± ATR14", "eje", color=M.TINTA2, tam=22)
    M.caja(fig, 520, 772, 560, 790, color=M.NEUTRO, z=2)
    _t(fig, 580, 790, "YESTERDAY'S RANGE", "eje", color=M.TINTA2, tam=22)
    M.leyenda_linea(fig, 940, 790, "KEY LEVELS")
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F9
def f9(serie, titulo, fuentes, otra="eth", nombre="ETH", dias=30, fecha=None, ruta="grafica.png"):
    """F9 COMPARACIÓN en base 100 con cierres diarios. otra: "eth", "sol" o "paxg" (nombre "TOKENIZED GOLD"); dias: 30 a 90.
    BTC va en azul y la otra en gris; a la derecha, la diferencia en puntos."""
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    ahora = dt.datetime.now(UTC).timestamp() * 1000
    b = [z for z in velas("1d") if z[6] < ahora][-(dias + 1):]
    o = [z for z in velas(otra + "_1d") if z[6] < ahora][-(dias + 1):]
    assert len(o) == len(b) == dias + 1, "F9: faltan velas diarias de la otra moneda"
    x = _x(b)
    yb = [z[4] / b[0][4] * 100 for z in b]
    yo = [z[4] / o[0][4] * 100 for z in o]
    ax = M.zona(fig, 64, 300, 1000, 730)
    M.estilo_eje(ax, lado="derecha", reglas=False)
    ax.plot(x, yo, color=M.TINTA2, lw=3.0, solid_capstyle="round", zorder=2)
    ax.plot(x, yb, **M.LINEA)
    ax.axhline(100, **M.REFERENCIA)
    M.punto(ax, x[-1], yb[-1])
    M.punto(ax, x[-1], yo[-1], color=M.TINTA2, tam=12)
    lo, hi = min(yb + yo + [100]), max(yb + yo + [100])
    pad = (hi - lo) * 0.12
    ax.set_xlim(x[0], x[-1] + (x[-1] - x[0]) * 0.03)
    ax.set_ylim(lo - pad, hi + pad)
    _niveles(ax, [yb[-1], yo[-1], 100], lo - pad, hi + pad, formato=lambda z: f"{z:.0f}", sep=0.07)
    _fechas(ax, b, 3)
    M.fuentes_eje(ax)
    dif = (yb[-1] - 100) - (yo[-1] - 100)
    _t(fig, 1536, 330, f"BTC VS {nombre.upper()}, {dias} DAYS", "etiqueta", color=M.TINTA2, ha="right", ancho=420)
    _t(fig, 1536, 420, M.pct(dif, signo=True).replace("%", " pts"), "valor_m", ha="right", ancho=420)
    _leyenda(fig, 1150, 520, f"BTC {M.pct(yb[-1] - 100)}", estilo=dict(M.LINEA))
    _leyenda(fig, 1150, 566, f"{nombre.upper()} {M.pct(yo[-1] - 100)}", estilo=dict(color=M.TINTA2, lw=3.0))
    _leyenda(fig, 1150, 612, "START = 100")
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F10
def f10(serie, titulo, fuentes, anios=9, fecha=None, ruta="grafica.png"):
    """F10 MAPA DE CALOR. Rendimiento mensual de BTC por año (velas mensuales), con el mes en curso resaltado."""
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    hoy = dt.datetime.now(UTC)
    tabla = {}
    for z in velas("1M"):
        f = dt.datetime.fromtimestamp(z[0] / 1000, UTC)
        tabla[(f.year, f.month)] = (z[4] / z[1] - 1) * 100
    ys = sorted({y for y, _ in tabla})[-anios:]
    x0, y0, ancho, alto = 190, 300, (1536 - 190) / 12, min(52, 480 / len(ys))
    for j, m in enumerate("JFMAMJJASOND"):
        _t(fig, x0 + ancho * (j + 0.5), 282, m, "eje", ha="center", color=M.TINTA2, tam=22)
    for i, y in enumerate(ys):
        yy = y0 + i * alto
        _t(fig, 64, yy + alto * 0.66, str(y), "eje", color=M.TINTA2, tam=22)
        for j in range(12):
            v = tabla.get((y, j + 1))
            if v is None:
                continue
            xx = x0 + j * ancho
            M.caja(fig, xx + 2, yy + 2, xx + ancho - 2, yy + alto - 2, color=M.color_divergente(v, 40))
            ahora = y == hoy.year and j + 1 == hoy.month
            _t(fig, xx + ancho / 2, yy + alto * 0.66, f"{v:+.0f}".replace("-", "\u2212"), "mono_b" if ahora else "mono", ha="center", tam=19 if ahora else 17,
               color=M.PAPEL if abs(v) >= 24 else M.TINTA)
            if ahora:
                for a, b_, c_, d_ in ((xx, yy, xx + ancho, yy + 3), (xx, yy + alto - 3, xx + ancho, yy + alto), (xx, yy, xx + 3, yy + alto), (xx + ancho - 3, yy, xx + ancho, yy + alto)):
                    M.caja(fig, a, b_, c_, d_, color=M.TINTA, z=0)
    return _fin(fig, ruta)


# ------------------------------------------------------------------ F13
def f13(serie, titulo, fuentes, ciclos=(("2018", "2017-12-16", "2018-12-15"), ("2022", "2021-11-08", "2022-11-21")), actual="2025-10-06", fecha=None, ruta="grafica.png"):
    """F13 CICLOS SUPERPUESTOS (solo T4), por cierre diario. ciclos: (nombre, fecha del máximo, fecha del mínimo) de los
    anteriores, en gris hasta su mínimo; actual: fecha del máximo del ciclo en curso, en azul hasta el último cierre."""
    fig = M.lienzo(serie, fecha or ahora_utc(), titulo, fuentes)
    ahora = dt.datetime.now(UTC).timestamp() * 1000
    dia = [(dt.datetime.fromtimestamp(z[0] / 1000, UTC).date(), z[4]) for z in velas("1d") if z[6] < ahora]

    def curva(a, b=None):
        a = dt.date.fromisoformat(a)
        b = dt.date.fromisoformat(b) if b else dia[-1][0]
        tr = [(f, c) for f, c in dia if a <= f <= b]
        return [(f - a).days for f, _ in tr], [(c / tr[0][1] - 1) * 100 for _, c in tr]

    ax = M.zona(fig, 64, 300, 930, 730)
    M.estilo_eje(ax, lado="derecha", reglas=False)
    estilos = [dict(color=M.TINTA2, lw=2.6), dict(color=M.TINTA2, lw=2.6, ls=(0, (5, 4)))]
    filas = []
    for (nombre, a, b), e in zip(ciclos, estilos):
        dx, dy = curva(a, b)
        ax.plot(dx, dy, zorder=2, **e)
        filas.append((f"{nombre}: {M.pct(dy[-1], 0)} IN {dx[-1]} DAYS", e))
    dx, dy = curva(actual)
    ax.plot(dx, dy, **M.LINEA)
    M.punto(ax, dx[-1], dy[-1])
    ax.set_xlim(0, max(dx[-1], 400) * 1.04)
    ax.set_ylim(-95, 8)
    ax.set_yticks([0, -50, -80])
    ax.set_yticklabels(["0%", M.pct(-50, 0), M.pct(-80, 0)])
    ax.set_xticks([0, 200, 400])
    ax.set_xticklabels(["DAY 0", "DAY 200", "DAY 400"])
    _bordes(ax)
    M.fuentes_eje(ax)
    _t(fig, 1536, 330, "FROM THE CLOSING HIGH", "etiqueta", color=M.TINTA2, ha="right", ancho=420)
    _t(fig, 1536, 420, M.pct(dy[-1]), "valor_m", ha="right", ancho=420)
    _leyenda(fig, 1110, 520, f"NOW: DAY {dx[-1]}", estilo=dict(M.LINEA))
    for i, (txt, e) in enumerate(filas):
        _leyenda(fig, 1110, 566 + 46 * i, txt, estilo=e)
    return _fin(fig, ruta)
