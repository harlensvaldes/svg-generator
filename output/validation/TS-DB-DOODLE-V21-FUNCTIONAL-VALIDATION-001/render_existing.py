from pathlib import Path
import json,hashlib
import fitz

OUT=Path(__file__).resolve().parent
records=[]
for i in range(1,7):
 d=OUT/f'V21-{i:02d}';source=d/'strokes.svg';target=d/'svg-render.png'
 if target.exists(): raise FileExistsError(target)
 fitz.TOOLS.mupdf_warnings(reset=True)
 with fitz.open(source) as document:
  assert len(document)==1
  pix=document[0].get_pixmap(matrix=fitz.Matrix(1,1),alpha=False)
  pix.save(target)
 records.append({'id':d.name,'renderer':'PyMuPDF/MuPDF','version':fitz.VersionBind,'matrix':[1,1],'alpha':False,'size':[pix.width,pix.height],'warnings':fitz.TOOLS.mupdf_warnings(reset=True),'svg_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'render_sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
(OUT/'render-records.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print(json.dumps(records,indent=2))
