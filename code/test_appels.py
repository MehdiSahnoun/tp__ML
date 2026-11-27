"""Vérifie HORS LIGNE tout le pipeline, sans clé ni quota ni réseau.

    python code/test_appels.py

On remplace le client Groq et la fonction classer() par des fausses versions :
le contrat des appels, le parsing JSON, les métriques, l'écriture du JSON de
résultat et le comparateur sont ainsi testés sans consommer une seule requête.
"""
import csv
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace

import classifieur
import comparer
import evaluer

ok = 0
total = 0


def check(condition, message):
    global ok, total
    total += 1
    if condition:
        ok += 1
    else:
        print(f"ECHEC : {message}")


# ---------------------------------------------------------------- faux client
class FauxChat:
    def __init__(self, contenu='{"categorie": "facturation"}'):
        self.appel = None
        self.contenu = contenu
        self.erreurs = 0  # nombre de RateLimitError à simuler avant de répondre

    def create(self, **kwargs):
        self.appel = kwargs
        if self.erreurs > 0:
            self.erreurs -= 1
            from groq import RateLimitError
            import httpx
            raise RateLimitError(
                "quota atteint",
                response=httpx.Response(429, request=httpx.Request("POST", "https://api.groq.com")),
                body=None,
            )
        message = SimpleNamespace(content=self.contenu)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


faux = FauxChat()
classifieur.client = SimpleNamespace(chat=SimpleNamespace(completions=faux))

# ---------------------------------------------------------------- classifieur
categorie = classifieur.classer("Ma facture est trop élevée", "modele_test")
check(categorie == "facturation", "catégorie valide extraite du JSON")
check(faux.appel["model"] == "modele_test", "modèle transmis à l'API")
check(faux.appel["temperature"] == 0.0, "température fixée à 0")
check(faux.appel["response_format"] == {"type": "json_object"}, "format JSON imposé")
msgs = faux.appel["messages"]
check(msgs[0]["role"] == "system" and "facturation" in msgs[0]["content"],
      "consigne système envoyée")
check(msgs[1] == {"role": "user", "content": "Ma facture est trop élevée"},
      "ticket envoyé comme message utilisateur")

faux.contenu = "pas du json"
check(classifieur.classer("ticket", "modele_test") == "invalide", "JSON cassé -> invalide")
faux.contenu = '{"categorie": "réclamation"}'
check(classifieur.classer("ticket", "modele_test") == "invalide",
      "catégorie inventée -> invalide")

faux.contenu = '{"categorie": "technique"}'
faux.erreurs = 1
classifieur.time.sleep = lambda secondes: None  # évite l'attente réelle
check(classifieur.classer("ticket", "modele_test") == "technique",
      "reprise après RateLimitError (429)")

check("Exemples :" in classifieur.CONSIGNE_EXEMPLES
      and classifieur.CONSIGNE_EXEMPLES != classifieur.CONSIGNE,
      "variante few-shot = consigne + 4 exemples")
with open(evaluer.DATA, encoding="utf-8") as f:
    textes_test = [l["texte"] for l in csv.DictReader(f)]
exemples = ['Le geste commercial promis n\'est pas sur mon relevé.',
            'Je paie chaque mois et rien ne marche depuis jeudi.',
            'Mon associé doit consulter les mêmes documents.',
            "Je déménage à l'étranger en septembre."]
check(not any(e in textes_test for e in exemples),
      "les exemples few-shot ne sont PAS dans le jeu de test")

# ---------------------------------------------------------------- évaluation
with tempfile.TemporaryDirectory() as tmp:
    dossier = Path(tmp)
    evaluer.DOSSIER_RESULTATS = dossier
    evaluer.CACHE_PATH = dossier / "cache_classifications.json"
    evaluer.time.sleep = lambda secondes: None

    # Fausse prédiction : correcte sauf un ticket, pour vérifier les métriques.
    lignes = [
        {"id": "T001", "texte": "a", "categorie": "facturation", "ambigu": "0"},
        {"id": "T002", "texte": "b", "categorie": "technique", "ambigu": "0"},
        {"id": "T003", "texte": "c", "categorie": "compte", "ambigu": "0"},
        {"id": "T004", "texte": "d", "categorie": "commercial", "ambigu": "0"},
    ]
    evaluer.classer = lambda texte, modele, consigne=None: (
        "commerce" if texte == "d" else lignes[[l["texte"] for l in lignes].index(texte)]["categorie"]
    )
    r = evaluer.evaluer("modele_test", lignes, etiquette="test_local", utiliser_cache=False)
    chemin = dossier / "test_local.json"
    check(chemin.exists(), "fichier de résultat JSON écrit")
    check(len(r["predits"]) == 4 and r["ids"] == ["T001", "T002", "T003", "T004"],
          "prédictions et ids alignés")
    check(abs(r["accuracy"] - 0.75) < 1e-9, "accuracy = 0,75")
    check(r["invalides"] == 0.25, "1 réponse invalide sur 4 comptée")
    check("matrice_confusion" in r and "par_classe" in r,
          "matrice et scores par classe sérialisés")

    resumes = comparer.charger_tous(dossier)
    check(len(resumes) == 1, "comparer lit le JSON (hors cache)")
    comparer.tableau(resumes)
    comparer.divergences(resumes)

    # Deux évaluations différentes pour tester l'écart en tickets.
    r2 = dict(r)
    r2["etiquette"] = "modele_test_2"
    r2["f1_macro"] = r["f1_macro"] - 0.07
    comparer.ecarts([r, r2])
    check(True, "calcul de l'écart en tickets sans erreur")

print(f"\n{ok}/{total} tests reussis")
