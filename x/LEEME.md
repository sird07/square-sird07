# x/ · versión para X (@CryptoSird07)

Piezas de la tarea programada "X CryptoSird07 · versión corta de Square". No cambian nada de lo que usa la tarea de Square:
esa tarea fija su propio commit y solo copia los `.py` de la raíz.

| Archivo | Qué hace |
|---|---|
| `inicio_x.py` | Portero. Corre `inicio.py`, busca el post de Square de la franja de esta hora (13, 15, 19, 21 o 23 h de Colombia, de hace 90 minutos o menos) y deja `fuente.json`. Códigos: 0 = ADAPTAR, 3 = NADA, 1 = falló. |
| `control_x.py` | Control antes de publicar: 280 caracteres como los cuenta X, un solo $BTC, sin enlaces, hashtags, cuentas ni emojis, sin consejo financiero, sin mencionar Binance Square, mismo sesgo y mismo umbral que el post de Square, y cada cifra con su origen (`datos.json` o el post de Square). Códigos: 0 = PASA, 2 = NO PASA. |
| `marca_x.py` | Gráficas para X: se importa antes de `formatos`. Pasa el pie de fuentes a la derecha y reserva la esquina inferior izquierda, donde X pone el botón ALT. |
| `prueba_x.py` | 33 casos de `control_x.py`, sin red. |

## Formatos de gráfica en X (24-dic-2026)
- F1 y F7: libres del botón ALT en computador y en celular (el tamaño en celular es una estimación).
- F2, F3, F4, F5, F9, F10, F12 y F13: libres en computador; en celular el botón puede tapar la primera fecha.
- F11: solo con 2 hitos (el tercero queda debajo del botón). F6 y F8: `marca_x.py` los rechaza.

## Límites declarados a X
Máximo 8 posts al día; nada de respuestas, likes ni seguimientos automáticos.

## Para cambiar algo
Edita aquí, corre `python3 x/prueba_x.py`, sube el commit y cambia el commit fijo en las instrucciones de la tarea de X.
No borres la rama mientras la tarea use un commit que solo está en ella.
