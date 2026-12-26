"""Bouton « etat_projet » : rapport de santé du projet ouvert dans Serena.

Lecture seule : aucun fichier n'est créé, modifié ou supprimé. Tout passe par
le pont Serena (app.project_root, app.config).

Ce que le rapport contient :
  - identité du projet (nom, chemin, dossier de travail)
  - volumétrie (nombre de fichiers, taille totale par extension)
  - arborescence de premier niveau
  - fichiers les plus lourds
  - fichiers modifiés récemment
  - points d'attention (fichiers oubliés, dossiers à ignorer, README présent)
"""
from datetime import datetime, timedelta
from pathlib import Path

import serena
from commun import envoyer_au_canal, etape

DEMO = "État du projet"
IMAGE_FIN = Path(__file__).resolve().parents[1] / "images" / "exemple.png"

# Dossiers ignorés dans les statistiques (chemins relatifs à la racine).
DOSSIERS_IGNORES = {
    ".git", ".hg", ".svn",
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    "node_modules", "venv", ".venv", "env",
    ".idea", ".vscode",
    "build", "dist", ".tox", ".eggs",
    "*.egg-info",
}

# Extensions considérées comme "à surveiller" si présentes à la racine.
EXTENSIONS_SUSPECTES = {".bak", ".orig", ".rej", ".swp", ".tmp", ".log"}

# Fichiers attendus à la racine d'un projet sain.
FICHIERS_ATTENDUS = ["README.md", "LICENSE", ".gitignore"]


def titre(texte):
    print(f"\n== {texte} ==")


def sous_titre(texte):
    print(f"\n-- {texte}")


def humain(taille):
    """Formate une taille en octets de façon lisible."""
    for unite in ("o", "Ko", "Mo", "Go"):
        if taille < 1024:
            return f"{taille:.1f} {unite}" if taille >= 10 else f"{taille:.2f} {unite}"
        taille /= 1024
    return f"{taille:.1f} To"


def ignorer(chemin_rel):
    """Vrai si le chemin traverse un dossier ignoré."""
    parties = chemin_rel.parts
    for partie in parties[:-1]:  # on ignore le nom du fichier lui-même
        if partie in DOSSIERS_IGNORES:
            return True
    return False


def parcourir(racine):
    """Parcourt récursivement la racine et rend (fichiers, dossiers).

    fichiers : liste de tuples (chemin_rel, taille, mtime)
    dossiers : set de chemins relatifs des dossiers rencontrés
    """
    fichiers = []
    dossiers = set()

    pile = [Path(".")]
    while pile:
        rel = pile.pop()
        try:
            contenu = list(racine.joinpath(rel).iterdir())
        except (PermissionError, FileNotFoundError):
            continue
        for enfant in contenu:
            nom = enfant.name
            chemin_rel = rel / nom if rel != Path(".") else Path(nom)
            if ignorer(chemin_rel):
                continue
            try:
                est_dossier = enfant.is_dir()
            except OSError:
                continue
            if est_dossier:
                dossiers.add(chemin_rel)
                pile.append(chemin_rel)
            else:
                try:
                    infos = enfant.stat()
                    taille, mtime = infos.st_size, infos.st_mtime
                except OSError:
                    taille, mtime = 0, 0
                fichiers.append((chemin_rel, taille, mtime))
    return fichiers, dossiers


def etat_du_projet(racine, work_dir):
    """Construit le rapport sous forme de sections prêtes à afficher."""
    print("Parcours de l'arborescence…")
    fichiers, dossiers = parcourir(racine)
    print(f"  {len(fichiers)} fichier(s), {len(dossiers)} dossier(s)")

    rapport = {}

    # --- Volumétrie par extension ---
    par_ext = {}
    total = 0
    for _, taille, _ in fichiers:
        total += taille
    for chemin, taille, _ in fichiers:
        ext = chemin.suffix.lower() or "(sans extension)"
        par_ext.setdefault(ext, [0, 0])
        par_ext[ext][0] += 1
        par_ext[ext][1] += taille
    rapport["par_ext"] = par_ext
    rapport["total"] = total

    # --- Plus gros fichiers ---
    rapport["plus_gros"] = sorted(fichiers, key=lambda x: x[1], reverse=True)[:15]

    # --- Fichiers récents (7 derniers jours) ---
    seuil = datetime.now().timestamp() - 7 * 86400
    recents = [f for f in fichiers if f[2] >= seuil]
    recents.sort(key=lambda x: x[2], reverse=True)
    rapport["recents"] = recents[:20]

    # --- Points d'attention ---
    alertes = []
    noms_racine = {f[0].name for f in fichiers if len(f[0].parts) == 1}

    for attendu in FICHIERS_ATTENDUS:
        if attendu not in noms_racine:
            alertes.append(f"Fichier attendu absent : {attendu}")

    suspects = [f[0] for f in fichiers if f[0].suffix.lower() in EXTENSIONS_SUSPECTES]
    if suspects:
        alertes.append(f"{len(suspects)} fichier(s) suspect(s) : "
                       + ", ".join(str(p) for p in suspects[:5]))

    lourds_racine = [f for f in fichiers
                     if len(f[0].parts) == 1 and f[1] > 1_000_000]
    if lourds_racine:
        alertes.append(f"{len(lourds_racine)} fichier(s) > 1 Mo à la racine : "
                       + ", ".join(f"{p.name} ({humain(t)})"
                                   for p, t, _ in lourds_racine))

    if not recents:
        alertes.append("Aucun fichier modifié depuis 7 jours — projet dormant ?")

    rapport["alertes"] = alertes
    rapport["noms_racine"] = noms_racine
    rapport["dossiers_racine"] = sorted(d.name for d in dossiers if len(d.parts) == 1)
    return rapport


