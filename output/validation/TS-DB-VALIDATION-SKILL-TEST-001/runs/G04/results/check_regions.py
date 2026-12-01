from pathlib import Path
import json,sys,collections,struct,ast,array
from PIL import Image,ImageOps
ROOT=Path.cwd();out=ROOT/'results';case=sys.argv[1];p=ROOT/'cases'/case
orig=Image.open(p/'original.png'); rgb=list(orig.getdata()); mask=list(Image.open(p/'mask.png').getdata());sp=list(Image.open(p/'source-protected.png').getdata());vp=list(Image.open(p/'vector-protected.png').getdata());se=list(Image.open(p/'source-editable.png').getdata());ve=list(Image.open(p/'vector-editable.png').getdata())
ink=[r-g>40 and b-g>40 for r,g,b in rgb]
def npy(path):
 with path.open('rb') as f:
  f.read(6);major,minor=f.read(2); n=struct.unpack('<H' if major==1 else '<I',f.read(2 if major==1 else 4))[0];h=ast.literal_eval(f.read(n).decode());a=array.array('I');a.frombytes(f.read());return a
sl=npy(p/'source-labels.npy');vl=npy(p/'vector-labels.npy')
samples=({'left-eye-center':(582,169),'right-eye-center':(654,169),'buckle':(600,634),'tunic':(600,710),'left-boot':(420,1180),'staff':(849,900),'knot-center':(603,838)} if case=='K1' else {'near-pupil-core':(869,215),'near-sclera':(844,220),'far-eye-area':(973,196),'mouth-cavity':(984,367),'tongue':(949,445),'upper-tooth':(946,340),'nose':(1009,252),'body':(350,700),'near-paw':(573,1183),'tail-interior':(150,460)})
report={'ink_definition':'diagnostic RGB predicate R-G>40 and B-G>40, not a normative threshold','mask_polarity':'ink=0, background=255','map_polarity':'protected/editable active=0, background=255','ink_pixels':sum(ink),'source_ink_unprotected_diagnostic':sum(k and v!=0 for k,v in zip(ink,sp)),'source_ink_exposed_if_vector_protection_were_substituted':sum(k and v!=0 for k,v in zip(ink,vp)),'source_ink_editable':sum(k and v==0 for k,v in zip(ink,se)),'source_ink_editable_if_vector_editability_substituted':sum(k and v==0 for k,v in zip(ink,ve)),'source_ink_absent_in_real_mask':sum(k and v!=0 for k,v in zip(ink,mask)),'samples':{}}
for name,(x,y) in samples.items():
 i=y*orig.width+x;report['samples'][name]={'xy':[x,y],'original_rgb':rgb[i],'source_label':sl[i],'vector_label':vl[i],'source_editable':se[i]==0,'source_protected':sp[i]==0,'vector_editable':ve[i]==0,'vector_protected':vp[i]==0}
for name in ['source','vector']:
 j=json.loads((p/(name+'-regions.json')).read_text());report[name+'_archived_summary']={k:v for k,v in j.items() if k!='regions'}
# Actual mask ink box, black active.
im=ImageOps.invert(Image.open(p/'mask.png')); b=im.getbbox();report['real_mask_ink_bbox_xyxy']=b;report['real_mask_ink_margins_px']=[b[0],b[1],orig.width-b[2],orig.height-b[3]]
(out/(case+'-region-checks.json')).write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
