from abc import ABC, abstractmethod

class Agent(ABC):
    def __init__(self, name):
        self.name = name
        self.score = 0
        
    @abstractmethod
    def make_decision(self, history: list, opponent_index: int) -> str:
        """
        Prend une décision : 'COOPERATE' ou 'DEFECT'.
        
        history : Liste de tuples [(move_p1, move_p2), ...] des tours précédents.
        opponent_index : 0 si l'adversaire est le joueur 1, 1 si l'adversaire est le joueur 2.
        (Cela permet de savoir quelle colonne de l'historique regarder).
        """
        pass
    
    def update_score(self, points):
        self.score += points
    
    def reset(self):
        """Remet le score à zéro pour une nouvelle partie"""
        self.score = 0

    def __repr__(self):
        return f"{self.name} (Score: {self.score})"