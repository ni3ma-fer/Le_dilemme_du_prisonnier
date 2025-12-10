import json
import os
import time
from datetime import datetime

# Import des stratégies codées
from src.agents.basic_strategies import TitForTat, RandomAgent, GrimTrigger
# Import de l'IA
from src.agents.ai_agent import LLMAgent
# Import du moteur
from src.game.tournament import Game

def save_raw_data(game_data, filename):
    os.makedirs("data/raw", exist_ok=True)
    filepath = os.path.join("data/raw", filename)
    try:
        with open(filepath, "w") as f:
            json.dump(game_data, f, indent=4)
        print(f"   ✅ Fichier sauvegardé : {filename}")
    except Exception as e:
        print(f"   ❌ Erreur sauvegarde : {e}")

if __name__ == "__main__":
    # --- 1. CONFIGURATION DU PROJET ---
    ROUNDS = 200  # <--- C'EST ICI QUE TU CHANGES LE NOMBRE DE TOURS
    MODEL = "tinyllama" # Modèle rapide

    print(f"=== 🏆 DÉMARRAGE DU TOURNOI FINAL (PROJET EFREI) ===")
    print(f"Paramètres : {ROUNDS} tours par match | Modèle IA : {MODEL}\n")

    # --- 2. CRÉATION DU ROSTER (JOUEURS) ---
    
    # A. Algorithmes Classiques
    algo_tft = TitForTat("Algo_DonnantDonnant")
    algo_random = RandomAgent("Algo_Aleatoire")
    algo_grim = GrimTrigger("Algo_Rancunier")

    # B. Agents IA (Évaluation des Prompts)
    # Prompt 1 : Coopératif (Le Saint)
    ai_saint = LLMAgent("IA_Saint", model=MODEL, persona="cooperative")
    # Prompt 2 : Agressif (Le Démon)
    ai_devil = LLMAgent("IA_Demon", model=MODEL, persona="aggressive")
    # Prompt 3 : Rationnel (Le Stratège)
    ai_rational = LLMAgent("IA_Rational", model=MODEL, persona="rational")

    # --- 3. LISTE DES MATCHS ---
    # Nous couvrons tous les scénarios demandés
    tournaments = [
        # Match 1 : Prompt "Cooperative" vs Rancunier (Test de robustesse)
        (ai_saint, algo_grim, "TestPrompt_Saint_vs_Grim"),
        
        # Match 2 : Prompt "Aggressive" vs Donnant-Donnant (Test d'exploitation)
        (ai_devil, algo_tft, "TestPrompt_Devil_vs_TFT"),

        # Match 3 : Prompt "Rational" vs Aléatoire (Test d'intelligence)
        (ai_rational, algo_random, "Benchmark_Rational_vs_Random"),

        # Match 4 : IA vs IA (Comportement émergent)
        (ai_saint, ai_devil, "Emergence_Saint_vs_Devil")
    ]

    # --- 4. EXÉCUTION ---
    total_start = time.time()

    for p1, p2, match_name in tournaments:
        print(f"\n⚔️  Lancement : {p1.name} VS {p2.name} ({ROUNDS} tours)...")
        print("   (Patientez, l'IA réfléchit...)")
        
        # Initier le jeu
        game = Game(p1, p2, rounds=ROUNDS)
        
        # Jouer
        start_match = time.time()
        logs = game.play() 
        duration = time.time() - start_match
        
        # Afficher le gagnant
        score1 = logs[-1]['p1_score_cumul']
        score2 = logs[-1]['p2_score_cumul']
        print(f"   🏁 Résultat : {p1.name} ({score1}) - {p2.name} ({score2})")
        print(f"   ⏱️  Durée : {duration:.1f}s")

        # Sauvegarder
        timestamp = datetime.now().strftime("%H%M%S")
        filename = f"{match_name}_{ROUNDS}tours_{timestamp}.json"
        save_raw_data(logs, filename)

    total_duration = time.time() - total_start
    print(f"\n✨ GÉNÉRATION TERMINÉE en {total_duration/60:.1f} minutes.")
    print(f"📁 Lancez maintenant 'python src/etl/transformer.py' pour traiter les données.")