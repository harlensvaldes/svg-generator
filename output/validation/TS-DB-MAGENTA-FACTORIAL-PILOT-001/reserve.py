from prepare import *
import sys
id=sys.argv[1]
for line in (O/'frozen-manifest.sha256').read_text().splitlines():
 h,p=line.split('  ',1);assert sha(O/p)==h,('frozen drift',p)
ledger=json.loads((O/'call-ledger.json').read_text());rows=json.loads((O/'frozen/matrix.json').read_text())
assert ledger['stop'] is None and len(ledger['reserved'])<24
assert id==rows[len(ledger['reserved'])]['id'] and id not in ledger['reserved']
ledger['reserved'].append(id);dump(O/'call-ledger.json',ledger)
print(json.dumps(next(r for r in rows if r['id']==id)))
