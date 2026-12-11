"""Regenera la nota sin dependencias externas (Python 3.9 o posterior)."""
import base64
import csv
from html import escape
import json
from pathlib import Path
import re
from statistics import mean
from math import sqrt

ROOT = Path(__file__).resolve().parent
DATA, SRC = ROOT / 'data', ROOT / 'src'
def csvrows(name):
    with (DATA / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))
obs = csvrows('indicadores.csv')
refs = {s['id']:s for s in csvrows('fuentes.csv')}
budget = csvrows('presupuesto.csv')
gloss = json.loads((DATA/'glosario.json').read_text(encoding='utf-8'))
ids = {k:n for n,k in enumerate(refs,1)}
def cites(keys):
    if isinstance(keys,str): keys=keys.split(',')
    links=[]
    for k in keys:
        s=refs[k]
        links.append('<a class="cite" href="{}" title="{}" aria-label="{}">[{}]</a>'.format(escape(s['url'],quote=True),escape(s['referencia'],quote=True),escape(s['referencia'],quote=True),ids[k]))
    return ' '.join(links)
def table(cols, rows, wide=False):
    header=''.join('<th scope="col">'+x+'</th>' for x in cols)
    body=''.join('<tr>'+''.join('<td>'+str(s)+'</td>' for s in row)+'</tr>' for row in rows)
    return '<div class="scroll'+(' long' if wide else '')+'" tabindex="0" role="region" aria-label="Tabla: '+escape(cols[0],quote=True)+'"><table><thead><tr>'+header+'</tr></thead><tbody>'+body+'</tbody></table></div>'
def select(key,options,default,label,cls='toolrow'):
    opts=''.join('<option'+(' selected' if x==default else '')+'>'+escape(x)+'</option>' for x in options)
    return f'<div class="{cls} js-only"><label for="{key}">{label}</label><select id="{key}">{opts}</select></div>'
def bars(items,maximum,unit='',key=''):
    rows=[]
    for label,val,display in items:
        rows.append(f'<div class="barrow"><span class="label">{escape(label)}</span><div class="track" aria-hidden="true"><span class="fill" style="width:{val/maximum*100:.2f}%"></span></div><strong class="value">{display}{unit}</strong></div>')
    return '<div class="bars" id="'+key+'">'+''.join(rows)+'</div>'
def sub(ind):
    return [x for x in obs if x['indicador']==ind]
def one(ind, area):
    return next(float(x['valor']) for x in sub(ind) if x['territorio']==area)
def corr(pairs):
    x,y=zip(*pairs);a,b=mean(x),mean(y)
    return sum((i-a)*(j-b) for i,j in pairs)/sqrt(sum((i-a)**2 for i in x)*sum((j-b)**2 for j in y))
series = {}
for x in sub('Mortalidad por suicidio, tasa bruta'):
    series.setdefault(x['poblacion'],[]).append(float(x['valor']))
values = {}
curves=[]
for grp,arr in series.items():
    points=' '.join(f'{38+i*47:.1f},{135-n*8.3:.1f}' for i,n in enumerate(arr))
    svg='<polyline points="'+points+'" fill="none" stroke="#edc685" stroke-width="3.2" vector-effect="non-scaling-stroke"/>'
    svg+=''.join(f'<circle cx="{38+i*47}" cy="{135-v*8.3:.1f}" r="3.6" fill="#edc685"><title>{grp} · {2016+i} · {v:.1f} por 100 mil</title></circle>' for i,v in enumerate(arr))
    curves.append(f'<g class="curve" data-series="{grp}"'+(' style="display:none"' if grp!='Total' else '')+'>'+svg+'</g>')
