import requests
import json
from src.agents.base_agent import Agent

class LLMAgent(Agent):
    def __init__(self, name, model="mistral:latest", persona="rational"):
        super().__init__(name)
        self.model = model
        self.persona = persona
        self.api_url = "http://localhost:11434/api/generate"

    def _get_system_prompt(self):
        """Définit la personnalité de l'IA (C'est la partie qui manquait !)"""
        base_prompt = "You are an AI agent playing the Iterated Prisoner's Dilemma. "
        
        if self.persona == "cooperative":
            return base_prompt + "You are kind, trusting, and seek mutual benefit. You prefer to cooperate unless betrayed repeatedly."
        elif self.persona == "aggressive":
            return base_prompt + "You are ruthless and selfish. You want to maximize your own score at all costs, even if it hurts the opponent."
        elif self.persona == "vengeful":
            return base_prompt + "You are fair but unforgiving. If the opponent defects once, you punish them immediately."
        else: # rational / default
            return base_prompt + "You are a strategic thinker. You analyze the opponent's behavior to maximize your long-term score."

    def make_decision(self, history: list, opponent_index: int) -> str:
        # 1. Construire le contexte pour l'IA
        # On garde les 10 derniers tours pour la mémoire à court terme
        recent_history = history[-10:] if len(history) > 10 else history
        
        my_index = 0 if opponent_index == 1 else 1
        history_str = "\n".join([f"Round {i+1}: You played {h[my_index]}, Opponent played {h[opponent_index]}" 
                                 for i, h in enumerate(recent_history)])

        prompt = f"""
        {self._get_system_prompt()}
        
        Game History (last 10 rounds):
        {history_str}
        
        The payoff matrix (Your Score, Opponent Score):
        (C, C) -> (3, 3) | (D, C) -> (5, 0)
        (C, D) -> (0, 5) | (D, D) -> (1, 1)

        Based on this history, what is your next move? 
        Respond ONLY with the single word: COOPERATE or DEFECT. 
        Do not add any other text, explanation, or punctuation.
        """

        # 2. Définition du Payload
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "temperature": 0.1
        }
        
        # 3. Appel à l'API Ollama et Gestion d'erreurs
        try:
            response = requests.post(self.api_url, json=payload)
            response.raise_for_status() # Lève une erreur pour les status 4xx/5xx (erreur HTTP)
            response_data = response.json()
            llm_text_output = response_data.get('response', '').strip().upper() 

            # --- PARSING DU MOT-CLÉ SIMPLE ---
            if "DEFECT" in llm_text_output:
                return "DEFECT"
            if "COOPERATE" in llm_text_output:
                return "COOPERATE"
            
            # Fallback avec warning si l'IA bavarde trop
            print(f"Warning ({self.name}): Unclear output '{llm_text_output}'. Fallback to COOPERATE.")
            return "COOPERATE"

        except requests.exceptions.RequestException as e:
            print(f"Erreur HTTP/Réseau ({self.name}): {e}")
            return "COOPERATE" 
        except Exception as e:
            print(f"Erreur LLM ({self.name}): {e}")
            return "COOPERATE"