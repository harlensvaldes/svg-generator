from pathlib import Path
import hashlib
import json
import os
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
before = json.loads((OUT / 'before-SHA256SUMS.json').read_text(encoding='utf-8'))
texts = {rel: (OUT / 'before' / rel).read_text(encoding='utf-8') for rel in before}
core = 'agents/dibujante-bocetos/CORE.md'
old = 'Solo una autorización explícita y vigente para ese encargo más lista de rasgos permite boceto-mark-v21; no heredes permisos de campañas terminadas.'
new = ('La petición explícita de pupilas sólidas, pupilas puntuales, ojos puntuales o marcas compactas basta como autorización de MARK V2.1 para los rasgos solicitados y el encargo actual. No exijas conocer el nombre técnico ni una autorización adicional. Registra la petición literal y deriva de ella la lista de rasgos; no heredes permisos de otros encargos. Pupilas sólidas o puntuales corresponden a compact-pupils, conservando el ojo representado; ojos puntuales corresponden a dot-eyes, con el ojo completo simplificado. Aplica la delimitación de modes.md y registra los campos según record.md.')
assert texts[core].count(old) == 1
texts[core] = texts[core].replace(old, new)

modes = 'docs/dibujante-bocetos/modes.md'
section = '''## Autorización natural de marcas por encargo

La solicitud explícita del usuario de **pupilas sólidas**, **pupilas puntuales**, **ojos puntuales** o **marcas compactas** constituye autorización suficiente para aplicar la excepción experimental MARK V2.1 exclusivamente a los rasgos solicitados en el encargo actual. No pedir que el usuario conozca esa denominación ni que confirme una autorización técnica adicional. Seleccionar Doodle, delegar la dirección artística o reutilizar un permiso de otro encargo no activa la excepción.

- **Pupila sólida o puntual:** `compact-pupils`; la marca representa la pupila, no todo el ojo. Conservar el contorno ocular y las regiones de esclerótica e iris cuando estén representadas o sean requeridas. No convertir el ojo completo en un punto ni inventar anatomía no solicitada.
- **Ojo puntual:** `dot-eyes`; cada marca representa el ojo completo intencionalmente simplificado. No añadir contorno ocular, iris o pupila separados por defecto.
- **Otras marcas compactas:** limitar la excepción a los rasgos indicados, por ejemplo pecas. Esto no autoriza pupilas, ojos, nariz u otras superficies no solicitadas. Mantener la representación ocular correspondiente al resto del encargo.

El agente extrae y registra la lista concreta de rasgos a partir de la petición; no exige al usuario que la formule como un parámetro técnico. Si «marcas compactas» no identifica su ubicación ni su función y el contexto tampoco lo resuelve, aclarar únicamente qué rasgos desea, sin pedir otra autorización. Una negación, una cita de ejemplo o una pregunta sobre la capacidad no equivalen a solicitar esos rasgos. Un encargo nuevo sin esa solicitud vuelve al contrato ordinario.

La excepción conserva tinta magenta, interiores blancos de las regiones, superficies destinadas a coloreado, variante gráfica y fondo vacío. No permite masas extensas, sombras ni decoración externa. Este criterio interpreta la autorización del contrato de boceto existente: no amplía MARK al modo coloreado. Allí siguen vigentes las pupilas oscuras no magenta y la separación cromática; resolver cualquier conflicto real de modo o de regiones sin pedir una fórmula técnica de autorización.

'''
anchor = '## Verificación posterior de separación cromática'
assert texts[modes].count(anchor) == 1
texts[modes] = texts[modes].replace(anchor, section + anchor)

record = 'docs/dibujante-bocetos/record.md'
texts[record] += '''
## Registro de una petición natural de marcas

Cuando el encargo solicita los rasgos descritos en modes.md, el agente pasa su frase literal a `mark_authorization` (`--mark-authorization` en CLI), enumera únicamente esos rasgos en `marks` (`--mark` por rasgo) y selecciona `eye_representation` (`--eye-representation`). Son campos internos preparados por el agente: no una segunda autorización que deba pedir al usuario. Mantener fuente y alcance del encargo en las obligaciones `mark-authorization` y `mark-features`, y distinguir ojo y pupila en las obligaciones visuales.

Ejemplos de traducción documental, sin ejecutar generaciones:

| Petición del encargo | eye_representation | marks | mark_authorization |
|---|---|---|---|
| «con pupilas sólidas» | compact-pupils | ["pupilas"] | frase literal del encargo |
| «con pupilas puntuales» | compact-pupils | ["pupilas"] | frase literal del encargo |
| «con ojos puntuales» | dot-eyes | ["ojos simplificados"] | frase literal del encargo |
| «con pecas como marcas compactas» | regions, si hay ojos representados | ["pecas"] | frase literal del encargo |
| «Doodle básico», sin petición de marcas | regions, si hay ojos representados | [] | null |

Conservar la solicitud original también en `user_requirements`. No editar flags del resultado para activar MARK, no trasladar permiso entre encargos ni considerar la mera validación estructural una prueba de interpretación semántica correcta.
'''

profile = '.codex/agents/dibujante-bocetos.toml'
cfg = tomllib.loads(texts[profile])
assert cfg['developer_instructions'] == (OUT / 'before' / core).read_text(encoding='utf-8')
cfg['developer_instructions'] = texts[core]
texts[profile] = ''.join(f'{k} = {json.dumps(v, ensure_ascii=False)}\n' for k,v in cfg.items())
assert tomllib.loads(texts[profile])['developer_instructions'] == texts[core]

def atomic_write(path, data):
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.mark-update-')
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

if __name__ == '__main__':
    for rel, expected in before.items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == expected, rel
    written = []
    try:
        for rel, text in texts.items():
            atomic_write(ROOT / rel, text.encode('utf-8'))
            written.append(rel)
    except Exception:
        for rel in reversed(written):
            atomic_write(ROOT / rel, (OUT / 'before' / rel).read_bytes())
        raise
    after = {rel: hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() for rel in texts}
    (OUT / 'after-SHA256SUMS.json').write_text(json.dumps(after, indent=2)+'\n', encoding='utf-8')
    print('Updated four instruction files; dependency skills and runtime code unchanged.')
