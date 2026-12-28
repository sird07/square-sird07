# Pruebas de control.py v6: el ejemplo de VOZ.md debe pasar y cada regla nueva debe fallar cuando se incumple.
# Uso (en una carpeta vacía): cp ../*.py . && python3 inicio.py >/dev/null; python3 ../pruebas/prueba_control.py
#   (con ';' y no '&&': inicio.py v6 sale con 3 cuando su veredicto es NO PUBLIQUES, y la prueba corre igual)
# No publica nada: solo corre control.py sobre textos de ejemplo. Los casos del artículo usan el del 18-dic-2026 si sigue en memoria.json.
import json, subprocess, re, sys, copy, os
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
voz=open(os.path.join(RAIZ,'VOZ.md'),encoding='utf-8').read()
ej=voz.split('no copies sus frases.\n')[1].split('\nEn su historia.json')[0].strip()
VER='son cortos que cierran, con 67 % del volumen habitual.'   # el veredicto del ejemplo de VOZ.md (v6: sin molde)
SES='sesgo neutral. Dos frenos y un empujón no confirman piso.'   # la respuesta con sesgo: solo en el cierre y en las alertas
H=dict(hipotesis='¿El rebote trae dinero nuevo?',respuesta=VER,
 evidencias=[dict(dato='interés abierto 24 h',valor='1,7 %',fuente='Binance'),dict(dato='volumen',valor='67 %',fuente='Binance'),dict(dato='cortos liquidados',valor='$192 millones',fuente='CoinGlass')],
 que_sigue='mapa',gancho=ej.split('\n')[0],titulo_imagen='Rebound without new money',tema_popular=None,franja='pulso',invitacion=False,marcador=None,
 al_lector='Si compraste en el rebote, hoy te acompañan cortos que cierran; todavía falta dinero nuevo.',lente='psicologia',
 frase_lente='Subir 6,7 % en un día da alivio, y el alivio se confunde fácil con confianza.')
M0=json.load(open('memoria.json',encoding='utf-8')); M0['ultima']={'banda':'larga','etiqueta':'Balance'}
# v5 y v6: las 5 publicaciones reales más recientes quedan sin invitación, línea de lectura ni "Si compraste…", para que ningún caso dependa de lo que
#     se publicó hoy; los casos que necesitan una invitación o un veredicto anterior lo ponen ellos (INVG y previo()).
INVG='Cada día a las 00:00 UTC publico el mapa del día. Si te sirve, sígueme.'
for q in [q for q in M0['publicaciones'] if q.get('franja')!='encuesta'][:5]:
    q['texto']='\n'.join(l for l in q['texto'].split('\n') if 'sígueme' not in l and not re.match(r'\s*(Diagnóstico|Lo que veo|Balance|Estado|Señal)\b',l) and not re.search(r'\bsi (compraste|entraste)\b',l,re.I))
M0['publicaciones'][0]['texto']+='\n'+INVG
json.dump({'x':1},open('datos.json','w'))
def corre(post,h,m,modo='post',titulo=None):
    open('post.txt','w',encoding='utf-8').write(post); json.dump(h,open('historia.json','w',encoding='utf-8'),ensure_ascii=False); json.dump(m,open('memoria.json','w',encoding='utf-8'),ensure_ascii=False)
    if titulo: open('titulo.txt','w',encoding='utf-8').write(titulo)
    r=subprocess.run([sys.executable,'control.py',modo],capture_output=True,text=True)
    o=r.stdout.strip().split('\n'); f=[l for l in o if l.startswith('FALLAS')]
    return (f[0] if f else 'ERROR: '+r.stderr[-300:]), o[0] if o else ''
TAGS='\n\n#Bitcoin #BTC '
def caso(nombre,post=None,h=None,m=None,espera=None,**k):
    f,linea=corre(post or ej+TAGS,h or H,m or M0,**k)
    ok=(f=="FALLAS: ninguna") if espera is None else (espera in f)
    print('OK ' if ok else 'MAL',nombre,'->',f[:230]); 
    if not ok or nombre.startswith('ejemplo'): print('    ',linea[-330:])
    return ok
