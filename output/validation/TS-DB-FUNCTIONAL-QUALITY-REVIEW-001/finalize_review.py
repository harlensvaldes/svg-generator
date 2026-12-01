"""Verify archived-source review and package it. Does not import/run the engine."""
from prepare_review import *
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
import csv,collections,xml.etree.ElementTree as ET,zipfile
import numpy as np
from PIL import Image

index=load(O/'history-index.json');allegations=load(O/'historical-allegations.json')
inventory=load(O/'inventory.json')['defects'];summary=load(O/'classification-summary.json')
measure=load(O/'existing-technical-measurements.json');browser=load(O/'gallery-browser-check.json')
assert len(index)==22 and len(inventory)==43 and len({d['physical_event_id'] for d in inventory})==42
assert {d['defect_id'] for d in inventory}=={d['defect_id'] for d in allegations}
assert [d['historical_reports'] for d in inventory]==[d['historical_reports'] for d in allegations]
assert set(x['id'] for x in index)==set(x['id'] for x in measure)
rows={x['id']:x for x in load(P/'results-by-request.json') if x['evaluation']}
seen={(d['blind_id'],h['reviewer'],h['criterion'],h['note']) for d in allegations for h in d['historical_reports']}
failed_reports=0
for reviewer in ['a','b']:
 for x in load(P/'reviews'/f'reviewer-{reviewer}.json')['images']:
  for criterion,v in x['criteria'].items():
   if any(v.get(k)=='FAIL' for k in ['status','status_C0','status_C1','C0','C1']):
    failed_reports+=1
    assert (x['id'],reviewer.upper(),criterion,v.get('note','')) in seen,(reviewer,x['id'],criterion)
source_checks=[]
for x in index:
 assert x['historical']==rows[x['id']]['evaluation'],x['id']
 assert sha(R/x['original'])==x['original_sha256'] and sha(R/x['svg'])==x['svg_sha256']
 im=Image.open(R/x['original']);arr=np.asarray(im.convert('RGB'));svg=ET.parse(R/x['svg']).getroot()
 paths=svg.findall('{http://www.w3.org/2000/svg}path')
 assert im.size==(1254,1254) and svg.attrib['viewBox']=='0 0 1254 1254'
 assert len(paths)==next(m['paths'] for m in measure if m['id']==x['id'])
 source_checks.append({'id':x['id'],'original_sha256':sha(R/x['original']),'svg_sha256':sha(R/x['svg']),'preview_sha256':sha(R/x['preview']),'original_mode':im.mode,'dimensions':list(im.size),'exact_magenta_pixels':int(np.all(arr==[255,0,255],axis=2).sum()),'svg_XML_parses':True,'svg_paths':len(paths),'all_paths_fill_none':all(y.attrib.get('fill')=='none' for y in paths)})
assert sum(x['exact_magenta_pixels']==0 for x in source_checks)==20
assert {x['id']:x['exact_magenta_pixels'] for x in source_checks if x['exact_magenta_pixels']}=={'FP-02':7,'FP-05':8}
assert [x['id'] for x in index if x['historical']['c0_graphic']=='PASS']==['FP-06','FP-12']
assert [x['id'] for x in index if x['historical']['c1_graphic']=='PASS']==['FP-06','FP-12']
assert all(m['mask_ink_not_protected_original']==0 and m['editable_protected_overlap_original']==0 and m['editable_protected_overlap_extracted']==0 for m in measure)
for name,n in [('inventory.csv',43),('functional-impact-matrix.csv',43),('owner-case-index.csv',22)]:
 with (O/name).open(encoding='utf-8-sig',newline='') as f:assert len(list(csv.DictReader(f)))==n,name

class Links(HTMLParser):
 def __init__(self):super().__init__();self.urls=[];self.ids=[];self.articles=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.append(a['id'])
  for key in ['href','src']:
   if a.get(key):self.urls.append(a[key])
  self.articles+=tag=='article'
links=Links();links.feed((O/'gallery.html').read_text(encoding='utf-8'))
assert links.articles==22 and len(links.ids)==len(set(links.ids))
for href in links.urls:
 u=urlsplit(href)
 if u.scheme or u.netloc:continue
 if u.path:assert (O/unquote(u.path)).exists(),href
 elif u.fragment:assert u.fragment in links.ids,href
