"""Regenera la presentación desde los archivos editoriales y las bases. Python 3.9+."""
import csv
import json
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
sys.dont_write_bytecode = True
sys.path.insert(0, str(SRC))
from figuras import cover, crowd

def read_csv(name):
    with (ROOT/'data'/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

rows = read_csv('indicadores.csv')
sources = {r['id']: r for r in read_csv('fuentes.csv')}
budget = read_csv('presupuesto.csv')
def entries(name):
    return [r for r in rows if r['indicador'] == name]

series = {}
for row in entries('Mortalidad por suicidio, tasa bruta'):
    series.setdefault(row['poblacion'], {})[row['periodo']] = float(row['valor'])
states = {r['territorio']: float(r['valor']) for r in entries('Mortalidad estatal por suicidio, estandarizada')}
regions = {}
for label in ('Malestar psicológico','Tratamiento profesional por salud mental'):
    for row in entries(label):
        if row['territorio'] != 'México' and row['ic95_inf']:
            regions.setdefault(row['territorio'], {})[label] = float(row['valor'])
world = {k:{r['territorio']:float(r['valor']) for r in entries(metric)} for k,metric in [
    ('especialistas','Psiquiatras'),('mortalidad','Mortalidad por suicidio, comparativo OCDE'),('personal','Personal de salud mental')]}
def source(match):
    key,label=match.groups()
    ref=sources[key]
    return f'<a class="source" href="{escape(ref["url"],quote=True)}" target="_blank" rel="noopener noreferrer">{escape(label)}<span aria-hidden="true"> ↗</span></a>'
def options(d, initial):
    return ''.join('<option'+(' selected' if k==initial else '')+'>'+escape(k)+'</option>' for k in sorted(d))

by_budget_id = {row['id']:row for row in budget}
e032 = [('primaria','Promoción, atención primaria y prevención'),('prev-adol','Prevención en adolescentes de 12 a 17 años'),('prev-otros','Prevención de 6 a 11 años y de 18 años en adelante'),('especializada','Tratamiento especializado de adicciones')]
red = [('imssb','IMSS-Bienestar · Atención en tres niveles','Anexo 19 · Ramo 56 · E031'),('materna','Salud · Atención oportuna en salud mental, comportamiento suicida y adicciones','Anexo 19 · Ramo 12 · P029'),('issste','ISSSTE · Programa Integral de Salud Mental','Anexo 19 · E072'),('investigacion','Salud · Investigación colaborativa en salud mental','Anexo 12 · Ramo 12 · Q008')]
poblaciones = [('juv27','Adolescentes · Salud mental y adicciones','Anexo 17 · E032'),('pueblos','Pueblos indígenas · Promoción y prevención de adicciones','Anexo 10 · P028'),('contencion','Mujeres o familias sobrevivientes de violencia · Contención','Anexo 13 · E032'),('consultas','Mujeres · Consultas de salud mental y adicciones','Anexo 13 · E032'),('estudiantes','Estudiantes de educación superior · Terapia psicológica para mujeres','Anexo 13 · E023')]
def funding_list(items):
    lines = []
    for key,label,*detail in items:
        value = int(by_budget_id[key]['aprobado_mxn'])
        number = f'{value/1e6:,.1f}' if value >= 1e6 else f'{value/1e6:.2f}'
        code = '<small>'+escape(detail[0])+'</small>' if detail else ''
        lines.append(f'<div><dt>{escape(label)}{code}</dt><dd>{number}</dd></div>')
    return '<dl class="budget-rows">'+''.join(lines)+'</dl>'

def world_rows():
    return ''.join(f'<div class="worldrow"><span>{k}</span><div class="rail"><i style="width:{v/12*100:.2f}%"></i></div><strong>{v:.1f}</strong></div>' for k,v in world['especialistas'].items())
def curve():
    def y(v):return 142-v*9
    path=' '.join(f'{30+i*44},{y(series["Total"][str(year)]):.1f}' for i,year in enumerate(range(2016,2026)))
    ticks=''.join(f'<path class="gridline" d="M29 {y(t)}H428"/><text x="20" y="{y(t)+3}" text-anchor="end">{t}</text>' for t in (0,4,8,12))
    years=''.join(f'<text x="{30+(yr-2016)*44}" y="162" text-anchor="middle">{yr}</text>' for yr in (2016,2019,2022,2025))
    return f'<svg viewBox="0 0 452 170" class="trend" aria-label="Tasa nacional por 100 mil habitantes de 2016 a 2025" role="img">{ticks}{years}<polyline id="trend-line" points="{path}"/><circle id="trend-mark" cx="426" cy="{y(6.9)}" r="5.5"/></svg>'
assert len(states)==32 and len(regions)==9
data={'series':series,'states':states,'regions':regions,'world':world}
parts={'cover':cover(),'crowd':crowd(),'curve':curve(),'regions':options(regions,'Sur'),'states':options(states,'Chihuahua'),'worldrows':world_rows(),'e032':funding_list(e032),'instituciones':funding_list(red),'poblaciones':funding_list(poblaciones),'subtotal_e032':f'{sum(int(by_budget_id[k]["aprobado_mxn"]) for k,_ in e032)/1e6:,.1f}','style':(SRC/'estilo.css').read_text(),'script':(SRC/'lector.js').read_text(),'data':json.dumps(data,ensure_ascii=False).replace('<','\\u003c')}
doc=(SRC/'articulo.html').read_text()
doc=re.sub(r'\{\{r:([\w-]+)\|([^}]+)\}\}',source,doc)
doc=re.sub(r'\{\{(\w+)\}\}',lambda m:parts[m[1]],doc)
assert '{{' not in doc
(ROOT/'index.html').write_text(doc,encoding='utf-8')
