# x/ · versión para X (@CryptoSird07)

Piezas de la tarea programada "X CryptoSird07 · versión corta de Square". No cambian nada de lo que usa la tarea de Square:
esa tarea fija su propio commit y solo copia los `.py` de la raíz.

| Archivo | Qué hace |
|---|---|
| `inicio_x.py` | Portero. Corre `inicio.py`, busca el post de Square de la franja de esta hora (13, 15, 19, 21 o 23 h de Colombia, de hace 90 minutos o menos), deja `fuente.json` y muestra el umbral que leyó (línea `UMBRAL:`). Códigos: 0 = ADAPTAR, 3 = NADA, 1 = falló. |
| `control_x.py` | Control antes de publicar: 280 caracteres como los cuenta X, un solo $BTC, sin enlaces, hashtags, cuentas ni emojis, sin consejo financiero, sin mencionar Binance Square, mismo sesgo y mismo umbral que el post de Square, 5 cifras distintas como máximo y cada una con su origen (`datos.json` o el post de Square). Códigos: 0 = PASA, 2 = NO PASA. |
| `marca_x.py` | Gráficas para X: se importa antes de `formatos`. Pasa el pie de fuentes a la derecha y reserva la esquina inferior izquierda, donde X pone el botón ALT. |
| `prueba_x.py` | 73 casos de `control_x.py` y 5 de cómo lee `inicio_x.py` el umbral, sin red. |

## Formatos de gráfica en X (24-dic-2026)
- F1 y F7: libres del botón ALT en computador y en celular (el tamaño en celular es una estimación).
- F2, F3, F4, F5, F9, F10, F12 y F13: libres en computador; en celular el botón puede tapar la primera fecha.
- F11: solo con 2 hitos (el tercero queda debajo del botón). Si las barras son partes de un total (16 de 18, 72 %), va con
  `proporcion=True` y cada valor como `(parte, total)`: `("Both down", (16, 18), "16 of 18")`.
- F6 y F8: `marca_x.py` los rechaza.

## Cambio del 26-dic-2026 (`inicio_x.py` v2 y `control_x.py` v2)
El umbral:
- `inicio_x.py` lee también los que llevan etiqueta ("◆ Umbral para sesgo alcista: …", "◆ Umbral para hablar de rally: …").
  Antes `umbral` quedaba en null y el control rechazaba el umbral correcto.
- Si el de Square dice "fuera de ese rango", aquí vale "sobre $50.705 o bajo $49.100", con los dos precios y cada uno en su lado.
  El rango sale del último "entre $A y $B" del post; si el post no lo escribe así, el control pasa con un AVISO para revisarlo.
- "Por encima de" y "por debajo de" se leen como "sobre" y "bajo".
- Si no lleva precio, tiene que decir en la misma línea qué pasa si se cumple ("…, cambia mi lectura"). Un monto ("$80 millones")
  no es un precio.
- El sesgo que nombra un umbral ("para sesgo alcista") ya no se toma por el del post, pero tiene que estar en el umbral de Square.
- "El umbral del viernes aguantó: …" se compara con lo que dice Square de ese umbral, no con el vigente.

Las cifras:
- Máximo 5 distintas en el post. No cuentan fechas, años, horas, plazos ("30 días") ni nombres ("S&P 500"), y repetir una no suma.
  El origen se sigue pidiendo para todas, también para los años y los días.
- El signo menos "−" (U+2212) ya no cuenta como emoji, aunque X lo pesa como 2 caracteres. Un signo pegado a una cifra tiene que
  ser el de `datos.json`.

Para tener en cuenta: un número con unidad de tiempo siempre se toma por un plazo, aunque sea un conteo ("108 semanas en verde"),
así que el máximo de 5 no lo ve.

## Límites declarados a X
Máximo 8 posts al día; nada de respuestas, likes ni seguimientos automáticos.

## Para cambiar algo
Edita aquí, corre `python3 x/prueba_x.py`, sube el commit y cambia el commit fijo en las instrucciones de la tarea de X.
No borres la rama mientras la tarea use un commit que solo está en ella.