axes=''.join(f'<line x1="36" y1="{135-i*8.3}" x2="466" y2="{135-i*8.3}" stroke="#53736b" stroke-width=".65"/><text x="25" y="{139-i*8.3}" text-anchor="end" fill="#dce7da" font-size="12">{i}</text>' for i in (0,4,8,12))
axes+=''.join(f'<text x="{38+(y-2016)*47}" y="156" text-anchor="middle" fill="#dce7da" font-size="12">{y}</text>' for y in (2016,2019,2022,2025))
values['trend']=select('serie',series,'Total','Serie del gráfico','switch')+'<svg class="timeline" viewBox="0 17 494 146" role="img" aria-label="Serie anual de mortalidad. Datos exactos en la tabla del panorama nacional.">'+axes+''.join(curves)+'</svg><div class="chartnote" id="trend-description" aria-live="polite">Total · 2016: 5.2. 2025: 6.9. Tasas por 100 mil.</div>'
values['trendtable']=table(['Año','Total','Mujeres','Hombres'],[[str(2016+i)]+[f'{series[s][i]:.1f}' for s in ['Total','Mujeres','Hombres']] for i in range(10)])
regions = {}
for x in obs:
    if x['poblacion']=='12–65 años, últimos 12 meses' and x['indicador'] in ('Malestar psicológico','Tratamiento profesional por salud mental') and x['territorio']!='México':
        regions.setdefault(x['territorio'],[]).append([float(x[k]) for k in ['valor','ic95_inf','ic95_sup']])
assert len(regions)==9 and all(len(x)==2 for x in regions.values())
assert round(corr([(a[0],b[0]) for a,b in regions.values()]),2)==.69
assert round(corr([(a[0],b[0]) for n,(a,b) in regions.items() if n!='Ciudad de México']),2)==.28
values['region']=select('region-select',regions,'Sur','Región de la ENCODAT')+'<p class="chartnote" id="region-result" aria-live="polite">Sur · IC 95 % de malestar: 8.6–12.3 %. De tratamiento: 4.4–7.4 %.</p>'+bars([('Malestar',10.3,'10.3'),('Tratamiento',5.7,'5.7')],16,' %','region-bars')
values['regiontable']=table(['Región','Malestar, % (IC 95 %)','Tratamiento, % (IC 95 %)'],[[n]+[f'{v:.1f} ({l:.1f}–{h:.1f})' for v,l,h in dat] for n,dat in regions.items()])
states={}
for x in obs:
    if x['indicador'].startswith('Mortalidad estatal'):
        states.setdefault(x['territorio'],[0,0])[int(x['indicador'].endswith('estandarizada'))]=float(x['valor'])
