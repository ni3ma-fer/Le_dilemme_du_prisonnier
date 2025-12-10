# Dashboard Streamlit pour le rendu
import streamlit as st
import pandas as pd
from src.agents.basic_strategies import TitForTat, RandomAgent, AlwaysDefect, AlwaysCooperate
from src.game.tournament import Game
from src.etl.transformer import DataTransformer


st.title("🎮 Dilemme du Prisonnier Itéré")

# Sidebar pour les paramètres
st.sidebar.header("Paramètres")

strategies = {
    "TitForTat": TitForTat,
    "Random": RandomAgent,
    "AlwaysDefect": AlwaysDefect,
    "AlwaysCooperate": AlwaysCooperate
}

player1_strategy = st.sidebar.selectbox("Stratégie Joueur 1", list(strategies.keys()))
player2_strategy = st.sidebar.selectbox("Stratégie Joueur 2", list(strategies.keys()), index=1)
rounds = st.sidebar.slider("Nombre de tours", 10, 500, 200)

if st.sidebar.button("Lancer la simulation"):
    player1 = strategies[player1_strategy]("Joueur 1")
    player2 = strategies[player2_strategy]("Joueur 2")
    
    game = Game(player1, player2, rounds=rounds)
    results = game.play()
    
    transformer = DataTransformer(results)
    df = transformer.get_dataframe()
    
    # Affichage des résultats
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Score Joueur 1", df['p1_score_cumul'].iloc[-1])
    with col2:
        st.metric("Score Joueur 2", df['p2_score_cumul'].iloc[-1])
    
    # Graphique d'évolution des scores
    st.line_chart(df[['p1_score_cumul', 'p2_score_cumul']])
    
    # Taux de coopération
    coop_rates = transformer.calculate_cooperation_rate()
    st.write(f"Taux de coopération J1: {coop_rates['player1']:.2%}")
    st.write(f"Taux de coopération J2: {coop_rates['player2']:.2%}")
    
    # Tableau des résultats
    st.dataframe(df)
