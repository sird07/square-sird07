# square-sird07

Scripts de la tarea programada que publica en Binance Square con la cuenta Sird07.
La tarea los descarga en cada corrida fijando un commit exacto, así que un cambio aquí
no afecta a la tarea hasta que su prompt apunte al commit nuevo.

| Archivo | Qué hace |
|---|---|
| `inicio.py` | Lee el perfil público de Sird07, arma `memoria.json` (14 días de publicaciones, vistas, likes, comentarios, interacción por cada 1.000 vistas y su versión real, sin el primer like, encuestas, invitaciones y a quién le toca hoy, banda de largo, etiqueta y línea de la lectura) y da el VEREDICTO de la corrida, a cualquier hora. |
| `datos.py` | PASOS 1 y 2 en un solo comando (5 segundos): baja las velas de BTCUSDT, el precio, los futuros y el Fear & Greed; comprueba la frescura y la segunda fuente de precio (compuertas 1 y 2); calcula los indicadores con una segunda pasada independiente, el ciclo, los niveles clave y los DESDE CUÁNDO; y marca la elegibilidad de los temas que salen solo de datos (T2, T4, T5, T9, T10 d y T11). Deja `datos.json` y `velas.json`. Uso: `python3 datos.py [ETH|SOL|XRP]`; `python3 datos.py --ticker` solo lee el precio, para el momento de publicar. |
| `radar.py` | Lee Binance News y deja en `radar.json` las notas de BTC de las últimas N horas. Uso: `python3 radar.py 24`. |
| `marcador.py` | En el cierre de las 19 h (hora Colombia), compara el umbral del cierre anterior con la vela diaria de Binance y deja en `marcador.json` la línea del marcador, el resumen de la semana y el resultado de la encuesta. |
| `control.py` | Control del texto antes de publicar: políticas de Square, voz Sird07 (v2: tope de cifras, frase al lector, lente y gancho; desde el 27-dic-2026, sesgo solo en el cierre y en las alertas y veredicto sin molde en las demás, frase al lector sin repetir "Si compraste…" y título del artículo sin nivel de precio), hashtags, monedas, invitación a seguir por turno, variedad de largo y etiqueta, y marcador. Uso: `python3 control.py post` o `python3 control.py articulo`. |
| `vecinos.py` | Para el aviso del cierre: lista hasta 6 publicaciones ajenas sobre Bitcoin de las últimas 6 horas (solo en español, 40 vistas o más) a las que Samir puede dejar un comentario escrito por él. Solo lee; no comenta ni publica. Uso: `python3 vecinos.py [minutos] [vistas]`. |
| `marca.py` | Identidad visual de las gráficas: papel, sello Sird07, tipografías, marcadores ▲ ◆ ▼ y una revisión que no deja guardar una imagen con textos encimados, cortados o en la esquina de la marca de agua de Square. |
| `formatos.py` | Los 13 formatos de gráfica (F1 a F13) como funciones sobre `marca.py`: reciben la serie, el título, las fuentes y los datos del formato, leen `velas.json` (lo deja `datos.py`) y guardan `grafica.png` ya revisada. F11 compara cantidades o, con `proporcion=True`, partes de un total. Dibujar los 13 tarda menos de 5 segundos. Si un texto no cabe, la función lo dice. |
| `VOZ.md` | Guía de redacción de la voz Sird07. |
| `pruebas/` | `prueba_control.py` (58 casos de `control.py`), `prueba_formatos.py` (dibuja los 13 formatos con datos reales, F11 en sus dos modos, y mide sus barras), `prueba_salidas.py` (códigos de salida de `inicio.py` y `datos.py`, la comparación del ticker y, desde el 27-dic-2026, la interacción real, la invitación por día y el veredicto a las 24 horas) y `prueba_alertas_x.py` (18 casos, sin red: la tarea de X no toma una alerta por el post de una franja y acepta un post de Square sin sesgo). No publican nada y salen con 1 si algo falla. |
| `fuentes/` | Bricolage Grotesque (instancias fijas, renombradas "Bricolage Sird07") e IBM Plex Mono, ambas con licencia SIL Open Font License 1.1 (textos en `fuentes/OFL-*.txt`). |
| `vigia/vigia.py` y `.github/workflows/vigia.yml` | Vigía fuera de Claude: GitHub Actions lee el perfil público cada 30 minutos (de 19:25 a 06:55 UTC) y abre el issue "Franja perdida: <franja> <fecha>" si una franja lleva 80 minutos sin salir. No publica nada ni usa claves. |

