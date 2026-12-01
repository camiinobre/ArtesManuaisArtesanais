"""Confere se a pasta de trabalho (padrão: ~/Videos-editados) está fora de iCloud, OneDrive, Dropbox e Google Drive.

Uso: python checar_pasta.py [PASTA]
Cria a pasta se não existir. Sai com código 1 se ela parecer sincronizada com a nuvem.
"""
import os
import sys
from pathlib import Path

pasta = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.home() / "Videos-editados"
pasta.mkdir(parents=True, exist_ok=True)
real = str(pasta.resolve()).lower()
suspeitos = ["icloud", "mobile documents", "cloudstorage", "onedrive", "dropbox", "google drive", "googledrive", "meu drive", "my drive"]
problemas = [s for s in suspeitos if s in real]
for var in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
    v = os.environ.get(var)
    if v and real.startswith(str(Path(v).resolve()).lower()):
        problemas.append(f"variável {var}")
print(f"Pasta: {pasta.resolve()}")
if problemas:
    print("ATENÇÃO: parece estar numa pasta sincronizada com a nuvem:", ", ".join(problemas))
    print("Arquivos grandes falham durante a sincronização. Escolha outra pasta fora da nuvem.")
    sys.exit(1)
print("OK: fora de iCloud, OneDrive, Dropbox e Google Drive.")
