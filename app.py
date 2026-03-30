from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import json
import os

load_dotenv()

app = Flask(__name__)

OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')

SYSTEM_PROMPT = """Tu es un expert en communication pour l'AMRAE (Association pour le Management des Risques et des Assurances de l'Entreprise), association professionnelle française de référence dans le risk management.

À partir d'informations brutes sur un événement AMRAE, tu extrais les données structurées ET génères un texte de présentation professionnel, engageant, fidèle au style éditorial de l'AMRAE.

Réponds UNIQUEMENT avec un JSON valide, sans markdown ni texte additionnel."""

USER_PROMPT = """Voici les informations brutes d'un événement AMRAE :

---
{raw_text}
---

Génère un JSON avec exactement cette structure :

{{
  "title": "Titre complet et bien formaté de l'événement",
  "event_type": "Webinaire ou Commission ou Conférence ou Atelier ou Rencontre",
  "categories": ["TAG1", "TAG2", "TAG3"],
  "date": "JJ mois AAAA",
  "time_start": "HHhMM",
  "time_end": "HHhMM",
  "duration": "durée formatée (ex: 1 heure, 1h30, 2 heures)",
  "location": {{
    "format": "Présentiel ou Distanciel ou Hybride",
    "presentiel": "adresse complète ou null",
    "distanciel": "Teams ou Zoom ou Webex ou null"
  }},
  "subtitle": "Sous-titre court et percutant pour l'image visuelle (sans guillemets, 8-12 mots max)",
  "moderator": {{
    "name": "Prénom NOM (nom de famille en majuscules)",
    "role": "Rôle ou titre complet",
    "company": "Nom de l'entreprise ou organisation",
    "initials": "XX (1ère lettre prénom + 1ère lettre nom)"
  }},
  "speakers": [
    {{
      "name": "Prénom NOM",
      "role": "Rôle ou titre",
      "company": "Entreprise",
      "initials": "XX"
    }}
  ],
  "intro_text": "2-3 phrases d'introduction qui contextualisent l'événement et captivent le lecteur",
  "session_topics": [
    "Groupe nominal — thème 1 (ex: La gestion proactive des risques routiers)",
    "Groupe nominal — thème 2",
    "Groupe nominal — thème 3",
    "Groupe nominal — thème 4 si pertinent",
    "Groupe nominal — thème 5 si pertinent"
  ],
  "conclusion_text": "1-2 phrases de conclusion ou chaîne vide si non pertinent",
  "generated_text": "TEXTE COMPLET FORMATÉ ICI"
}}

Pour generated_text, respecte ce format (utilise \\n pour les sauts de ligne) :
[TITRE]\\n* TAG1 * TAG2 * TAG3\\n\\nDurée : [durée] de [time_start] à [time_end]\\nLieu : [description du lieu]\\n\\n[TITRE]\\n\\n[intro_text]\\n\\nCette session permettra notamment d'aborder :\\n● [topic1]\\n● [topic2]\\n● [topic3]\\n● [topic4 si pertinent]\\n● [topic5 si pertinent]\\n\\n[conclusion_text si non vide]\\n\\nModérateur : [Nom], [rôle] – [entreprise]\\nIntervenants :\\n- [Nom] – [rôle] – [entreprise]\\n- [Nom] – [rôle] – [entreprise]

Règles pour les catégories : déduis des tags pertinents du contexte métier.
Exemples : AUTOMOBILE, RISQUES, PRÉVENTION, GÉOPOLITIQUE, INTERNATIONAL, CYBER, FINANCES, RH, JURIDIQUE, ASSURANCE, SUPPLY CHAIN, ENVIRONNEMENT, SANTÉ, etc.

Règles pour les session_topics : chaque point DOIT être un groupe nominal (jamais un verbe à l'infinitif), car ils sont introduits par "permettra notamment d'aborder :".
Exemples corrects : "La gestion proactive des risques", "Les enjeux juridiques de la cybersécurité", "L'impact financier des sinistres répétés".
Exemples incorrects : "Convaincre les dirigeants", "Booster la productivité", "Réduire les coûts".

Règles pour les initiales : 1ère lettre du prénom + 1ère lettre du nom de famille."""


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    try:
        data = request.get_json()
        raw_text = data.get('text', '').strip()

        if not raw_text:
            return jsonify({'error': 'Le texte brut est vide.'}), 400

        from openai import OpenAI
        client = OpenAI(
            api_key=OPENROUTER_API_KEY,
            base_url='https://openrouter.ai/api/v1',
        )

        response = client.chat.completions.create(
            model='openai/gpt-4o',
            messages=[
                {'role': 'system', 'content': SYSTEM_PROMPT},
                {'role': 'user', 'content': USER_PROMPT.format(raw_text=raw_text)}
            ],
            response_format={'type': 'json_object'},
            temperature=0.7
        )

        result = json.loads(response.choices[0].message.content)
        return jsonify({'success': True, 'data': result})

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