R=[]
mA=copy.deepcopy(M0); mA['invitacion_toca']=['cierre','noticia','futuros']
mB=copy.deepcopy(M0); mB['invitacion_toca']=['cierre','pulso','previa']
R.append(caso('ejemplo de VOZ.md (día sin invitación en el pulso)',m=mA))
INVP='Cada día leo el pulso del precio con velas de 1 hora. Para verlo, sígueme.'
hI=dict(H,invitacion=True)
R.append(caso('ejemplo + invitación del pulso (día que le toca)',post=ej+'\n\n'+INVP+TAGS,h=hI,m=mB))
R.append(caso('le toca y no la lleva',m=mB,espera='hoy esta franja lleva UNA invitación'))
R.append(caso('no le toca y la lleva',post=ej+'\n\n'+INVP+TAGS,h=hI,m=mA,espera='hoy esta franja no lleva invitación'))
R.append(caso('invitación de otra franja',post=ej+'\n\nCada día dejo la agenda de las próximas 24 horas en UTC. Si te sirve, sígueme.'+TAGS,h=hI,m=mB,espera='esa invitación es de la franja previa'))
R.append(caso('invitación general repetida (está en las 5 anteriores)',post=ej+'\n\n'+INVG+TAGS,h=hI,m=mB,espera='repite la invitación'))
R.append(caso('invitación general nueva',post=ej+'\n\nCada jueves a las 02:00 UTC publico un artículo sobre la mente del trader. Si te interesa, sígueme.'+TAGS,h=hI,m=mB))
R.append(caso('invitación del balance con el día en UTC (lunes)',post=ej+'\n\nEl lunes a las 00:00 UTC hago el balance de la semana con estos niveles. Si te interesa, sígueme.'+TAGS,h=hI,m=mB))
R.append(caso('invitación del balance con la frase anterior (domingo)',post=ej+'\n\nEl domingo hago el balance de la semana con estos niveles. Si te interesa, sígueme.'+TAGS,h=hI,m=mB,espera='copiada tal cual'))
# --- v5: el sesgo va solo en el cierre y en las alertas; en las demás, el veredicto ---
def con(resp,post=None): return dict(post=(post or ej.replace(VER,resp))+TAGS,h=dict(H,respuesta=resp))
R.append(caso('pulso con "sesgo neutral" (ya no va)',**con(SES),m=mA,espera='va solo en el cierre y en las alertas'))
R.append(caso('pulso con el sesgo en otra línea',post=ej.replace('◆ Umbral: precio','◆ Umbral para sesgo alcista: precio')+TAGS,m=mA,espera='va solo en el cierre y en las alertas'))
R.append(caso('veredicto con la palabra sesgo',**con('es un sesgo de recencia, no una tendencia: el volumen va en 67 % de su promedio.'),m=mA,espera='no lleva la palabra "sesgo"'))
v='Es un rebote de cortos que cierran, no dinero nuevo: el volumen va en 67 % de su promedio.'
R.append(caso('veredicto sin etiqueta',**con(v,ej.replace('Estado: '+VER,v)),m=mA,espera='va con su etiqueta'))
R.append(caso('veredicto sin cifra',**con('es un rebote de cortos que cierran, no dinero nuevo.'),m=mA,espera='lleva una cifra'))
R.append(caso('veredicto sin contraste (v6: ya no hay molde)',**con('es un rebote de cortos que cierran, con 67 % del volumen habitual.'),m=mA))
R.append(caso('veredicto en dos frases',**con('es un rebote de cortos que cierran, no dinero nuevo. El volumen va en 67 % de su promedio.'),m=mA,espera='UNA sola frase'))
R.append(caso('veredicto con la forma "no es…: es…"',**con('no es dinero nuevo: es un rebote de cortos que cierran, con 67 % del volumen habitual.'),m=mA))
R.append(caso('veredicto con decimales y miles',**con('fue un susto de 2,4 %, no una ruptura: en 2 velas volvió sobre $45.000.'),m=mA))
def previo(linea,k=0,m=None):   # memoria en la que la publicación de k puestos atrás trae esa línea (0 = la anterior)
    m=copy.deepcopy(m or mA); m['publicaciones'][k]=dict(m['publicaciones'][k],texto='$BTC cae 3 %.\n\n'+linea+'\n\n#Bitcoin #BTC ',franja='noticia'); return m
