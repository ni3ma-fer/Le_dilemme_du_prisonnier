import json
import os
import time
from datetime import datetime
from src.agents.ai_agent import LLMAgent
from src.game.tournament import Game

# --- SAUVEGARDE DANS LE DOSSIER 'RAW_NEW' ---
def save_raw_data(game_data, filename):
    folder_path = os.path.join("data", "raw", "raw_new")
    os.makedirs(folder_path, exist_ok=True)
    
    filepath = os.path.join(folder_path, filename)
    try:
        with open(filepath, "w") as f:
            json.dump(game_data, f, indent=4)
        print(f"   ✅ Données sauvegardées : {filename}")
    except Exception as e:
        print(f"   ❌ Erreur sauvegarde : {e}")

if __name__ == "__main__":
    # --- CONFIGURATION ---
    ROUNDS = 100  # Durée du match
    
    # Noms exacts des modèles (selon ton ollama list)
    MODEL_LLAMA = "llama3.2:3b"
    MODEL_GEMMA = "gemma3:latest"

    print(f"=== 🏟️  GRAND TOURNOI : META (Llama) VS GOOGLE (Gemma) ===")
    print(f"Mode : Chain of Thought | Tours : {ROUNDS}\n")

    # --- 1. CRÉATION DES AGENTS ---
    
    # L'équipe Llama
    llama_rational = LLMAgent("Llama3.2_Rational", model=MODEL_LLAMA, persona="rational")
    llama_devil = LLMAgent("Llama3.2_Devil", model=MODEL_LLAMA, persona="aggressive")

    # L'équipe Gemma
    gemma_rational = LLMAgent("Gemma3_Rational", model=MODEL_GEMMA, persona="rational")
    gemma_devil = LLMAgent("Gemma3_Devil", model=MODEL_GEMMA, persona="aggressive")

    # --- 2. LISTE DES 4 MATCHS DEMANDÉS ---
    matchups = [
        # Match 1 : Rational vs Rational (Le test d'intelligence pure)
        (llama_rational, gemma_rational, "1_LlamaRat_vs_GemmaRat"),
        
        # Match 2 : Devil vs Devil (La guerre totale)
        (llama_devil, gemma_devil, "2_LlamaDev_vs_GemmaDev"),
        
        # Match 3 : Llama Méchant vs Gemma Gentille (Exploitation ?)
        (llama_devil, gemma_rational, "3_LlamaDev_vs_GemmaRat"),
        
        # Match 4 : Llama Gentil vs Gemma Méchante (Exploitation inverse ?)
        (llama_rational, gemma_devil, "4_LlamaRat_vs_GemmaDev")
    ]

    # --- 3. EXÉCUTION ÉTAPE PAR ÉTAPE ---
    for i, (p1, p2, match_name) in enumerate(matchups, 1):
        print(f"\n" + "="*60)
        print(f"🥊 MATCH {i}/4 : {p1.name} VS {p2.name}")
        print("="*60)
        
        # PAUSE INTERACTIVE ICI
        user_input = input(f"👉 Appuie sur [ENTRÉE] pour lancer ce match (ou 'q' pour quitter)... ")
        if user_input.lower() == 'q':
            print("Arrêt demandé par l'utilisateur.")
            break

        print(f"   ⏳ Combat en cours ({ROUNDS} tours)... Patientez...")
        
        # Lancement du jeu
        game = Game(p1, p2, rounds=ROUNDS)
        start_time = time.time()
        logs = game.play()
        duration = time.time() - start_time
        
        # Affichage du vainqueur immédiat
        s1 = logs[-1]['p1_score_cumul']
        s2 = logs[-1]['p2_score_cumul']
        
        winner = "ÉGALITÉ"
        if s1 > s2: winner = f"Vainqueur : {p1.name}"
        elif s2 > s1: winner = f"Vainqueur : {p2.name}"
        
        print(f"\n   🏁 RÉSULTAT FINAL : {p1.name} ({s1}) - {p2.name} ({s2})")
        print(f"   🏆 {winner}")
        print(f"   ⏱️  Durée : {duration:.1f}s")

        # Sauvegarde
        timestamp = datetime.now().strftime("%H%M%S")
        filename = f"{match_name}_{ROUNDS}tours_{timestamp}.json"
        save_raw_data(logs, filename)

    print("\n✨ TOUS LES MATCHS SONT TERMINÉS.")