# Pruebas de control.py v4: el ejemplo de VOZ.md debe pasar y cada regla nueva debe fallar cuando se incumple.
# Uso (en una carpeta vacía): cp ../*.py . && python3 inicio.py >/dev/null; python3 ../pruebas/prueba_control.py
#   (con ';' y no '&&': inicio.py v6 sale con 3 cuando su veredicto es NO PUBLIQUES, y la prueba corre igual)
# No publica nada: solo corre control.py sobre textos de ejemplo. Los casos del artículo usan el del 18-dic-2026 si sigue en memoria.json.
import json, subprocess, re, sys, copy, os
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
voz=open(os.path.join(RAIZ,'VOZ.md'),encoding='utf-8').read()
ej=voz.split('no copies sus frases.\n')[1].split('\nEn su historia.json')[0].strip()
H=dict(hipotesis='¿El rebote trae dinero nuevo?',respuesta='sesgo neutral. Dos frenos y un empujón no confirman piso.',
 evidencias=[dict(dato='interés abierto 24 h',valor='1,7 %',fuente='Binance'),dict(dato='volumen',valor='67 %',fuente='Binance'),dict(dato='cortos liquidados',valor='$192 millones',fuente='CoinGlass')],
 que_sigue='mapa',gancho=ej.split('\n')[0],titulo_imagen='Rebound without new money',tema_popular=None,franja='pulso',invitacion=False,marcador=None,
 al_lector='Si compraste en el rebote, hoy te acompañan cortos que cierran; todavía falta dinero nuevo.',lente='psicologia',
 frase_lente='Subir 6,7 % en un día da alivio, y el alivio se confunde fácil con confianza.')
