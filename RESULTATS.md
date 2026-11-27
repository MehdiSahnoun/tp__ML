# Résultats des évaluations — atelier 2

## État

Aucune clé Groq n'était disponible : les appels aux modèles n'ont pas été
effectués. Les valeurs dépendant du réseau sont marquées **« à mesurer »**.
Aucune métrique n'a été simulée. La procédure complète est dans le
[README](README.md#4-commandes).

Vérifié hors ligne : `test_evaluation.py` (accuracy 0,75 sur l'exemple du TP),
`test_appels.py` **18/18**, `explorer.py` (72 tickets, 22/20/16/14, 7 ambigus).

---

## Tableau comparatif

À remplir après `python code/evaluer.py <modele>` pour chaque candidat puis
`python code/comparer.py` :

| Étiquette | Modèle | accuracy | macro-F1 | invalides | n | latence moy. |
|---|---|---:|---:|---:|---:|---:|
| gpt-oss-20b | `openai/gpt-oss-20b` | à mesurer | à mesurer | à mesurer | 72 | à mesurer |
| gpt-oss-120b | `openai/gpt-oss-120b` | à mesurer | à mesurer | à mesurer | 72 | à mesurer |
| qwen3.8-27b | `qwen/qwen3.8-27b` | à mesurer | à mesurer | à mesurer | 72 | à mesurer |
| gpt-oss-120b + 4 exemples | `openai/gpt-oss-120b` (consigne few-shot) | à mesurer | à mesurer | à mesurer | 72 | à mesurer |

Repères : **1 ticket = 1,4 point de macro-F1** ; seuil de décision = 5 tickets
(≈ 7 points). Les fichiers détaillés sont dans `resultats/*.json` (accuracy,
macro-F1, invalides, scores par classe, matrice de confusion, prédictions ID
par ID, durée).

---

## Écart et divergences

À reporter depuis la sortie de `comparer.py` :

- Meilleur modèle : **à mesurer**. Deuxième : **à mesurer**.
- Écart : **à mesurer** en points **et en tickets** (`comparer.py` le calcule).
- Décision : si écart < 5 tickets → pas de différence mesurable ; privilégier
  le modèle le plus rapide si sa latence est nettement meilleure.
- Tickets divergents (à identifier avec la liste affichée par `comparer.py`) :
  1. T… : …
  2. T… : …

---

## Matrice de confusion à interpréter

Pour le modèle retenu, recopier la matrice du JSON puis répondre :

- Quelle est la confusion la plus fréquente ? (case hors diagonale la plus forte)
- Quelle catégorie a le F1 le plus faible ? Est-ce la plus rare (commercial) ?
- Le modèle prédit-il une classe qu'il ne devrait jamais prédire (`invalide`) ?

Rappel de lecture : la case (technique, commercial) compte les tickets
techniques envoyés par erreur à l'équipe commerciale.

---

## Effet de la consigne (étape 6)

Si le gain dû aux 4 exemples few-shot est **supérieur** à l'écart entre les
modèles, alors le choix du modèle n'était pas le levier principal : c'est la
consigne qu'il faut retenir. Les exemples sont volontairement **hors du jeu de
test** (vérifié par `test_appels.py`) pour éviter de révéler les réponses.
