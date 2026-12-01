import json,hashlib,re
from pathlib import Path
R=Path(__file__).resolve().parent
def read(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def path(p,case):
    p=p.replace('\\','/')
    if '/TS-DB-INTEGRATED-PRODUCTION-TEST-001/' in p:p=p.split('/TS-DB-INTEGRATED-PRODUCTION-TEST-001/')[1]
    return p if p.startswith(case+'/') else case+'/'+p
requests=[('P01','Ratón cosmonauta','Dibújame un ratón cosmonauta simpático en variante básica'),('P02','Caballero medieval','Dibújame un caballero medieval a caballo en pose heroica, variante avanzada'),('P03','Castillo de fantasía','Dibújame un espectacular castillo de fantasía, variante avanzada'),('P04','Porsche 911 clásico','Dibújame un Porsche 911 clásico en variante básica. Escoge el formato más adecuado'),('P05','Dragón épico de fantasía','Dibújame un dragón épico de fantasía en ambas variantes'),('P06','Exploradora aventurera','Dibújame una exploradora aventurera en la selva, variante avanzada, formato vertical 9:16')]
cases=[]
for case,subject,request in requests:
    d=read(case+('/gallery-data.json' if case in ('P01','P04') else '/result.json'))
    c={'id':case,'subject':subject,'request':request,'report':case+'/report.md','candidates':[]}
    if case=='P06':
        c['candidates']=d['candidates'];c['notes']=d['notes'];cases.append(c);continue
    rows=d.get('results',d.get('candidates',[]))
    for i,x in enumerate(rows):
        if case in ('P01','P04'):
            dims=x['obtained_dimensions'];svg=path(x['exact_engine_svg'],case);report=path(x['technical_report'],case)
            er=read(report)
            a={'original':path(x['original'],case),'render':path(x['render'],case) if x.get('render') else None,'svg':svg,'report':report,'format':f'{dims[0]} × {dims[1]}','variant':x['variant'],'paths':er['path_count'],'elapsed_ms':er['elapsed_ms'],'graphic':x['graphic_conformity'],'functional':f'Original: {x["original_static_quality"]}; extracción del especialista: {x["extraction_static_quality"]}','delivery':x['recommendation'],'notes':' '.join(x['observations'])}
            if case=='P01':a['crops']=[[path(f'candidate-{i+1:02}-diagnostic/face-comparison-2x.png',case),'Rostro · original / máscara / render · 2×']]
            else:
                a['render']='controller-supplement-P04/svg-render.png'
                a['notes']+=' Render añadido por el controlador después del cierre P04; no cambia el dictamen histórico NO VERIFICADO del especialista. Suplemento limitado: lectura estática global conservada, manilla con irregularidades locales.'
                a['crops']=[['controller-supplement-P04/handle-comparison-2x.png','Manilla · suplemento del controlador · original / máscara / render · 2×']]
        elif case=='P02':
            stem=x['id'];a={'original':path(x['original'],case),'render':path(stem+'-render.png',case),'svg':path(stem+'-strokes.svg',case),'report':path(stem+'-engine-report.json',case),'format':'1254 × 1254 · 1:1','variant':x['variant'],'paths':x['path_count_diagnostic_only'],'elapsed_ms':x['engine_elapsed_ms'],'graphic':x['graphic_conformity'],'functional':f'Original: {x["static_original"]}; extracción: {x["static_extraction"]}','delivery':x['delivery_recommendation'].replace('?','Ó'),'notes':' '.join(x['observations'])}
        elif case=='P03':
            report=path(f'candidate-{i+1:02}-diagnostic/engine-report.json',case);er=read(report)
            a={'original':path(x['original'],case),'render':path(x['render'],case),'svg':path(x['svg_diagnostic'],case),'report':report,'format':'1254 × 1254 · 1:1','variant':x['variant'],'paths':er['path_count'],'elapsed_ms':er['elapsed_ms'],'graphic':x['graphic_conformity'],'functional':f'Original: {x["static_original"]}; extracción: {x["static_extraction"]}','delivery':x['recommendation'],'notes':x['recommendation_reason']}
        else:
            v=x['variant'];er=read(f'{case}/{v}-engine-report.json')
            a={'original':path(x['source'],case),'render':path(x['render'],case),'svg':path(x['svg'],case),'report':path(v+'-engine-report.json',case),'format':'1254 × 1254 · 1:1','variant':v,'paths':er['path_count'],'elapsed_ms':x['engine_elapsed_ms'],'graphic':x['graphic_conformity'],'functional':f'Original: {x["static_original_quality"]}; extracción: {x["static_extraction_quality"]}','delivery':x['recommendation'],'notes':x['inspection_note'],'crops':[[path(v+'-comparison-head.png',case),'Fosa y ojos · original / máscara / render · 2×']]}
        a['label']=('Inicial' if i==0 or case=='P05' else f'Corrección {i}')+f' · {case} · '+a['variant']
        a['corrections']=0 if case in ('P04','P05') else i
        c['candidates'].append(a)
    if case=='P03':c['notes']='El especialista prefiere C01 para revisión, sin liberarlo como conforme. C02 no resolvió la paleta.'
    cases.append(c)
data={'status':'Campaña ejecutada: 7 iniciales + 4 correcciones = 11 llamadas. Todos los candidatos NO CONFORMES. Evaluación del arquitecto y decisión del Owner pendientes. P04 incluye render complementario del controlador, separado de su resultado histórico.','time_scope':'elapsed_ms muestra tiempo interno del motor; excluye generación y render. Los informes individuales también conservan tiempos de reloj. No es benchmark de rendimiento.','cases':cases}
(R/'campaign-results.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
ledger=[]
for f in sorted((R/'observable-logs').glob('p*.jsonl')):
    n=0
    for l in f.read_text(encoding='utf-8').splitlines():
        row=json.loads(l);p=row['payload'];s=p.get('input','') or p.get('arguments','')
        if p.get('type') in ('custom_tool_call','function_call') and re.search(r'(?:tools\.)?image_gen__imagegen\s*\(',s):
            n+=1;initial=(f.stem=='p05' or n==1)
            ledger.append({'case':f.stem.upper(),'ordinal_within_case':n,'kind':'initial' if initial else 'correction','timestamp_utc':row['timestamp'],'observable_call_id':p.get('call_id'),'log':f'observable-logs/{f.name}'})
summary={'initial':sum(x['kind']=='initial' for x in ledger),'corrections':sum(x['kind']=='correction' for x in ledger),'total':len(ledger),'maximum':11,'events':ledger,'provider_errors_or_blocks':0,'provider_status_source':'all six specialists generation logs plus outputs retained'}
assert (summary['initial'],summary['corrections'],summary['total'])==(7,4,11)
(R/'generation-ledger.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps({'cases':len(cases),'candidates':sum(len(x['candidates']) for x in cases),'generations':len(ledger)}))
