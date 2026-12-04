# Instalación candidata · organizador-trazos1.1.0-rc.1

1. Verificar SHA externo del ZIP, extraer en destino nuevo y comprobar INVENTORY/MANIFEST/SHA256SUMS. Incluye núcleo, adaptador y cuatro skills; runtime externo. Conservar instalación 1.0.0 y ZIP anteriores.
2. Instalar agents/organizador-trazos/, .codex/agents/organizador-trazos.toml y la nueva .agents/skills/optimizacion-geometrica/. Los otros tres skills son los estables exactos: verificar/reutilizar sus hashes sin sustituir otros skills/agentes. No instalar globalmente.
3. Identidad existente organizador-trazos. Checkout ya registra config_file=agents/organizador-trazos.toml; conservar .codex/config.toml byte a byte. En destino nuevo incorporar SOLO tabla adapters/codex/config.fragment.toml; nunca sustituir otras tablas con config mínimo del ZIP.
4. Localizar una copia externa del toolkit 0.1.0-rc.4/contrato1 y Studio organization 0.1.0-rc.2/contrato1, EditorDocument v2 y pin. Exigir runtime-sources.json del cuarto skill, no los SHA históricos de ZIP. Node 20+ y Python 3.11+ para verificación.
5. Ejecutar python agents/organizador-trazos/verify_install.py --target RUTA_PROYECTO --module RUTA_MODULO --organization-root RUTA_STUDIO --manifest RUTA_INSTALLED_PAYLOAD. Verifica hashes, core/perfil, fuentes LF e identidades; no prueba conexión viva, reconocimiento nativo, arte o tiempo.
6. Sesión nueva/selector nativo: comprobar versión antes de leer disco. Si conserva perfil estable, registrar limitación y reinicializar mediante mecanismo existente, sin otro agente ni sustituto genérico. Después descubrir ready/capabilities en página real antes de intervenir.

Paquete/inicialización distintos de primera validación operativa. Hereda modelo/permisos, sin proveedor/credenciales. No autoriza imágenes, pilotos completos, campañas, commits ni push.
