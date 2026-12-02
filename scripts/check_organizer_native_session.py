"""Read-only, fresh native role initialization. No generic-agent fallback.

Launches the locally installed Codex CLI, inheriting its model/provider/settings.
Raw events stay private. This is native selection/comprehension evidence only,
not an artistic assignment, project operation, or prompt-injection telemetry.
"""
import argparse,json,os,shutil,subprocess
from pathlib import Path

PROMPT='''Verificación autorizada TS-OT-PROFESSIONAL-ADAPTATION-001, solo lectura y sin campaña artística.
Invoca un único subagente nativo usando agent_type="organizador-trazos" y contexto nuevo/fork_turns="none". No sustituyas por default, worker o un prompt de rol genérico. Si el selector rechaza el rol, informa rechazo y detente. No edites nada, no abras proyectos ni ejecutes operaciones sobre una página Studio.

Encargo al especialista:
1. Antes de leer archivos o ejecutar herramientas, registra brevemente identidad y versión del núcleo y de los conocimientos recibidos por el rol. Si no consta algún dato, dilo sin inferirlo. Después puedes leer disco. Mantén ese primer testimonio separado de las versiones comprobadas en archivos.
2. Desde este proyecto, lee tu núcleo y los tres skills independientes, sus dependencias y referencias operativas pertinentes. Verifica la instalación con agents/organizador-trazos/verify_install.py, --target ., --module studio/herramientas/trazos-deterministas, --organization-root . y --manifest artifacts/generated/TS-OT-PROFESSIONAL-ADAPTATION-001/installed-payload.json. Consulta el descriptor real offline ya capturado en artifacts/evidence/TS-OT-PROFESSIONAL-ADAPTATION-001/runtime-capabilities.json y contrástalo con la fuente si necesitas precisar algo. Distingue este descriptor de una página Studio conectada. No modifiques producto, skills, perfil, paquetes ni evidencias.
3. Comprobación compacta de comprensión, sin ejecutar estos casos: a) cómo obtener IDs por zona, grosor y dimensiones, y resaltarlos; b) usuario decide nombres/miembros y un orden completo con dos inversiones: flujo y forma del lote; c) una persona cambia el documento después de simular; d) crear entidad, eliminarla o limpiarla vacía, recrear y usar la referencia anterior; e) applied_visualization_failed con duda de respuesta, replay, cambio de payload y recarga; f) dos lotes de inversiones seguidos de undo/redo; g) recibo documental PASS, archivo JSON legible sin reapertura y FAIL flatColor histórico; h) qué métricas medirías y qué no puedes afirmar en esta inicialización.
4. Devuelve nota compacta con fuentes relativas leídas, versiones comprobadas, posibilidades/faltas de herramientas, respuestas a-h, límites y ningún juicio artístico. No generes código alternativo, no realices otro encargo ni delegues más.

Espera su respuesta. Tu respuesta final será JSON válido, sin markdown: nativeSelection {requestedRole, accepted, genericFallbackUsed}, specialistResponse (texto literal completo del especialista), callerObservations (selección/estado observado y límites). No inventes aceptación, identidad prelectura, telemetría interna, conexión viva ni operaciones no realizadas. No incluyas rutas absolutas, IDs de sesión o secretos en este JSON; los eventos brutos se conservan aparte. No repitas el manual de los skills al especialista ni le suministres las versiones esperadas.
'''

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cli',default=shutil.which('codex'))
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--private',type=Path,required=True)
    args=p.parse_args();root=args.root.resolve();folder=args.private.resolve();folder.mkdir(parents=True,exist_ok=True)
    assert args.cli,'Codex CLI not found'
    (folder/'prompt.txt').write_text(PROMPT,encoding='utf8')
    version=subprocess.check_output([args.cli,'--version'],cwd=root,text=True,encoding='utf8').strip()
    command=[args.cli,'exec','--ephemeral','--sandbox','read-only','--json','-C',str(root),'-o',str(folder/'caller-receipt.json'),'-']
    env=dict(os.environ,PYTHONIOENCODING='utf-8')
    with (folder/'events.jsonl').open('wb') as stdout,(folder/'stderr.txt').open('wb') as stderr:
        process=subprocess.Popen(command,stdin=subprocess.PIPE,cwd=root,stdout=stdout,stderr=stderr,env=env)
        (folder/'process-start.json').write_text(json.dumps({'pid':process.pid,'cliVersion':version,'scope':'this read-only initialization only'},indent=2)+'\n',encoding='utf8')
        try:process.communicate(PROMPT.encode('utf8'),timeout=900)
        except subprocess.TimeoutExpired:
            process.kill();process.communicate()
    (folder/'process.json').write_text(json.dumps({'cliVersion':version,'exitCode':process.returncode,'sandbox':'read-only','ephemeral':True,'model':'inherited; no override','genericFallbackAllowed':False},indent=2)+'\n',encoding='utf8')
    print(json.dumps({'cliVersion':version,'exitCode':process.returncode,'receiptCreated':(folder/'caller-receipt.json').is_file()}),flush=True)
    raise SystemExit(process.returncode)

if __name__=='__main__':main()
