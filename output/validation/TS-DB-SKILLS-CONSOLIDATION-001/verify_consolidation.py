"""Document/integrity verification for this consolidation only; no behavioral experiment."""
from pathlib import Path
import difflib
import hashlib
import json
import re
import subprocess
import sys

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
LIVE=ROOT/'.agents/skills'
ALLOWED={'.agents/skills/validacion-boceto/SKILL.md',
         '.agents/skills/validacion-boceto/README.md',
         '.agents/skills/validacion-boceto/references/defect-classification.md'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text(path):
    return path.read_text(encoding='utf-8')


def main():
    before=json.loads(text(OUT/'preservation-before.json'))
    changed=[p for p,h in before['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
    unexpected_changes=sorted(set(changed)-ALLOWED)
    missing_allowed_changes=sorted(ALLOWED-set(changed))
    scope_files={p.relative_to(ROOT).as_posix() for p in ROOT.iterdir() if p.is_file()}
    for base in before['scope'][:-1]:
        scope_files.update(p.relative_to(ROOT).as_posix() for p in (ROOT/base).rglob('*') if p.is_file())
    unexpected_additions=sorted(p for p in scope_files-before['files'].keys() if not p.startswith(OUT.relative_to(ROOT).as_posix()+'/'))
    val=LIVE/'validacion-boceto'
    candidate=OUT/'proposal/trazostudio-magenta'
    copied=OUT/'proposal/validacion-boceto'
    norm_files=['common-prompt.md','basic-variant.md','advanced-variant.md']
    prompts_identical={name:sha(LIVE/'trazostudio-magenta/references'/name)==sha(candidate/'references'/name) for name in norm_files}
    invariant_pattern=r'## Reglas invariantes\n(.*?)\n## '
    old_invariants=re.search(invariant_pattern,text(LIVE/'trazostudio-magenta/SKILL.md'),re.S).group(1)
    new_invariants=re.search(invariant_pattern,text(candidate/'SKILL.md'),re.S).group(1)
    snapshot_equal=all(sha(p)==sha(copied/p.relative_to(val)) for p in val.rglob('*') if p.is_file())
    frontmatter={}
    validator='C:/Users/cvaldes/.codex/skills/.system/skill-creator/scripts/quick_validate.py'
    for name,path in [('validacion-boceto-0.1.1',val),('trazostudio-magenta-1.0.0-rc.1',candidate)]:
        proc=subprocess.run([sys.executable,'-X','utf8',validator,str(path)],capture_output=True,text=True,encoding='utf-8')
        frontmatter[name]={'exit':proc.returncode,'output':proc.stdout+proc.stderr}
    broken,optional=[],[]
    count=0
    for folder in [val,candidate,copied]:
        for path in folder.rglob('*.md'):
            for link in re.findall(r'\]\(([^)]+)\)',text(path)):
                target=(path.parent/link).resolve(); count+=1
                if not target.exists():
                    item={'file':str(path.relative_to(ROOT)),'link':link}
                    if folder==copied and path.name=='README.md':optional.append(item)
                    else:broken.append(item)
    diffs=[]
    inventory=[]
    for skill,after,status in [('validacion-boceto',val,'active documentary clarification'),
                               ('trazostudio-magenta',candidate,'proposal only; not installed')]:
        prior=OUT/'before'/skill
        names={p.relative_to(prior).as_posix() for p in prior.rglob('*') if p.is_file()}
        names|={p.relative_to(after).as_posix() for p in after.rglob('*') if p.is_file()}
        for name in sorted(names):
            old=prior/name;new=after/name
            old_hash=sha(old) if old.exists() else None
            new_hash=sha(new) if new.exists() else None
            inventory.append({'skill':skill,'path':name,'status':status,'before_sha256':old_hash,
                              'after_sha256':new_hash,'changed_or_added':old_hash!=new_hash})
            if old_hash!=new_hash:
                diffs.extend(difflib.unified_diff(text(old).splitlines(keepends=True) if old.exists() else [],
                    text(new).splitlines(keepends=True) if new.exists() else [],
                    fromfile=f'before/{skill}/{name}',tofile=f'{status}/{skill}/{name}'))
    (OUT/'before-after.diff').write_text(''.join(diffs),encoding='utf-8')
    (OUT/'change-inventory.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
    # Record source documents/assets used for consolidation; no image processing.
    documents=[
      'TS-DB-INK-PRIMITIVES-001/INK-PRIMITIVES-TEST-001.md',
      'TS-DB-MAGENTA-CONTRACT-REVISION-001/MAGENTA-CONTRACT-REVISION-DESIGN-001.md',
      'TS-DB-MAGENTA-CONTRACT-IMPLEMENTATION-001/MAGENTA-CONTRACT-IMPLEMENTATION-001.md',
      'TS-DB-MAGENTA-CONTRACT-IMPLEMENTATION-001/trazostudio-magenta-c1-experimental/references/classes.md',
      'TS-DB-MAGENTA-CONTRACT-IMPLEMENTATION-001/trazostudio-magenta-c1-experimental/references/comparison-c0-c1.md',
      'TS-DB-MAGENTA-REFERENCES-IMPLEMENTATION-001/MAGENTA-REFERENCES-IMPLEMENTATION-001.md',
      'TS-DB-MAGENTA-REFERENCES-IMPLEMENTATION-001/generator-index.json',
      'TS-DB-MAGENTA-FACTORIAL-PILOT-001/MAGENTA-FACTORIAL-PILOT-001.md',
      'TS-DB-FUNCTIONAL-QUALITY-REVIEW-001/FUNCTIONAL-QUALITY-REVIEW-001.md',
      'TS-DB-FUNCTIONAL-QUALITY-REVIEW-001/restrictions-evidence.md',
      'TS-DB-QUALITY-CONTRACT-001/QUALITY-CONTRACT-DESIGN-001.md',
      'TS-DB-VALIDATION-SKILL-TEST-001/VALIDACION-BOCETO-TEST-001.md']
    sources=[ROOT/'output/validation'/name for name in documents]
    sources+=sorted((ROOT/'output/validation/TS-DB-MAGENTA-REFERENCES-IMPLEMENTATION-001/positive').glob('*'))
    source_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in sources if p.is_file()}
    (OUT/'source-hashes.json').write_text(json.dumps(source_hashes,indent=2),encoding='utf-8')
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    diff=subprocess.run(['git','diff','--check'],cwd=ROOT,capture_output=True,text=True)
    versions_ok=('version: "0.1.1"' in text(val/'SKILL.md') and 'version: "1.0.0-rc.1"' in text(candidate/'SKILL.md'))
    report={'scope':before['scope'],'preexisting_files':len(before['files']),
            'authorized_active_changes':sorted(ALLOWED),'actual_active_changes':sorted(changed),
            'unexpected_changes':unexpected_changes,'missing_authorized_changes':missing_allowed_changes,
            'unexpected_additions':unexpected_additions,'unchanged_preexisting_files':len(before['files'])-len(changed),
            'baseline_files':sum(p.startswith('output/baselines/') for p in before['files']),
            'frontmatter':frontmatter,'versions_match_proposal':versions_ok,
            'normative_prompt_files_identical':prompts_identical,
            'five_invariants_text_identical':old_invariants==new_invariants,
            'validation_distribution_snapshot_identical':snapshot_equal,
            'markdown_links_checked':count,'broken_required_links':broken,
            'portable_validation_readme_optional_unresolved':optional,
            'head_before':before['head'],'head_after':head,'git_diff_check_exit':diff.returncode,
            'git_diff_check_output':diff.stdout+diff.stderr,
            'behavioral_tests':'NOT RUN; no extension of v0.1.0 evidence to new versions',
            'material_graphic_obligation_changes_applied':False,
            'semantic_review':'documentary review by implementer; rationale in SKILLS-CONSOLIDATION-001.md',
            'limits':['No new generative or extraction experiment','No native agent integration or functional approval',
                      'Preservation applies to declared scope, excluding git metadata, environment, worktrees, work and root caches']}
    ok=(not any([unexpected_changes,missing_allowed_changes,unexpected_additions,broken])
        and all(prompts_identical.values()) and old_invariants==new_invariants and snapshot_equal
        and versions_ok and all(v['exit']==0 for v in frontmatter.values())
        and head==before['head'] and diff.returncode==0)
    report['documentary_result']='PASS' if ok else 'FAIL'
    (OUT/'verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['documentary_result','preexisting_files','unchanged_preexisting_files',
        'actual_active_changes','unexpected_changes','baseline_files','normative_prompt_files_identical',
        'five_invariants_text_identical','broken_required_links']}))
    return 0 if ok else 1


if __name__=='__main__':
    raise SystemExit(main())
