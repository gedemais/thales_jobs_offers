import pandas as pd
from openai import OpenAI
import time
import json
import tiktoken
import python-dotenv
import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PROFILE_DESCRIPTION = os.getenv("PROFILE_DESCRIPTION")

def count_tokens(text, model="gpt-4o-mini"):
    encoding = tiktoken.encoding_for_model(model)
    return len(encoding.encode(text))


# =========================
# CONFIG
# =========================

API_KEY = OPENAI_API_KEY

client = OpenAI(api_key=API_KEY)

CSV_FILE = "thales_jobs.csv"
OUTPUT_FILE = "thales_jobs_ai.json"

# =========================
# PROMPT SYSTÈME CUSTOM
# =========================

SYSTEM_PROMPT = f"""
Tu es un assistant expert en recrutement et analyse d'offres d'emploi.
Je suis un candidat noyé par la multitude d'offres émises par Thalès, et j'ai besoin de ton aide pour y voir plus clair.
Je cherche à obtenir mon premier CDI en entreprise. Mes seules expériences en tant qu'employé sont mes deux stages d'études, le reste de mon début de carrière s'est fait en tant que freelance dans l'animation de formations, ainsi que par un projet entrepreunarial d'environ un an et demi.
Voici mon profil détaillé:

------------------------------------------------------------
{PROFILE_DESCRIPTION}
------------------------------------------------------------

Je vais te donner une offre d'emploi, et j'aimerais que tu la note sur les critères suivants :
- A quel point ce poste correspond à mes hardskills (0-10)
- A quel point ce poste correspond à mes softskills (0-10)
- A quel point ce poste correspond à mon niveau d'expérience professionnelle (0-10)
- A quel point ce poste semble intéressant dans l'optique de la défense nationale (0-10)

Tu sortira ces notes avec des commentaires sous le format suivant :
{
    "job_title": "Titre du poste analysé",
    "short_description": "Résumé en 1-2 lignes de l'offre",
    "date_pub": "Date de publication de l'offre",
    "location": "Lieu du poste",
    "hardskills": 0,
    "softskills": 0,
    "experience": 0,
    "national_defense": 0,
    "hardskills_short_description": "Résumé des hardskills demandés dans l'offre",
    "softskills_short_description": "Résumé des softskills demandés dans l'offre",
    "experience_short_description": "Résumé de l'expérience professionnelle requise",
    "national_defense_short_description": "Résumé des éléments liés à la défense nationale dans l'offre"
}

Tu ne répondra qu'avec du JSON strict respectant ce format, sans aucune explication ni commentaire supplémentaire.
Prends le temps de bien réfléchir avant de répondre, et n'hésite pas à faire plusieurs passes de réflexion pour affiner tes notes et commentaires.
C'est important pour moi.
"""

# =========================
# HISTORIQUE CUSTOM (optionnel)
# =========================

BASE_MESSAGES = [
    {"role": "system", "content": SYSTEM_PROMPT},
]

# =========================
# CHARGEMENT CSV
# =========================

df = pd.read_csv(CSV_FILE)

results = []

# =========================
# LOOP SUR LES JOBS
# =========================

total_input_tokens = 0
total_output_tokens = 0

for i, row in df.iterrows():
    title = str(row["title"])

    print(f"Traitement {i+1}/{len(df)} : {title}")

    messages = BASE_MESSAGES.copy()


    msg = f"Analyse ce poste : {title} à {row['location']}, émise le {row['date']}.\nVoici la description complète de l'offre : {row['description']}\n"

    print(msg)

    print("-" * 50)

    messages.append({
        "role": "user",
        "content": msg
    })

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.3
        )

        output = response.choices[0].message.content

        # Compter les tokens
        input_tokens = count_tokens(msg)
        output_tokens = count_tokens(output)
        total_input_tokens += input_tokens
        total_output_tokens += output_tokens


        output = output[output.find("{"):]  # Extraire la partie JSON à partir du premier '{'
        output = output[:output.rfind("}")+1]  # Extraire la partie JSON jusqu'au dernier '}'

        print(output)
        print("-" * 50)
        print(f"Tokens utilisés pour l'entrée : {total_input_tokens}")
        print(f"Tokens utilisés pour la sortie : {total_output_tokens}")

        notation = json.loads(output)
        notation["url"] = row["url"]
        results.append(notation)

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)


        # éviter rate limit
        time.sleep(0.5)

    except Exception as e:
        print(f"Erreur API sur {title}: {e}")

# =========================
# SAUVEGARDE RESULTATS
# =========================

print(f"Terminé -> résultats sauvegardés dans {OUTPUT_FILE}")