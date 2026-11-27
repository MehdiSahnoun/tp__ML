"""Étape 1 — regarder le jeu de test AVANT de mesurer quoi que ce soit.

    python code/explorer.py

La répartition des classes décide de la métrique : avec 30,6 % de facturation
et 19,4 % de commercial, l'accuracy est trompeuse (un modèle paresseux qui
répond toujours « facturation » aurait 30,6 % d'accuracy). Le macro-F1,
moyenne des F1 à poids égal, protège les petites catégories.
"""
import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "tickets.csv"


def charger(chemin: Path = DATA) -> list[dict]:
    """Lit le CSV avec l'encodage UTF-8 (indispensable pour les accents)."""
    with open(chemin, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    lignes = charger()
    compteurs = Counter(l["categorie"] for l in lignes)
    print(f"{len(lignes)} tickets annotés\n")
    print(f"{'catégorie':<14}{'n':>4}{'%':>8}  histogramme")
    print("-" * 55)
    for cat, n in compteurs.most_common():
        print(f"{cat:<14}{n:>4}{100 * n / len(lignes):>7.1f} %  {'#' * n}")

    ambigus = sum(1 for l in lignes if l["ambigu"] == "1")
    print(f"\nTickets ambigus à l'annotation : {ambigus} / {len(lignes)}")

    rare = min(compteurs, key=compteurs.get)
    print(
        f"\nCatégorie la plus rare : {rare} ({compteurs[rare]} tickets, "
        f"{100 * compteurs[rare] / len(lignes):.1f} %)."
    )
    print(
        "Un modèle qui ne prédirait JAMAIS 'commercial' perdrait au maximum "
        "19,4 points d'accuracy... mais l'équipe commerciale ne recevrait "
        "aucun ticket. C'est exactement pour cela que l'on choisit le macro-F1."
    )


if __name__ == "__main__":
    main()