## Parrilla y horario (desde el 20-dic-2026)
- Franjas, hora Colombia: 13 h noticia, 15 h pulso, 19 h cierre, 21 h futuros y 23 h previa. La de las 17 h se movió a las 23 h:
  en una muestra de 5.506 posts, publicar de 16:00 a 18:59 rinde x0,76 y de 19:00 a 23:59, entre x1,12 y x1,31.
- Desde el 27-dic-2026 la tarea corre 24 veces al día, a las :45 de cada hora (`CRON_TZ=America/Bogota 45 * * * *`): las de las 12, 14, 18, 20 y 22 publican la parrilla,
  la siguiente a cada una recupera la franja o alerta, y las otras 14 solo miran si hay una alerta mayor (casi siempre terminan en SILENCIO tras un comando).
  Del 20 al 27-dic corrió 10 veces al día (12, 13, 14, 15 y 18 a 23 h).
- `inicio.py` usa el "día operativo": lo publicado entre las 00:00 y las 00:40 cuenta como la previa del día anterior.
- Alertas: solo disparadores mayores (4 % en 1 h o 6 % en 4 h; mínimo del ciclo, máximo o mínimo de 30 días o múltiplo de $10.000;
  12 % en ETH, SOL o XRP; CPI, empleo y FOMC; noticia mayor confirmada).
- Segunda fuente de precio: Coinbase, respaldo CoinGecko y, si la red del entorno las bloquea, el índice de precio de los futuros de Binance.
  El 20-dic-2026 la red bloqueaba `api.exchange.coinbase.com` y `api.coingecko.com`: sin ese tercer respaldo la compuerta 2 no se cumple
  y la tarea pide aprobación en vez de publicar.

## Cambios del 22-dic-2026 (correcciones del análisis del 21-dic)
- Códigos de salida. `inicio.py`: 0 con PARRILLA, RECUPERAR, REVISAR y SILENCIO; 3 con NO PUBLIQUES; cualquier otro código
  significa que el script falló y no hay veredicto. `datos.py`: 0 si se puede seguir, 1 si Binance no respondió y 2 si dice
  NO PUBLIQUES. El código frena un comando encadenado con `&&`, pero no reemplaza leer 'franjas de hoy' antes de publicar:
  el 3 solo cubre una publicación de hace menos de 25 minutos o la franja ya publicada en su propia hora.
- `datos.py --ticker [precio]` ya compara (compuerta 1 al publicar): el precio de ahora contra el de `datos.json`, o contra el
  que se le pase, a ±0,5 % y en el mismo día UTC. Sin `datos.json` no da el visto bueno. Su OK es solo de BTC y de esa compuerta.
- `datos.py` pide 1.000 velas semanales: con 500, la serie dejaba de empezar en 2017 desde marzo de 2027.
- `inicio.py` (v6): `get()` reintenta 3 veces; las referencias de interacción pasan a 25 % de publicaciones con alguna
  interacción y 1,5 interacciones por cada 1.000 vistas (cuentas de 0 a 100 seguidores en la muestra del 21-dic-2026, de 8.707
  posts; antes 39 % y 4,6); y `alertas_hoy` cuenta las alertas del día (antes ninguna hora de corrida podía recibir la etiqueta
  "alerta" y el tope de 3 alertas no se podía contar).
- `vecinos.py` (v2): 6 horas, 40 vistas y solo español (campo `detectedLanguage` de Square). El aviso del cierre ya no lleva
  comentarios redactados: lleva el enlace y un dato, y Samir escribe el comentario con sus palabras.
- Invitación general del balance: "El lunes a las 00:00 UTC hago el balance de la semana con estos niveles. Si te interesa,
  sígueme." El cierre semanal sale el domingo a las 19 h de Colombia, que en UTC ya es lunes. Cambia en `VOZ.md` y en `control.py`.
