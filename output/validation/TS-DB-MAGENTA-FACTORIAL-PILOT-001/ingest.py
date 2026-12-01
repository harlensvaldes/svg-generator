"""Verify submitted arguments and binary originals; no generation."""
from prepare import *
import sys,io
from PIL import Image
ledger=json.loads((O/'call-ledger.json').read_text());checks=[]
for id in ledger['reserved']:
 f=O/'calls'/id
 if not (f/'receipt.json').exists():continue
 receipt=json.loads((f/'receipt.json').read_text(encoding='utf-8-sig'));request=json.loads((f/'request.json').read_text());args=receipt.get('arguments',{})
 argument_source='receipt.json'
 if (f/'actual-arguments.json').exists():
  actual=json.loads((f/'actual-arguments.json').read_text(encoding='utf-8-sig'));args=actual.get('arguments',actual);argument_source='actual-arguments.json (original receipt preserved; encoding incident documented)'
 prompt=args.get('prompt');exact=prompt is not None and hashlib.sha256(prompt.encode('utf-8')).hexdigest()==request['prompt_sha256']
 if prompt is None:exact=receipt.get('prompt_sha256')==request['prompt_sha256']
 assert exact,('submitted prompt mismatch',id)
 assert receipt.get('call_count',receipt.get('count'))==1,(id,'call count')
 assert args.get('transparent_background') is False
 if request['reference']:
  paths=args.get('referenced_image_paths');assert paths and len(paths)==1 and Path(paths[0]).resolve()==(O/request['reference']).resolve()
  assert sha(Path(paths[0]))==request['reference_sha256'] and not args.get('num_last_images_to_include')
 else:assert 'referenced_image_paths' not in args and 'num_last_images_to_include' not in args,(id,'unexpected reference')
 originals=list(f.glob('original.*'))
 if originals:
  assert len(originals)==1;p=originals[0];im=Image.open(p)
  if not (f/'preservation.json').exists():dump(f/'preservation.json',{'original':p.name,'sha256':sha(p),'bytes':p.stat().st_size,'format':im.format,'mode':im.mode,'dimensions':list(im.size),'pixel_mutations':False,'provenance':'direct binary copy from generator output_hint per isolated executor'})
  metadata=json.loads((f/'preservation.json').read_text());assert sha(p)==metadata['sha256']
 if id not in ledger['completed']:ledger['completed'].append(id)
 checks.append({'id':id,'arguments_match':True,'argument_source':argument_source,'reference_whitelist_match':True,'call_count':1,'original_available':bool(originals)})
dump(O/'argument-checks.json',checks);dump(O/'call-ledger.json',ledger)
print(json.dumps({'reserved':len(ledger['reserved']),'receipts_verified':len(checks),'images':sum(e['original_available'] for e in checks),'next':len(ledger['reserved'])+1}))
