"""Fonctions fournies par Serena à ses scripts."""
def envoyer_au_canal(source, nom=None):
    """Place un fichier (ou un dossier, compressé en ZIP) sur le canal de retour de Serena."""
    import os, shutil
    canal = os.environ.get("SERENA_CANAL") or os.path.abspath("canal_serena")
    os.makedirs(canal, exist_ok=True)
    source = os.path.abspath(source)
    nom = os.path.basename(nom or source).lstrip(".")
    temp = os.path.join(canal, "." + nom + ".part")
    if os.path.isdir(source):
        temp = shutil.make_archive(temp, "zip", source)
        nom = nom if nom.endswith(".zip") else nom + ".zip"
    else:
        shutil.copyfile(source, temp)
    cible = os.path.join(canal, nom)
    os.replace(temp, cible)    # apparaît d'un coup, jamais à moitié écrit
    return cible


def envoyer_page(source, titre="page"):
    """Renvoie une page HTML : le serveur de fichiers l'affiche à sa propre adresse (même URL, même port),
    avec un bouton de retour vers Serena.
    source : chemin d'un fichier .html, ou le HTML lui-même. La page doit tenir en un seul fichier (CSS, JS, images intégrés)."""
    import os
    if not str(source).lstrip().startswith("<"):
        with open(source, encoding="utf-8") as f:
            source = f.read()
    canal = os.environ.get("SERENA_CANAL") or os.path.abspath("canal_serena")
    os.makedirs(canal, exist_ok=True)
    nom = "".join(c if c.isalnum() or c in " -_" else "_" for c in titre).strip() or "page"
    cible = os.path.join(canal, nom + ".page.html")
    with open(cible + ".part", "w", encoding="utf-8") as f:
        f.write(str(source))
    os.replace(cible + ".part", cible)
    return cible


def etape(nom, etat="cours", port=None):
    """Signale une étape sur la carte de la compétence. etat : cours, fait, pause ou echec ; port : port du serveur lancé."""
    import json, os
    if chemin := os.environ.get("SERENA_ETAPES"):
        with open(chemin, "a", encoding="utf-8") as f:
            f.write(json.dumps({"nom": nom, "etat": etat, "port": port}) + "\n")
    print(f"[{etat}] {nom}", flush=True)


def api(route, corps=None):
    """API interne de Serena (Control Panel, fichiers, terminal...). Sans corps : GET ; avec un dict : POST."""
    import json, os, urllib.error, urllib.request
    requete = urllib.request.Request(os.environ["SERENA_API_URL"] + route,
                                     None if corps is None else json.dumps(corps).encode(),
                                     {"X-GY-Plugin-Token": os.environ["SERENA_API_TOKEN"], "Content-Type": "application/json"})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(requete) as reponse:
            resultat = json.load(reponse)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(json.load(exc).get("error", str(exc))) from None
    return resultat.get("data")


class ProjetOuvert:
    """Le dossier de travail ouvert dans Serena (pas forcément SERENA_PROJET). Chemins relatifs à sa racine."""
    def __init__(self, racine):
        from pathlib import Path
        self.racine = Path(racine).resolve()
        self.nom = self.racine.name

    def chemin(self, relatif="."):
        cible = (self.racine / relatif).resolve()
        if not cible.is_relative_to(self.racine):
            raise ValueError(f"Hors du projet : {relatif}")
        return cible

    def lire(self, relatif):
        return api("/files/read", {"path": str(self.chemin(relatif))})["content"]

    def ecrire(self, relatif, texte):
        cible = self.chemin(relatif)
        if not cible.exists():
            api("/files/create", {"path": str(cible)})     # crée aussi les dossiers parents
        api("/files/write", {"path": str(cible), "content": texte})


def projet_ouvert():
    """L'objet projet du dossier de travail ouvert en ce moment."""
    chemin = (api("/project") or {}).get("path")
    if not chemin:
        raise RuntimeError("Aucun projet ouvert dans Serena")
    return ProjetOuvert(chemin)