# --- Programme principal ----------------------------------------------------

etape(DEMO)

# 1. Identité du projet
titre("1. Identité du projet")

racine = serena.app.project_root.lire()
if racine is None:
    print("Aucun projet ouvert dans Serena. Rien à inspecter.")
    etape(DEMO, "fait")
    raise SystemExit(0)

racine = Path(racine.as_posix())   # pont -> vrai chemin, lisible directement
work_dir = serena.app.config.get("work_dir")

print(f"Nom         : {racine.name}")
print(f"Chemin      : {racine.as_posix()}")
print(f"Dossier de travail : {work_dir}")

# 2. Lecture seule : on s'assure qu'on n'écrira rien
titre("2. Mode lecture seule")
print("Aucun fichier ne sera créé, modifié ou supprimé.")
print("Aucune méthode _run_* du Control Panel ne sera appelée.")
print("Le projet est seulement lu : iterdir(), is_dir() et stat().")

# 3. Parcours
titre("3. Parcours de l'arborescence")
rapport = etat_du_projet(racine, work_dir)

# 4. Volumétrie
titre("4. Volumétrie")
print(f"Total fichiers (hors dossiers ignorés) : {sum(v[0] for v in rapport['par_ext'].values())}")
print(f"Taille totale                          : {humain(rapport['total'])}")
print()
sous_titre("Répartition par extension")
tries = sorted(rapport["par_ext"].items(), key=lambda kv: kv[1][1], reverse=True)
for ext, (nb, taille) in tries[:15]:
    print(f"  {ext:20s} {nb:5d} fichier(s)   {humain(taille):>10s}")
if len(tries) > 15:
    print(f"  … et {len(tries) - 15} autre(s) extension(s)")

# 5. Plus gros fichiers
titre("5. Fichiers les plus lourds")
if rapport["plus_gros"]:
    for chemin, taille, _ in rapport["plus_gros"]:
        print(f"  {humain(taille):>10s}   {chemin}")
else:
    print("  (aucun)")

# 6. Modifications récentes
titre("6. Fichiers modifiés depuis 7 jours")
if rapport["recents"]:
    for chemin, _, mtime in rapport["recents"]:
        quand = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
        print(f"  {quand}   {chemin}")
else:
    print("  (aucun)")

# 7. Arborescence de premier niveau
titre("7. Arborescence de premier niveau")
print("Dossiers :")
for nom in rapport["dossiers_racine"] or ["(aucun)"]:
    print(f"  {nom}/")
print()
print("Fichiers :")
for nom in sorted(rapport["noms_racine"]):
    print(f"  {nom}")

# 8. Points d'attention
titre("8. Points d'attention")
if rapport["alertes"]:
    for alerte in rapport["alertes"]:
        print(f"  ⚠  {alerte}")
else:
    print("  Aucun point d'attention détecté.")

# 9. Conclusion
titre("9. Résumé")
n_alertes = len(rapport["alertes"])
if n_alertes == 0:
    verdict = "Projet en bonne santé apparente."
elif n_alertes <= 2:
    verdict = "Projet globalement sain, quelques points à vérifier."
else:
    verdict = "Projet à nettoyer : plusieurs points d'attention."

print(verdict)
print(f"  {len(rapport['plus_gros'])} gros fichiers listés")
print(f"  {len(rapport['recents'])} fichiers récents")
print(f"  {n_alertes} alerte(s)")

# 10. Image de clôture (facultative)
titre("10. Clôture")
if IMAGE_FIN.is_file():
    try:
        envoyer_au_canal(IMAGE_FIN)
        print(f"Image de clôture envoyée : {IMAGE_FIN.name}")
    except Exception as e:
        print(f"Image non envoyée : {e}")
else:
    print("Pas d'image de clôture configurée.")

