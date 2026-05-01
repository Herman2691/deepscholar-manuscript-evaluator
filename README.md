# ✦ DeepScholar AI

> **Système d'évaluation automatisée de manuscrits académiques par intelligence artificielle**  
> *Prototype de recherche — Herman Kandolo, Chercheur en IA*

---

## Vue d'ensemble

DeepScholar AI est un outil d'assistance à la révision de documents académiques qui exploite les capacités des grands modèles de langage (LLM) pour produire une évaluation structurée et multilingue de manuscrits scientifiques. Le système accepte en entrée un document au format PDF — mémoire de master, thèse de doctorat ou article scientifique — et génère automatiquement une analyse argumentée, des recommandations de révision organisées par thème, ainsi qu'un tableau de corrections orthographiques localisées par page.

L'objectif de ce prototype est d'explorer dans quelle mesure un LLM de dernière génération peut se substituer, au moins partiellement, à un relecteur humain expert dans les premières étapes du processus de révision académique.

---

## Fonctionnalités principales

**Analyse sémantique profonde** — Le modèle est sollicité dans le rôle d'un réviseur senior. Il produit une analyse globale de la cohérence argumentative, de la structure et de la qualité scientifique du document soumis.

**Suggestions de révision structurées** — Les recommandations sont organisées en sections thématiques avec des points d'action concrets, ce qui facilite leur intégration dans un flux de travail de révision.

**Correction orthographique contextualisée** — Le modèle identifie les erreurs orthographiques et grammaticales en les associant au numéro de page dans le document source, permettant une localisation précise.

**Rapport exportable au format Word** — L'ensemble de l'analyse est compilé en un document `.docx` téléchargeable, structuré et signé, prêt à être partagé ou archivé.

**Interface bilingue** — L'application fonctionne en français et en anglais. Le choix de la langue est transmis directement dans le prompt système, ce qui influence la langue de l'analyse produite par le modèle.

---

## Architecture technique

```
Review.py                   ← Point d'entrée unique (application Streamlit)
│
├── Extraction de texte      ← PyMuPDF (fitz) — extraction page par page avec numérotation
├── Appel API                ← Mistral AI via HTTP REST (mistral-large-latest par défaut)
├── Parsing de la réponse    ← JSON structuré avec champs : analyse, suggestions, fautes
├── Rendu interface          ← Streamlit — sidebar, expanders, tableaux
└── Génération du rapport    ← python-docx — export Word en mémoire (BytesIO)
```

Le texte extrait conserve les balises de page (`[PAGE N]`) afin que le modèle puisse attribuer les erreurs à une page précise. La réponse du modèle est contrainte au format JSON via le paramètre `response_format: json_object` de l'API Mistral, ce qui garantit un parsing fiable sans post-traitement fragile par expressions régulières.

---

## Prérequis

- Python 3.9 ou supérieur
- Une clé API Mistral AI active ([console.mistral.ai](https://console.mistral.ai))

---

## Installation

**1. Cloner le dépôt**
```bash
git clone https://github.com/<votre-compte>/deepscholar-ai.git
cd deepscholar-ai
```

**2. Créer et activer un environnement virtuel** *(recommandé)*
```bash
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows
```

**3. Installer les dépendances**
```bash
pip install -r requirements.txt
pip install python-docx          # Dépendance manquante dans requirements.txt — voir note ci-dessous
```

**4. Configurer les variables d'environnement**

Créer un fichier `.env` à la racine du projet :
```env
MISTRAL_API_KEY=your_api_key_here
MISTRAL_MODEL=mistral-large-latest    # Optionnel — valeur par défaut : mistral-large-latest
```

**5. Lancer l'application**
```bash
streamlit run Review.py
```

L'interface est ensuite accessible à l'adresse `http://localhost:8501`.

---

## Utilisation

Une fois l'application lancée, la barre latérale permet de sélectionner la langue de l'analyse (Français / English), le type de document (mémoire, thèse ou article), puis d'importer un fichier PDF. Le bouton **✦ Lancer l'évaluation** déclenche l'extraction du texte, l'appel au modèle et l'affichage des résultats. Le rapport Word peut ensuite être téléchargé directement depuis l'interface.

---

## Dépendances

| Bibliothèque | Rôle |
|---|---|
| `streamlit` | Interface web |
| `requests` | Appels HTTP à l'API Mistral |
| `pymupdf` | Extraction de texte depuis les PDF |
| `python-docx` | Génération du rapport Word ⚠️ *à ajouter dans requirements.txt* |
| `pandas` | Affichage du tableau de corrections |
| `python-dotenv` | Chargement des variables d'environnement |
| `tabulate` | Formatage tabulaire |

> ⚠️ **Note** : `python-docx` est utilisé dans le code source (`from docx import Document`) mais absent du fichier `requirements.txt`. Il convient de l'ajouter pour garantir un déploiement reproductible.

---

## Variables d'environnement

| Variable | Description | Valeur par défaut |
|---|---|---|
| `MISTRAL_API_KEY` | Clé d'authentification API Mistral | *(obligatoire)* |
| `MISTRAL_MODEL` | Identifiant du modèle Mistral à utiliser | `mistral-large-latest` |

---

## Limites connues et pistes de recherche futures

**Contrainte de fenêtre de contexte** — Les documents très longs (thèses de 200+ pages) peuvent dépasser la fenêtre de contexte du modèle. Une stratégie de découpage par chunks avec consolidation des analyses partielles serait à envisager pour les versions futures.

**Absence de mémoire inter-sessions** — L'application est sans état. Chaque soumission repart d'une analyse à zéro, sans historique des révisions antérieures d'un même document.

**Localisation des erreurs** — La précision de l'attribution des fautes à une page précise dépend entièrement de la capacité du modèle à interpréter les balises `[PAGE N]` injectées dans le texte. Une validation empirique de cette précision serait nécessaire.

**Évaluation de la qualité** — Il n'existe pas encore de mécanisme de comparaison entre l'analyse produite par le modèle et celle d'un relecteur humain expert, ce qui constitue la prochaine étape naturelle dans une démarche de recherche rigoureuse.

---

## Auteur

**Herman Kandolo** — Chercheur en Intelligence Artificielle  

---

## Licence

Ce projet est un prototype de recherche à usage académique. Toute réutilisation à des fins commerciales nécessite l'accord explicite de l'auteur.