CONTR='es un rebote con 67 % del volumen habitual, no dinero nuevo.'; ANT='Balance: es una pausa, no un giro: el volumen va en 58 % de su promedio.'; LIBRE='Balance: el techo aguantó 4 toques y ningún cierre pasó de $46.409.'
R.append(caso('veredicto que arranca con la palabra clave de una de las 5 anteriores',**con('es un rebote con 67 % del volumen habitual.'),m=previo('Balance: es un rebote sin volumen, no un giro: va en 58 % de su promedio. Lo demás es ruido.',3),espera='repite el de una de las 5'))
R.append(caso('v6: dos publicaciones seguidas con el contraste',**con(CONTR),m=previo(ANT),espera='dos publicaciones seguidas con el contraste'))
R.append(caso('v6: contraste después de un veredicto sin contraste',**con(CONTR),m=previo(LIBRE)))
R.append(caso('v6: contraste, con otro contraste dos publicaciones atrás',**con(CONTR),m=previo(ANT,1,previo(LIBRE))))
R.append(caso('v6: contraste después de un cierre con sesgo',**con(CONTR),m=previo('Estado: sesgo neutral mientras bitcoin no cierre un día sobre $50.000.')))
SIC='Si compraste arriba de $45.000, vas 2 % abajo.'; OTRA='Si miras solo el precio, ves un rebote de 6,7 %; todavía falta dinero nuevo.'
R.append(caso('v6: "Si compraste…" cuando salió en la publicación anterior',m=previo(SIC),espera='ya salió en una de las 2'))
R.append(caso('v6: "Si compraste…" cuando salió dos publicaciones atrás',m=previo(SIC,1),espera='ya salió en una de las 2'))
R.append(caso('v6: "Si compraste…" cuando salió tres publicaciones atrás',m=previo(SIC,2)))
R.append(caso('v6: otra frase al lector después de un "Si compraste…"',post=ej.replace(H['al_lector'],OTRA)+TAGS,h=dict(H,al_lector=OTRA),m=previo(SIC)))
R.append(caso('veredicto nuevo aunque repita el "qué no es"',m=previo('Balance: es una pausa, no dinero nuevo: el volumen va en 58 % de su promedio.')))
R.append(caso('veredicto nuevo tras una publicación con sesgo',m=previo('Balance: sesgo neutral. Es un rebote, no un giro.')))
R.append(caso('alerta con sesgo',post=ej.replace(VER,SES)+TAGS,h=dict(H,franja='alerta',respuesta=SES,lente=None,frase_lente=None),m=mA))
R.append(caso('alerta con veredicto en vez de sesgo',h=dict(H,franja='alerta',lente=None,frase_lente=None),m=mA,espera='no dice "sesgo alcista"'))
R.append(caso('sin al_lector',h={k:v for k,v in H.items() if k!='al_lector'},m=mA,espera='falta al_lector'))
R.append(caso('al_lector que no está en el post',h=dict(H,al_lector='Si compraste ayer, hoy ganas 3 %.'),m=mA,espera='falta al_lector'))
t3='Quien compró en el rebote va acompañado por cortos que cierran; falta dinero nuevo.'
R.append(caso('al_lector en tercera persona',post=ej.replace(H['al_lector'],t3)+TAGS,h=dict(H,al_lector=t3),m=mA,espera='no le habla de tú'))
tc='Si compraste en el rebote, vende antes del cierre.'
R.append(caso('al_lector con consejo',post=ej.replace(H['al_lector'],tc)+TAGS,h=dict(H,al_lector=tc),m=mA,espera='aconseja (P1)'))
R.append(caso('pulso sin lente de psicología',h=dict(H,lente=None,frase_lente=None),m=mA,espera='la lente es la de psicología'))
R.append(caso('lente de operaciones fuera de la noticia',h=dict(H,franja='previa',lente='operaciones'),m=mA,espera='solo va en la noticia'))
R.append(caso('frase_lente que no está',h=dict(H,frase_lente='El miedo manda.'),m=mA,espera='frase_lente no está'))
R.append(caso('dos expresiones de duda',post=ej.replace('rebote en prueba.','rebote sin confirmar, aún no hay piso.')+TAGS,m=mA,espera='más de una expresión de duda'))
muchas=ej.replace('Revisé tres señales:','Revisé tres señales: en 7 días sube 9,1 %, en 30 días cae 27,5 %, el RSI está en 41, el ATR en 5,2 % y el volumen de 24 horas fue de $31.000 millones, con 12 velas verdes de 16.')
R.append(caso('más de 12 cifras en la prosa',post=muchas+TAGS,m=mA,espera='cifras en el texto corrido'))
niv=ej.replace('rebote en prueba.','rebote en prueba, con $45.700 y $46.100 en medio.')
R.append(caso('más de 5 niveles',post=niv+TAGS,m=mA,espera='niveles de precio distintos'))
g='Los compradores de $BTC volvieron con urgencia, con poco tamaño.'
R.append(caso('gancho abstracto, sin cifra',post=ej.replace(ej.split('\n')[0],g)+TAGS,h=dict(H,gancho=g),m=mA,espera='el gancho no trae una cifra'))
g='$BTC tuvo su peor inicio de semana desde junio y las apuestas bajan.'
R.append(caso('gancho con DESDE CUÁNDO sin dígitos',post=ej.replace(ej.split('\n')[0],g)+TAGS,h=dict(H,gancho=g),m=mA))
R.append(caso('noticia con lente de operaciones',post=ej.replace(H['frase_lente'],'En operaciones, un servicio que vuelve a verde sin tráfico sigue en prueba.')+'\n\nCada día explico la noticia de Bitcoin que más pesa, con sus cifras. Si te sirve, sígueme.'+TAGS,h=dict(hI,franja='noticia',lente='operaciones',frase_lente='En operaciones, un servicio que vuelve a verde sin tráfico sigue en prueba.'),m=mA))
R.append(caso('alerta sin lente ni invitación',post=ej.replace(VER,SES)+TAGS,h=dict(H,franja='alerta',respuesta=SES,lente=None,frase_lente=None),m=mA))
print('RESULTADO:',sum(R),'de',len(R),'como se esperaba')