etape(DEMO, "fait")
"""Bouton « etat_projet » : rapport de santé du projet ouvert dans Serena.

Lecture seule : aucun fichier n'est créé, modifié ou supprimé. Tout passe par
le pont Serena (app.project_root, app.config).

Ce que le rapport contient :
  - identité du projet (nom, chemin, dossier de travail)
  - volumétrie (nombre de fichiers, taille totale par extension)
  - arborescence de premier niveau
  - fichiers les plus lourds
  - fichiers modifiés récemment
  - points d'attention (fichiers oubliés, dossiers à ignorer, README présent)
"""
from datetime import datetime, timedelta
from pathlib import Path

import serena
from commun import envoyer_au_canal, etape

DEMO = "État du projet"
IMAGE_FIN = Path(__file__).resolve().parents[1] / "images" / "exemple.png"

# Dossiers ignorés dans les statistiques (chemins relatifs à la racine).
DOSSIERS_IGNORES = {
    ".git", ".hg", ".svn",
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    "node_modules", "venv", ".venv", "env",
    ".idea", ".vscode",
    "build", "dist", ".tox", ".eggs",
    "*.egg-info",
}

# Extensions considérées comme "à surveiller" si présentes à la racine.
EXTENSIONS_SUSPECTES = {".bak", ".orig", ".rej", ".swp", ".tmp", ".log"}

# Fichiers attendus à la racine d'un projet sain.
FICHIERS_ATTENDUS = ["README.md", "LICENSE", ".gitignore"]


def titre(texte):
    print(f"\n== {texte} ==")


def sous_titre(texte):
    print(f"\n-- {texte}")


def humain(taille):
    """Formate une taille en octets de façon lisible."""
    for unite in ("o", "Ko", "Mo", "Go"):
        if taille < 1024:
            return f"{taille:.1f} {unite}" if taille >= 10 else f"{taille:.2f} {unite}"
        taille /= 1024
    return f"{taille:.1f} To"


def ignorer(chemin_rel):
    """Vrai si le chemin traverse un dossier ignoré."""
    parties = chemin_rel.parts
    for partie in parties[:-1]:  # on ignore le nom du fichier lui-même
        if partie in DOSSIERS_IGNORES:
            return True
    return False


def parcourir(racine):
    """Parcourt récursivement la racine et rend (fichiers, dossiers).

    fichiers : liste de tuples (chemin_rel, taille, mtime)
    dossiers : set de chemins relatifs des dossiers rencontrés
    """
    fichiers = []
    dossiers = set()

    pile = [Path(".")]
    while pile:
        rel = pile.pop()
        try:
            contenu = list(racine.joinpath(rel).iterdir())
        except (PermissionError, FileNotFoundError):
            continue
        for enfant in contenu:
            nom = enfant.name
            chemin_rel = rel / nom if rel != Path(".") else Path(nom)
            if ignorer(chemin_rel):
                continue
            try:
                est_dossier = enfant.is_dir()
            except OSError:
                continue
            if est_dossier:
                dossiers.add(chemin_rel)
                pile.append(chemin_rel)
            else:
                try:
                    infos = enfant.stat()
                    taille, mtime = infos.st_size, infos.st_mtime
                except OSError:
                    taille, mtime = 0, 0
                fichiers.append((chemin_rel, taille, mtime))
    return fichiers, dossiers


def etat_du_projet(racine, work_dir):
    """Construit le rapport sous forme de sections prêtes à afficher."""
    print("Parcours de l'arborescence…")
    fichiers, dossiers = parcourir(racine)
    print(f"  {len(fichiers)} fichier(s), {len(dossiers)} dossier(s)")

    rapport = {}

    # --- Volumétrie par extension ---
    par_ext = {}
    total = 0
    for _, taille, _ in fichiers:
        total += taille
    for chemin, taille, _ in fichiers:
        ext = chemin.suffix.lower() or "(sans extension)"
        par_ext.setdefault(ext, [0, 0])
        par_ext[ext][0] += 1
        par_ext[ext][1] += taille
    rapport["par_ext"] = par_ext
    rapport["total"] = total

    # --- Plus gros fichiers ---
    rapport["plus_gros"] = sorted(fichiers, key=lambda x: x[1], reverse=True)[:15]

    # --- Fichiers récents (7 derniers jours) ---
    seuil = datetime.now().timestamp() - 7 * 86400
    recents = [f for f in fichiers if f[2] >= seuil]
    recents.sort(key=lambda x: x[2], reverse=True)
    rapport["recents"] = recents[:20]

    # --- Points d'attention ---
    alertes = []
    noms_racine = {f[0].name for f in fichiers if len(f[0].parts) == 1}

    for attendu in FICHIERS_ATTENDUS:
        if attendu not in noms_racine:
            alertes.append(f"Fichier attendu absent : {attendu}")

    suspects = [f[0] for f in fichiers if f[0].suffix.lower() in EXTENSIONS_SUSPECTES]
    if suspects:
        alertes.append(f"{len(suspects)} fichier(s) suspect(s) : "
                       + ", ".join(str(p) for p in suspects[:5]))

    lourds_racine = [f for f in fichiers
                     if len(f[0].parts) == 1 and f[1] > 1_000_000]
    if lourds_racine:
        alertes.append(f"{len(lourds_racine)} fichier(s) > 1 Mo à la racine : "
                       + ", ".join(f"{p.name} ({humain(t)})"
                                   for p, t, _ in lourds_racine))

    if not recents:
        alertes.append("Aucun fichier modifié depuis 7 jours — projet dormant ?")

    rapport["alertes"] = alertes
    rapport["noms_racine"] = noms_racine
    rapport["dossiers_racine"] = sorted(d.name for d in dossiers if len(d.parts) == 1)
    return rapport


