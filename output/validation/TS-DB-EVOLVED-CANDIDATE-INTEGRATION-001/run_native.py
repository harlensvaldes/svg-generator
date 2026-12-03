from pathlib import Path
import subprocess,shutil,json
root=Path.cwd(); e=root/'output/validation/TS-DB-EVOLVED-CANDIDATE-INTEGRATION-001'
prompt='''Verificación documental de instalación autorizada en el proyecto principal de TrazoStudio. Cero imágenes, cero modificaciones y cero servicios externos; no hacer auditoría general. Selecciona NATIVAMENTE dibujante-bocetos con contexto nuevo, SIN override de perfil y sin sustituir por default. Antes de leer disco, que comunique versión, identificador y raíz operativa recibidos; no anticipes la respuesta. Luego: (1) comprueba dependencias con su comando, (2) lee núcleo y contratos instalados y compositor, (3) resuelve cerdito Doodle gracioso básico, zorro Toon básico a color (acabado abierto que resolverá), astronauta Anime avanzada cel-shading; registra formato, modo y ojos, (4) confirma MARK apagado sin permiso y rechaza una petición de dot-eyes sin autorización, (5) construye ficha artística breve y prompt concreto para el cerdito usando compositor, no bloques enteros. Puede comprobar conservación en memoria importando check_record; no hace falta escribir archivos. No generar ni llamar image_gen. Registra presencia de la herramienta solo por inventario. Entrega recibo compacto (máximo 1000 palabras más payload), comandos/códigos y límites. No pidas al Owner rutas ni activadores; este nombre habitual debe cargar por defecto. Si recibes otro perfil o faltan capacidades obligatorias de integración, informa y detén la prueba. No necesitas un plan nuevo: esta prueba está autorizada por TS-DB-EVOLVED-CANDIDATE-INTEGRATION-001.'''
(e/'native-request.txt').write_text(prompt,encoding='utf-8')
cmd=[shutil.which('codex'),'exec','--ephemeral','--json','-s','read-only','-C',str(root),'-o',str(e/'native-receipt.md'),prompt]
(e/'native-command.json').write_text(json.dumps(cmd,ensure_ascii=False,indent=2),encoding='utf-8')
with (e/'native-events.jsonl').open('w',encoding='utf-8') as out,(e/'native-stderr.txt').open('w',encoding='utf-8') as err:
 result=subprocess.run(cmd,stdout=out,stderr=err)
(e/'native-exit.json').write_text(json.dumps({'exit_code':result.returncode,'profile_override':False,'cwd':str(root),'sandbox':'read-only','images_authorized':False},indent=2),encoding='utf-8')
if result.returncode:
 from rollback import restore
 print('Native command failed; rollback:',restore(root,apply=True))
print('Native check exit:',result.returncode)
