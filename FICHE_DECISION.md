# Fiche de décision — atelier 2

*À lire par quelqu'un qui n'a pas assisté à la séance.*

| Rubrique | Contenu |
|---|---|
| **Tâche et jeu de test** | Router des tickets clients vers quatre équipes (facturation, technique, compte, commercial). 72 tickets annotés, déséquilibrés : 22 / 20 / 16 / 14 ; 7 ambigus. Aucun entraînement : on évalue des modèles existants. |
| **Métrique de décision** | **macro-F1**, choisie avant de voir les résultats. L'accuracy est aveugle au déséquilibre (un modèle constant sur « facturation » aurait 30,6 % d'accuracy et aucun ticket pour les autres équipes). |
| **Candidats évalués** | `openai/gpt-oss-20b` (petit), `openai/gpt-oss-120b` (gros, même famille), `qwen/qwen3.8-27b` (famille autre, taille intermédiaire). Variable unique à chaque étape. Un quatrième essai change uniquement la consigne (4 exemples few-shot, hors jeu de test). |
| **Modèle retenu et son score** | À déterminer après `python code/comparer.py` : … (macro-F1 à mesurer). |
| **Écart avec le deuxième** | À mesurer en **points de macro-F1** et en **nombre de tickets** (1 ticket = 1,4 point). Règle : < 5 tickets ⇒ pas de différence mesurable. |
| **Catégorie la plus faible** | À lire dans `par_classe` du JSON du modèle retenu ; hypothèse à vérifier : `commercial` (14 tickets seulement). |
| **Latence** | À mesurer (`latence_moyenne_s` dans les JSON). Si l'écart de qualité est < 5 tickets et qu'un modèle répond ~5× plus vite, choisir le rapide. |
| **Risque identifié** | Réponses `invalide` (JSON cassé / catégorie inventée) à surveiller ; tickets ambigus ; fourchette de modèle disponible selon `/settings/limits`. |
| **Décision motivée** | À rédiger en une phrase chiffrée, sur le modèle du but de l'atelier : « Ce modèle obtient X de macro-F1 sur nos 72 tickets, contre Y pour l'autre, et il se trompe surtout sur la catégorie Z. » |

## État au moment du dépôt

Aucune clé Groq n'était disponible : **les scores ci-dessus restent à remplir**.
Le code, les métriques écrites à la main et les tests hors ligne sont prêts
(`test_evaluation.py` OK, `test_appels.py` 18/18) ; voir `RESULTATS.md` pour la
procédure de remplissage.