M0=json.load(open('memoria.json',encoding='utf-8')); M0['ultima']={'banda':'larga','etiqueta':'Balance'}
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
R.append(caso('invitación general repetida (está en las 5 anteriores)',post=ej+'\n\nCada día a las 00:00 UTC publico el mapa del día. Si te sirve, sígueme.'+TAGS,h=hI,m=mB,espera='repite la invitación'))
R.append(caso('invitación general nueva',post=ej+'\n\nCada jueves a las 02:00 UTC publico un artículo sobre la mente del trader. Si te interesa, sígueme.'+TAGS,h=hI,m=mB))
R.append(caso('invitación del balance con el día en UTC (lunes)',post=ej+'\n\nEl lunes a las 00:00 UTC hago el balance de la semana con estos niveles. Si te interesa, sígueme.'+TAGS,h=hI,m=mB))
R.append(caso('invitación del balance con la frase anterior (domingo)',post=ej+'\n\nEl domingo hago el balance de la semana con estos niveles. Si te interesa, sígueme.'+TAGS,h=hI,m=mB,espera='copiada tal cual'))
R.append(caso('sin sesgo en la respuesta',post=ej.replace('sesgo neutral. Dos','Dos')+TAGS,h=dict(H,respuesta='Dos frenos y un empujón no confirman piso.'),m=mA,espera='no dice "sesgo alcista"'))
R.append(caso('sin al_lector',h={k:v for k,v in H.items() if k!='al_lector'},m=mA,espera='falta al_lector'))
R.append(caso('al_lector que no está en el post',h=dict(H,al_lector='Si compraste ayer, hoy ganas 3 %.'),m=mA,espera='falta al_lector'))
t3='Quien compró en el rebote va acompañado por cortos que cierran; falta dinero nuevo.'
R.append(caso('al_lector en tercera persona',post=ej.replace(H['al_lector'],t3)+TAGS,h=dict(H,al_lector=t3),m=mA,espera='no le habla de tú'))
tc='Si compraste en el rebote, vende antes del cierre.'
R.append(caso('al_lector con consejo',post=ej.replace(H['al_lector'],tc)+TAGS,h=dict(H,al_lector=tc),m=mA,espera='aconseja (P1)'))
R.append(caso('pulso sin lente de psicología',h=dict(H,lente=None,frase_lente=None),m=mA,espera='la lente es la de psicología'))
R.append(caso('lente de operaciones fuera de la noticia',h=dict(H,franja='previa',lente='operaciones'),m=mA,espera='solo va en la noticia'))
R.append(caso('frase_lente que no está',h=dict(H,frase_lente='El miedo manda.'),m=mA,espera='frase_lente no está'))
R.append(caso('dos expresiones de duda',post=ej.replace('rebote en prueba','rebote sin confirmar')+TAGS,m=mA,espera='más de una expresión de duda'))
muchas=ej.replace('Revisé tres señales:','Revisé tres señales: en 7 días sube 9,1 %, en 30 días cae 27,5 %, el RSI está en 41, el ATR en 5,2 % y el volumen de 24 horas fue de $31.000 millones, con 12 velas verdes de 16.')
R.append(caso('más de 12 cifras en la prosa',post=muchas+TAGS,m=mA,espera='cifras en el texto corrido'))
niv=ej.replace('rebote en prueba.','rebote en prueba, con $45.700 y $46.100 en medio.')
R.append(caso('más de 5 niveles',post=niv+TAGS,m=mA,espera='niveles de precio distintos'))
g='Los compradores de $BTC volvieron con urgencia, con poco tamaño.'
R.append(caso('gancho abstracto, sin cifra',post=ej.replace(ej.split('\n')[0],g)+TAGS,h=dict(H,gancho=g),m=mA,espera='el gancho no trae una cifra'))
g='$BTC tuvo su peor inicio de semana desde junio y las apuestas bajan.'
R.append(caso('gancho con DESDE CUÁNDO sin dígitos',post=ej.replace(ej.split('\n')[0],g)+TAGS,h=dict(H,gancho=g),m=mA))
R.append(caso('noticia con lente de operaciones',post=ej.replace(H['frase_lente'],'En operaciones, un servicio que vuelve a verde sin tráfico sigue en prueba.')+'\n\nCada día explico la noticia de Bitcoin que más pesa, con sus cifras. Si te sirve, sígueme.'+TAGS,h=dict(hI,franja='noticia',lente='operaciones',frase_lente='En operaciones, un servicio que vuelve a verde sin tráfico sigue en prueba.'),m=mA))
R.append(caso('alerta sin lente ni invitación',h=dict(H,franja='alerta',lente=None,frase_lente=None),m=mA))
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
mC=copy.deepcopy(M0); mC['ultima']={'banda':'larga','etiqueta':'Estado'}
R2=[caso('cierre v2 con marcador e invitación',post=cierre,h=hc,m=mC)]
R2.append(caso('cierre: marcador cambiado',post=cierre.replace('aguantó: pedía','se sostuvo: pedía'),h=hc,m=mC,espera='marcador'))
R2.append(caso('cierre sin umbral fijo',post=cierre.replace('◆ Umbral: si $BTC cierra el día sobre $46.493, cambio de lectura.','◆ Umbral: un cierre sobre $46.493.'),h=hc,m=mC,espera='falta el umbral en formato fijo'))
LIN='El umbral del viernes aguantó: pedía no cerrar sobre $46.493 y cerró en $45.742.'; SEM='Esta semana, de 1 umbral, 1 aguantó y 0 se rompieron.'
json.dump(dict(linea=LIN,semana=SEM,encuesta=None),open('marcador.json','w',encoding='utf-8'),ensure_ascii=False)
arts=[p for p in M0['publicaciones'] if p['hora_col'].startswith('2026-12-18T22:19')]
if arts:
    art=arts[0]['texto']
    tit,cu=art.split('\n',1); L=cu.strip().split('\n')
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
    hw=dict(ha,franja='futuros'); mW=copy.deepcopy(mC); mW['invitacion_toca']=['cierre','noticia','futuros']
    R2.append(caso('artículo del miércoles (franja futuros, día que le toca)',post=cuerpoA,h=hw,m=mW,modo='articulo',titulo=tit))
print('RESULTADO 2:',sum(R2),'de',len(R2),'como se esperaba')