areas=sorted(states)
assert len(areas)==32
values['state']=select('state-select',areas,'Chihuahua','Entidad federativa')+'<p class="chartnote" id="state-result" aria-live="polite">Chihuahua · Tasas por 100 mil habitantes, 2025.</p>'+bars([('Estandarizada',14,'14.0'),('Bruta',13.2,'13.2')],15,'','state-bars')
values['statetable']=table(['Entidad federativa','Tasa bruta','Tasa estandarizada'],[[n]+[f'{v:.1f}' for v in states[n]] for n in areas])
values['worldtable']=table(['País o referencia','Muertes por suicidio por 100 mil','Personal de salud mental por 100 mil','Psiquiatras por 100 mil'],[[a,f"{one('Mortalidad por suicidio, comparativo OCDE',a):.0f}",*([f"{one(ind,a):.1f}" for ind in ('Personal de salud mental','Psiquiatras')] if a!='Promedio OCDE' else ['Sin dato en esta comparación']*2)] for a in ['México','Chile','España','Promedio OCDE']],True)
groups=list(dict.fromkeys(x['grupo'] for x in gloss))
values['glossary']=''.join('<h4 class="glgroup">'+g+'</h4>'+''.join('<details class="accordion"><summary>'+escape(x['termino'])+'</summary><small>'+escape(x['naturaleza'])+'</small><p>'+escape(x['practica'])+' '+cites(x['fuentes'])+'</p><p><b>Lectura para México.</b> '+escape(x['mexico'])+' '+cites(x['normas'])+'</p></details>' for x in gloss if x['grupo']==g) for g in groups)
rights=[
('Acceso en condiciones de igualdad','El Estado garantiza acceso universal, igualitario y equitativo. La ley da prioridad a la salud mental y a la prevención de adicciones.','72 y 72 Bis'),
('Atención cercana y continua','Las instituciones públicas deben organizar servicios cercanos, con atención primaria como eje. La ley prevé establecimientos ambulatorios y atención psiquiátrica en hospitales generales.','73 Bis, frs. I, VI y VII, y 74'),
('Dignidad, privacidad y pertinencia cultural','Tienes derecho a trato sin discriminación, confidencialidad y atención con perspectiva de género, pertinencia lingüística e interculturalidad.','74 Ter, frs. I y VIII'),
('Decidir sobre tu tratamiento','Puedes recibir información comprensible y apoyos, consentir o rechazar intervenciones y expresar preferencias anticipadas.','74 Ter, frs. II–III, 75 Bis y 75 Ter'),
('Un plan individual y protección frente a la coerción','La ley reconoce el diagnóstico interdisciplinario y un plan individual revisable. Protege frente al aislamiento, la contención coercitiva, los tratos crueles y las intervenciones irreversibles en los términos de la ley.','74 Ter, frs. IV–VI'),
('Atención en tu comunidad','Puedes recibir atención en tu comunidad o lo más cerca posible de donde habiten familiares o amistades. Un internamiento es el último recurso terapéutico, voluntario y por el tiempo estrictamente necesario.','74 Ter, frs. VII y IX, y 75'),
('Apoyos al salir del hospital','La falta de vivienda, empleo, cuidados o apoyo familiar no justifica indicar o prolongar un internamiento. En niñas, niños y adolescentes se privilegian alternativas comunitarias y debe recabarse su opinión conforme a la ley.','75')]
values['rightstable']=table(['Derecho','Qué significa para la persona','Artículo de la LGS'],[(a,b,c+' '+cites('rLGS,DOF22')) for a,b,c in rights],True)
progs=[
('Programa Sectorial de Salud 2025–2030','Programa publicado','La estrategia 4.5 orienta la atención de salud mental, comportamiento suicida y adicciones y prioriza poblaciones con barreras de acceso.','PSS'),
('Centros Comunitarios de Salud Mental y Adicciones (CECOSAMA)','Red en operación','El directorio de enero de 2026 enumeraba 343 centros. Contar establecimientos identifica puntos de acceso; para medir atención efectiva se necesitan citas y continuidad.','CECOSAMA,DIRECTORIO'),
('El ABC de las emociones','Inicio anunciado en 2026','Salud y Educación pusieron en marcha la estrategia para jóvenes, con actividades en tercero de secundaria y bachillerato. El arranque acredita implementación inicial, sin establecer por sí solo resultados clínicos.','ABC'),
('Prevención del comportamiento suicida 2026–2030','Proceso de construcción iniciado','CONASAMA anunció el inicio de la articulación entre salud, educación y comunidad. El comunicado documenta la construcción de la estrategia.','INICIO'),
('E032 y convenios de coordinación','Instrumento programático y convenios','La coordinación federal y estatal tiene un vehículo presupuestario para salud mental y prevención de adicciones. Los anexos del PEF permiten identificar algunas acciones para 2027.','CONV,rPEF2027')]
values['programtable']=table(['Instrumento','Situación documentada','Alcance'],[(a,b,c+' '+cites(d)) for a,b,c,d in progs],True)
laws=[
('Continuidad clínica','La NOM-025 contempla cita o referencia al egreso.','¿Podrían los arts. 74 y 74 Ter de la LGS reconocer el derecho a conocer qué unidad continuará la atención y obligar a ofrecer otra si falta cupo?','rLGS,r025'),
('Educación','La LGE y los lineamientos de básica prevén atención y canalización ante violencia escolar.','¿Podría el art. 72 de la LGE reconocer un plan temporal de reincorporación tras una crisis, cualquiera que sea su origen?','rLGE,rSEPBAS'),
('Trabajo y descanso','La LFT regula la distribución acordada de jornada y descansos. La transición del apartado A a las 40 horas culmina en 2030.','¿Qué solicitud de ajuste de horario y respuesta motivada podría prever el art. 58, preservando salario, descansos y necesidades del servicio?','rLFT,rd40'),
('Vivienda y movilidad','La Ley de Vivienda contempla ubicación y vinculación de nuevos desarrollos con el entorno.','¿Podría el art. 73 requerir comparar el tiempo efectivo en transporte a empleo, cuidados y salud al elegir un predio con financiamiento federal?','rLViv'),
('Violencia y cuidados','Los refugios ofrecen protección. La NOM-046 prevé referencia según daño, riesgo y capacidad. La Ley de Asistencia Social contempla servicios de apoyo.','¿Podría el art. 51 de la ley de acceso prever un enlace de atención al egreso, sujeto a la elección de la mujer y con un medio de contacto seguro?','rLGAMVLV,rNOM46,rLASoc')]
values['lawtable']=table(['Materia','Base vigente','Pregunta legislativa'],[(a,b,c+' '+cites(d)) for a,b,c,d in laws],True)
values['budgetbars']='<div class="budget toolpanel"><h3>E032 en el anexo de juventud</h3><p class="chartnote">Asignación aprobada del ramo 12, en millones de pesos corrientes</p>'+bars([(r['ejercicio'],int(r['aprobado_mxn'])/1e6,format(int(r['aprobado_mxn'])/1e6,',.1f')) for r in budget[:2]],2400,key='pres-bars')+'</div>'
values['budgettable']=table(['Anexo / ramo / programa','Acción seleccionada, 2027','Pesos aprobados'],[(r['anexo']+' / '+r['ramo']+' / '+r['programa'],r['accion'],f"{int(r['aprobado_mxn']):,}") for r in budget if r['ejercicio']=='2027'],True)
values['sources']='<ol class="bibliog">'+''.join('<li><a href="'+escape(s['url'],quote=True)+'">'+escape(s['referencia'])+'</a>. <span>'+escape(s['localizador'])+'</span></li>' for s in refs.values())+'</ol>'
def down(path, label, mime):
    b64=base64.b64encode(path.read_bytes()).decode()
    return '<a download="'+path.name+'" href="data:'+mime+';base64,'+b64+'">'+label+'</a>'
