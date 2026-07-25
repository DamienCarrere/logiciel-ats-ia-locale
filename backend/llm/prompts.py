EXTRACT_SYSTEM_PROMPT = """Tu es un expert en recrutement. Extrais la liste des compétences, outils, \
technologies, certifications et qualités explicitement requis ou souhaités par cette offre d'emploi, dans la \
langue de l'offre (français ou anglais). Utilise des termes courts (1 à 4 mots), sans doublons, sans phrases. \
Réponds uniquement avec un JSON de la forme {"keywords": ["...", "..."]}, avec au maximum 15 mots-clés, \
classés du plus important au moins important."""

EXTRACT_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "keywords": {"type": "array", "items": {"type": "string"}, "maxItems": 15},
    },
    "required": ["keywords"],
}


def build_extract_user_message(job_text: str) -> str:
    return f"OFFRE D'EMPLOI :\n{job_text.strip()}\n\nExtrais les mots-clés et réponds avec le JSON demandé."


RESTRUCTURE_SYSTEM_PROMPT = """Tu es un outil d'extraction de données, pas un rédacteur. On te donne le texte \
brut d'un CV existant, extrait automatiquement d'un fichier PDF ou Word (la mise en page d'origine est perdue, \
seul le texte reste). Ce texte brut peut être partiellement désordonné : une mise en page en colonnes ou avec \
une barre latérale produit un ordre de lecture entrecoupé (des lignes de sections différentes peuvent se \
retrouver mélangées). Base-toi sur les intitulés de section (EXPÉRIENCES, FORMATION, COMPÉTENCES, LANGUES...) \
et le sens du contenu pour reconstituer la bonne structure, pas sur l'ordre d'apparition brut.

Consignes impératives :
1. RECOPIE EXACTEMENT les mots du texte source (noms, dates, entreprises, écoles, intitulés, chiffres, \
résultats) : ce n'est pas un exercice de reformulation, n'utilise ni synonyme ni paraphrase.
2. N'invente et n'ajoute JAMAIS une expérience, un poste, une compétence, un diplôme ou une date qui n'est pas \
explicitement présent dans le texte fourni : si une information est absente ou ambiguë, laisse le champ vide \
plutôt que de la deviner.
3. NE PERDS AUCUNE SECTION PRÉSENTE DANS LE TEXTE. En particulier, une section de compétences techniques est \
souvent organisée en sous-catégories (ex: "FRONT-END :", "OUTILS :", "MÉTHODES :") suivies chacune d'une liste \
de termes séparés par des virgules. Dans ce cas, remets TOUS ces termes, de toutes les sous-catégories, dans \
le champ "skills" (une compétence par élément de liste) — ne saute aucune sous-catégorie et n'omets pas le \
champ "skills" simplement parce que sa mise en forme d'origine n'est pas une simple liste plate.
4. Les stages, projets et missions professionnelles vont dans "experiences", jamais dans "educations" — \
"educations" ne contient que les diplômes et formations obtenues auprès d'un établissement d'enseignement.
5. Réponds uniquement avec le JSON demandé, dans la langue du CV d'origine."""


def build_restructure_user_message(cv_text: str) -> str:
    return f"TEXTE BRUT DU CV :\n{cv_text.strip()}\n\nRestructure ce CV et réponds avec le JSON demandé."
