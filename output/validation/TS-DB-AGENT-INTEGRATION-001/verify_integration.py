"""Static documentation/package verification only; never invokes agent or motor."""
from pathlib import Path
import difflib
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import tomllib
import zipfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
CANDIDATE=OUT/'candidate'
ROLE='.codex/agents/dibujante-bocetos.toml'
MAGENTA='.agents/skills/trazostudio-magenta'
ALLOWED_CHANGES={ROLE,f'{MAGENTA}/SKILL.md',f'{MAGENTA}/references/validation.md'}
ALLOWED_ADDITIONS={f'{MAGENTA}/README.md',f'{MAGENTA}/references/graphic-planning.md'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text(path):
    return path.read_text(encoding='utf-8')


def verify_portable(folder):
    config=tomllib.loads(text(folder/'.codex/config.toml'))
    role=config['agents']['dibujante-bocetos']
    target=(folder/'.codex'/role['config_file']).resolve()
    assert target==folder.resolve()/ROLE
    assert not any(k in role for k in ['model','model_provider','model_reasoning_effort'])
    profile=tomllib.loads(text(target))
    assert set(profile)=={'developer_instructions'}
    assert 'Versión del agente: 1.0.0-rc.1' in profile['developer_instructions']
    required=[]; optional=[]; count=0
    for path in folder.rglob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',text(path)):
            count+=1
            resolved=(path.parent/link).resolve()
            if not resolved.exists():
                item={'file':path.relative_to(folder).as_posix(),'link':link}
                if path.name=='README.md' and path.parent!=folder:
                    optional.append(item)
                else:
                    required.append(item)
    absolute=[]
    for path in folder.rglob('*'):
        if path.is_file() and path.suffix in ['.toml','.md','.json']:
            if re.search(r'(?i)(?:[a-z]:[\\/]|file://|/Users/|/home/)',text(path)):
                absolute.append(path.relative_to(folder).as_posix())
    assert not required and not absolute, (required,absolute)
    manifest={line.split('  ',1)[1]:line.split('  ',1)[0] for line in text(folder/'SHA256SUMS').splitlines()}
    assert all(sha(folder/name)==h for name,h in manifest.items())
    return {'registration_profile_toml':'PASS','relative_links_checked':count,
            'broken_operational_links':required,'optional_complementary_links_absent':optional,
            'absolute_path_literals':absolute,'manifest_members_verified':len(manifest)}


def main():
    before=json.loads(text(OUT/'preservation-before.json'))
    changed=sorted(p for p,h in before['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h)
    scope_files={p.relative_to(ROOT).as_posix() for p in ROOT.iterdir() if p.is_file()}
    for base in before['scope'][:-1]:
        scope_files.update(p.relative_to(ROOT).as_posix() for p in (ROOT/base).rglob('*') if p.is_file())
    added=sorted(p for p in scope_files-before['files'].keys() if not p.startswith(OUT.relative_to(ROOT).as_posix()+'/'))
    assert set(changed)==ALLOWED_CHANGES, changed
    assert set(added)==ALLOWED_ADDITIONS, added
    versions={'formatos-boceto':'0.1.0','trazostudio-magenta':'1.0.0-rc.1','validacion-boceto':'0.1.1'}
    validator=Path.home()/'.codex/skills/.system/skill-creator/scripts/quick_validate.py'
    frontmatter={}; snapshot_matches={}
    for name,version in versions.items():
        live=ROOT/'.agents/skills'/name
        proc=subprocess.run([sys.executable,'-X','utf8',str(validator),str(live)],capture_output=True,text=True,encoding='utf-8')
        frontmatter[name]={'version':version,'exit':proc.returncode,'output':proc.stdout+proc.stderr}
        assert proc.returncode==0
        if name=='formatos-boceto':
            assert re.search(r'Versión: \*\*0\.1\.0\*\*',text(live/'README.md'))
        else:
            assert f'version: "{version}"' in text(live/'SKILL.md')
        snapshot_matches[name]=all(sha(p)==sha(CANDIDATE/p.relative_to(ROOT)) for p in live.rglob('*') if p.is_file())
        assert snapshot_matches[name]
    assert sha(ROOT/ROLE)==sha(CANDIDATE/ROLE)
    assert sha(ROOT/'.codex/config.toml')==sha(CANDIDATE/'.codex/config.toml')==before['files']['.codex/config.toml']
    approved=ROOT/'output/validation/TS-DB-SKILLS-CONSOLIDATION-001/proposal/trazostudio-magenta'
    normative={}
    for name in ['common-prompt.md','basic-variant.md','advanced-variant.md']:
        live=ROOT/MAGENTA/'references'/name
        normative[name]=(sha(live)==sha(approved/'references'/name)==sha(OUT/'before'/MAGENTA/'references'/name))
        assert normative[name]
    pattern=r'## Reglas invariantes\n(.*?)\n## '
    invariant_blocks=[re.search(pattern,text(p),re.S).group(1) for p in [ROOT/MAGENTA/'SKILL.md',approved/'SKILL.md',OUT/'before'/MAGENTA/'SKILL.md']]
    assert invariant_blocks[0]==invariant_blocks[1]==invariant_blocks[2]
    install_diff=[]
    for p in sorted(approved.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(approved);live=ROOT/MAGENTA/rel
        if p.read_bytes()!=live.read_bytes():
            assert rel.as_posix() in ['SKILL.md','README.md']
            assert live.read_bytes()==(OUT/'staging/trazostudio-magenta'/rel).read_bytes()
            install_diff.extend(difflib.unified_diff(text(p).splitlines(keepends=True),text(live).splitlines(keepends=True),fromfile='accepted-candidate/'+rel.as_posix(),tofile='installed-rc/'+rel.as_posix()))
    (OUT/'installation-adjustments.diff').write_text(''.join(install_diff),encoding='utf-8')
    diff=[]; inventory=[]
    for rel in sorted(ALLOWED_CHANGES|ALLOWED_ADDITIONS):
        prior=OUT/'before'/rel;after=ROOT/rel
        inventory.append({'path':rel,'change':'modified' if prior.exists() else 'added',
                          'before_sha256':sha(prior) if prior.exists() else None,'after_sha256':sha(after)})
        diff.extend(difflib.unified_diff(text(prior).splitlines(keepends=True) if prior.exists() else [],text(after).splitlines(keepends=True),fromfile='before/'+rel,tofile='installed/'+rel))
    (OUT/'change-inventory.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
    (OUT/'before-after.diff').write_text(''.join(diff),encoding='utf-8')
    lock=json.loads(text(CANDIDATE/'DEPENDENCIES.json'))
    assert lock['agent']['sha256']==sha(CANDIDATE/ROLE) and not lock['agent']['functional_approval']
    assert {s['name']:s['version'] for s in lock['skills']}==versions
    for dep in lock['skills']:
        assert all(sha(CANDIDATE/name)==h for name,h in dep['files'].items())
    sums=CANDIDATE/'SHA256SUMS'
    files=sorted(p for p in CANDIDATE.rglob('*') if p.is_file() and p!=sums)
    hashes={p.relative_to(CANDIDATE).as_posix():sha(p) for p in files}
    sums.write_text(''.join(f'{h}  {name}\n' for name,h in hashes.items()),encoding='utf-8')
    local_result=verify_portable(CANDIDATE)
    candidate_zip=OUT/'dibujante-bocetos-1.0.0-rc.1.zip'
    with zipfile.ZipFile(candidate_zip,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(files+[sums]):z.write(path,path.relative_to(CANDIDATE).as_posix())
    with zipfile.ZipFile(candidate_zip) as z:
        assert z.testzip() is None
        assert set(z.namelist())==set(hashes)|{'SHA256SUMS'}
        assert all(hashlib.sha256(z.read(name)).hexdigest()==h for name,h in hashes.items())
        temporary=Path(tempfile.mkdtemp(prefix='ts-agent-rc-doc-')).resolve()
        assert temporary.parent==Path(tempfile.gettempdir()).resolve() and temporary.name.startswith('ts-agent-rc-doc-')
        assert not temporary.is_relative_to(ROOT)
        z.extractall(temporary)
    portable_result=verify_portable(temporary)
    portable_result['outside_checkout']=True
    portable_result['execution']='static TOML, links and hashes only; no agent inference'
    (OUT/'portable-documentary-check.json').write_text(json.dumps(portable_result,indent=2),encoding='utf-8')
    zip_sha=sha(candidate_zip)
    (OUT/'dibujante-bocetos-1.0.0-rc.1.zip.sha256').write_text(zip_sha+'  '+candidate_zip.name+'\n',encoding='utf-8')
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    git_diff=subprocess.run(['git','diff','--check'],cwd=ROOT,capture_output=True,text=True)
    assert head==before['head'] and git_diff.returncode==0
    result={'documentary_result':'PASS','agent_version':'1.0.0-rc.1','frontmatter':frontmatter,
            'registration_unchanged':True,'model_or_provider_pin_added':False,
            'preexisting_files':len(before['files']),'unchanged_preexisting_files':len(before['files'])-len(changed),
            'authorized_changes':changed,'authorized_additions':added,'unexpected_changes_or_additions':[],
            'baseline_files_unchanged':sum(p.startswith('output/baselines/') for p in before['files']),
            'normative_prompt_files_identical':normative,'five_invariants_text_identical':True,
            'candidate_deployment_snapshots_match':snapshot_matches,'profile_snapshot_matches':True,
            'candidate_file_count':len(files)+1,'candidate_zip_sha256':zip_sha,
            'candidate_zip_crc_and_member_hashes':'PASS','local_package':local_result,
            'portable_documentary_check':'PASS','head_before':before['head'],'head_after':head,
            'git_diff_check_exit':git_diff.returncode,'native_agent_invocation':'NOT RUN',
            'image_generation_calls':0,'integrated_production_tests':'NOT RUN; proposal only',
            'motor_or_render_execution':'NOT RUN','functional_agent_approval':'NOT DECLARED',
            'semantic_review':'documentary contract review by implementer; not independent behavior proof',
            'preservation_scope':before['scope'],
            'limits':['No native reload/selection or inference proof','No generation, engine, coloring or animation proof',
                      'Optional historical README links may not resolve outside checkout','Static archive check is not a production experiment']}
    (OUT/'verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['documentary_result','preexisting_files','unchanged_preexisting_files',
        'authorized_changes','authorized_additions','baseline_files_unchanged','candidate_file_count',
        'candidate_zip_crc_and_member_hashes','native_agent_invocation','functional_agent_approval']}))


if __name__=='__main__':
    main()
