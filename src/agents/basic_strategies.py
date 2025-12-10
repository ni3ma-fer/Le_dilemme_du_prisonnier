import random
from src.agents.base_agent import Agent

class AlwaysCooperate(Agent):
    def make_decision(self, history, opponent_index):
        return "COOPERATE"

class AlwaysDefect(Agent):
    def make_decision(self, history, opponent_index):
        return "DEFECT"

class RandomAgent(Agent):
    def make_decision(self, history, opponent_index):
        return random.choice(["COOPERATE", "DEFECT"])

class TitForTat(Agent):
    def make_decision(self, history, opponent_index):
        # 1. Premier tour : on coopère toujours
        if not history:
            return "COOPERATE"
        
        # 2. Tours suivants : on regarde ce que l'adversaire a fait au dernier tour
        last_round = history[-1]
        opponent_last_move = last_round[opponent_index]
        
        return opponent_last_move
    
    
    
class GrimTrigger(Agent):
    """
    Rancunier : Coopère jusqu'à ce que l'adversaire trahisse.
    Dès qu'une trahison est subie, il trahit pour TOUJOURS.
    """
    def __init__(self, name):
        super().__init__(name)
        self.has_been_betrayed = False

    def make_decision(self, history, opponent_index):
        # Si aucune histoire, on coopère
        if not history:
            return "COOPERATE"
        
        # Si on a déjà été trahi, on ne pardonne jamais
        if self.has_been_betrayed:
            return "DEFECT"
        
        # Vérifier si l'adversaire a trahi au dernier tour
        last_round = history[-1]
        opponent_move = last_round[opponent_index]
        
        if opponent_move == "DEFECT":
            self.has_been_betrayed = True
            return "DEFECT"
        
        return "COOPERATE"
        
    def reset(self):
        super().reset()
        self.has_been_betrayed = False