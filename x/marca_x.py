"""marca_x.py: las gráficas de Sird07 para X (v1, 24-dic-2026). No cambia marca.py ni formatos.py.

Uso: importarlo ANTES de dibujar; después, todo igual que siempre:
    import marca_x            # deja marca.py en modo X
    import formatos as F, marca as M
    F.f1(...)

Qué cambia: X pone el botón ALT en la esquina inferior IZQUIERDA (en Square, la marca de agua va en la derecha).
- El pie de fuentes va alineado a la derecha.
- M.guardar() rechaza la imagen si un texto cae en ZONA_ALT, en vez de la esquina de Square.
ZONA_ALT sale de una captura de X en computador (24-dic-2026): ahí el botón ocupa de (34, 791) a (185, 866) en el
lienzo de 1600x900. El margen extra a la derecha es para el celular, donde el botón se ve más grande (estimado, sin medir).
"""
import marca as M

ZONA_ALT = (0, 788, 320, M.H)   # x0, y0, x1, y1


def _pie_x(fig, s):
    """Fuentes abajo a la derecha, en una o dos líneas, sin entrar en la zona del botón ALT."""
    limite = M.DERECHA - ZONA_ALT[2] - 24
    r = fig.canvas.get_renderer()

    def ancho(txt, tam):
        t = M.texto(fig, M.DERECHA, 870, txt, "pie", tam=tam, ha="right")
        a = t.get_window_extent(r).width
        t.remove()
        return a

    def pon(y, txt, tam):
        M.texto(fig, M.DERECHA, y, txt, "pie", color=M.TINTA2, tam=tam, ha="right")

    for tam in (18, 17, 16):
        if ancho(s, tam) <= limite:
            return pon(870, s, tam)
        for k in M._cortes(s):
            a, b = s[:k].rstrip(), s[k:].lstrip()
            if ancho(a, tam) <= limite and ancho(b, tam) <= limite:
                pon(840, a, tam)
                return pon(870, b, tam)
    raise SystemExit("marca_x.py: el pie de fuentes no cabe en dos líneas; acórtalo.")


_revisar = M.revisar


def _revisar_x(fig):
    errores, avisos = _revisar(fig)
    return [e.replace("en la esquina de Square (marca de agua)", "en la esquina del botón ALT de X") for e in errores], avisos


M._pie = _pie_x
M.ZONA_SQUARE = ZONA_ALT
M.revisar = _revisar_x
M.VERSION = "marca v1 + X v1"
