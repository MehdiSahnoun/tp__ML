# Atelier 2 — Choisir un modèle sur preuves

Classification de tickets du guichet Fibrelune : router 72 tickets annotés vers
quatre équipes (facturation, technique, compte, commercial). On n'entraîne rien :
on **mesure** des modèles déjà entraînés, avec une méthode reproductible.

> ⚠️ **État des évaluations** : aucune clé `GROQ_API_KEY` n'était disponible.
> Le code est complet et vérifié hors ligne (voir §5), mais les appels réels
> aux trois modèles n'ont pas été lancés. Les métriques sont laissées
> explicitement « à mesurer » dans [`RESULTATS.md`](RESULTATS.md) et la
> [`FICHE_DECISION.md`](FICHE_DECISION.md) : aucun chiffre n'a été inventé.

---

## 1. Données

`data/tickets.csv` : 72 tickets, colonnes `id`, `texte`, `categorie`, `ambigu`.
Fichier fourni copié depuis `C:\ISETN\5eme semestre\ML\tp2\tickets.csv`.

| catégorie | n | part |
|---|---:|---:|
| facturation | 22 | 30,6 % |
| technique | 20 | 27,8 % |
| compte | 16 | 22,2 % |
| commercial | 14 | 19,4 % |

7 tickets ambigus à l'annotation. Le déséquilibre rend l'accuracy trompeuse :
un modèle qui répondrait toujours « facturation » aurait 30,6 % d'accuracy
mais l'équipe commerciale ne recevrait rien. **Métrique de décision : macro-F1**,
choisie *avant* de regarder les résultats.

---

## 2. Méthode

**Benchmark = jeu de données + métrique + protocole**, fixés une fois pour tous.
Les classements publics (arena.ai, artificialanalysis.ai, MMLU…) ne font que
**présélectionner** : nos tickets sont en français, avec nos quatre catégories.

Protocole : même jeu de test, même consigne, même parsing, `temperature=0.0`.
On ne change qu'une variable à la fois :
- étape 5 : on change **le modèle** → l'écart vient du modèle ;
- étape 6 : on change **la consigne** (4 exemples few-shot) → l'écart vient de la consigne.

Règle de décision : **1 ticket = 100/72 ≈ 1,4 point de macro-F1**. On ne déclare
un modèle meilleur qu'à partir de **5 tickets d'écart** (~7 points). En dessous :
« pas de différence mesurable » — conclusion valable, surtout si l'autre modèle
est beaucoup plus rapide.

---

## 3. Arborescence et rôles

```
atelier2/
├── data/tickets.csv          jeu de test fourni (72 tickets)
├── code/
│   ├── essai.py              étape 0 : test de connexion à Groq
│   ├── explorer.py           étape 1 : répartition des classes
│   ├── classifieur.py        étape 2 : appel Groq + JSON + validation
│   ├── evaluation.py         étape 3 : accuracy, precision, recall, F1, macro-F1, matrice
│   ├── evaluer.py            étape 4 : boucle sur 72 tickets + JSON de résultat (+ cache)
│   ├── comparer.py           étape 5 : tableau, divergences, écart en tickets
│   ├── variante.py           étape 6 : même modèle, consigne + 4 exemples
│   ├── test_evaluation.py    test hors ligne des métriques
│   ├── test_classifieur.py   test en ligne du classifieur (nécessite la clé)
│   └── test_appels.py        test hors ligne de tout le pipeline (faux client Groq)
└── resultats/                JSON produits par evaluer.py (vide sans clé)
```

---

## 4. Commandes

```bash
cd atelier2
python -m pip install groq

# PowerShell : $env:GROQ_API_KEY = "gsk_votre_cle"    (bash : export ...)
python code/essai.py                       # doit répondre "OK"
python code/explorer.py                    # répartition + pourquoi le macro-F1

python code/test_evaluation.py             # accuracy 0,75 attendue
python code/test_appels.py                 # 18/18, sans réseau
python code/test_classifieur.py            # 5 phrases (avec clé)

python code/evaluer.py openai/gpt-oss-20b      # ~2 min 30
python code/evaluer.py openai/gpt-oss-120b
python code/evaluer.py qwen/qwen3.8-27b
python code/variante.py                        # few-shot, une seule variable changée
python code/comparer.py                         # tableau + tickets divergents
```

Vérifiez `console.groq.com/settings/limits` avant de choisir : la doc générale
liste des modèles que votre compte gratuit ne sert pas forcément (`model_not_found`).
Éviter `meta-llama/llama-prompt-guard` (détecteur, pas générateur) et
`groq/compound` / `compound-mini` (systèmes agentiques, latence supérieure).

Palier gratuit : 30 requêtes/minute (d'où `PAUSE = 2,1 s`), 1 000 requêtes/jour
(72 × 4 évaluations = 288, dans le budget).

**Les réponses sont mises en cache** dans `resultats/cache_classifications.json`
(clé = modèle + consigne + texte). Relancer une évaluation ne coûte rien et ne
change pas les conditions. `utiliser_cache=False` force de nouveaux appels.

---

## 5. Vérifications exécutées ici (sans clé)

| Commande | Résultat |
|---|---|
| `python code/explorer.py` | 72 tickets ; 22 / 20 / 16 / 14 ; 7 ambigus ; commercial = 19,4 % |
| `python code/test_evaluation.py` | accuracy 0,75, macro-F1 0,583, matrice correcte, **OK** |
| `python code/test_appels.py` | **18/18** : format JSON, temperature 0, consigne, parsing, "invalide", reprise 429, cache, JSON de résultat, comparateur |
| `python -m py_compile code/*.py` | syntaxe OK |

---

## 6. Livrables

- [`RESULTATS.md`](RESULTATS.md) : tableau comparatif à remplir, procédure, interprétation.
- [`FICHE_DECISION.md`](FICHE_DECISION.md) : fiche de décision d'une demi-page.
- `resultats/*.json` : rapports détaillés (générés par `evaluer.py` avec une clé).

---

## 7. À retenir

1. Les classements publics **présélectionnent**, le jeu de test **décide**.
2. La métrique se choisit **avant** de voir les résultats.
3. Une seule variable change à la fois.
4. Un écart de moins de 5 tickets n'est pas un écart.
5. Le jeu de test annoté vaut plus cher que le code.
