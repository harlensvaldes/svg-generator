"""Build the authorized stable organizer release; never change product tools.

Run prepare, build, install in that order. Existing archives and baselines are
immutable. Dependencies remain external and pinned to the accepted candidate.
Only repository-scoped skills and the organizer profile are installed.
"""
import argparse, difflib, hashlib, json, shutil, subprocess, tomllib
from pathlib import Path
from package_organizer_adaptation import files_at, archive

ROOT = Path(__file__).resolve().parents[1]
TASK = 'TS-OT-RELEASE-1.0.0-001'
GEN = ROOT/'artifacts/generated'/TASK
EV = ROOT/'artifacts/evidence'/TASK
BACK = ROOT/'artifacts/backups'/TASK
STAGE = GEN/'staging'
RELEASE = ROOT/'output/releases'/TASK
VERSIONS = {'inspeccion-trazos':'0.1.0','organizador-estudio':'2.0.0','validacion-secuencia':'0.1.0'}
TARGETS = [f'.agents/skills/{n}' for n in VERSIONS]+['agents/organizador-trazos','.codex/agents/organizador-trazos.toml']
OLD = ROOT/'artifacts/generated/TS-OT-PROFESSIONAL-ADAPTATION-001'
META = {'MANIFEST.json','INVENTORY.txt','SHA256SUMS.txt'}