- Pruebas: `pruebas/prueba_salidas.py` y dos casos más en `prueba_control.py`. Dos casos de `prueba_control.py` ("ejemplo +
  invitación del pulso" e "invitación general repetida") dependen de las invitaciones de las 5 publicaciones reales más
  recientes y pueden salir MAL sin que haya un error en `control.py`.
- La tarea se llama ahora "Square Sird07 · radar y posts" (publica solo en español desde el 10-dic-2026).

## Cambio del 23-dic-2026 (UTC): `inicio.py` v7 conserva su código si le recortan la salida
- Qué pasaba: en las corridas del 22-dic de las 12:45 y las 18:45 (hora Colombia), la comprobación de duplicados se hizo con
  `python3 inicio.py | head -3`. `head` cerró la tubería al leer la tercera línea, `inicio.py` falló al seguir imprimiendo
  (tubería rota) y salió con código 1, aunque `memoria.json` y el veredicto estaban bien. La corrida lo notó y repitió la
  comprobación completa: no hubo riesgo, pero costó un paso de más en cada publicación.
- Qué cambia: si quien lee corta la salida después de la línea del VEREDICTO, `inicio.py` descarta lo que falte por imprimir
  y sale con el código del veredicto (0, o 3 con NO PUBLIQUES). Con la salida completa no cambia nada: mismo texto, mismo
  `memoria.json` y mismos códigos que la v6 (comparado en 16 horas simuladas, con los cinco veredictos).
- Si la salida se cierra antes de que salga la línea del VEREDICTO (`| true`, `| head -0`), nadie leyó el veredicto y
  sigue sin haber código 0: sale con 1 y un aviso de una línea (antes, con 1 o 120 y un error de tubería rota). Con
  NO PUBLIQUES ahora conserva su 3 (antes, 1 o 120).
- Qué sigue igual: si Square no responde, el script falla con código 1. Y el código 0 no reemplaza la lectura del
  veredicto y de 'franjas de hoy'.
- `memoria.json` se cierra ahora de forma explícita antes de imprimir. Antes, si el disco se llenaba al final de la
  escritura, el script daba el veredicto con el archivo incompleto; ahora falla con código 1 y sin veredicto.
- Dato del entorno: el contenedor de estas sesiones trae `PYTHONUNBUFFERED=1` (Python escribe sin búfer; comprobado en una
  sesión de trabajo, no dentro de una corrida de la tarea). En ese modo la v6 falló 15 de 15 veces con `| head -3` cuando el
  veredicto traía el detalle (PARRILLA, RECUPERAR o REVISAR), y ninguna con búfer. Para reproducirlo: `python3 -u inicio.py | head -3`.
- `datos.py` no cambia. Imprime poco y de una vez, así que con `| head` suele conservar su código (16 de 16 en una serie
  de prueba y 36 de 40 en otra), pero no está garantizado: en las otras 4, y siempre que nadie lee su salida, termina con
  código 141 (señal SIGPIPE) y sin mensaje. En las corridas revisadas la tarea lo corrió directo o hacia un archivo, nunca con `| head`.
- Pruebas: `pruebas/prueba_salidas.py` suma 26 casos (una hora con NO PUBLIQUES forzado y la salida recortada tras 0, 1 y 3
  líneas, sin búfer y con búfer); pasa 49 de 49.

## Cambio del 26-dic-2026: F11 tiene un modo para proporciones (`formatos.py` v2)
- Qué pasaba: el largo de cada barra es 676 px × |valor| / máximo, así que la mayor siempre llena el ancho. Con cantidades está
  bien ($125 millones frente a $18 millones); con proporciones engañaba: 16 de 18 y 72 % se veían como 100 %.
- Qué cambia: con `proporcion=True` cada barra va sobre una pista visible, que es el 100 %, y el valor se da como `(parte, total)`:
  `barras=[("Both down", (16, 18), "16 of 18"), ("Both up", (6, 12), "6 of 12")], proporcion=True`. Un 72 % es `(72, 100)`.
  Si el valor llega suelto (72 o 0.72), o la parte pasa del total, la función se detiene y lo dice.
- Cuándo va: cuando las barras son partes de un total (un porcentaje, "16 of 18"). Para montos sigue el modo de siempre.
- Qué sigue igual: sin `proporcion=True` la imagen es la misma, píxel a píxel (6 imágenes, de Square y de X, comparadas en
  6 versiones de matplotlib, de la 3.9.4 a la 3.11.2).
- Pruebas: `pruebas/prueba_formatos.py` dibuja F11 en los dos modos, mide las barras en píxeles y le da valores malos. Ahora
  sale con 1 si algo falla.
- Falla conocida, anterior a este cambio y sin corregir: en un Mac, ninguna de esas 6 versiones de matplotlib pasa los 14 dibujos.
  Con la 3.11 no pasa F6 ("ALL-TIME HIGH" queda pegado al borde) y con la 3.9 y la 3.10 no pasa F11 con una cifra grande como
  `$192M` (queda a menos de 5 px de la línea de abajo). En la nube no se ha comprobado: allá la tarea instala matplotlib con
  `pip`, sin fijar la versión.
- Los cambios del mismo día en `x/` están en `x/LEEME.md`.

## Cambios del 27-dic-2026 (revisión del 27-dic)
Cinco ajustes que salen de comparar la semana del 20 al 27-dic con cuentas de control. Scripts: `inicio.py` v8, `control.py` v6 (la v5 duró dos horas: ver el punto 6), `VOZ.md`.
Los archivos de `x/` no cambian y la tarea de X sigue en su commit (`c15fb32`).

1. Alertas las 24 horas. Solo cambia el horario de la tarea (arriba). Motivo: del 20 al 27-dic hubo 7 disparos de alerta mayor y no
   salió ninguna alerta; 5 cayeron en horas sin corrida. `inicio.py` ya daba veredicto a cualquier hora (REVISAR o SILENCIO fuera de
   la parrilla). Comprobado con `pruebas/prueba_alertas_x.py`: una alerta de las horas nuevas se publica fuera de la ventana de toda
   franja (queda como "alerta"), y `x/inicio_x.py` solo toma el primer post con la etiqueta de su franja. Límite que ya existía: una
   alerta publicada 55 minutos o más después de arrancar su corrida (12:40, 18:40…) cae en la ventana de la franja siguiente y pasa
   por su post, igual que una alerta que gana la franja en una corrida de la parrilla.
   Ojo con el consumo: 24 corridas al día con Fable 5.2 es la combinación que agotó el límite de uso entre el 18 y el 20-dic.
2. El sesgo, una vez al día. "sesgo alcista|bajista|neutral" va solo en el cierre y en las alertas (franja `cierre` o `alerta` de
   `historia.json`). En las demás, la `respuesta` es un veredicto: una sola frase, con su etiqueta, sin la palabra "sesgo" y con una
   cifra, que toma postura sobre lo que pasó (ver el punto 6: no tiene molde). `control.py` exige el sesgo o lo rechaza según la
   franja. Motivo: 30 de 37 publicaciones dijeron "sesgo neutral", las últimas 21 seguidas, en una semana en que BTC subió 6,1 %.
   Para la tarea de X: un post con veredicto llega con `sesgo` en null; `x/control_x.py` pasa la versión corta que no nombra un sesgo
   y rechaza la que lo inventa. Las instrucciones de la tarea de X todavía hablan de "la línea del sesgo": conviene ajustarlas.
3. Artículos con postura en el título: toma postura contra lo que la mayoría espera y no reporta un nivel (`control.py` rechaza un
   "$" con cifra en el título). Funcionaron "42 días de miedo extremo no le deben un rebote a Bitcoin" (3.755 vistas) y "Bitcoin
   cortó 9 semanas rojas. En 2022, eso no fue el piso." (548); no funcionó "Bitcoin cerró la semana a $14 de su peor cierre semanal
   desde 2024" (111). El del domingo abre con la lectura de la semana en 2 o 3 frases, con la lente de psicología, y deja las cifras
   de la semana para después del mapa.
4. Interacción sin el primer like. `inicio.py` calcula la interacción real de cada publicación (comentarios + compartidos + citas +
   likes por encima del primero): `interaccion_real` e `interaccion_real_1000` por publicación; en `aprendizaje`,
   `pct_con_interaccion_real_7d` e `interaccion_real_7d`, y `top_interaccion` se ordena por ella. El aviso del cierre dice
   "con interacción real: X %". Las publicaciones sin moneda (`$BTC` o, en la alerta de otra moneda, `$ETH`, `$SOL` o `$XRP`) son las
   que Samir hace a mano: llevan `manual: true` y quedan fuera del aprendizaje (`sin_moneda_fuera` dice cuántas). Motivo: 27 de 37
   publicaciones tenían exactamente 1 like, sin relación con sus vistas; el indicador marcaba 87,9 % y la interacción real era 13,5 %.
5. Invitación en días alternos, también en el cierre, hasta el 10-ene-2027: días pares del año, en cierre, noticia y futuros; impares,
   en pulso y previa (del 28-dic al 10-ene son 7 y 7). Después vuelve la regla anterior (el cierre siempre y otras dos, que rotan).
   `aprendizaje.invitacion_por_franja` trae la mediana de vistas y el n, con y sin invitación, de cada franja. Motivo: del 20 al 26-dic,
   dentro de una misma franja, las publicaciones con invitación tuvieron 32 % menos vistas (11 frente a 13; indicio, no prueba).

6. Redacción sin moldes (ajuste de la misma noche, `control.py` v6). La v5 exigía que el veredicto tuviera la forma "es X, no Y":
   en 4 de cada 5 publicaciones habría salido la misma construcción, es decir, otra muletilla en lugar de "sesgo neutral". Ahora el
   veredicto se escribe con cualquier construcción (`VOZ.md`, regla 3, trae cinco formas de ejemplo); el contraste "es X, no Y" es
   una más y no va en dos publicaciones seguidas, y el veredicto no arranca con la misma palabra clave que alguno de los 5
   anteriores. Y la frase al lector no lleva "Si compraste…" si ya salió en alguna de las 2 publicaciones anteriores (`VOZ.md`,
   regla 2). Medido en los 36 posts de la tarea del 20 al 27-dic: 30 decían "sesgo neutral", 17 "Si compraste…" y 9 "vas X % abajo";
   los 36 llevan etiqueta y la línea "◆ Umbral", que son la firma de Sird07 y se quedan. `inicio.py` no cambia.

En las instrucciones de la tarea, el catálogo de gráficas (F1 a F13) quedó en lo que no trae la ayuda de `formatos.py`
(`python3 -c "import formatos as F; help(F)"`): la regla de F12 con T1. Siguen QUÉ FORMATO USAR y ROTACIÓN.

Línea base del 27-dic-2026: 32 seguidores; mediana de 245 vistas (publicaciones con 48 horas o más); 2.018 vistas por día;
interacción real en 5 de 37 publicaciones. Próxima revisión: 10-ene-2027, con el mismo método (comparar contra cuentas de control
del feed de #Bitcoin con 5 o más publicaciones en cada semana).

## Estado de la tarea (27-dic-2026, 21:52 COL)
- Commit que usa la tarea de Square: `f21bfe9d40ba552fc193318bcee6af8afc30be04` (control v6 y VOZ con la redacción sin moldes; inicio v8 y los
  demás scripts, igual que en `26e1ebc`). Rama `claude/square-ajustes-27-dic`: no la borres mientras la tarea use ese commit.
  La tarea de X sigue en `c15fb32636ea340df0939148397d87bc53dbb29c`; no se tocó.
- Prompt: 64.392 bytes (límite 65.536; quedan 1.144), sha256 `8112fc9269ac92494fb3966f1c6ec3b5d027bbad2b85a3772fee486a087cc953`.
  Cambian 4 líneas frente al de las 20:58: el commit, el veredicto sin molde, la frase al lector sin repetir "Si compraste…" (con la regla
  SIN MULETILLAS) y el encargo del verificador.
- Modelo (Fable 5.2) y horario (`CRON_TZ=America/Bogota 45 * * * *`), sin cambio.
- Comprobado antes de actualizar: `prueba_control.py` 58 de 58, `prueba_formatos.py` 14 de 14 y 12 de 12, `prueba_salidas.py` 90 de 90,
  `x/prueba_x.py` 73 de 73 y 5 de 5, `prueba_alertas_x.py` 18 de 18; un ensayo en seco de un pulso con las reglas nuevas frente a las
  publicaciones reales (el control rechazó repetir la banda del post anterior y pasó al corregirla), sin publicar; y la línea del INICIO
  corrida tal cual en una carpeta limpia. Después, el prompt guardado resultó idéntico, byte por byte, al archivo probado.
- Para revertir hay dos niveles, y en ninguno hay que tocar este repositorio:
  1. Solo la redacción sin moldes: el prompt de las 20:58 (63.937 bytes, sha256 `3c773e9e…5bac1`, fija `26e1ebc`).
  2. Todo lo del 27-dic: el prompt original (64.782 bytes, sha256 `092d4111…5cafd5`, fija `c15fb32`) y el horario anterior
     (`CRON_TZ=America/Bogota 45 12,13,14,15,18,19,20,21,22,23 * * *`).
  Samir tiene los dos archivos (`prompt_square_respaldo_27dic2026_2058.txt` y `prompt_square_respaldo_27dic2026.txt`).

## Estado de la tarea (27-dic-2026, 20:58 COL; vigente hasta las 21:52)
- Commit que usa la tarea de Square: `26e1ebc1fb3ebeb8300804bf81313c6f9e66bd68` (inicio v8, control v5, VOZ con los ajustes del 27-dic; datos, formatos,
  marcador, radar y vecinos sin cambio). Está en la rama `claude/square-ajustes-27-dic`, no en `main`: no la borres mientras la tarea use ese commit.
  La tarea de X sigue en `c15fb32636ea340df0939148397d87bc53dbb29c` (rama `claude/x-correcciones-26-dic`); no se tocó.
- Prompt: 63.937 bytes (límite 65.536; quedan 1.599), sha256 `3c773e9e6283a93c22723ed9526c976554fa7cb6b4e3d1dd32dd7ee30895bac1`.
  El anterior, de 64.782 bytes (sha256 `092d4111f0bd850d8bb55b6f1cae9269889c5f77659cb5a65f624810615cafd5`), usaba el commit `c15fb32`.
- Modelo: Fable 5.2 (sin cambio). Horario: `CRON_TZ=America/Bogota 45 * * * *` (24 corridas al día); el anterior era
  `CRON_TZ=America/Bogota 45 12,13,14,15,18,19,20,21,22,23 * * *`.
- Comprobado antes de actualizar la tarea: `prueba_control.py` 50 de 50, `prueba_formatos.py` 14 de 14 y 12 de 12, `prueba_salidas.py` 90 de 90,
  `x/prueba_x.py` 73 de 73 y 5 de 5, y `prueba_alertas_x.py` 18 de 18; un ensayo en seco de un pulso (T5, con veredicto y F12) y de un cierre
  (con sesgo, marcador, umbral fijo, sin invitación por ser día impar, y F5) hasta el ticker y el NO DUPLICAR, sin publicar; y la línea del INICIO
  del prompt corrida tal cual en una carpeta limpia. Los ensayos no leyeron los temas populares ni lanzaron el verificador independiente, y no
  se ensayó un artículo completo (sus reglas nuevas están en `prueba_control.py`).
- Después de actualizar, el prompt guardado en la tarea resultó idéntico, byte por byte, al archivo probado (en la respuesta de la actualización y
  en una lectura aparte de la tarea).
- Para revertir: actualizar la tarea con el prompt anterior (Samir tiene el archivo `prompt_square_respaldo_27dic2026.txt`) y el horario anterior.
  Ese prompt ya fija `c15fb32`, así que no hay que cambiar nada en este repositorio.

## Estado de la tarea (20-dic-2026, 13:03 COL)
- Commit que usa la tarea: `9f5e24f1548f35ffaf9959088b911d39cce74f74` (inicio v5, control v4, datos v1, formatos v1, vecinos v1, VOZ v2).
- Prompt: 63.132 bytes (límite 65.536). El anterior a este, de 62.204 bytes, usaba el commit `6689d43`.
- Modelo: Opus 5.5. Horario: 10 corridas al día (12:45, 13:45, 14:45, 15:45, 18:45, 19:45, 20:45, 21:45, 22:45 y 23:45, hora Colombia).
- Primera corrida real tras los cambios de horario y modelo: franja de las 13 h del 20-dic, publicada a las 12:56:52 COL, 11 minutos después de arrancar.
- Primeras corridas reales con este prompt (20-dic): pulso de las 15 h, publicado a las 14:55:04 COL, 9 minutos después de arrancar (meta: 10), con el sesgo, la frase al lector y la lente de psicología; artículo semanal de las 19 h, publicado a las 19:04:31 COL, 4 minutos después del cierre diario.
- Comprobación independiente del 20-dic: las 12 cifras del pulso y más de 40 del artículo (semana, medias, RSI, ATR, diciembres desde 2017 y el estudio de las rachas de miedo) coinciden con cuentas propias sobre las velas de Binance.
- Línea base del 20-dic para medir los cambios: 28 seguidores, base de 160 vistas por publicación y 14 % de publicaciones con alguna interacción en 7 días (referencia: 39 %).
- En el feed de Square, la portada de un artículo se recorta a su mitad superior: el título y las cifras de F5 quedan a la vista; la minigráfica, no.
- El 20-dic la segunda fuente de precio volvió a ser Coinbase.

## Caída del 18 al 20-dic-2026
La tarea dejó de publicar porque se agotó el límite de uso de la cuenta: corría con Fable 5.2, que cuesta el doble por token que Opus 5.5
y tiene su propio tope semanal. No fue un fallo de los scripts ni de la red. Lo que baja el consumo: 10 corridas al día en vez de 24,
`datos.py` y `formatos.py` (menos trabajo por corrida) y el modelo de la tarea: el 20-dic-2026 Samir pidió pasarla a Opus 5.5
(`claude-opus-5-5`). El modelo solo se cambia si él lo pide. El verificador independiente de cada corrida sigue en Sonnet (lo fija el prompt).

## Voz v2 (20-dic-2026)
Las reglas están en `VOZ.md` y `control.py` las exige. El post declara en `historia.json` tres claves nuevas:
`al_lector` (la frase que le habla de tú al lector), `lente` (`"psicologia"`, `"operaciones"` o `null`) y `frase_lente`.
- Máximo 12 cifras en el texto corrido (sin contar el mapa ▲ ◆ ▼, el marcador, la invitación, fechas ni horas)
  y 5 niveles de precio distintos (6 en el cierre). El artículo no tiene tope.
- La `respuesta` dice "sesgo alcista", "sesgo bajista" o "sesgo neutral" solo en el cierre y en las alertas; en las demás es un veredicto
  sin molde (cambios del 27-dic-2026). Una sola expresión de duda por post.
- Lente de psicología en el pulso, el cierre y los futuros; la de operaciones, solo en la noticia.
- El gancho trae una cifra o un DESDE CUÁNDO.
- Invitación a seguir: `inicio.py` deja en `memoria.json` quién la lleva hoy (`invitacion_toca`: hasta el 10-ene-2027, días alternos,
  también en el cierre; después, el cierre y otras dos franjas, que rotan por día, y el miércoles la del artículo de las 21 h)
  y cuáles no repetir (`invitaciones_recientes`).
- Pruebas: `pruebas/prueba_control.py` arma 58 casos (en una carpeta vacía: `cp ../*.py . && python3 inicio.py >/dev/null; python3 ../pruebas/prueba_control.py`); el ejemplo de `VOZ.md` debe pasar tal cual.

Son criterio de redacción, no un resultado medido: en los posts de Sird07 las vistas no dependen de cuántas cifras llevan.
Lo que sí salió de la muestra de 5.506 posts: hablarle al lector sube la interacción (59 % frente a 43 %).

## Cómo la usa la tarea
Cada corrida de la tarea es una sesión nueva que empieza por esta línea de sus instrucciones
(paso INICIO), con el commit fijado:

    git clone -q https://github.com/sird07/square-sird07 scripts && git -C scripts checkout -q <commit> && cp scripts/*.py . && python3 inicio.py

Los `.py` quedan en la carpeta de trabajo; `fuentes/` y `VOZ.md` se leen desde `scripts/`
(`marca.py` busca las fuentes ahí solo).

## Para cambiar algo (también desde un chat nuevo)
1. Edita y prueba aquí: `datos.py` contra las referencias de ciclo del prompt (2018: -83 % en 364 días; 2022: -77 % en 378; actual: máximo de cierre 124.658,54 el 6-oct-2025)
   y contra un cálculo aparte de sus indicadores, `formatos.py` con `pruebas/prueba_formatos.py` (los 14 dibujos y las 12 comprobaciones de F11 deben pasar, salvo la falla anotada en el cambio del 26-dic; mira las imágenes), `control.py` con posts de ejemplo, `marca.py` con `M.guardar()`
   (debe decir OK), `marcador.py` con `MARCADOR_AHORA=<fecha ISO en UTC>`, `inicio.py`
   con `SQUARE_AHORA=<fecha ISO en hora Colombia>` y comparando su `memoria.json` con la versión
   anterior, lo que lee la tarea de X con `python3 pruebas/prueba_alertas_x.py` y `python3 x/prueba_x.py`, y el vigía con `VIGIA_AHORA=<fecha ISO en hora Colombia> python3 vigia/vigia.py --seco`.
2. Haz commit y push.
3. Cambia el commit en la línea del INICIO de las instrucciones de la tarea
   "Square Sird07 · radar y posts" y comprueba que el texto guardado en la tarea sea
   idéntico al que probaste. Mientras no cambie ese commit, la tarea sigue con la versión anterior.

No contienen claves ni datos privados: solo leen endpoints públicos de Binance. La clave
de publicación vive como secreto del entorno de la tarea, nunca en este repositorio.