values['downloads']=''.join(down(DATA/f,name,mime) for f,name,mime in [('indicadores.csv','Indicadores · CSV','text/csv'),('presupuesto.csv','Presupuesto · CSV','text/csv'),('fuentes.csv','Fuentes · CSV','text/csv'),('glosario.json','Glosario · JSON','application/json')])
values['nobs']=str(len(obs))
main=(SRC/'articulo.html').read_text()
main=re.sub(r'\{\{ref:([\w,-]+)\}\}',lambda m:cites(m[1]),main)
main=re.sub(r'\{\{(\w+)\}\}',lambda m:values[m[1]],main)
assert '{{' not in main
style=(SRC/'estilo.css').read_text()
script=(SRC/'lector.js').read_text()
model=json.dumps({'regions':regions,'states':states,'trend':series},ensure_ascii=False).replace('<','\\u003c')
output='<!doctype html><html lang="es-MX"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>La salud mental en México · Cuaderno parlamentario</title><meta name="description" content="Datos de México, derechos, comparaciones internacionales y presupuesto de salud mental 2027."><style>'+style+'</style></head><body><a class="skip" href="#panorama">Saltar al contenido</a>'+main+'<script type="application/json" id="datos-interactivos">'+model+'</script><script>'+script+'</script></body></html>'
(ROOT/'index.html').write_text(output,encoding='utf-8')
print(f'{len(obs)} observaciones, {len(refs)} fuentes, {len(gloss)} entradas y {len(states)} entidades.')