def sha(data): return hashlib.sha256(data).hexdigest()
def write(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def git(*args): return subprocess.check_output(['git',*args],cwd=ROOT)
def text(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s,encoding='utf-8',newline='\n')
def replace(p,old,new):
    s=p.read_text(encoding='utf-8');assert s.count(old)==1,(p,old,s.count(old))
    text(p,s.replace(old,new))
def in_targets(p): return any(p==ROOT/t or ROOT/t in p.parents for t in TARGETS)

def prepare():
    assert not (EV/'protected-before.json').exists(),'Baseline already exists'
    EV.mkdir(parents=True,exist_ok=True)
    (EV/'git-before.txt').write_bytes(git('status','--porcelain=v1','-uall'))
    (EV/'index-before.txt').write_bytes(git('ls-files','--stage','-z'))
    text(EV/'head-before.txt',git('rev-parse','HEAD').decode().strip()+'\n')
    protected={};before={}
    roots=['studio','svg_generator','tests','docs','scripts','.agents','.codex','agents','output','artifacts/evidence','.playwright-cli']
    for folder in roots:
        for p in (ROOT/folder).rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts or EV in p.parents or RELEASE in p.parents:continue
            if p==Path(__file__).resolve():continue
            if any('profile' in part.lower() for part in p.relative_to(ROOT).parts):continue
            rel=p.relative_to(ROOT).as_posix()
            if in_targets(p):
                before[rel]=sha(p.read_bytes())
                for base in [BACK,STAGE]:
                    dst=base/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
            else:protected[rel]=sha(p.read_bytes())
    for p in (ROOT/'artifacts/generated').glob('*/packages/*'):
        if p.is_file():protected[p.relative_to(ROOT).as_posix()]=sha(p.read_bytes())
    for name in ['.gitignore','.git/info/exclude']:
        protected[name]=sha((ROOT/name).read_bytes())
    write(EV/'protected-before.json',protected)
    write(EV/'installation-before.json',before)
    write(EV/'scope.json',{'task':TASK,'authorization':'Owner mandate authorizes stable promotion and installation; no commits/tags/push','excludedFromProtection':'active browser profile files, caches; task outputs and authorized installed targets','baselineFiles':len(protected),'installedFiles':len(before)})
    print(json.dumps({'prepared':len(before),'protected':len(protected)}),flush=True)

LIMITS='''# Limitaciones de la primera release estable

Promoción autorizada por el Owner en TS-OT-RELEASE-1.0.0-001 tras aceptación arquitectónica de la cabra paracaidista SOL/high, maniquí y conejo. Se conserva el FAIL artístico anterior y el FAIL de contexto original→D0 del maniquí. La aceptación no certifica competencia universal.

- El criterio artístico es variable; cada encargo exige validar por separado integridad, narrativa y persistencia real.
- Pueden permanecer discontinuidades locales y recorridos mixtos que atraviesan varias regiones. Se conservan completos.
- Las extracciones pueden contener redundancias geométricas de origen; conservar D0/Df no demuestra su ausencia. Se documentan, sin corregirlas dentro de la organización.
- La operación actual depende de Studio y de visión/interacción disponibles. No hay un servicio headless completo, MCP o REST implementado por esta release.
- La compatibilidad de proyectos históricos sigue pendiente: el primer guardado del maniquí añadió flatColor ausente. El PASS desde D0 no elimina ese FAIL.
- Dependencias candidatas fijadas: studio-organization 0.1.0-rc.2 y trazos-deterministas 0.1.0-rc.4, contratos 1, EditorDocument v2 y pin exacto en dependencies.json. No se promueven ni se incluyen sus implementaciones.
- Escalabilidad con miles de recorridos no certificada. La serpiente ausente fue sustituida por el conejo; no se acredita su topología.
- Compatibilidad nativa limitada al runtime Codex/Windows y registro de proyecto efectivamente comprobados. Portabilidad documental no prueba compatibilidad con otros entornos. No se fija proveedor/modelo; SOL/high fue solicitado en las evaluaciones, sin telemetría efectiva verificable.

Los procedimientos operativos y contratos permanecen iguales salvo identidades de versión. Las comprobaciones de release no son nuevas campañas artísticas. Distribuciones candidatas, originales, reservas y evidencias históricas deben conservarse.
'''

def seal(folder,name,version):
    payload={p:d for p,d in files_at(folder).items() if p not in META}
    text(folder/'INVENTORY.txt',''.join(f'{len(d):>9}  {p}\n' for p,d in payload.items()))
    payload['INVENTORY.txt']=(folder/'INVENTORY.txt').read_bytes()
    write(folder/'MANIFEST.json',{'name':name,'version':version,'release':TASK,'status':'stable; per-assignment validation required','files':[{'path':p,'bytes':len(d),'sha256':sha(d)} for p,d in sorted(payload.items())]})
    payload['MANIFEST.json']=(folder/'MANIFEST.json').read_bytes()
    text(folder/'SHA256SUMS.txt',''.join(f'{sha(d)}  {p}\n' for p,d in sorted(payload.items())))

def build():
    assert (EV/'installation-before.json').exists()
    assert not list((RELEASE/'packages').glob('*.zip')),'Do not overwrite stable packages'
    proofs=[]
    for name,version in VERSIONS.items():
        folder=STAGE/'.agents/skills'/name
        old=version+'-rc.2'
        replace(folder/'SKILL.md',f'version: "{old}"',f'version: "{version}"')
        replace(folder/'SKILL.md','Candidata para evaluación.','Versión estable; validación obligatoria por encargo.')
        obsolete={'inspeccion-trazos':' Las comprobaciones documentales de este skill no demuestran todavía competencia profesional.','validacion-secuencia':' Las comprobaciones documentales iniciales no demuestran competencia artística del futuro agente.'}
        if name in obsolete:replace(folder/'SKILL.md',obsolete[name],' La identidad estable no certifica competencia universal.')
        replace(folder/'README.md',f'· {old}',f'· {version}')
        replace(folder/'README.md','Candidata de TS-OT-PROFESSIONAL-ADAPTATION-001.','Release estable autorizada en TS-OT-RELEASE-1.0.0-001. [Limitaciones](LIMITATIONS.md).')
        replace(folder/'INSTALLATION.md',f'{name} {old}',f'{name} {version}')
        dep=json.loads((folder/'dependencies.json').read_text(encoding='utf-8'));dep['version']=version;write(folder/'dependencies.json',dep)
        schema=json.loads((folder/'references/contrato.schema.json').read_text(encoding='utf-8'));schema['properties']['skillVersion']['const']=version;write(folder/'references/contrato.schema.json',schema)
        example=json.loads((folder/'references/example.json').read_text(encoding='utf-8'));example['skillVersion']=version;write(folder/'references/example.json',example)
        text(folder/'LIMITATIONS.md',LIMITS)
        # All operational sections and all other reference bytes are frozen.
        oldskill=(BACK/'.agents/skills'/name/'SKILL.md').read_text(encoding='utf-8')
        newskill=(folder/'SKILL.md').read_text(encoding='utf-8')
        assert oldskill[oldskill.index('\n## '):]==newskill[newskill.index('\n## '):]
        for p,d in files_at(BACK/'.agents/skills'/name/'references').items():
            current=(folder/'references'/p).read_bytes()
            if p in ['contrato.schema.json','example.json']:
                a=json.loads(d);b=json.loads(current)
                if p=='contrato.schema.json':b['properties']['skillVersion']['const']=old
                else:b['skillVersion']=old
                assert a==b,(name,p)
            else:assert current==d,(name,p)
        proofs.append({'component':name,'operationalSections':'byte-equivalent UTF-8 text after status paragraph','referenceContracts':'identical except skillVersion constant/example','otherReferences':'byte-identical'})
        seal(folder,name,version)
    agent=STAGE/'agents/organizador-trazos'
    oldcore=(agent/'CORE.md').read_text(encoding='utf-8')
    replace(agent/'CORE.md','# organizador-trazos · 1.0.0-rc.2','# organizador-trazos · 1.0.0')
    replace(agent/'CORE.md','Agente y skills son candidatos; su integración documental no es competencia profesional demostrada ni promoción estable.','Agente y skills son estables por promoción autorizada; la aceptación de los casos observados no certifica competencia universal y cada encargo requiere validación.')
    for name,version in VERSIONS.items():replace(agent/'CORE.md',f'{name}/SKILL.md` — {version}-rc.2:',f'{name}/SKILL.md` — {version}:')
    core=(agent/'CORE.md').read_text(encoding='utf-8')
    assert oldcore[oldcore.index('## Juicio y autonomía'):]==core[core.index('## Juicio y autonomía'):]
    profile=STAGE/'.codex/agents/organizador-trazos.toml'
    s=profile.read_text(encoding='utf-8');assert oldcore in s
    s=s.replace(oldcore,core).replace('# organizador-trazos 1.0.0-rc.2; núcleo SHA-256 '+sha(oldcore.encode()),'# organizador-trazos 1.0.0; núcleo SHA-256 '+sha(core.encode()))
    text(profile,s)
    replace(agent/'README.md','· 1.0.0-rc.2','· 1.0.0')
    replace(agent/'README.md','Candidata de TS-OT-PROFESSIONAL-ADAPTATION-001.','Release estable autorizada en TS-OT-RELEASE-1.0.0-001. [Limitaciones](LIMITATIONS.md).')
    replace(agent/'INSTALLATION.md','organizador-trazos 1.0.0-rc.2','organizador-trazos 1.0.0')
    text(agent/'LIMITATIONS.md',LIMITS)
    text(agent/'CHANGE-SCOPE.md','# Alcance de 1.0.0\n\nPromoción estable autorizada en TS-OT-RELEASE-1.0.0-001. Cambios limitados a versiones, estado de release, metadatos, documentación, manifiestos y empaquetado. Los conocimientos, procedimientos, contratos operativos y verificador de instalación se conservan; solo cambia skillVersion en esquemas y ejemplos. Dependencias candidatas externas sin promoción: studio-organization 0.1.0-rc.2 y trazos-deterministas 0.1.0-rc.4.\n\nNo modifica producto, dibujante, extracción, exportador ni implementaciones compartidas. Conserva todos los FAIL históricos. [Limitaciones](LIMITATIONS.md). Validación obligatoria por encargo; no certificación universal.\n')
    packages=[]
    for name,version in VERSIONS.items():packages.append(archive(RELEASE/'packages'/f'{name}-{version}.zip',{f'{name}/{p}':d for p,d in files_at(STAGE/'.agents/skills'/name).items()}))
    dep=json.loads((agent/'dependencies.json').read_text(encoding='utf-8'));dep['version']='1.0.0'
    for item,package in zip(dep['skills'],packages):
        item.update(version=VERSIONS[item['name']],individualArchiveSha256=package['sha256'],payloadFiles=len(files_at(STAGE/'.agents/skills'/item['name'])))
    dep['compatibility']='Accepted professional cases plus fresh native initialization in tested environment; per-assignment validation required; see LIMITATIONS.md'
    write(agent/'dependencies.json',dep)
    payload={}
    for relative in TARGETS:
        p=STAGE/relative
        payload.update({relative:p.read_bytes()} if p.is_file() else {relative+'/'+n:d for n,d in files_at(p).items()})
    fragment=(OLD/'portable-installation/adapters/codex/config.fragment.toml').read_bytes()
    payload['adapters/codex/config.fragment.toml']=fragment
    for name in ['INSTALLATION.md','README.md','verify_install.py','dependencies.json','LIMITATIONS.md']:payload[name]=(agent/name).read_bytes()
    payload['README.md']=payload['README.md'].decode().replace('](CORE.md)','](agents/organizador-trazos/CORE.md)').replace('](CHANGE-SCOPE.md)','](agents/organizador-trazos/CHANGE-SCOPE.md)').encode()
    installed=json.loads((OLD/'installed-payload.json').read_text(encoding='utf-8'))
    # Keep every accepted shared-source pin, not a newly inferred baseline.
    for group,base in [('sharedModuleSource',ROOT/'studio/herramientas/trazos-deterministas'),('organizationSource',ROOT)]:
        for item in installed[group]:assert sha((base/item['path']).read_bytes().replace(b'\r\n',b'\n'))==item['sha256Lf'],item['path']
    installed['files']=[{'path':p,'bytes':len(d),'sha256':sha(d)} for p,d in sorted(payload.items()) if p.startswith(('.agents/','.codex/','agents/'))]
    write(GEN/'installed-payload.json',installed);payload['installed-payload.json']=(GEN/'installed-payload.json').read_bytes()
    payload['LICENSE']=(ROOT/'LICENSE').read_bytes()
    portable=GEN/'portable-installation'
    for p,d in payload.items():target=portable/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(d)
    seal(portable,'organizador-trazos','1.0.0')
    packages.append(archive(RELEASE/'packages/organizador-trazos-1.0.0.zip',files_at(portable)))
    (portable/'.codex/config.toml').write_bytes(fragment)
    write(RELEASE/'packages.json',packages);write(GEN/'packages.json',packages)
    text(RELEASE/'packages/SHA256SUMS.txt',''.join(f"{p['sha256']}  {Path(p['path']).name}\n" for p in packages))
    proofs.append({'component':'organizador-trazos','autonomyOperationsDelivery':'byte-identical','coreEmbedding':'exact','installVerifier':'byte-identical','sharedSourcePins':'identical to accepted rc.2 installation manifest'})
    write(EV/'operational-preservation.json',{'status':'PASS','checks':proofs})
    diffs=[];changes=[]
    before=json.loads((EV/'installation-before.json').read_text())
    for p,d in files_at(STAGE).items():
        old=(BACK/p).read_bytes() if (BACK/p).exists() else b''
        if d!=old:
            changes.append({'path':p,'beforeSha256':sha(old) if old else None,'afterSha256':sha(d),'bytes':len(d),'scope':'release metadata/version/status/documentation/manifests only'})
            diffs.extend(difflib.unified_diff(old.decode().splitlines(True),d.decode().splitlines(True),fromfile='candidate/'+p,tofile='stable/'+p))
    text(EV/'candidate-to-stable.diff',''.join(diffs));write(EV/'release-modifications.json',changes)
    print(json.dumps({'packages':packages,'changedOrAdded':len(changes),'preservation':'PASS'}),flush=True)

def install():
    before=json.loads((EV/'installation-before.json').read_text())
    for p,h in before.items():assert sha((ROOT/p).read_bytes())==h,'Concurrent installation change: '+p
    config=tomllib.loads((ROOT/'.codex/config.toml').read_text(encoding='utf-8'))
    assert config['agents']['organizador-trazos']['config_file']=='agents/organizador-trazos.toml'
    installed=json.loads((GEN/'installed-payload.json').read_text())
    for item in installed['files']:
        p=item['path'];data=(STAGE/p).read_bytes();assert sha(data)==item['sha256']
        dst=(ROOT/p).resolve();assert dst.is_relative_to(ROOT) and in_targets(dst)
        dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
    write(EV/'installation-receipt.json',{'files':len(installed['files']),'scope':'repository only','configChanged':False,'globalInstall':False})
    print(json.dumps({'installed':len(installed['files'])}),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('action',choices=['prepare','build','install'])
    globals()[parser.parse_args().action]()
