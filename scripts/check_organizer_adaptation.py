"""Validate skill packages and their examples against real discovery schemas.

Run the CJS companion first to capture the real API descriptor and fixture request.
Requires PyYAML and jsonschema (2020-12); verification dependencies may be provided
with --dependency-path, without adding them to product dependencies or packages.
"""
import argparse,copy,hashlib,importlib.util,json,re,subprocess,sys,tomllib
from pathlib import Path

VERSIONS={'inspeccion-trazos':'0.1.0-rc.2','organizador-estudio':'2.0.0-rc.2','validacion-secuencia':'0.1.0-rc.2'}
PIN='fb490ce214052d3dc700c4dd114da8ece72e808f96c229904565697beccff59d'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True,help='Staged or installed root with .agents and agents')
    p.add_argument('--evidence',type=Path,required=True)
    p.add_argument('--skill-validator',type=Path,required=True,help='skill-creator scripts/quick_validate.py')
    p.add_argument('--dependency-path',type=Path,action='append',default=[])
    args=p.parse_args()
    for folder in args.dependency_path:sys.path.insert(0,str(folder.resolve()))
    import yaml
    from jsonschema import Draft202012Validator as Validator
    spec=importlib.util.spec_from_file_location('skill_quick_validate',args.skill_validator)
    quick=importlib.util.module_from_spec(spec);spec.loader.exec_module(quick)
    checks=[]
    def passed(name,details=None):checks.append({'check':name,'status':'PASS',**({'details':details} if details is not None else {})})
    root=args.root.resolve();ev=args.evidence
    for name,version in VERSIONS.items():
        folder=root/'.agents/skills'/name
        valid,message=quick.validate_skill(folder);assert valid,(name,message)
        front=yaml.safe_load((folder/'SKILL.md').read_text(encoding='utf8').split('---',2)[1]);assert front['metadata']['version']==version
        passed(name+' frontmatter and skill-creator validation')
        dep=json.loads((folder/'dependencies.json').read_text(encoding='utf8'))
        assert dep['skill']==name and dep['version']==version and dep['otherSkillsRequired']==[]
        assert dep['mandatory']['trazos-deterministas']['version']=='0.1.0-rc.4'
        assert dep['mandatory']['trazos-deterministas']['editorDocumentSha256Lf']==PIN
        assert dep['mandatory']['studio-organization']['version']=='0.1.0-rc.2'
        assert all(x['contract']==1 and x['bundled'] is False for x in dep['mandatory'].values())
        assert dep['toolsDocumentationSha256']==hashlib.sha256((folder/'references/herramientas.md').read_bytes()).hexdigest()
        passed(name+' dependency identities, independent installation and tools-reference hash')
        schema=json.loads((folder/'references/contrato.schema.json').read_text(encoding='utf8'))
        Validator.check_schema(schema);v=Validator(schema)
        example=json.loads((folder/'references/example.json').read_text(encoding='utf8'));v.validate(example)
        wrong=copy.deepcopy(example);wrong['skillVersion']='0.0.0';assert not v.is_valid(wrong)
        if name=='validacion-secuencia':
            wrong=copy.deepcopy(example);wrong['persistence']['verdict']='PASS';wrong['persistence']['mode']='archivo-leido';assert not v.is_valid(wrong)
            wrong=copy.deepcopy(example);wrong['integrity']['verdict']='PASS';wrong['integrity']['reportArtifact']=None
            # Use the actual required report field from the schema, not a guessed one.
            report_fields=[k for k in example['integrity'] if 'report' in k.lower()]
            assert report_fields,example['integrity']
            wrong=copy.deepcopy(example)
            for key in report_fields:wrong['integrity'][key]=None
            assert not v.is_valid(wrong)
        passed(name+' interchange schema/example and negative controls')
        links=0
        for doc in folder.rglob('*.md'):
            for link in re.findall(r'(?<!!)\[[^\]]+\]\(([^\s)]+)\)',doc.read_text(encoding='utf8')):
                if '://' in link or link.startswith('#'):continue
                target=(doc.parent/link.split('#')[0]).resolve()
                assert target.is_relative_to(folder) and target.is_file(),(doc,link)
                links+=1
        passed(name+' standalone relative links',links)
    caps=json.loads((ev/'runtime-capabilities.json').read_text(encoding='utf8'))
    request=json.loads((ev/'documentation-request.json').read_text(encoding='utf8'))
    Validator.check_schema(caps['requestSchema']);Validator(caps['requestSchema']).validate(request)
    for op in request['operations']:
        args_op={k:v for k,v in op.items() if k!='type'}
        Validator(caps['operations'][op['type']]).validate(args_op)
    passed('fixture request and every operation against actual runtime schemas',len(request['operations']))
    query={'ids':['a','b'],'zones':['zone-user-1'],'groups':['group-1'],'passes':['main','detail'],'closed':False,'pinned':True,'unzoned':False,'lengthMin':0,'lengthMax':100,'widthMin':1,'widthMax':3,'boundsWidthMin':0,'boundsWidthMax':100,'boundsHeightMin':0,'boundsHeightMax':80}
    Validator(caps['querySchema']).validate(query)
    wrong=dict(query,zoneNames=['A']);assert not Validator(caps['querySchema']).is_valid(wrong)
    Validator(caps['methods']['select']['input']).validate({'expected':request['expected'],'ids':['a']})
    passed('documented query and selection fields; invented selector rejected')
    profile=tomllib.loads((root/'.codex/agents/organizador-trazos.toml').read_text(encoding='utf8'))
    core=(root/'agents/organizador-trazos/CORE.md').read_text(encoding='utf8')
    assert profile['name']=='organizador-trazos' and core in profile['developer_instructions']
    assert 'model' not in profile and 'model_provider' not in profile
    agent=json.loads((root/'agents/organizador-trazos/dependencies.json').read_text(encoding='utf8'))
    assert agent['version']=='1.0.0-rc.2' and {s['name']:s['version'] for s in agent['skills']}==VERSIONS
    assert agent['sharedDependency']['version']=='0.1.0-rc.4' and agent['organization']['version']=='0.1.0-rc.2'
    passed('native TOML, exact embedded core, inherited model and agent dependency versions')
    report={'status':'PASS','scope':'documentary portability and actual synthetic API examples; native selection, live connection and art require separate evidence','checks':checks,'schemaValidator':'jsonschema Draft202012Validator','skillValidator':'skill-creator quick_validate.py','querySchemaExample':query}
    ev.mkdir(parents=True,exist_ok=True);(ev/'skill-contract-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'status':'PASS','checks':len(checks),'skills':len(VERSIONS)}))

if __name__=='__main__':main()
