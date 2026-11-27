"""Étape 3 — métriques écrites à la main : aucun chiffre n'est une boîte noire.

Vocabulaire pour une catégorie C :
  VP : le ticket est C et le modèle a dit C (bien routé) ;
  FP : le ticket n'est pas C et le modèle a dit C (équipe dérangée) ;
  FN : le ticket est C et le modèle a dit autre chose (client oublié).

  precision(C) = VP / (VP + FP)   « quand le modèle dit C, a-t-il raison ? »
  recall(C)    = VP / (VP + FN)   « parmi les vrais C, combien retrouvés ? »
  F1(C)        = moyenne harmonique des deux
  macro-F1     = moyenne simple des F1 des quatre classes (à poids égal)

Le macro-F1 est la métrique de DÉCISION, choisie avant de voir les résultats.
L'accuracy est aussi calculée, mais seulement comme point de comparaison :
elle est aveugle au déséquilibre des classes.
"""

CATEGORIES = ["facturation", "technique", "compte", "commercial"]


def accuracy(vrais: list[str], predits: list[str]) -> float:
    """Part de tickets correctement classés."""
    return sum(1 for v, p in zip(vrais, predits) if v == p) / len(vrais)


def scores_par_classe(vrais: list[str], predits: list[str],
                      classes: list[str] = CATEGORIES) -> dict:
    """Précision, rappel, F1 et effectif pour chaque catégorie."""
    resultat = {}
    for c in classes:
        vp = sum(1 for v, p in zip(vrais, predits) if v == c and p == c)
        fp = sum(1 for v, p in zip(vrais, predits) if v != c and p == c)
        fn = sum(1 for v, p in zip(vrais, predits) if v == c and p != c)
        precision = vp / (vp + fp) if (vp + fp) else 0.0
        recall = vp / (vp + fn) if (vp + fn) else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
        resultat[c] = {"precision": precision, "recall": recall,
                       "f1": f1, "support": vp + fn}
    return resultat


def f1_macro(scores: dict) -> float:
    """Moyenne des F1 : chaque catégorie pèse pareil, même la plus rare."""
    return sum(d["f1"] for d in scores.values()) / len(scores)


def taux_invalides(predits: list[str], classes: list[str] = CATEGORIES) -> float:
    """Part de réponses hors nomenclature (JSON cassé ou classe inventée)."""
    return sum(1 for p in predits if p not in classes) / len(predits)


def matrice_confusion(vrais: list[str], predits: list[str],
                      classes: list[str] = CATEGORIES) -> tuple[dict, list[str]]:
    """Croise vérité (lignes) et prédiction (colonnes), plus une colonne invalide.

    La case (technique, commercial) compte les tickets techniques envoyés
    à l'équipe commerciale.
    """
    colonnes = list(classes) + ["invalide"]
    m = {v: {p: 0 for p in colonnes} for v in classes}
    for v, p in zip(vrais, predits):
        m[v][p if p in classes else "invalide"] += 1
    return m, colonnes


def afficher_rapport(etiquette: str, vrais: list[str], predits: list[str],
                     classes: list[str] = CATEGORIES) -> dict:
    """Affiche le rapport et renvoie un dictionnaire sérialisable en JSON."""
    scores = scores_par_classe(vrais, predits, classes)
    print(f"\n=== {etiquette} ===")
    print(f"accuracy    : {accuracy(vrais, predits):.3f}")
    print(f"macro-F1    : {f1_macro(scores):.3f}")
    print(f"invalides   : {taux_invalides(predits, classes):.3f}")
    print(f"\n{'categorie':<13}{'precision':>11}{'recall':>9}{'F1':>8}{'n':>6}")
    for c, d in scores.items():
        print(f"{c:<13}{d['precision']:>11.3f}{d['recall']:>9.3f}"
              f"{d['f1']:>8.3f}{d['support']:>6d}")

    m, colonnes = matrice_confusion(vrais, predits, classes)
    largeur = max(len(c) for c in colonnes) + 2
    print("\nMatrice de confusion (lignes = vérité, colonnes = prédiction)")
    print(" " * 13 + "".join(f"{c[:6]:>{largeur}}" for c in colonnes))
    for v in classes:
        print(f"{v:<13}" + "".join(f"{m[v][p]:>{largeur}d}" for p in colonnes))

    return {
        "etiquette": etiquette,
        "accuracy": accuracy(vrais, predits),
        "f1_macro": f1_macro(scores),
        "invalides": taux_invalides(predits, classes),
        "par_classe": scores,
        "matrice_confusion": m,
        "colonnes": colonnes,
    }
