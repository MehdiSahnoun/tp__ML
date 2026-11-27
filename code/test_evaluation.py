"""Vérifie les métriques écrites à la main, SANS appel réseau.

    python code/test_evaluation.py

Attendu : accuracy 0,75 (3 prédictions correctes sur 4).
"""
from evaluation import (accuracy, f1_macro, matrice_confusion,
                        scores_par_classe, taux_invalides)

vrais = ["compte", "technique", "compte", "commercial"]
predits = ["compte", "technique", "commercial", "commercial"]

scores = scores_par_classe(vrais, predits)
m, colonnes = matrice_confusion(vrais, predits)

print("Accuracy :", accuracy(vrais, predits))
print("Scores :", scores)
print("Macro-F1 :", f1_macro(scores))
print("Taux invalides :", taux_invalides(predits))
print("Matrice :", m)
print("Colonnes :", colonnes)

# Quelques garde-fous : les fonctions doivent rester correctes si une classe
# est totalement absente des prédictions (cas fréquent avec un petit modèle).
assert accuracy(vrais, predits) == 0.75
assert accuracy(vrais, vrais) == 1.0
assert all(d["f1"] == 1.0 for d in scores_par_classe(vrais, vrais).values()
           if d["support"] > 0)  # une classe absente a un F1 de 0 par convention
assert m["compte"]["commercial"] == 1  # un vrai 'compte' envoyé au commercial
assert taux_invalides(["facturation", "réclamation", "invalide"]) == 2 / 3
print("OK — métriques cohérentes")
