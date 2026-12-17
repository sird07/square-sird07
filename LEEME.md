# square-sird07

Scripts de la tarea programada que publica en Binance Square con la cuenta Sird07.
La tarea los descarga en cada corrida fijando un commit exacto, así que un cambio aquí
no afecta a la tarea hasta que su prompt apunte al commit nuevo.

| Archivo | Qué hace |
|---|---|
| `inicio.py` | Lee el perfil público de Sird07, arma `memoria.json` (14 días de publicaciones, vistas, likes, comentarios, interacción por cada 1.000 vistas, encuestas, invitaciones, banda de largo y etiqueta) y da el VEREDICTO de la corrida. |
| `radar.py` | Lee Binance News y deja en `radar.json` las notas de BTC de las últimas N horas. Uso: `python3 radar.py 24`. |
| `marcador.py` | En el cierre de las 19 h (hora Colombia), compara el umbral del cierre anterior con la vela diaria de Binance y deja en `marcador.json` la línea del marcador, el resumen de la semana y el resultado de la encuesta. |
| `control.py` | Control del texto antes de publicar: políticas de Square, voz Sird07, hashtags, monedas, invitación a seguir, variedad de largo y etiqueta, y marcador. Uso: `python3 control.py post` o `python3 control.py articulo`. |
| `marca.py` | Identidad visual de las gráficas: papel, sello Sird07, tipografías, marcadores ▲ ◆ ▼ y una revisión que no deja guardar una imagen con textos encimados, cortados o en la esquina de la marca de agua de Square. |
| `VOZ.md` | Guía de redacción de la voz Sird07. |
| `fuentes/` | Bricolage Grotesque (instancias fijas, renombradas "Bricolage Sird07") e IBM Plex Mono, ambas con licencia SIL Open Font License 1.1 (textos en `fuentes/OFL-*.txt`). |

## Cómo la usa la tarea
Cada corrida de la tarea es una sesión nueva que empieza por esta línea de sus instrucciones
(paso INICIO), con el commit fijado:

    git clone -q https://github.com/sird07/square-sird07 scripts && git -C scripts checkout -q <commit> && cp scripts/*.py . && python3 inicio.py

Los `.py` quedan en la carpeta de trabajo; `fuentes/` y `VOZ.md` se leen desde `scripts/`
(`marca.py` busca las fuentes ahí solo).

## Para cambiar algo (también desde un chat nuevo)
1. Edita y prueba aquí: `control.py` con posts de ejemplo, `marca.py` con `M.guardar()`
   (debe decir OK), `marcador.py` con `MARCADOR_AHORA=<fecha ISO en UTC>` y `inicio.py`
   comparando su `memoria.json` con la versión anterior.
2. Haz commit y push.
3. Cambia el commit en la línea del INICIO de las instrucciones de la tarea
   "Square Sird07 · radar y posts ES/EN" y comprueba que el texto guardado en la tarea sea
   idéntico al que probaste. Mientras no cambie ese commit, la tarea sigue con la versión anterior.

No contienen claves ni datos privados: solo leen endpoints públicos de Binance. La clave
de publicación vive como secreto del entorno de la tarea, nunca en este repositorio.
