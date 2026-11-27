"""Étape 6 — ne changer QU'UNE chose : la consigne (few-shot, 4 exemples).

    python code/variante.py

Le modèle est figé (celui arrivé en tête à l'étape 5) ; seule la consigne
change. On peut alors attribuer l'écart à la consigne, pas au modèle.
Les exemples sont hors du jeu de test (voir classifieur.CONSIGNE_EXEMPLES).
"""
from classifieur import CONSIGNE_EXEMPLES
from evaluer import charger, evaluer

MODELE_RELUE = "openai/gpt-oss-120b"  # à remplacer par le vainqueur de l'étape 5


def main() -> None:
    evaluer(
        MODELE_RELUE,
        charger(),
        consigne=CONSIGNE_EXEMPLES,
        etiquette=f"{MODELE_RELUE} + 4 exemples",
    )


if __name__ == "__main__":
    main()
