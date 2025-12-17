# 🎲 Le Dilemme du Prisonnier - Projet IA

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

Projet de simulation du Dilemme du Prisonnier Itéré (IPD) avec différentes stratégies et un agent IA connecté à Ollama.

## 📋 Structure du projet

```
Le_dilemme_du_prisonnier/
│
├── data/                      # Stockage des données
│   ├── raw/                   # Logs bruts des parties (JSON)
│   └── processed/             # Données nettoyées et enrichies (Parquet)
│
├── notebooks/                 # Pour l'exploration et l'analyse
│   └── 02_analysis_viz.ipynb
│
├── scripts/                   # Scripts utilitaires
│   └── bonus_duel.py         # Match bonus entre modèles
│
├── src/                       # Code source principal
│   ├── agents/                # Les cerveaux des joueurs
│   │   ├── base_agent.py      # Classe abstraite (parent)
│   │   ├── basic_strategies.py # TitForTat, Random, AlwaysDefect...
│   │   └── ai_agent.py        # L'agent connecté à Ollama
│   │
│   ├── game/                  # Moteur du jeu
│   │   └── tournament.py      # Logique de simulation (boucle de jeu)
│   │
│   └── etl/                   # Pipeline de données
│       └── transformer.py     # Nettoyage et calculs de métriques
│
├── main.py                    # 🚀 Point d'entrée principal
├── requirements.txt           # Liste des dépendances
├── LICENSE                    # Licence MIT
└── README.md                  # Documentation du projet
```

## 🚀 Installation

```bash
# Cloner le repository
git clone https://github.com/ni3ma-fer/Le_dilemme_du_prisonnier.git
cd Le_dilemme_du_prisonnier

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt
```

## 📖 Utilisation

### Lancer une simulation principale

```bash
python main.py
```

### Lancer un match bonus entre modèles

```bash
python scripts/bonus_duel.py
```

### Analyser les résultats

Ouvrez le notebook Jupyter :
```bash
jupyter notebook notebooks/02_analysis_viz.ipynb
```

## 🎮 Stratégies disponibles

- **TitForTat**: Coopère au premier tour, puis imite le dernier coup de l'adversaire
- **AlwaysCooperate**: Coopère toujours
- **AlwaysDefect**: Trahit toujours
- **RandomAgent**: Choix aléatoire entre coopération et trahison
- **GrimTrigger**: Coopère jusqu'à la première trahison, puis trahit pour toujours
- **OllamaAgent**: Agent IA utilisant Ollama pour prendre ses décisions

## 📊 Matrice des gains

| Joueur 1 | Joueur 2 | Score J1 | Score J2 |
|----------|----------|----------|----------|
| COOPERATE | COOPERATE | 3 | 3 |
| COOPERATE | DEFECT | 0 | 5 |
| DEFECT | COOPERATE | 5 | 0 |
| DEFECT | DEFECT | 1 | 1 |

## 🤖 Configuration Ollama

Assurez-vous d'avoir Ollama installé et les modèles téléchargés :

```bash
# Installer Ollama (si nécessaire)
# Voir: https://ollama.ai

# Télécharger les modèles
ollama pull llama3.2:3b
ollama pull gemma3:latest
ollama pull tinyllama
```

## 📝 License

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 👨‍💻 Auteur

**ni3ma-fer**
