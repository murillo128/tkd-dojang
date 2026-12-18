import json
from pathlib import Path
base=Path(__file__).parent.parent/'data'
cat=json.loads((base/'catalog.json').read_text())
book='https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf'
urls={k:f'https://www.gimnasiolee.com/taekwondo_html/tecnicas_{v}.html' for k,v in [('pos','sogui'),('def','maki'),('ata','gongkiok'),('pum','pum')]}
# Concise original mnemonic labels, not excerpts. Each pose is specified separately.
rows={
'pos-01':('Charyeot-seogi','Atención; brazos junto al cuerpo.','Talones juntos; puntas en V','stance',{'stance':'attention'}),
'pos-02':('Moa-seogi','Posición con ambos pies unidos.','Base cerrada','stance',{'stance':'closed'}),
'pos-03':('Narani-seogi','Posición natural con pies paralelos.','Anchura cómoda','stance',{'stance':'parallel'}),
'pos-04':('Ap-seogi','Paso corto, como al caminar.','Tronco erguido','stance',{'stance':'walk'}),
'pos-05':('Ap-gubi','Posición larga; rodilla delantera flexionada.','Apoyo adelantado','stance',{'stance':'front'}),
'pos-06':('Dwit-gubi','Posición en L con apoyo atrás.','Rodillas flexionadas','stance',{'stance':'back'}),
'pos-07':('Wen-seogi','Posición lateral hacia la izquierda.','Pie izquierdo girado','stance',{'stance':'left'}),
'pos-08':('Oreun-seogi','Posición lateral hacia la derecha.','Pie derecho girado','stance',{'stance':'right'}),
'pos-09':('Dwi-kkoa-seogi','Cruce por detrás del pie de apoyo.','Rodillas flexionadas','stance',{'stance':'crossBack'}),
'pos-10':('Beom-seogi','Posición de tigre; apoyo principalmente atrás.','Talón delantero elevado','stance',{'stance':'tiger'}),
'pos-11':('Juchum-seogi','Posición de jinete, amplia y flexionada.','Pies paralelos','stance',{'stance':'horse'}),
'pos-12':('Ap-kkoa-seogi','Cruce por delante del pie de apoyo.','Rodillas flexionadas','stance',{'stance':'crossFront'}),
'pos-13':('Hakdari-seogi','Equilibrio sobre una pierna: la grulla.','Pie junto a rodilla','stance',{'stance':'crane'}),
'def-01':('Arae-makgi','Bloqueo descendente con el antebrazo.','Zona baja','low',{}),
'def-02':('Momtong-makgi','Bloqueo interior con antebrazo.','Mismo lado que el avance','in',{'relation':'same'}),
'def-03':('Eolgul-makgi','Antebrazo en protección sobre la cabeza.','Zona alta','high',{}),
'def-04':('Momtong-an-makgi','Bloqueo interior con antebrazo.','Brazo contrario al avance','in',{'relation':'opposite'}),
'def-05':('Han-sonnal-momtong-bakkat-makgi','Bloqueo exterior con una mano abierta.','Canto externo','out',{'hand':'knife'}),
'def-06':('Sonnal-momtong-makgi','Defensa media con ambas manos abiertas.','Una mano acompaña','out',{'hand':'knife','support':True}),
'def-07':('Momtong-bakkat-makgi','Antebrazo hacia el exterior a media altura.','Puño cerrado','out',{}),
'def-08':('Eolgul-bakkat-makgi','Antebrazo hacia el exterior a altura alta.','Protección lateral','out',{'level':'high'}),
'def-09':('Hecheo-arae-makgi','Apertura simultánea de los dos antebrazos.','Zona baja','doublelow',{}),
'def-10':('Batangson-momtong-makgi','Bloqueo interior con base de la palma.','Mismo lado que el avance','in',{'hand':'palm','relation':'same'}),
'def-11':('Batangson-momtong-an-makgi','Bloqueo interior con base de la palma.','Brazo contrario al avance','in',{'hand':'palm','relation':'opposite'}),
'def-12':('Sonnal-arae-makgi','Defensa baja con manos abiertas.','Una mano acompaña','low',{'hand':'knife','support':True}),
'def-13':('Geodeureo-batangson-momtong-an-makgi','Bloqueo interior con palma y refuerzo.','Apoyo bajo el codo','in',{'hand':'palm','relation':'opposite','support':True}),
'def-14':('Hecheo-momtong-makgi','Apertura de ambos antebrazos a media altura.','Superficie exterior','doublemid',{}),
'def-15':('Eotgeoreo-arae-makgi','Antebrazos cruzados en protección baja.','Forma de X','crosslow',{}),
'def-16':('Han-sonnal-momtong-yeop-makgi','Defensa lateral con una mano abierta.','Canto externo','sideblock',{'hand':'knife'}),
'def-17':('Geodeureo-momtong-makgi','Defensa media con un brazo de refuerzo.','Puños cerrados','out',{'support':True}),
'def-18':('Geodeureo-arae-makgi','Defensa baja con un brazo de refuerzo.','Puños cerrados','low',{'support':True}),
'def-19':('Han-sonnal-arae-makgi','Bloqueo bajo con una sola mano abierta.','Otra mano recogida','low',{'hand':'knife'}),
'def-20':('An-palmok-hecheo-momtong-makgi','Apertura de ambos antebrazos a media altura.','Superficie interior','doublemid',{'inside':True}),
'def-21':('Batangson-nulleo-makgi','Presión descendente con base de la palma.','Palma hacia abajo','press',{'hand':'palm'}),
'def-22':('Han-sonnal-momtong-makgi','Defensa media con una sola mano abierta.','Canto de una mano','in',{'hand':'knife','ambiguous':True}),
'def-23':('Sonnal-hecheo-arae-makgi','Apertura baja con ambos cantos de mano.','Manos abiertas','doublelow',{'hand':'knife'}),
'ata-01':('Momtong-bandae-jireugi','Puñetazo recto dirigido al tronco.','Mismo lado que el avance','punch',{'relation':'same'}),
'ata-02':('Momtong-baro-jireugi','Puñetazo recto dirigido al tronco.','Brazo contrario al avance','punch',{'relation':'opposite'}),
'ata-03':('Eolgul-bandae-jireugi','Puñetazo recto a altura de la cara.','Mismo lado que el avance','punch',{'level':'high','relation':'same'}),
'ata-04':('Momtong-dubeon-jireugi','Dos puñetazos medios, uno tras otro.','Alternar brazos','doublepunch',{}),
'ata-05':('Sonnal-an-chigi','Golpe interior con el canto de la mano.','Arco hacia dentro','knifestrike',{}),
'ata-06':('Pyeonsonkkeut-sewo-jjireugi','Ataque recto con punta de dedos.','Mano vertical','spear',{'hand':'spear'}),
'ata-07':('Deung-jumeok-ap-chigi','Golpe frontal con dorso del puño.','Recorrido ascendente','backfist',{}),
'ata-08':('Palkkup-dollyeo-chigi','Golpe circular con el codo.','Brazo flexionado','elbowround',{}),
'ata-09':('Me-jumeok-naeryeo-yeop-chigi','Puño martillo descendente hacia el lateral.','Golpea la base del puño','hammer',{}),
'ata-10':('Du-jeocheo-jireugi','Dos puños atacan simultáneamente boca arriba.','Ambos brazos','doubleup',{}),
'ata-11':('Deung-jumeok-bakkat-chigi','Golpe exterior con dorso del puño.','Arco hacia fuera','backfist',{'out':True}),
'ata-12':('Yeop-jireugi','Puñetazo recto hacia el lateral.','Mirada al golpe','sidepunch',{}),
'ata-13':('Sonnal-mok-chigi','Golpe de canto dirigido al cuello.','Mano abierta','knifestrike',{'neck':True}),
'ata-14':('Sonnal-bakkat-chigi','Golpe exterior con canto de mano.','Arco hacia fuera','knifestrike',{'out':True}),
'ata-15':('Palkkup-yeop-chigi','Golpe de codo hacia un lado.','Puño cerca del pecho','elbowside',{}),
'pum-01':('Gibon-junbi','Preparación básica, puños delante del cinturón.','Pies paralelos','ready',{}),
'pum-02':('Jebipum-mok-chigi','Defensa alta y golpe de canto simultáneos.','Forma de golondrina','swallow',{}),
'pum-03':('Momtong-pyojeok-palkkup-chigi','Codo dirigido a la palma que marca.','Objetivo a media altura','elbowtarget',{}),
'pum-04':('Biteureo-han-sonnal-eolgul-bakkat-makgi','Defensa alta exterior con torsión.','Una mano abierta','twist',{}),
'pum-05':('Bojumeok-junbi','Preparación con una mano cubriendo el puño.','Puño envuelto','covered',{}),
'pum-06':('Gawi-makgi','Defensas baja y media simultáneas.','Forma de tijera','scissor',{}),
'pum-07':('Dangyeo-ollyeo-mureup-chigi','Rodilla ascendente con tracción de manos.','Tirar y subir','knee',{}),
'pum-08':('Pyojeok-chagi','Patada dirigida a la palma como objetivo.','Trayectoria interior','kicktarget',{}),
'pum-09':('Oe-santeul-makgi','Defensa alta lateral y baja simultáneas.','Media montaña','halfmountain',{}),
'pum-10':('Dangyeo-teok-jireugi','Puño ascendente con tracción contraria.','Altura del mentón','uppercutpull',{}),
'pum-11':('Tongmilgi-junbi','Preparación con ambas palmas empujando delante.','Movimiento controlado','logready',{}),
'pum-12':('Ageumson-kaljaebi','Ataque frontal con mano en arco.','Arco entre índice y pulgar','arc',{}),
'pum-13':('Mureup-kkeokgi','Acción de palanca sobre una rodilla.','Manos en oposición','kneelock',{}),
'pum-14':('Pyojeok-jireugi','Puñetazo hacia la palma que marca.','Objetivo lateral','targetpunch',{}),
'pum-15':('Jageun-doljjeogwi','Preparación compacta de bisagra pequeña.','Nudillos superiores al frente','smallhinge',{}),
'pum-16':('Dangyeo-arae-pyeonsonkkeut-jeocheo-jjireugi','Ataque bajo de dedos con tracción.','Palma atacante arriba','spearLowPull',{}),
'pum-17':('Me-jumeok-arae-pyojeok-chigi','Puño martillo hacia la palma baja.','Objetivo bajo','hammertarget',{}),
'pum-18':('Batangson-teok-chigi','Golpe de base de palma al mentón.','Trayectoria ascendente','palmup',{}),
'pum-19':('Geumgang-makgi','Defensa sobre cabeza y defensa baja.','Brazos simultáneos','diamond',{}),
'pum-20':('Keun-doljjeogwi','Preparación de bisagra grande.','Nudillos superiores arriba','bighinge',{}),
'pum-21':('Santeul-makgi','Protección alta a ambos lados.','Forma de montaña','mountain',{}),
'pum-22':('Georeo-makgi','Desvío fluido con mano abierta.','Prepara el contraataque','hook',{'ambiguous':True}),
'pum-23':('An-palmok-geumgang-momtong-makgi','Defensa alta y exterior media simultáneas.','Antebrazo interior al medio','diamondmid',{})
}
assert set(rows)=={t['id'] for t in cat['techniques']}
details={}
for t in cat['techniques']:
 std,desc,cue,kind,opts=rows[t['id']]
 d={'standardName':std,'description':desc,'cues':[cue],'kind':kind,**opts,'sourceUrl':urls[t['id'].split('-')[0]]}
 if t['id'] in ['def-09','def-12','def-14','def-15','def-17','def-18','def-20','def-23','pum-02','pum-05','pum-06','pum-08','pum-09','pum-11','pum-15','pum-19','pum-20','pum-21','pum-23']:
  d['sourceUrl']=book
 if t['id']=='pum-23':d['sourceUrl']='https://www.kukkiwon.or.kr/eng/board/read?boardManagementNo=55&boardNo=1358&menuLevel=3&menuNo=72&page=1&searchCategory=&searchType=&searchWord='
 if t['id'] in ['pos-01','pum-10']:d['sourceUrl']='https://www.kiap.es/webkiap/taekwondo/documentos/nomenclatura_detallada.pdf'
 if t['id']=='def-22':d['diagramNote']='El PDF no indica dirección. El esquema muestra una mano a media altura sin fijar trayectoria; confirma la ejecución usada en tu escuela.'
 if t['id']=='pum-22':d['diagramNote']='Se conserva «Kolcho» del PDF. Desvío de preparación, sin impacto final.';d['standardName']='Kolcho Maki';d['sourceUrl']='https://www.kiap.es/webkiap/taekwondo/documentos/nomenclatura_detallada.pdf'
 if t['category'] in ['defensas','ataques']:d.setdefault('diagramNote','Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada.')
 details[t['id']]=d
(base/'technique-details.json').write_text(json.dumps(details,ensure_ascii=False,indent=2))
print('Created',len(details),'details')
for src in set(d['sourceUrl'] for d in details.values()):
 words=sum(len((d['description']+' '+' '.join(d['cues'])).split()) for d in details.values() if d['sourceUrl']==src)
 print(src,words)

project=base.parent
template=project/'tools'/'diagrams-template.js'
(project/'web'/'diagrams.js').write_text(template.read_text().replace('__DETAILS__',json.dumps(details,ensure_ascii=False,indent=2)))
