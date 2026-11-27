"""Étape 2 — un appel Groq par ticket, une catégorie en retour.

Trois précautions rendent la sortie exploitable :
1. `response_format={"type": "json_object"}` impose un JSON ;
2. `temperature=0.0` réduit le hasard (réponses presque reproductibles) ;
3. on vérifie que la catégorie appartient à la nomenclature, sinon "invalide".

Une réponse invalide est un RÉSULTAT compté dans les métriques, jamais
corrigée à la main : elle renseigne sur la fiabilité réelle du modèle.
"""
import json
import os
import time

from groq import Groq, RateLimitError

from evaluation import CATEGORIES

# .get() plutôt que [] permet d'importer le module (et de tester le parsing)
# même sans clé ; les appels réels échoueront avec un message explicite.
client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))

CONSIGNE = """Tu es un agent de tri du service client.
Classe le ticket dans exactement une catégorie :
- facturation : montant, facture, paiement, remboursement.
- technique : un service ne fonctionne pas comme prévu.
- compte : accès au compte ou données personnelles.
- commercial : choix d'offre, abonnement, résiliation.
Si plusieurs catégories semblent possibles, retiens l'intention
principale du client : ce qu'il veut obtenir.
Réponds uniquement par un objet JSON de la forme
{"categorie": "<une des quatre>"}."""

# Étape 6 : quatre exemples, UN par catégorie, pris hors du jeu de test.
# Règle : tout ce qui sert à régler le système sort du jeu de test, sinon on
# évalue le modèle sur les réponses qu'on vient de lui donner.
CONSIGNE_EXEMPLES = CONSIGNE + """
Exemples :
"Le geste commercial promis n'est pas sur mon relevé." -> {"categorie": "facturation"}
"Je paie chaque mois et rien ne marche depuis jeudi." -> {"categorie": "technique"}
"Mon associé doit consulter les mêmes documents." -> {"categorie": "compte"}
"Je déménage à l'étranger en septembre." -> {"categorie": "commercial"}"""


def classer(texte: str, modele: str, consigne: str = CONSIGNE,
            temperature: float = 0.0) -> str:
    """Renvoie une catégorie, ou "invalide" si la réponse est inexploitable.

    Le protocole impose : même consigne, même parsing et même température pour
    tous les modèles, afin qu'un écart ne puisse venir que du modèle.
    """
    # Le palier gratuit limite à 30 requêtes/minute : on attend et on réessaie
    # en cas de 429 plutôt que d'interrompre une évaluation de 72 tickets.
    for tentative in range(4):
        try:
            reponse = client.chat.completions.create(
                model=modele,
                temperature=temperature,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": consigne},
                    {"role": "user", "content": texte},
                ],
            )
            break
        except RateLimitError:
            attente = 5 * (tentative + 1)
            print(f"  quota atteint, pause de {attente} s", flush=True)
            time.sleep(attente)
    else:
        raise RuntimeError("quota toujours atteint après 4 tentatives")

    brut = reponse.choices[0].message.content
    try:
        categorie = json.loads(brut).get("categorie", "")
    except (json.JSONDecodeError, AttributeError, TypeError):
        return "invalide"  # JSON tronqué ou absent : compté, pas corrigé
    categorie = str(categorie).strip().lower()
    return categorie if categorie in CATEGORIES else "invalide"
