"""Étape 4 — évaluer un modèle sur les 72 tickets et sauvegarder le JSON.

    python code/evaluer.py openai/gpt-oss-20b

Protocole : même jeu de test, même consigne, même parsing, température 0.
Une pause de 2,1 s entre deux appels tient le rythme sous 30 requêtes/minute.
Les réponses déjà obtenues sont mises en cache dans resultats/ : relancer une
évaluation ne coûte rien et ne change pas le protocole (la clé de cache
comprend le modèle ET la consigne, donc la variante few-shot est bien distincte).
"""
import csv
import hashlib
import json
import sys
import time
from pathlib import Path

from classifieur import CONSIGNE, classer
from evaluation import afficher_rapport

PAUSE = 2.1  # 30 requêtes / minute maximum sur le palier gratuit
RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data" / "tickets.csv"
DOSSIER_RESULTATS = RACINE / "resultats"
CACHE_PATH = DOSSIER_RESULTATS / "cache_classifications.json"


def charger(chemin: Path = DATA) -> list[dict]:
    """Lit le CSV des tickets avec l'encodage utf-8."""
    with open(chemin, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def nom_fichier(texte: str) -> str:
    """Nom de fichier sûr : 'openai/gpt-oss-20b' devient 'openai_gpt-oss-20b'."""
    return "".join(c if c.isalnum() or c in "-._" else "_" for c in texte)


def cle_cache(modele: str, consigne: str, texte: str) -> str:
    """Empreinte unique d'un appel : modèle + consigne + texte ticket."""
    chaine = f"{modele}\x00{consigne}\x00{texte}"
    return hashlib.sha256(chaine.encode("utf-8")).hexdigest()[:16]


def evaluer(modele: str, lignes: list[dict], consigne: str = CONSIGNE,
            etiquette: str | None = None, utiliser_cache: bool = True) -> dict:
    """Boucle sur les tickets, calcule les métriques et écrit le JSON.

    Args:
        modele: identifiant Groq, ex. "openai/gpt-oss-20b".
        lignes: tickets chargés depuis tickets.csv.
        consigne: prompt système (identique pour tous sauf la variante).
        etiquette: nom du fichier de résultat ; défaut = nom du modèle.
        utiliser_cache: False force 72 nouveaux appels (vérification).

    Returns:
        Le dictionnaire de résultats (aussi écrit dans resultats/).
    """
    etiquette = etiquette or modele
    cache = {}
    if utiliser_cache and CACHE_PATH.exists():
        cache = json.loads(CACHE_PATH.read_text(encoding="utf-8"))

    vrais, predits, latences = [], [], []
    debut_global = time.time()

    for i, ligne in enumerate(lignes, 1):
        texte = ligne["texte"]
        cle = cle_cache(modele, consigne, texte)
        if cle in cache:
            # Réponse déjà mesurée avec EXACTEMENT le même modèle/consigne/texte.
            categorie = cache[cle]["categorie"]
            latence = cache[cle]["latence_s"]
        else:
            debut = time.time()
            categorie = classer(texte, modele, consigne=consigne)
            latence = round(time.time() - debut, 2)
            cache[cle] = {"categorie": categorie, "latence_s": latence,
                          "modele": modele, "etiquette": etiquette}
            DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)
            CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=1),
                                  encoding="utf-8")
            time.sleep(PAUSE)  # respect du quota 30 requêtes/minute

        vrais.append(ligne["categorie"])
        predits.append(categorie)
        latences.append(latence)
        print(f"\r  {etiquette} : {i}/{len(lignes)} tickets", end="", flush=True)
    print()

    resume = afficher_rapport(etiquette, vrais, predits)
    resume.update(
        modele=modele,
        etiquette=etiquette,
        consigne=consigne,
        duree_s=round(time.time() - debut_global, 1),
        latence_moyenne_s=round(sum(latences) / len(latences), 2),
        n=len(lignes),
        ids=[l["id"] for l in lignes],
        vrais=vrais,
        predits=predits,
        textes=[l["texte"] for l in lignes],
    )

    DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)
    sortie = DOSSIER_RESULTATS / f"{nom_fichier(etiquette)}.json"
    sortie.write_text(json.dumps(resume, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Résultats enregistrés dans : {sortie}")
    return resume


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    evaluer(sys.argv[1], charger())
