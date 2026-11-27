"""Étape 0 — vérifier que la clé Groq et un modèle sont accessibles.

    python code/essai.py

Une réponse contenant « OK » signifie que l'environnement est prêt.
Si l'erreur est `model_not_found`, ouvrez console.groq.com/settings/limits :
le catalogue général n'est pas la liste des modèles servis à VOTRE compte.
"""
import os
import sys

from groq import Groq

MODELE = "openai/gpt-oss-20b"  # petit modèle de la famille gpt-oss


def main() -> None:
    """Envoie une requête minimale et affiche la réponse du modèle."""
    # On lit la clé dans l'environnement : jamais écrite dans le code ni le dépôt.
    cle = os.environ.get("GROQ_API_KEY", "")
    if not cle:
        sys.exit(
            "GROQ_API_KEY absente. PowerShell : $env:GROQ_API_KEY='gsk_...' "
            "| bash : export GROQ_API_KEY=gsk_..."
        )

    client = Groq(api_key=cle)
    reponse = client.chat.completions.create(
        model=MODELE,
        messages=[{"role": "user", "content": "Réponds : OK"}],
    )
    print(reponse.choices[0].message.content)


if __name__ == "__main__":
    main()