# --- Programme principal ----------------------------------------------------

etape(DEMO)

# 1. Identité du projet
titre("1. Identité du projet")

racine = serena.app.project_root.lire()
if racine is None:
    print("Aucun projet ouvert dans Serena. Rien à inspecter.")
    etape(DEMO, "fait")
    raise SystemExit(0)

racine = Path(racine.as_posix())   # pont -> vrai chemin, lisible directement
work_dir = serena.app.config.get("work_dir")

print(f"Nom         : {racine.name}")
print(f"Chemin      : {racine.as_posix()}")
print(f"Dossier de travail : {work_dir}")

# 2. Lecture seule : on s'assure qu'on n'écrira rien
titre("2. Mode lecture seule")
print("Aucun fichier ne sera créé, modifié ou supprimé.")
print("Aucune méthode _run_* du Control Panel ne sera appelée.")
print("Le projet est seulement lu : iterdir(), is_dir() et stat().")

# 3. Parcours
titre("3. Parcours de l'arborescence")
rapport = etat_du_projet(racine, work_dir)

# 4. Volumétrie
titre("4. Volumétrie")
print(f"Total fichiers (hors dossiers ignorés) : {sum(v[0] for v in rapport['par_ext'].values())}")
print(f"Taille totale                          : {humain(rapport['total'])}")
print()
sous_titre("Répartition par extension")
tries = sorted(rapport["par_ext"].items(), key=lambda kv: kv[1][1], reverse=True)
for ext, (nb, taille) in tries[:15]:
    print(f"  {ext:20s} {nb:5d} fichier(s)   {humain(taille):>10s}")
if len(tries) > 15:
    print(f"  … et {len(tries) - 15} autre(s) extension(s)")

# 5. Plus gros fichiers
titre("5. Fichiers les plus lourds")
if rapport["plus_gros"]:
    for chemin, taille, _ in rapport["plus_gros"]:
        print(f"  {humain(taille):>10s}   {chemin}")
else:
    print("  (aucun)")

# 6. Modifications récentes
titre("6. Fichiers modifiés depuis 7 jours")
if rapport["recents"]:
    for chemin, _, mtime in rapport["recents"]:
        quand = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
        print(f"  {quand}   {chemin}")
else:
    print("  (aucun)")

# 7. Arborescence de premier niveau
titre("7. Arborescence de premier niveau")
print("Dossiers :")
for nom in rapport["dossiers_racine"] or ["(aucun)"]:
    print(f"  {nom}/")
print()
print("Fichiers :")
for nom in sorted(rapport["noms_racine"]):
    print(f"  {nom}")

# 8. Points d'attention
titre("8. Points d'attention")
if rapport["alertes"]:
    for alerte in rapport["alertes"]:
        print(f"  ⚠  {alerte}")
else:
    print("  Aucun point d'attention détecté.")

# 9. Conclusion
titre("9. Résumé")
n_alertes = len(rapport["alertes"])
if n_alertes == 0:
    verdict = "Projet en bonne santé apparente."
elif n_alertes <= 2:
    verdict = "Projet globalement sain, quelques points à vérifier."
else:
    verdict = "Projet à nettoyer : plusieurs points d'attention."

print(verdict)
print(f"  {len(rapport['plus_gros'])} gros fichiers listés")
print(f"  {len(rapport['recents'])} fichiers récents")
print(f"  {n_alertes} alerte(s)")

# 10. Image de clôture (facultative)
titre("10. Clôture")
if IMAGE_FIN.is_file():
    try:
        envoyer_au_canal(IMAGE_FIN)
        print(f"Image de clôture envoyée : {IMAGE_FIN.name}")
    except Exception as e:
        print(f"Image non envoyée : {e}")
else:
    print("Pas d'image de clôture configurée.")

etape(DEMO, "fait")
