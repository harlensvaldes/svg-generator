"""Read-only verification of the distribution's installation and shared dependency."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,tomllib

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target',type=Path,required=True)
    parser.add_argument('--module',type=Path,required=True)
    parser.add_argument('--organization-root',type=Path,required=True,help='Existing compatible TrazoStudio checkout; read-only source verification')
    parser.add_argument('--manifest',type=Path,default=Path(__file__).with_name('installed-payload.json'))
    args=parser.parse_args()
    expected=json.loads(args.manifest.read_text(encoding='utf8'))
    target=args.target.resolve();module=args.module.resolve();problems=[];checked=0
    for entry in expected['files']:
        relative=Path(entry['path'])
        if relative.is_absolute() or '..' in relative.parts:raise ValueError('Unsafe manifest path')
        path=target/relative
        if not path.is_file():problems.append({'path':entry['path'],'problem':'missing'});continue
        if hashlib.sha256(path.read_bytes()).hexdigest()!=entry['sha256']:problems.append({'path':entry['path'],'problem':'hash mismatch'})
        checked+=1
    try:
        config=tomllib.loads((target/'.codex/config.toml').read_text(encoding='utf8'))
        role=config['agents']['organizador-trazos']
        if role['config_file']!='agents/organizador-trazos.toml':problems.append({'problem':'native config_file mismatch'})
        profile=tomllib.loads((target/'.codex'/role['config_file']).read_text(encoding='utf8'))
        core=(target/'agents/organizador-trazos/CORE.md').read_text(encoding='utf8')
        if core not in profile['developer_instructions']:problems.append({'problem':'portable core missing from adapter'})
    except (OSError,ValueError,KeyError) as error:problems.append({'problem':'configuration unavailable or invalid','detail':str(error)})
    identity=None;organization=None
    try:
        # Only run the identity service after its documented implementation bytes match.
        for item in expected['sharedModuleSource']:
            path=module/item['path']
            if not path.is_file() or hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=item['sha256Lf']:
                raise ValueError('Shared module differs: '+item['path'])
        result=subprocess.run(['node','-e',"const k=require('./src/node.js').toolkit();console.log(JSON.stringify({tool:k.tool,editorDocument:k.editorDocument}))"],cwd=module,capture_output=True,text=True,encoding='utf8',timeout=30,check=True)
        identity=json.loads(result.stdout)
        wanted=expected['dependency']
        if identity['tool']['version']!=wanted['version'] or identity['tool']['contract']!=wanted['contract'] or not identity['editorDocument']['matches'] or identity['editorDocument']['pinned']!=wanted['editorDocumentSha256Lf']:
            problems.append({'problem':'shared dependency incompatible','identity':identity})
    except (OSError,ValueError,subprocess.SubprocessError) as error:problems.append({'problem':'shared module not verified','detail':str(error)})
    try:
        root=args.organization_root.resolve()
        for item in expected['organizationSource']:
            path=root/item['path']
            if not path.is_file() or hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=item['sha256Lf']:
                raise ValueError('Studio source differs: '+item['path'])
        result=subprocess.run(['node','-e',"const c=require('./studio/static/structured-organization.js').capabilities();console.log(JSON.stringify({name:c.name,version:c.version,contract:c.contract,methods:Object.keys(c.methods),transport:c.transport}))"],cwd=root,capture_output=True,text=True,encoding='utf8',timeout=30,check=True)
        organization=json.loads(result.stdout)
        wanted=expected['organization']
        if organization['version']!=wanted['version'] or organization['contract']!=wanted['contract'] or organization['name']!='studio-organization':
            problems.append({'problem':'organization dependency incompatible','identity':organization})
    except (OSError,ValueError,subprocess.SubprocessError) as error:problems.append({'problem':'organization source not verified','detail':str(error)})
    report={'installation':'PASS' if not problems else 'FAIL','filesChecked':checked,'problems':problems,'sharedModule':identity,'organizationOfflineDescriptor':organization,'liveStudioConnection':'Not tested by this verifier; discover in actual page','nativeRecognition':'Not tested by this verifier; requires native session selection','artisticCompetence':'Not tested'}
    print(json.dumps(report,ensure_ascii=False,indent=2));return 0 if not problems else 1

if __name__=='__main__':
    try:raise SystemExit(main())
    except (OSError,ValueError,KeyError) as error:
        print(json.dumps({'installation':'FAIL','problem':str(error)},ensure_ascii=False));raise SystemExit(1)
