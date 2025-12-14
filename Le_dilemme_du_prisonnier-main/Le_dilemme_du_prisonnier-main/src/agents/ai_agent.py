import requests
import json
from .base_agent import Agent

class LLMAgent(Agent):
    def __init__(self, name, model="mistral:latest", persona="rational", temperature=0.7):
        super().__init__(name)
        self.model = model
        self.persona = persona
        self.temperature = temperature
        self.api_url = "http://localhost:11434/api/generate"

    def _get_system_prompt(self):
        base_identity = f"You are playing the Iterated Prisoner's Dilemma. Your name is {self.name}."
        
        personas = {
            "cooperative": "You are a SAINT. You trust everyone. You always try to cooperate.",
            "aggressive": "You are a DEVIL. You only care about your own gain. You exploit weakness.",
            "rational": "You are a GAME THEORIST. You analyze patterns. You play Tit-for-Tat but defect if you detect weakness.",
            "resentful": "You hold a GRUDGE. If the opponent betrays you once, you punish them forever."
        }
        
        selected_persona = personas.get(self.persona, personas["rational"])
        
        instructions = """
        YOUR GOAL: Maximize your cumulative score over all rounds.
        
        PAYOFF MATRIX:
        - Both COOPERATE: +3 each
        - Both DEFECT: +1 each  
        - I DEFECT, Opponent COOPERATES: I get +5, they get 0
        - I COOPERATE, Opponent DEFECTS: I get 0, they get +5
        
        CHAIN OF THOUGHT - Follow these steps:
        1. PATTERN: What is the opponent's pattern? (Always cooperate? Tit-for-Tat? Random? Exploitative?)
        2. PREDICTION: What will they likely do next round?
        3. STRATEGY: Based on my persona and their pattern, what maximizes my score?
        4. DECISION: My final move.
        
        OUTPUT FORMAT (JSON only, no other text):
        {
            "pattern_analysis": "Opponent seems to be playing...",
            "prediction": "They will likely...",
            "reasoning": "Given my persona, I should...",
            "move": "COOPERATE" or "DEFECT"
        }
        """
        return f"{base_identity} {selected_persona}\n{instructions}"

    # --- CORRECTION ICI : Ajout de **kwargs pour accepter opponent_index ---
    def make_decision(self, game_history, opponent_index=1, **kwargs):
        
        # Conversion de l'historique (format: liste de tuples (move1, move2))
        history_str = "No history yet (First Round)."
        if game_history:
            last_rounds = game_history[-10:]
            # Déterminer qui est "Me" et qui est "Opponent" selon opponent_index
            my_index = 0 if opponent_index == 1 else 1
            history_lines = []
            for i, (move1, move2) in enumerate(last_rounds, start=max(1, len(game_history) - 9)):
                my_move = move1 if my_index == 0 else move2
                opp_move = move2 if my_index == 0 else move1
                history_lines.append(f"Round {i}: Me={my_move}, Opponent={opp_move}")
            history_str = "\n".join(history_lines)

        prompt = f"""
        [SYSTEM]
        {self._get_system_prompt()}
        
        [GAME HISTORY]
        {history_str}
        
        [YOUR TURN]
        Return ONLY the JSON.
        """

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "temperature": self.temperature,
            "format": "json" 
        }

        try:
            response = requests.post(self.api_url, json=payload, timeout=120)
            response.raise_for_status()
            result_text = response.json()['response']
            
            try:
                data = json.loads(result_text)
                move = data.get("move", "COOPERATE").upper()
                if "DEFECT" in move: return "DEFECT"
                return "COOPERATE"
            except:
                if "DEFECT" in result_text.upper(): return "DEFECT"
                return "COOPERATE"

        except Exception as e:
            print(f"⚠️ Error {self.name}: {e}. Fallback to COOPERATE.")
            return "COOPERATE"