# ---- cierre con marcador (datos del 17-dic) y artículo real del 18-dic ----
print('--- cierre y artículo ---')
MARC='El umbral del miércoles aguantó: pedía no cerrar bajo $42.507 y cerró en $44.843.'
cierre='''$BTC llegó a $46.493 el jueves y cerró en $44.843: devolvió dos tercios de la subida.
Si compraste arriba de $45.000 durante la subida, el cierre te dejó otra vez en pérdida.

'''+MARC+'''

Bitcoin llegó a subir 5,6 % y terminó +1,8 %: primer día verde tras 4 rojos. En su última hora cayó 2 %, con 58 % más volumen que el promedio, según mis cuentas.

Balance: sesgo bajista mientras el cierre diario siga bajo $45.000. Un rebote que devuelve dos tercios en horas deja más miedo que el que había antes de subir.

▲ Cierre del viernes sobre $46.493: siguiente techo, cerca de $47.400.
◆ Entre $43.869 y $46.493: rango sin dirección.
▼ Cierre del viernes bajo $43.869: siguiente piso, cerca de $42.500.

◆ Umbral: si $BTC cierra el día sobre $46.493, cambio de lectura.
El sábado a las 00:00 UTC reviso si este umbral aguantó. Si quieres verlo, sígueme.
#Bitcoin #BTC '''
hc=dict(H,franja='cierre',gancho=cierre.split('\n')[0],respuesta='sesgo bajista mientras el cierre diario siga bajo $45.000.',invitacion=True,marcador=MARC,
 evidencias=[dict(dato='máximo',valor='$46.493',fuente='Binance'),dict(dato='cierre',valor='$44.843',fuente='Binance'),dict(dato='volumen última hora',valor='58 %',fuente='Binance')],
 al_lector='Si compraste arriba de $45.000 durante la subida, el cierre te dejó otra vez en pérdida.',frase_lente='Un rebote que devuelve dos tercios en horas deja más miedo que el que había antes de subir.')
