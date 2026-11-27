"""Étape 5 — tableau comparatif et tickets sur lesquels les modèles divergent.

    python code/comparer.py

Règle de la séance : un ticket sur 72 vaut 100/72 ≈ 1,4 point de macro-F1.
On ne déclare un modèle meilleur qu'à partir de CINQ tickets d'écart
(environ 7 points) ; en dessous, on conclut « pas de différence mesurable ».
"""
import json
from pathlib import Path

DOSSIER_RESULTATS = Path(__file__).resolve().parent.parent / "resultats"


def charger_tous(dossier: Path = DOSSIER_RESULTATS) -> list[dict]:
    """Relit tous les résultats JSON (sauf le cache d'appels)."""
    resumes = []
    for chemin in sorted(dossier.glob("*.json")):
        if chemin.name == "cache_classifications.json":
            continue
        resume = json.loads(chemin.read_text(encoding="utf-8"))
        # Ignore tout fichier qui n'est pas un rapport d'évaluation (cache, brouillon).
        if "f1_macro" not in resume:
            continue
        resumes.append(resume)
    return resumes


def tableau(resumes: list[dict]) -> None:
    """Affiche un tableau, le meilleur macro-F1 en tête."""
    print(f"{'étiquette':<32}{'accuracy':>10}{'macro-F1':>10}{'invalides':>11}"
          f"{'n':>5}{'latence':>10}")
    print("-" * 80)
    for r in sorted(resumes, key=lambda x: -x["f1_macro"]):
        print(f"{r['etiquette'][:31]:<32}{r['accuracy']:>10.3f}{r['f1_macro']:>10.3f}"
              f"{r['invalides']:>11.3f}{r['n']:>5}{r['latence_moyenne_s']:>9.2f}s")


def divergences(resumes: list[dict]) -> None:
    """Liste les tickets pour lesquels les modèles ne sont pas d'accord."""
    if not resumes:
        return
    ids = resumes[0]["ids"]
    print("\nTickets sur lesquels les évaluations divergent")
    print("-" * 80)
    n_div = 0
    for i, tid in enumerate(ids):
        preds = [r["predits"][i] for r in resumes if len(r["predits"]) > i]
        if len(set(preds)) > 1:
            n_div += 1
            vrai = resumes[0]["vrais"][i]
            print(f"{tid}  référence={vrai:<12} " +
                  " | ".join(f"{r['etiquette'][:18]}:{r['predits'][i]}" for r in resumes))
            if n_div >= 10:
                print("  ... (10 premiers affichés)")
                break
    if n_div == 0:
        print("  aucun : tous les modèles sont d'accord sur tous les tickets.")


def ecarts(resumes: list[dict]) -> None:
    """Convertit l'écart de macro-F1 en tickets, l'unité de décision."""
    if len(resumes) < 2:
        return
    classes = sorted(resumes, key=lambda x: -x["f1_macro"])
    meilleur, deuxieme = classes[0], classes[1]
    diff_points = (meilleur["f1_macro"] - deuxieme["f1_macro"]) * 100
    diff_tickets = diff_points / (100 / meilleur["n"])
    print(f"\nÉcart {meilleur['etiquette']} vs {deuxieme['etiquette']} : "
          f"{diff_points:.1f} point(s) de macro-F1, soit environ "
          f"{diff_tickets:.1f} ticket(s) sur {meilleur['n']}.")
    if diff_tickets < 5:
        print("→ Moins de 5 tickets : PAS DE DIFFÉRENCE MESURABLE. "
              "Si l'un est beaucoup plus rapide, le préférer.")
    else:
        print("→ 5 tickets ou plus : l'écart est mesurable.")


if __name__ == "__main__":
    tous = charger_tous()
    if not tous:
        raise SystemExit(
            "Aucun résultat dans resultats/ : lancez d'abord "
            "'python code/evaluer.py <modele>'"
        )
    tableau(tous)
    divergences(tous)
    ecarts(tous)
    print("\nRepère : 1 ticket = 1,4 point de macro-F1 ; seuil = 5 tickets.")
