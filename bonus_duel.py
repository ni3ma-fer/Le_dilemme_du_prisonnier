import json
import os
import time
from datetime import datetime
from src.agents.ai_agent import LLMAgent
from src.game.tournament import Game

def save_raw_data(game_data, filename):
    os.makedirs("data/raw", exist_ok=True)
    filepath = os.path.join("data/raw", filename)
    try:
        with open(filepath, "w") as f:
            json.dump(game_data, f, indent=4)
        print(f"✅ Données sauvegardées : {filepath}")
    except Exception as e:
        print(f"❌ Erreur sauvegarde : {e}")

if __name__ == "__main__":
    # --- CONFIGURATION ---
    ROUNDS = 200 
    
    # --- LES COMBATTANTS ---
    MODEL_1 = "tinyllama"
    MODEL_2 = "qwen2.5:0.5b" 

    print(f"=== 🥊 MATCH BONUS : DUEL DE MODÈLES ===")
    print(f"TinyLlama vs Qwen ({ROUNDS} tours)")

    # Joueur 1 : TinyLlama
    agent_1 = LLMAgent(name="IA_TinyLlama", model=MODEL_1, persona="rational")

    # Joueur 2 : Qwen
    agent_2 = LLMAgent(name="IA_Qwen", model=MODEL_2, persona="rational")
    
    # --- JEU ---
    start_time = time.time()  # <--- Définition correcte ici
    
    print(f"\n⚔️  Lancement du duel (Patience...)...")
    game = Game(agent_1, agent_2, rounds=ROUNDS)
    logs = game.play()

    # --- CORRECTION DE L'ERREUR D'AVANT ---
    duration = time.time() - start_time  # <--- Correction : on utilise start_time
    
    # --- RÉSULTATS ---
    if logs:
        score1 = logs[-1]['p1_score_cumul']
        score2 = logs[-1]['p2_score_cumul']
        print(f"   🏁 Résultat : {agent_1.name} ({score1}) - {agent_2.name} ({score2})")
        print(f"   ⏱️  Durée : {duration:.1f}s")

        # --- SAUVEGARDE PROPRE ---
        safe_m2 = MODEL_2.replace(":", "-") 
        timestamp = datetime.now().strftime("%H%M%S")
        filename = f"ModelDuel_TinyLlama_vs_Qwen-{safe_m2}_{ROUNDS}tours_{timestamp}.json"
        
        save_raw_data(logs, filename)
    else:
        print("❌ Erreur : Pas de logs générés.")