json.dump(dict(linea=MARC,semana=None,encuesta=None),open('marcador.json','w',encoding='utf-8'),ensure_ascii=False)
mC=copy.deepcopy(M0); mC['ultima']={'banda':'larga','etiqueta':'Estado'}; mC['invitacion_toca']=['cierre','noticia','futuros']   # v5: día par, el cierre lleva invitación
R2=[caso('cierre v2 con marcador e invitación',post=cierre,h=hc,m=mC)]
R2.append(caso('cierre: marcador cambiado',post=cierre.replace('aguantó: pedía','se sostuvo: pedía'),h=hc,m=mC,espera='marcador'))
R2.append(caso('cierre con veredicto en vez de sesgo',post=cierre.replace('sesgo bajista mientras el cierre diario siga bajo $45.000.','es un rebote que devolvió dos tercios, no un cambio de tendencia: cerró en $44.843.'),h=dict(hc,respuesta='es un rebote que devolvió dos tercios, no un cambio de tendencia: cerró en $44.843.'),m=mC,espera='no dice "sesgo alcista"'))
mI=copy.deepcopy(mC); mI['invitacion_toca']=['pulso','previa']   # v5: día impar, el cierre va sin invitación
R2.append(caso('cierre en día impar, sin invitación',post=cierre.replace('El sábado a las 00:00 UTC reviso si este umbral aguantó. Si quieres verlo, sígueme.\n',''),h=dict(hc,invitacion=False),m=mI))
R2.append(caso('cierre en día impar con invitación',post=cierre,h=hc,m=mI,espera='hoy esta franja no lleva invitación'))
# artículo armado con el cierre de arriba y relleno (no depende de memoria.json): el título toma postura y no reporta un nivel
RELL=''.join('\n◆ SECCIÓN %s\n'%'ABCDE'[i]+' '.join(['El volumen manda cuando el precio duda, y esta semana el precio dudó en cada intento de subir.']*7)+'\n' for i in range(5))
artS=cierre.replace('\n◆ Umbral: si',RELL+'\n◆ Umbral: si'); TP='42 días de miedo extremo no le deben un rebote a Bitcoin'; TN='Bitcoin cerró la semana a $14 de su peor cierre semanal desde 2024'
R2.append(caso('artículo con título de postura',post=artS,h=dict(hc,gancho=TP),m=mC,modo='articulo',titulo=TP))
R2.append(caso('artículo con un nivel de precio en el título',post=artS,h=dict(hc,gancho=TN),m=mC,modo='articulo',titulo=TN,espera='reporta un nivel de precio'))
VW='es un rebote que devolvió dos tercios, no un cambio de tendencia: cerró en $44.843.'; mW0=copy.deepcopy(mC); mW0['invitacion_toca']=['cierre','noticia','futuros']
artW=artS.replace('sesgo bajista mientras el cierre diario siga bajo $45.000.',VW).replace('El sábado a las 00:00 UTC reviso si este umbral aguantó. Si quieres verlo, sígueme.','Cada jueves a las 02:00 UTC publico un artículo sobre la mente del trader. Si te interesa, sígueme.')
R2.append(caso('artículo del miércoles con veredicto (franja futuros)',post=artW,h=dict(hc,franja='futuros',gancho=TP,respuesta=VW),m=mW0,modo='articulo',titulo=TP))
R2.append(caso('artículo del miércoles con sesgo',post=artW.replace(VW,'sesgo bajista mientras el cierre diario siga bajo $45.000.'),h=dict(hc,franja='futuros',gancho=TP),m=mW0,modo='articulo',titulo=TP,espera='va solo en el cierre y en las alertas'))
R2.append(caso('cierre sin umbral fijo',post=cierre.replace('◆ Umbral: si $BTC cierra el día sobre $46.493, cambio de lectura.','◆ Umbral: un cierre sobre $46.493.'),h=hc,m=mC,espera='falta el umbral en formato fijo'))
LIN='El umbral del viernes aguantó: pedía no cerrar sobre $46.493 y cerró en $45.742.'; SEM='Esta semana, de 1 umbral, 1 aguantó y 0 se rompieron.'
json.dump(dict(linea=LIN,semana=SEM,encuesta=None),open('marcador.json','w',encoding='utf-8'),ensure_ascii=False)
arts=[p for p in M0['publicaciones'] if p['hora_col'].startswith('2026-12-18T22:19')]
if arts:
    art=arts[0]['texto']
    tit,cu=art.split('\n',1); L=cu.strip().split('\n')
    tit='Un cierre verde tras 4 rojos no cambia la tendencia de Bitcoin'   # v5: el título real traía dos niveles de precio
    print('   artículo real: última línea =',repr(L[-1][:80]))
    cuerpo='\n'.join(l for l in L if not l.startswith('#')).strip()
    ALA='Si esperabas un cierre sobre $45.000 para volver a mirar el mercado, ya lo tienes.'
    FLA='Un número redondo recuperado da alivio, y el alivio no es todavía una tendencia.'
    cuerpoA=cuerpo.replace('\n\n◆ EL CIERRE DEL VIERNES','\n'+ALA+' '+FLA+'\n\n◆ EL CIERRE DEL VIERNES',1)+'\n\n#Bitcoin #BTC '
    cuerpoA=re.sub(r'^.*sígueme\.$','Cada jueves a las 02:00 UTC publico un artículo sobre la mente del trader. Si te interesa, sígueme.',cuerpoA,flags=re.M)
    resp=re.search(r'^(Lo que veo[^\n]*)',cuerpo,re.M).group(1); print('   lectura real del artículo:',resp[:160])
    resp2='sesgo neutral. '+resp.split(': ',1)[1]
    cuerpoA=cuerpoA.replace(resp.split(': ',1)[1],resp2)
    ha=dict(H,franja='cierre',gancho=tit,respuesta=resp2,invitacion=True,marcador=LIN,al_lector=ALA,frase_lente=FLA,
     evidencias=[dict(dato='cierre',valor='$45.742',fuente='Binance'),dict(dato='máximo',valor='$47.279',fuente='Binance')])
    R2.append(caso('artículo real del 18-dic con los campos de voz v2',post=cuerpoA,h=ha,m=mC,modo='articulo',titulo=tit))
    R2.append(caso('artículo sin al_lector',post=cuerpoA,h={k:v for k,v in ha.items() if k!='al_lector'},m=mC,modo='articulo',titulo=tit,espera='falta al_lector'))
    vw='es un alivio por el número redondo, no una tendencia: el cierre quedó en $45.742.'   # v5: el miércoles lleva veredicto
    hw=dict(ha,franja='futuros',respuesta=vw); mW=copy.deepcopy(mC); mW['invitacion_toca']=['cierre','noticia','futuros']
    R2.append(caso('artículo real como artículo del miércoles (franja futuros, día que le toca)',post=cuerpoA.replace(resp2,vw),h=hw,m=mW,modo='articulo',titulo=tit))
print('RESULTADO 2:',sum(R2),'de',len(R2),'como se esperaba')
sys.exit(0 if all(R) and all(R2) else 1)   # v5: sale con 1 si algún caso no dio lo esperado
