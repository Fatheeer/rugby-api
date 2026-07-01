# English Coach — Ava

Application de bureau (Python, pas de navigateur) pour t'entraîner à l'anglais oral et écrit avec
un avatar animé, "Ava". Tu parles au micro, Ava te répond à voix haute et corrige en direct ta
grammaire, ta conjugaison, ta formulation et ton vocabulaire, avec des explications en français.
Un des sujets d'entraînement est dédié à ton entretien professionnel CIFRE avec Kinvent.

Comme demandé, ce n'est **pas** une application web : elle tourne en local, l'accès au micro se
fait directement via le système d'exploitation (pas de popup de permission navigateur à chaque
session).

## Fonctionnalités

- Sessions chronométrées de 30, 45 ou 60 minutes.
- Choix du sujet : conversation générale, voyage, vie professionnelle, culture générale, sujet
  libre, et un sujet **"Entretien CIFRE - Kinvent"** qui simule un entretien professionnel en
  anglais pour ta proposition de thèse CIFRE (tu peux préciser ton sujet de thèse en texte libre).
- Reconnaissance vocale locale (Vosk, hors-ligne, gratuite).
- Synthèse vocale locale (voix du système via `pyttsx3`), avec un avatar dont la bouche s'anime
  pendant qu'il parle.
- Corrections en direct : grammaire, conjugaison, formulation, vocabulaire, expliquées en
  français ; suggestions de prononciation basées sur les mots mal reconnus par la reconnaissance
  vocale.
- Bilan de fin de séance généré par Claude (points forts, erreurs récurrentes, vocabulaire à
  retenir, conseils), sauvegardé dans `sessions/` (JSON + Markdown).

## Limites à connaître

- La reconnaissance vocale locale (Vosk, gratuite/hors-ligne) est bonne pour transcrire ce que tu
  dis, mais **elle ne fait pas une vraie analyse phonétique de ta prononciation**. L'app repère les
  mots que le moteur de reconnaissance a eu du mal à comprendre (score de confiance bas) et te les
  signale comme pistes de travail — c'est une heuristique, pas une note de prononciation
  certifiée. Pour une évaluation phonétique plus rigoureuse, il faudrait un service cloud dédié
  (ex. Azure Pronunciation Assessment), non inclus ici pour rester gratuit et 100% local sur cette
  partie.
- La qualité de la voix de synthèse dépend des voix installées sur ton système d'exploitation
  (meilleure en général sur Windows/Mac qu'avec `espeak` sur Linux). L'écran d'accueil propose un
  menu déroulant "Voix d'Ava" (avec un bouton "🔊 Tester la voix") pour choisir la meilleure voix
  anglaise disponible sur ta machine. Si aucune voix ne te convient, va dans **Windows > Paramètres
  > Heure et langue > Voix** (ou **Accessibilité > Synthèse vocale** selon la version) pour ajouter
  gratuitement une voix anglaise (ex. "English (United States)"), puis relance l'application.
- Cet environnement de développement (sandbox distante) n'a pas de micro/haut-parleur : l'app n'a
  donc pas pu être testée en conditions réelles ici. Teste-la sur ta machine avec un vrai micro
  avant de considérer que tout fonctionne.

## Prérequis

- Python 3.10 ou plus récent.
- Un microphone.
- Une clé API Anthropic (Claude) : https://console.anthropic.com/

## Installation

### 1. Cloner le dépôt et créer un environnement virtuel

```bash
git clone <ce-dépôt>
cd rugby-api
python3 -m venv .venv
source .venv/bin/activate   # Windows : .venv\Scripts\activate
```

### 2. Dépendances système

- **Linux** : `tkinter` et `espeak` (voix de synthèse) ne sont pas toujours installés par défaut :
  ```bash
  sudo apt install python3-tk espeak libespeak1 portaudio19-dev
  ```
- **macOS** : `tkinter` est inclus avec Python officiel (python.org). Pour l'audio, PortAudio est
  généralement déjà présent ; sinon `brew install portaudio`.
- **Windows** : rien de spécial normalement, `tkinter` et les voix SAPI5 sont inclus.

### 3. Dépendances Python

```bash
pip install -r requirements.txt
```

### 4. Télécharger le modèle de reconnaissance vocale (une seule fois)

```bash
python setup_vosk_model.py
```

Cela télécharge et installe le petit modèle anglais Vosk (~40 Mo) dans `vosk-model/`.

### 5. Configurer ta clé API

```bash
cp .env.example .env
```

Puis édite `.env` et renseigne `ANTHROPIC_API_KEY`.

### 6. Lancer l'application

```bash
python main.py
```

## Choix du modèle Claude et coût

Par défaut, l'app utilise `claude-opus-4-8` (le modèle le plus performant, notamment pour des
corrections de grammaire nuancées). Chaque échange oral pendant une séance déclenche un appel à
l'API Claude, donc une séance de 30-60 minutes peut représenter plusieurs dizaines d'appels.

Si tu veux réduire le coût (ou avoir des réponses un peu plus rapides pendant la conversation), tu
peux changer le modèle dans `.env` :

```
CLAUDE_MODEL=claude-sonnet-5
```

`claude-sonnet-5` reste très bon pour ce cas d'usage (conversation + corrections) à un coût
nettement inférieur à Opus. Voir la tarification à jour sur https://www.anthropic.com/pricing.

## Utilisation

1. Choisis un sujet et une durée, puis clique sur "Commencer la séance".
2. Ava t'accueille et lance la conversation à voix haute.
3. Clique sur "🎤 Parler", parle, puis reclique pour arrêter l'enregistrement.
4. Ava répond à l'oral et affiche à l'écrit : ta transcription, les corrections éventuelles (en
   français), sa réponse, et parfois une astuce de vocabulaire.
5. Répète jusqu'à la fin du temps imparti, ou clique sur "Terminer la séance" à tout moment.
6. Un bilan de séance s'affiche et est sauvegardé dans `sessions/`.

## Structure du projet

```
main.py                 Point d'entrée
setup_vosk_model.py      Script de téléchargement du modèle de reconnaissance vocale
app/
  config.py              Configuration (clé API, chemins, paramètres)
  topics.py               Liste des sujets d'entraînement (dont Kinvent CIFRE)
  teacher.py              Intégration Claude : conversation, corrections, bilan
  stt.py                  Reconnaissance vocale (Vosk)
  tts.py                  Synthèse vocale (pyttsx3)
  audio_io.py             Enregistrement micro (sounddevice)
  avatar.py               Avatar animé (Tkinter Canvas)
  session.py              Suivi de séance et sauvegarde (JSON + Markdown)
  ui.py                    Interface graphique (Tkinter)
tests/                   Tests unitaires (logique, sans micro ni réseau)
sessions/                Historique des séances (généré à l'usage, ignoré par git)
```

## Tests

Les tests couvrent la logique (analyse des réponses JSON de Claude, sauvegarde de séance) sans
nécessiter de micro ni d'appel réseau réel :

```bash
python -m unittest discover tests
```
