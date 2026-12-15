"""
Génère le menu Docsify (_sidebar.md) à partir des fichiers MD du dossier.
À placer à la racine du dépôt, à côté de index.html, puis : python generer_sidebar.py
Relançable à volonté après chaque ajout de recette.
"""
import re
from pathlib import Path
from urllib.parse import quote

racine = Path(__file__).parent  # Fichiers à ne pas lister dans le menu
IGNORES = {"readme.md", "_sidebar.md", "index.md", "modele.md"}
# Dossiers à ignorer
DOSSIERS_IGNORES = {
    ".git",
    ".github",
    "node_modules",
}  # Libellés affichés dans le menu (clé = nom du dossier sans son numéro, en minuscules).
# Ajoute ici une ligne par nouveau dossier qui a des accents ou un nom particulier.
LIBELLES = {
    "entrees": "Entrées",
    "plats": "Plats",
    "desserts": "Desserts",
}


def nettoyer(nom: str) -> str:
    """'1_entrees' -> 'entrees'"""
    return re.sub(r"^\d+[_\-\s]+", "", nom)


def libelle_partie(nom: str) -> str:
    propre = nettoyer(nom)
    if propre.lower() in LIBELLES:
        return LIBELLES[propre.lower()]
    propre = propre.replace("_", " ").replace("-", " ")
    return propre[:1].upper() + propre[1:]


def libelle_dossier(dossier: Path) -> str:
    parts = dossier.relative_to(racine).parts
    return " / ".join(libelle_partie(p) for p in parts)


def cle_dossier(dossier: Path):
    """Tri par numéro de préfixe (1_, 2_, 10_...), puis par nom ; sans numéro = à la fin."""
    cle = []
    for p in dossier.relative_to(racine).parts:
        m = re.match(r"^(\d+)", p)
        cle.append((int(m.group(1)) if m else 9999, p.lower()))
    return cle
# Ancien lien « retour à l'index » ajouté par le script précédent
MOTIF_RETOUR = re.compile(r"^\[← Retour à l'index\]\(.*\)\s*$")


def retirer_lien_retour(f: Path):
    lignes = f.read_text(encoding="utf-8").splitlines()
    if lignes and MOTIF_RETOUR.match(lignes[0]):
        lignes.pop(0)
        if lignes and lignes[0].strip() == "":
            lignes.pop(0)
        f.write_text("\n".join(lignes) + "\n", encoding="utf-8")


def titre(f: Path) -> str:
    for ligne in f.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("# "):
            return ligne[2:].strip()
    return f.stem


def lien(f: Path) -> str:
    chemin = "/" + quote(f.relative_to(racine).as_posix())
    return chemin


def est_valide(f: Path) -> bool:
    if f.name.lower() in IGNORES and f.parent == racine:
        return False
    if f.name.lower() == "_sidebar.md":
        return False
    rel_parts = f.relative_to(racine).parts[:-1]
    return not any(p in DOSSIERS_IGNORES or p.startswith(".") for p in rel_parts)


fichiers = sorted(f for f in racine.rglob("*.md") if est_valide(f))

for f in fichiers:
    retirer_lien_retour(f)

menu = ["- [Accueil](/)"]  # Fichiers à la racine
for f in fichiers:
    if f.parent == racine:
        menu.append(f"- [{titre(f)}]({lien(f)})")  # Sous-dossiers
dossiers = sorted({f.parent for f in fichiers if f.parent != racine}, key=cle_dossier)
for dossier in dossiers:
    menu.append(f"- {libelle_dossier(dossier)}")
    for f in fichiers:
        if f.parent == dossier:
            menu.append(f"  - [{titre(f)}]({lien(f)})")

(racine / "_sidebar.md").write_text(
    "\n".join(menu) + "\n", encoding="utf-8"
)  # Page d'accueil si elle n'existe pas
accueil = racine / "README.md"
if not accueil.exists():
    accueil.write_text(
        "# Mes recettes\n\nUtilise le menu ou la recherche (ingrédient, tag, nom de recette).\n",
        encoding="utf-8",
    )  # Empêche GitHub Pages de traiter les fichiers avec Jekyll
(racine / ".nojekyll").touch()

print(f"Menu généré : {len(fichiers)} recettes")