assert browser['images_loaded']==87 and browser['cases']==22 and browser['page_errors_during_interaction']==[]
assert browser['mobile_horizontal_overflow'] is False
manifest_checks=0
for line in (P/'manifest.sha256').read_text(encoding='utf-8-sig').splitlines():
 if not line.strip():continue
 expected,relative=line.split('  ',1);file=P/relative
 assert file.is_file() and sha(file)==expected,relative
 manifest_checks+=1
before=load(O/'protected-before.json');after=snapshot()
changed=[p for p,h in before.items() if after.get(p)!=h]
assert not changed,changed
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True)==(O/'head-before.txt').read_text()
extras=sorted(set(after)-set(before))
verification={
 'date_client':'2026-12-01','status':'CHECKS_COMPLETED; no new product approvals',
 'scope':{'existing_images':22,'existing_SVG':22,'new_generative_calls':0,'new_extractions':0,'new_segmentations':0,'E2E_coloring_executed':False,'VideoScribe_executed':False,'historical_verdicts_changed':False,'new_acceptance_verdicts':0},
 'history':{'complete_evaluation_objects_equal':True,'historical_FAIL_images':20,'historical_PASS_controls':['FP-06','FP-12'],'A_B_FAIL_reports_covered':failed_reports,'historical_reason_records':43,'physical_events_after_duplicate_link':42,'pilot_manifest_members_verified':manifest_checks,'pilot_conclusion_preserved':'INCONCLUSO'},
 'protected_state':{'before_files':len(before),'changed_or_missing':changed,'HEAD_equal':True,'new_paths_outside_review_not_in_before':extras,'note':'Additions are reported separately; no previous file removed or rewritten. Own ZIP sidecars may appear here on a repeated packaging run.'},
 'source_files':source_checks,
 'measurements':{'own_mask_ink_unprotected_all':0,'own_protected_editable_overlap_all':0,'source_ink_intersects_reconstruction_editable_range':[min(x['original_ink_editable_if_reconstruction_used'] for x in measure),max(x['original_ink_editable_if_reconstruction_used'] for x in measure)],'IoU_range':[min(x['iou'] for x in measure),max(x['iou'] for x in measure)],'paths_range':[min(x['paths'] for x in measure),max(x['paths'] for x in measure)],'interpretation':'Cross-map intersection is a conditional source-substitution risk, not damage from executed coloring. Global metrics do not establish local semantic fidelity or new thresholds.'},
 'coverage_and_links':{'inventory_rows':43,'impact_rows':43,'case_rows':22,'gallery_cases':22,'local_HTML_links_resolve':True,'CSV_encoding':'UTF-8 BOM','JSON_and_HTML_encoding':'UTF-8'},
 'classification':summary,'browser_check':browser,
 'archive_validation':'ZIP CRC and all member hashes are checked after writing; receipt next to the ZIP, outside this manifest.',
 'limits':['No new PASS/FAIL or retrospective approval','No controlled causal trial or blind reevaluation','One new subject reviewer per image; no double new evaluation of each image','No fresh rendering in a second SVG viewer','No universal size/IoU/path thresholds','Rubric needs Owner approval before future use']
}
dump(O/'verification.json',verification)
files=sorted(p for p in O.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='manifest.sha256')
(O/'manifest.sha256').write_text(''.join(f'{sha(p)}  {p.relative_to(O).as_posix()}\n' for p in files),encoding='utf-8')
files.append(O/'manifest.sha256')
archive=O.parent/'FUNCTIONAL-QUALITY-REVIEW-001.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in sorted(files):z.write(p,(Path(O.name)/p.relative_to(O)).as_posix())
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(files)
 for p in files:
  member=(Path(O.name)/p.relative_to(O)).as_posix()
  assert hashlib.sha256(z.read(member)).hexdigest()==sha(p),member
receipt={'archive':archive.name,'sha256':sha(archive),'bytes':archive.stat().st_size,'members':len(files),'CRC_valid':True,'all_member_hashes_match':True,'native_originals_and_SVGs_not_duplicated':True,'requires_adjacent_pilot_for_full_native_audit':True}
dump(O.parent/'FUNCTIONAL-QUALITY-REVIEW-001.zip-verification.json',receipt)
(O.parent/'FUNCTIONAL-QUALITY-REVIEW-001.zip.sha256').write_text(f'{receipt["sha256"]}  {archive.name}\n',encoding='utf-8')
print(json.dumps({'history_unchanged':True,'protected_files_unchanged':len(before),'prior_pilot_hashes_verified':manifest_checks,'historical_FAIL_reports_covered':failed_reports,'cases':22,'records':43,'events':42,'ZIP':receipt},ensure_ascii=False))
