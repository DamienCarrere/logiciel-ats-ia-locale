# Logiciel ATS

Logiciel Windows pour générer et vérifier des CV compatibles avec les logiciels ATS (Applicant Tracking System).
100% local : aucune clé API, aucun abonnement, aucune connexion internet requise après l'installation.

## Fonctionnalités

- **Analyser un CV** : upload d'un CV (PDF/DOCX) et calcul d'un score de compatibilité ATS avec la liste des problèmes détectés (colonnes, tableaux, images, polices non standard, etc.).
- **Comparer à une offre** : extraction des mots-clés d'une offre d'emploi via une IA locale embarquée (Qwen2.5-7B, aucune clé API) et comparaison avec le CV, avec suggestions de reformulation. Si le modèle IA est absent, un dictionnaire de mots-clés bilingue FR/EN prend automatiquement le relais.
- **Générer un CV** : formulaire de saisie qui produit un CV DOCX (et PDF) au format garanti ATS-friendly.
- **Adapter mon CV** : uploadez un CV existant (+ optionnellement une offre, collée ou via URL), l'IA locale le restructure au format ATS et met en avant les compétences déjà présentes qui correspondent à l'offre — sans jamais inventer une expérience ou compétence absente de l'original. Nécessite le modèle IA local (pas de repli dictionnaire pour cette fonctionnalité, la tâche est trop complexe pour une approche par règles).

## Utilisation (sans rien installer)

Si tu as reçu `LogicielATS.exe` (dossier `dist/LogicielATS/`), double-clique dessus. Une fenêtre s'ouvre directement, comme n'importe quel logiciel Windows.

## Développement / construire l'exécutable soi-même

Prérequis : Python 3.10+. (Optionnel, recommandé) [LibreOffice](https://www.libreoffice.org/) installé, pour une conversion PDF fidèle — sans lui, un PDF simplifié est généré via reportlab.

1. `setup.bat` — crée l'environnement virtuel et installe les dépendances.
2. `download_model.bat` — télécharge le modèle IA local (~4,7 Go, une seule fois). Sans ce modèle, l'appli fonctionne quand même (repli automatique sur le dictionnaire de mots-clés).
3. `run_desktop.bat` — lance l'application en fenêtre native, pour tester rapidement sans construire l'exe.
4. `build_exe.bat` — construit l'exécutable final avec PyInstaller. Le résultat est dans `dist/LogicielATS/LogicielATS.exe` (à distribuer avec tout le dossier `dist/LogicielATS/`).

`start.bat` reste disponible pour lancer l'appli en mode navigateur classique (utile en développement).

## Structure du projet

- `backend/` — serveur FastAPI (parsing, scoring, IA locale, génération de documents)
- `frontend/` — interface (HTML + Alpine.js + Tailwind CDN), affichée dans une fenêtre native via pywebview
- `desktop_main.py` — point d'entrée de l'application desktop (démarre le serveur en arrière-plan + ouvre la fenêtre)
- `models/` — modèle IA local au format GGUF (téléchargé via `download_model.bat`, non versionné vu sa taille)
- `data/uploads/`, `data/generated/` — fichiers temporaires et CV générés (en mode `.exe`, stockés dans `%LOCALAPPDATA%\LogicielATS`)
- `tests/` — tests automatisés

## Tests

```
venv\Scripts\activate
pytest tests/
```

## Notes

- Le fichier `requirements.txt` ne fixe pas de versions précises afin de rester compatible avec les versions récentes de Python (les paquets scientifiques comme `pydantic` publient leurs wheels binaires avec un léger délai après la sortie d'une nouvelle version de Python).
- `llama-cpp-python` n'a pas de wheel précompilée pour les toutes dernières versions de Python : `setup.bat` peut donc compiler ce paquet depuis les sources (nécessite les outils de compilation C++, généralement déjà présents avec Visual Studio Build Tools). Ça prend quelques minutes la première fois.
- Sans LibreOffice installé, le PDF généré est produit par un moteur de secours (`reportlab`) : la mise en page est simplifiée mais reste 100% ATS-friendly (texte sélectionnable, une seule colonne).
- Le dictionnaire de repli (`backend/nlp/skills_dictionary.py`) est extensible : ajoutez des entrées pour couvrir d'autres compétences ou secteurs.
- L'IA locale extrait les mots-clés de l'offre (tâche qu'un petit modèle fait bien) puis le code vérifie leur présence dans le CV de façon déterministe (plutôt que de faire raisonner le modèle sur la comparaison elle-même, peu fiable avec un modèle aussi petit).
