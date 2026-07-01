import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

MODEL_URL = "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
BASE_DIR = Path(__file__).resolve().parent
TARGET_DIR = BASE_DIR / "vosk-model"
ZIP_PATH = BASE_DIR / "_vosk_model.zip"


def main():
    if TARGET_DIR.exists():
        print(f"Le dossier {TARGET_DIR} existe déjà. Supprime-le d'abord si tu veux le re-télécharger.")
        return

    print(f"Téléchargement du modèle Vosk (anglais, ~40 Mo) depuis {MODEL_URL} ...")
    urllib.request.urlretrieve(MODEL_URL, ZIP_PATH)

    print("Extraction...")
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        zf.extractall(BASE_DIR)

    extracted_dirs = [
        p for p in BASE_DIR.iterdir() if p.is_dir() and p.name.startswith("vosk-model-small-en-us")
    ]
    if not extracted_dirs:
        print("Extraction terminée mais le dossier attendu est introuvable.", file=sys.stderr)
        sys.exit(1)

    shutil.move(str(extracted_dirs[0]), str(TARGET_DIR))
    ZIP_PATH.unlink(missing_ok=True)
    print(f"Modèle prêt dans {TARGET_DIR}")


if __name__ == "__main__":
    main()
