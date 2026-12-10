import os
import re
from pathlib import Path

racine = Path(__file__).parent
NOM_INDEX = "INDEX.md"
lignes = ["# Index", ""]

# Repère une ligne de lien retour existante (pour la mettre à jour sans doublon)
MOTIF_RETOUR = re.compile(r"^\[← Retour à l'index\]\(.*\)\s*$")


def est_index(f: Path) -> bool:
    return f.parent == racine and f.name.lower() == NOM_INDEX.lower()


def titre(fichier: Path) -> str:
    for ligne in fichier.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("# "):
            return ligne[2:].strip()
    return fichier.stem


def ajouter_lien_retour(f: Path):
    chemin_index = os.path.relpath(racine / NOM_INDEX, f.parent).replace("\\", "/")
    lien = f"[← Retour à l'index]({chemin_index})"

    contenu = f.read_text(encoding="utf-8").splitlines()
    # Supprime un ancien lien retour (et la ligne vide qui le suit) s'il existe
    if contenu and MOTIF_RETOUR.match(contenu[0]):
        contenu.pop(0)
        if contenu and contenu[0].strip() == "":
            contenu.pop(0)

    nouveau = [lien, ""] + contenu
    f.write_text("\n".join(nouveau) + "\n", encoding="utf-8")


fichiers = [f for f in racine.rglob("*.md") if not est_index(f)]
dossiers = sorted({f.parent for f in fichiers})

for dossier in dossiers:
    rel = dossier.relative_to(racine)
    if str(rel) != ".":
        lignes += [f"## {rel.as_posix()}", ""]
    for f in sorted(f for f in fichiers if f.parent == dossier):
        chemin = f.relative_to(racine).as_posix().replace(" ", "%20")
        lignes.append(f"- [{titre(f)}]({chemin})")
        ajouter_lien_retour(f)
    lignes.append("")

(racine / NOM_INDEX).write_text("\n".join(lignes), encoding="utf-8")
print(f"{NOM_INDEX} généré, lien retour ajouté dans {len(fichiers)} fichiers")
