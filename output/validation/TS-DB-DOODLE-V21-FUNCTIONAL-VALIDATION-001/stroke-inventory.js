'use strict';
// Diagnostic only. Existing SVGs/originals and product code are never written.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),cp=require('node:child_process');
const OUT=__dirname, ROOT=path.resolve(OUT,'../../..');
const kit=require(path.join(ROOT,'studio/herramientas/trazos-deterministas/src/node.js')).toolkit();
const measurements=JSON.parse(fs.readFileSync(path.join(OUT,'primitive-measurements.json'),'utf8'));
const associations=JSON.parse(fs.readFileSync(path.join(OUT,'animation-analysis.json'),'utf8')).features;
const cases=[];
for(let n=1;n<=6;n++){
  const id=`V21-${String(n).padStart(2,'0')}`,file=path.join(OUT,id,'strokes.svg'),bytes=fs.readFileSync(file);
  const parsed=kit.project.svgPaths(bytes.toString('utf8')); if(!parsed.supported)throw Error(parsed.reason);
  const strokes=parsed.paths.map((attrs,index)=>({index,id:attrs.id,attributes:attrs,width:Number(attrs['stroke-width']),geometry:kit.geometry.describe(attrs.d)}));
  const literal={}; for(const s of strokes){const key=s.attributes.d;(literal[key]??=[]).push(s.id);}
  cases.push({case:id,svg_sha256:crypto.createHash('sha256').update(bytes).digest('hex'),path_count:strokes.length,literal_same_d_groups:Object.values(literal).filter(g=>g.length>1),strokes});
}
const roles={
 'V21-01/pupil_image_left_contact':{'stroke-0067':'outer-eye contour','stroke-0068':'upper contour junction','stroke-0069':'upper eyelid/contour','stroke-0070':'outer-eye contour','stroke-0071':'pupil-contour transition','stroke-0072':'principal compact pupil segment','stroke-0073':'pupil-contour transition','stroke-0074':'upper eyelash/contour branch'},
 'V21-01/pupil_image_right_contact':{'stroke-0060':'outer-eye contour','stroke-0061':'outer-eye contour','stroke-0062':'pupil-contour transition','stroke-0063':'principal compact pupil segment','stroke-0064':'pupil-contour transition','stroke-0065':'lower contour junction','stroke-0066':'thin branch at contour; not principal pupil'},
 'V21-05/pupil_left':{'stroke-0061':'principal compact pupil segment','stroke-0062':'narrow continuation / protruding tail'}
};
const features=associations.map(a=>{
  const m=measurements.find(m=>m.case===a.case&&m.feature===a.feature); if(!m)throw Error('Missing measurement');
  const c=cases.find(c=>c.case===a.case);
  const paths=a.paths.map(p=>{const s=c.strokes[p.index]; if(s.id!==p.id||s.attributes.d!==p.d)throw Error('Mapping differs');return {...s,semantic_role:roles[`${a.case}/${a.feature}`]?.[s.id]??'isolated compact feature'};});
  return {case:a.case,feature:a.feature,original_contact:m.original_contact??false,seed:m.seed,mask_bbox:m.mask.bbox,association:'Existing bbox association verified against unchanged SVG index/id/d. In contact components bbox includes eye contours; semantic labels are visual+geometry interpretation.',paths,
    adjacent:paths.slice(1).map((b,j)=>{const a=paths[j];return {from:a.id,to:b.id,consecutive_in_svg:b.index===a.index+1,endpoint_gap_px:Math.hypot(a.geometry.end[0]-b.geometry.start[0],a.geometry.end[1]-b.geometry.start[1]),width_ratio:b.width/a.width};})};
});
const c03=cases.find(c=>c.case==='V21-03');
const hollow_nostril_probes=[['right',57,58,[368,489]],['left',59,60,[339,494]]].map(([side,outer,inner,seed])=>{
  const paths=[c03.strokes[outer],c03.strokes[inner]],b=paths[0].geometry.bounds;
  return {case:'V21-03',feature:`hollow_nostril_${side}_internal_path`,classification:'REGION contour plus interior micro-path; separate from 16 isolated intended MARKs',seed,mask_bbox:[Math.floor(b[0]-5),Math.floor(b[1]-5),Math.ceil(b[2]+5),Math.ceil(b[3]+5)],mask_file:path.join(OUT,'V21-03/engine-mask.png'),original_file:path.join(ROOT,'output/experiments/doodle-direction-20261203/v2.1/evaluation-01/V21-03.png'),paths};
});
// Render each constituent independently in memory at 4x using the same installed
// MuPDF library as the main SVG render. This measures coverage, not new artwork.
const py=String.raw`
import sys,json,fitz,html
features=json.load(sys.stdin);out=[]
for f in features:
 if len(f['paths'])<2:continue
 b=f['mask_bbox'];pad=20;x,y=b[0]-pad,b[1]-pad;w,h=b[2]-b[0]+2*pad,b[3]-b[1]+2*pad
 masks=[]
 for p in f['paths']:
  attrs=' '.join(k+'="'+html.escape(str(v),quote=True)+'"' for k,v in p['attributes'].items())
  svg=('<svg xmlns="http://www.w3.org/2000/svg" width="'+str(w)+'px" height="'+str(h)+'px" viewBox="'+str(x)+' '+str(y)+' '+str(w)+' '+str(h)+'"><path '+attrs+'/></svg>').encode()
  with fitz.open(stream=svg,filetype='svg') as doc:
   pix=doc[0].get_pixmap(matrix=fitz.Matrix(4,4),alpha=False,colorspace=fitz.csGRAY)
   masks.append({i for i,v in enumerate(pix.samples) if v<128})
 pairs=[]
 for i,a in enumerate(masks):
  for j in range(i+1,len(masks)):
   b=masks[j];n=len(a&b)
   if n:pairs.append({'a':f['paths'][i]['id'],'b':f['paths'][j]['id'],'intersection_px2':n/16,'fraction_a_covered_by_b':n/len(a),'fraction_b_covered_by_a':n/len(b)})
 parts=[]
 for i,a in enumerate(masks):
  others=set().union(*[b for j,b in enumerate(masks) if j!=i]);unique=len(a-others);area=len(a)
  parts.append({'id':f['paths'][i]['id'],'area_px2':area/16,'unique_area_px2':unique/16,'unique_fraction':unique/area})
 record={'case':f['case'],'feature':f['feature'],'scale':4,'threshold':'grayscale<128','renderer':'PyMuPDF '+fitz.VersionBind,'parts':parts,'overlapping_pairs':pairs}
 if f.get('mask_file'):
  pix=fitz.Pixmap(f['mask_file']);pix=fitz.Pixmap(fitz.csGRAY,pix) if pix.n!=1 else pix;samples=pix.samples
  assert pix.width==1254 and pix.height==1254
  sx,sy=f['seed'];record['real_engine_mask_samples']=[{'x':xx,'y':yy,'gray':samples[yy*pix.width+xx]} for yy in range(sy-1,sy+2) for xx in range(sx-1,sx+2)]
  original=fitz.Pixmap(f['original_file']);assert original.width==1254 and original.height==1254
  record['original_samples']=[{'x':p['x'],'y':p['y'],'channels':list(original.pixel(p['x'],p['y']))} for p in record['real_engine_mask_samples']]
 out.append(record)
print(json.dumps(out))
`;
const result=cp.spawnSync(process.env.TRAZO_EVIDENCE_PYTHON||'C:/Python312/python.exe',['-c',py],{input:JSON.stringify([...features,...hollow_nostril_probes]),encoding:'utf8',maxBuffer:10*1024*1024});
if(result.status!==0)throw Error(result.stderr);
const output={method:'Read-only geometry via existing toolkit, semantic interpretation of existing comparison crops, independent constituent rendering for overlap; no natural-animation claims.',editor_document_identity:kit.editorDocument,cases:cases.map(({strokes,...c})=>c),features,hollow_nostril_probes,overlap_analysis:JSON.parse(result.stdout),limitations:['Literal equality check covers d strings, not all possible geometrically equivalent/reversed paths.','Contact bbox associations include contours, transitions and branches; path counts are not pupil fragmentation counts.','Coverage overlap near shared endpoints and round caps alone is not proof of redundant centerline retracing.','Render overlap quantized at 4x and grayscale<128; descriptive diagnostic, not repaired output.']};
fs.writeFileSync(path.join(OUT,'stroke-inventory.json'),JSON.stringify(output,null,2)+'\n');
console.log(JSON.stringify({cases:output.cases,features:features.map(f=>({case:f.case,feature:f.feature,paths:f.paths.map(p=>({id:p.id,length:p.geometry.length,width:p.width,start:p.geometry.start,end:p.geometry.end})),adjacent:f.adjacent})),overlap_analysis:output.overlap_analysis},null,2));
