class Game:
    def __init__(self, agent1, agent2, rounds=200):
        self.agent1 = agent1
        self.agent2 = agent2
        self.rounds = rounds
        self.history = [] # Liste de tuples (move1, move2)
        self.data_log = [] # Liste de dicts pour l'export Data

        # Matrice de gains (Score J1, Score J2)
        self.payoff_matrix = {
            ('COOPERATE', 'COOPERATE'): (3, 3),
            ('COOPERATE', 'DEFECT'):    (0, 5),
            ('DEFECT', 'COOPERATE'):    (5, 0),
            ('DEFECT', 'DEFECT'):       (1, 1),
        }

    def play(self):
        """Lance la simulation complète"""
        # Reset des scores avant de commencer
        self.agent1.reset()
        self.agent2.reset()
        self.history = []
        self.data_log = []

        print(f"--- Début du match : {self.agent1.name} vs {self.agent2.name} ---")

        for i in range(1, self.rounds + 1):
            # 1. Demander les décisions
            # Agent 1 joue (son adversaire est index 1 dans l'historique)
            move1 = self.agent1.make_decision(self.history, opponent_index=1)
            
            # Agent 2 joue (son adversaire est index 0 dans l'historique)
            move2 = self.agent2.make_decision(self.history, opponent_index=0)

            # 2. Calculer les gains
            score1, score2 = self.payoff_matrix[(move1, move2)]

            # 3. Mise à jour des agents
            self.agent1.update_score(score1)
            self.agent2.update_score(score2)

            # 4. Stockage Historique (Mémoire des agents)
            self.history.append((move1, move2))

            # 5. Logging pour la Data (ETL)
            self.data_log.append({
                "round": i,
                "player1_name": self.agent1.name,
                "player2_name": self.agent2.name,
                "p1_move": move1,
                "p2_move": move2,
                "p1_score_turn": score1,
                "p2_score_turn": score2,
                "p1_score_cumul": self.agent1.score,
                "p2_score_cumul": self.agent2.score
            })

        print(f"--- Fin du match ---")
        print(f"{self.agent1.name}: {self.agent1.score} pts")
        print(f"{self.agent2.name}: {self.agent2.score} pts")
        
        return self.data_log
