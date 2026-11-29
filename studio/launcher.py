"""Windows double-click launcher for the local Studio."""

from __future__ import annotations

import argparse
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import venv
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADDRESS = "http://127.0.0.1:8765/"
REQUIREMENTS = ROOT / "requirements.txt"
ENVIRONMENT = ROOT / ".venv"


def python_in(environment: Path) -> Path:
    return environment / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def dependencies_ready(python: Path) -> bool:
    """Check pinned versions before deciding whether pip needs network access."""
    check = (
        "from importlib.metadata import version, PackageNotFoundError\n"
        "import sys\n"
        "try:\n"
        " for item in sys.argv[1:]:\n"
        "  name, expected = item.split('==', 1)\n"
        "  if version(name) != expected: sys.exit(1)\n"
        "except PackageNotFoundError: sys.exit(1)\n"
    )
    pins = [line.strip().split('[')[0] + '==' + line.strip().split('==')[1]
            if '[' in line else line.strip()
            for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines()
            if '==' in line and not line.lstrip().startswith('#')]
    result = subprocess.run([str(python), "-c", check, *pins], cwd=ROOT, check=False)
    return result.returncode == 0


def environment_supported(python: Path) -> bool:
    result = subprocess.run([str(python), "-c", "import sys; sys.exit(sys.version_info[:2] != (3, 12))"],
                            cwd=ROOT, check=False)
    return result.returncode == 0


def port_available() -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        try:
            probe.bind(("127.0.0.1", 8765))
            return True
        except OSError:
            return False


def wait_for_server(process: subprocess.Popen, timeout: float = 30) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            return False
        try:
            with urllib.request.urlopen(ADDRESS, timeout=1) as response:
                if response.status == 200:
                    return True
        except (OSError, urllib.error.URLError):
            time.sleep(0.2)
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inicia TrazoStudio en el equipo local.")
    parser.add_argument("--no-browser", action="store_true", help="No abrir el navegador automáticamente.")
    args = parser.parse_args(argv)
    if sys.version_info[:2] != (3, 12):
        print("Se necesita Python 3.12 para iniciar TrazoStudio.", flush=True)
        return 1
    if not port_available():
        print("El puerto 8765 ya está ocupado. Cierra el programa que lo usa y vuelve a intentarlo.", flush=True)
        return 1
    python = python_in(ENVIRONMENT)
    try:
        if not python.exists():
            if ENVIRONMENT.exists():
                print("La carpeta .venv existe, pero no contiene Python. Revisa el entorno antes de continuar.", flush=True)
                return 1
            print("Preparando el entorno de TrazoStudio...", flush=True)
            venv.create(ENVIRONMENT, with_pip=True)
        if not environment_supported(python):
            print("El entorno .venv no usa Python 3.12. Revisa el entorno antes de continuar.", flush=True)
            return 1
        if not dependencies_ready(python):
            print("Instalando dependencias; la primera vez necesitas conexión a Internet...", flush=True)
            subprocess.run([str(python), "-m", "pip", "install", "-r", str(REQUIREMENTS)], cwd=ROOT, check=True)
        print("Iniciando TrazoStudio. Mantén esta ventana abierta mientras lo uses.", flush=True)
        process = subprocess.Popen([str(python), "-m", "uvicorn", "studio.app:app", "--host", "127.0.0.1", "--port", "8765"], cwd=ROOT)
        try:
            if not wait_for_server(process):
                print("El servidor no ha podido iniciarse. Revisa los mensajes anteriores.", flush=True)
                return 1
            print(f"TrazoStudio está disponible en {ADDRESS}", flush=True)
            if not args.no_browser and not webbrowser.open(ADDRESS):
                print("Abre esa dirección en tu navegador.", flush=True)
            return process.wait()
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait()
    except KeyboardInterrupt:
        print("\nTrazoStudio se ha detenido.", flush=True)
        return 0
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"No se pudo preparar o iniciar TrazoStudio: {error}", flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
