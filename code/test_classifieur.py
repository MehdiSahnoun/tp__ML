"""Étape 2 — tester le classifieur sur cinq phrases (NÉCESSITE UNE CLÉ).

    python code/test_classifieur.py

Pour un test sans clé ni quota, voir test_appels.py.
"""
import os

from classifieur import classer

if not os.environ.get("GROQ_API_KEY"):
    raise SystemExit("GROQ_API_KEY absente : exportez-la ou lancez test_appels.py")

modele = "openai/gpt-oss-20b"
tests = [
    "Ma facture est trop élevée",
    "Je ne peux plus me connecter à mon compte",
    "L'application ne fonctionne plus",
    "Je souhaite changer mon abonnement",
    " bonjour ! ",
]

for texte in tests:
    resultat = classer(texte, modele)
    print(f"Ticket : {texte}")
    print(f"Catégorie : {resultat}\n")
