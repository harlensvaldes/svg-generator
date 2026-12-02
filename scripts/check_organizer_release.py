"""Read-only stable identities, unchanged contracts and installation checks.

No artistic case or product mutation. Validation-only Python dependencies may be
supplied outside the product with --dependency-path.
"""
import argparse, copy, hashlib, importlib.util, json, re, sys, tomllib
from pathlib import Path

VERSIONS={'inspeccion-trazos':'0.1.0','organizador-estudio':'2.0.0','validacion-secuencia':'0.1.0'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--skill-validator',type=Path,required=True)
    p.add_argument('--dependency-path',type=Path,action='append',default=[])
    a=p.parse_args()
    for folder in a.dependency_path:sys.path.insert(0,str(folder.resolve()))
    import yaml
    from jsonschema import Draft202012Validator as Validator
    spec=importlib.util.spec_from_file_location('skill_quick_validate',a.skill_validator)
    quick=importlib.util.module_from_spec(spec);spec.loader.exec_module(quick)
    root=a.root.resolve();checks=[]
    for name,version in VERSIONS.items():
        folder=root/'.agents/skills'/name
        valid,message=quick.validate_skill(folder);assert valid,(name,message)
        front=yaml.safe_load((folder/'SKILL.md').read_text(encoding='utf-8').split('---',2)[1])
        dep=json.loads((folder/'dependencies.json').read_text(encoding='utf-8'))
        assert front['name']==name and front['metadata']['version']==version==dep['version']
        assert dep['skill']==name and dep['otherSkillsRequired']==[]
        assert dep['mandatory']['trazos-deterministas']['version']=='0.1.0-rc.4'
        assert dep['mandatory']['studio-organization']['version']=='0.1.0-rc.2'
        assert all(x['contract']==1 and x['bundled'] is False for x in dep['mandatory'].values())
        assert dep['toolsDocumentationSha256']==hashlib.sha256((folder/'references/herramientas.md').read_bytes()).hexdigest()
        schema=json.loads((folder/'references/contrato.schema.json').read_text(encoding='utf-8'))
        Validator.check_schema(schema);v=Validator(schema)
        sample=json.loads((folder/'references/example.json').read_text(encoding='utf-8'));v.validate(sample)
        assert schema['properties']['skillVersion']['const']==version
        wrong=copy.deepcopy(sample);wrong['skillVersion']=version+'-rc.2';assert not v.is_valid(wrong)
        negative=['candidate identity rejected']
        if name=='validacion-secuencia':
            wrong=copy.deepcopy(sample);wrong['persistence'].update(verdict='PASS',mode='archivo-leido');assert not v.is_valid(wrong)
            wrong=copy.deepcopy(sample);wrong['integrity']['verdict']='PASS'
            fields=[k for k in wrong['integrity'] if 'report' in k.lower()];assert fields
            for key in fields:wrong['integrity'][key]=None
            assert not v.is_valid(wrong);negative+=['read-only file does not certify reopen','PASS requires integrity report']
        links=0
        for doc in folder.rglob('*.md'):
            for link in re.findall(r'(?<!!)\[[^\]]+\]\(([^\s)]+)\)',doc.read_text(encoding='utf-8')):
                if '://' in link or link.startswith('#'):continue
                target=(doc.parent/link.split('#')[0]).resolve();assert target.is_relative_to(folder) and target.is_file(),(doc,link)
                links+=1
        checks.append({'skill':name,'version':version,'frontmatter':'PASS','dependencies':'PASS','schemaExample':'PASS','negativeControls':negative,'localLinks':links})
    profile=tomllib.loads((root/'.codex/agents/organizador-trazos.toml').read_text(encoding='utf-8'))
    core=(root/'agents/organizador-trazos/CORE.md').read_text(encoding='utf-8')
    agent=json.loads((root/'agents/organizador-trazos/dependencies.json').read_text(encoding='utf-8'))
    assert profile['name']=='organizador-trazos' and core in profile['developer_instructions']
    assert 'model' not in profile and 'model_provider' not in profile
    assert agent['version']=='1.0.0' and {s['name']:s['version'] for s in agent['skills']}==VERSIONS
    assert agent['sharedDependency']['version']=='0.1.0-rc.4' and agent['organization']['version']=='0.1.0-rc.2'
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps({'status':'PASS','skills':checks,'agentVersion':'1.0.0','embeddedCore':'exact','model':'inherited','scope':'release identity/schema checks; no artistic or live project operations'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','skills':len(checks),'agent':'1.0.0'}))

if __name__=='__main__':main()
