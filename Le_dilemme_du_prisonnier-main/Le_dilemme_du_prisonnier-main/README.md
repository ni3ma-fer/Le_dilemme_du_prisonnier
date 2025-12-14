# IPD AI Project

Projet de simulation du Dilemme du Prisonnier Itéré (IPD) avec différentes stratégies et un agent IA connecté à Ollama.

## Structure du projet

```
ipd-ai-project/
│
├── data/                      # Stockage des données
│   ├── raw/                   # Logs bruts des parties (JSON)
│   └── processed/             # Données nettoyées et enrichies (Parquet)
│
├── notebooks/                 # Pour l'exploration et l'analyse
│   ├── 01_test_strategies.ipynb
│   └── 02_analysis_viz.ipynb
│
├── src/                       # Code source principal
│   ├── __init__.py
│   ├── agents/                # Les cerveaux des joueurs
│   │   ├── __init__.py
│   │   ├── base_agent.py      # Classe abstraite (parent)
│   │   ├── basic_strategies.py # TitForTat, Random, AlwaysDefect...
│   │   └── ai_agent.py        # L'agent connecté à Ollama
│   │
│   ├── game/                  # Moteur du jeu
│   │   ├── __init__.py
│   │   └── tournament.py      # Logique de simulation (boucle de jeu)
│   │
│   └── etl/                   # Pipeline de données
│       ├── __init__.py
│       └── transformer.py     # Nettoyage et calculs de métriques
│
├── main.py                    # Point d'entrée pour lancer la simulation
├── app.py                     # Dashboard Streamlit pour le rendu
├── requirements.txt           # Liste des librairies
└── README.md                  # Documentation du projet
```

## Installation

```bash
pip install -r requirements.txt
```

## Utilisation

### Lancer une simulation

```bash
python main.py
```

### Lancer le dashboard Streamlit

```bash
streamlit run app.py
```

## Stratégies disponibles

- **TitForTat**: Coopère au premier tour, puis imite le dernier coup de l'adversaire
- **AlwaysCooperate**: Coopère toujours
- **AlwaysDefect**: Trahit toujours
- **RandomAgent**: Choix aléatoire entre coopération et trahison
- **OllamaAgent**: Agent IA utilisant Ollama pour prendre ses décisions

## Matrice des gains

| Joueur 1 | Joueur 2 | Score J1 | Score J2 |
|----------|----------|----------|----------|
| COOPERATE | COOPERATE | 3 | 3 |
| COOPERATE | DEFECT | 0 | 5 |
| DEFECT | COOPERATE | 5 | 0 |
| DEFECT | DEFECT | 1 | 1 |
