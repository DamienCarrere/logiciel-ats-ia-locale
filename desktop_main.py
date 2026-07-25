import os
import shutil
import socket
import sys
import threading
import time
from pathlib import Path

# En mode --windowed (PyInstaller), sys.stdout/stderr valent None : sans ça, la moindre
# librairie qui logge ou print() (uvicorn, warnings...) lève une exception silencieuse et
# bloque le démarrage sans aucun message visible.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

import uvicorn
import webview

from backend.config import GENERATED_DIR
from backend.main import app


class Api:
    """Exposée au JS de la fenêtre : la balise <a download> ne déclenche pas de
    téléchargement dans une fenêtre pywebview (contrairement à un vrai navigateur),
    donc on ouvre nous-mêmes un dialogue natif "Enregistrer sous"."""

    def save_file(self, download_url: str, suggested_filename: str) -> dict:
        filename = download_url.rsplit("/", 1)[-1]
        source_path = GENERATED_DIR / filename
        if not source_path.exists():
            return {"ok": False, "error": "Fichier introuvable."}

        result = webview.windows[0].create_file_dialog(
            webview.FileDialog.SAVE, save_filename=suggested_filename or filename
        )
        if not result:
            return {"ok": False, "cancelled": True}

        destination = Path(result if isinstance(result, str) else result[0])
        shutil.copyfile(source_path, destination)
        return {"ok": True, "path": str(destination)}


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _run_server(port: int):
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


def _wait_for_server(port: int, timeout: float = 15.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError("Le serveur local n'a pas démarré à temps.")


def main():
    port = _find_free_port()
    server_thread = threading.Thread(target=_run_server, args=(port,), daemon=True)
    server_thread.start()
    _wait_for_server(port)

    webview.create_window(
        "Logiciel ATS",
        f"http://127.0.0.1:{port}",
        width=1200,
        height=850,
        min_size=(900, 650),
        js_api=Api(),
    )
    webview.start()


if __name__ == "__main__":
    main()
