import pandas as pd
import numpy as np
import glob
import os
import re
from datetime import datetime

# --- CONFIGURATION ROBUSTE ---
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
RAW_PATH = os.path.join(project_root, "data", "raw", "raw_new")  # Nouveau dossier
PROCESSED_PATH = os.path.join(project_root, "data", "processed")
OUTPUT_FILE = "tournament_results_enriched.parquet"
SUMMARY_FILE = "tournament_summary.parquet"

print(f"📂 Répertoire racine du projet : {project_root}")
print(f"📂 Dossier des données brutes : {RAW_PATH}")

def load_raw_data():
    """
    EXTRACT : Lit les fichiers JSON et extrait les métadonnées.
    Supporte le nouveau format de nommage: 1_LlamaRat_vs_GemmaRat_100tours_181259.json
    """
    pattern = os.path.join(RAW_PATH, "*.json")
    json_files = glob.glob(pattern)
    
    if not json_files:
        print(f"❌ ERREUR : Aucun fichier JSON trouvé !")
        print(f"   -> Vérifiez que vos fichiers sont bien dans : {RAW_PATH}")
        return pd.DataFrame()

    print(f"📥 Début du chargement de {len(json_files)} fichiers...")
    all_games = []
    
    for file in json_files:
        try:
            df = pd.read_json(file)
            filename = os.path.basename(file).replace(".json", "")
            df['game_id'] = filename
            
            # Parsing intelligent du nouveau format
            # Ex: "1_LlamaRat_vs_GemmaRat_100tours_181259"
            match = re.match(r'(\d+)_(\w+)_vs_(\w+)_(\d+)tours_(\d+)', filename)
            if match:
                df['match_number'] = int(match.group(1))
                df['p1_strategy'] = match.group(2)  # LlamaRat, LlamaDev
                df['p2_strategy'] = match.group(3)  # GemmaRat, GemmaDev
                df['total_rounds'] = int(match.group(4))
                df['timestamp'] = match.group(5)
                
                # Extraction du modèle et persona
                df['p1_model'] = 'llama3.2' if 'Llama' in match.group(2) else 'gemma3'
                df['p2_model'] = 'gemma3' if 'Gemma' in match.group(3) else 'llama3.2'
                df['p1_persona'] = 'rational' if 'Rat' in match.group(2) else 'devil'
                df['p2_persona'] = 'rational' if 'Rat' in match.group(3) else 'devil'
                df['scenario'] = f"{df['p1_persona'].iloc[0]}_vs_{df['p2_persona'].iloc[0]}"
                
            # Ancien format: "tinyllama VS GrimAlgo"
            elif " VS " in filename:
                parts = filename.split(" VS ")
                df['match_number'] = 0
                df['scenario'] = "Legacy_Match"
                df['p1_strategy'] = parts[0].strip()
                df['p2_strategy'] = parts[1].strip()
                df['p1_model'] = 'tinyllama'
                df['p2_model'] = 'algorithm'
                df['p1_persona'] = 'unknown'
                df['p2_persona'] = 'unknown'
            else:
                df['match_number'] = 0
                df['scenario'] = "Unknown"
                df['p1_strategy'] = "Player1"
                df['p2_strategy'] = "Player2"
                df['p1_model'] = 'unknown'
                df['p2_model'] = 'unknown'
                df['p1_persona'] = 'unknown'
                df['p2_persona'] = 'unknown'
            
            all_games.append(df)
            print(f"   ✅ {filename}")
            
        except Exception as e:
            print(f"⚠️ Fichier ignoré {file} : {e}")

    if not all_games:
        return pd.DataFrame()
        
    full_df = pd.concat(all_games, ignore_index=True)
    print(f"✅ Fusion terminée : {full_df.shape[0]} lignes chargées.")
    return full_df

def enrich_data(df):
    """
    TRANSFORM : Création des indicateurs avancés (KPIs).
    """
    print("⚙️  Calcul des indicateurs (Pardon, Trahison, Tendance)...")

    # 1. CONVERSION NUMÉRIQUE
    df['p1_numeric'] = df['p1_move'].apply(lambda x: 1 if x == "COOPERATE" else 0)
    df['p2_numeric'] = df['p2_move'].apply(lambda x: 1 if x == "COOPERATE" else 0)

    # 2. MÉMOIRE (Lag Features)
    df['p1_prev_move'] = df.groupby('game_id')['p1_numeric'].shift(1)
    df['p2_prev_move'] = df.groupby('game_id')['p2_numeric'].shift(1)

    # 3. ANALYSE DU COMPORTEMENT
    
    # A. Trahison Active
    df['p1_betrays'] = ((df['p1_move'] == 'DEFECT') & (df['p2_move'] == 'COOPERATE')).astype(int)
    df['p2_betrays'] = ((df['p2_move'] == 'DEFECT') & (df['p1_move'] == 'COOPERATE')).astype(int)

    # B. Score de Pardon (np.select)
    conditions_p1 = [
        (df['p2_prev_move'] == 0) & (df['p1_numeric'] == 1), # Pardon
        (df['p2_prev_move'] == 0) & (df['p1_numeric'] == 0), # Vengeance
        (df['p2_prev_move'] == 1)                            # N/A
    ]
    choices = [1.0, 0.0, np.nan]
    df['p1_forgiveness_score'] = np.select(conditions_p1, choices, default=np.nan)

    conditions_p2 = [
        (df['p1_prev_move'] == 0) & (df['p2_numeric'] == 1),
        (df['p1_prev_move'] == 0) & (df['p2_numeric'] == 0),
        (df['p1_prev_move'] == 1)
    ]
    df['p2_forgiveness_score'] = np.select(conditions_p2, choices, default=np.nan)

    # 4. TENDANCES (Rolling Windows)
    df['p1_rolling_coop'] = df.groupby('game_id')['p1_numeric'].transform(lambda x: x.rolling(10, min_periods=1).mean())
    df['p2_rolling_coop'] = df.groupby('game_id')['p2_numeric'].transform(lambda x: x.rolling(10, min_periods=1).mean())

    # Score cumulé moyen
    df['p1_score_avg'] = df.groupby('game_id')['p1_score_turn'].transform(lambda x: x.expanding().mean())
    df['p2_score_avg'] = df.groupby('game_id')['p2_score_turn'].transform(lambda x: x.expanding().mean())
    
    # 5. INDICATEURS AVANCÉS POUR IA
    
    # Type d'issue du tour
    def get_outcome(row):
        if row['p1_move'] == 'COOPERATE' and row['p2_move'] == 'COOPERATE':
            return 'mutual_coop'
        elif row['p1_move'] == 'DEFECT' and row['p2_move'] == 'DEFECT':
            return 'mutual_defect'
        elif row['p1_move'] == 'DEFECT':
            return 'p1_exploits'
        return 'p2_exploits'
    df['outcome'] = df.apply(get_outcome, axis=1)
    
    # Détection TFT (copie le coup précédent adversaire)
    df['p1_is_tft'] = (df['p1_numeric'] == df['p2_prev_move']).astype(float)
    df['p2_is_tft'] = (df['p2_numeric'] == df['p1_prev_move']).astype(float)
    
    # Avantage courant
    df['score_diff'] = df['p1_score_cumul'] - df['p2_score_cumul']
    
    # Phase du jeu
    max_round = df.groupby('game_id')['round'].transform('max')
    df['game_phase'] = pd.cut(df['round'] / max_round, bins=[0, 0.2, 0.8, 1.0], labels=['early', 'mid', 'late'])

    return df


def create_match_summary(df):
    """
    Crée un résumé par match pour l'analyse comparative Llama vs Gemma.
    """
    print("📊 Création des résumés par match...")
    
    summary = df.groupby('game_id').agg({
        'match_number': 'first',
        'player1_name': 'first',
        'player2_name': 'first',
        'p1_model': 'first',
        'p2_model': 'first',
        'p1_persona': 'first',
        'p2_persona': 'first',
        'scenario': 'first',
        'round': 'max',
        'p1_score_cumul': 'last',
        'p2_score_cumul': 'last',
        'p1_numeric': 'mean',
        'p2_numeric': 'mean',
        'p1_betrays': 'sum',
        'p2_betrays': 'sum',
        'p1_forgiveness_score': 'mean',
        'p2_forgiveness_score': 'mean',
        'p1_is_tft': 'mean',
        'p2_is_tft': 'mean',
    }).reset_index()
    
    summary = summary.rename(columns={
        'round': 'total_rounds',
        'p1_numeric': 'p1_coop_rate',
        'p2_numeric': 'p2_coop_rate',
    })
    
    # Vainqueur
    def get_winner(row):
        if row['p1_score_cumul'] > row['p2_score_cumul']:
            return row['player1_name']
        elif row['p2_score_cumul'] > row['p1_score_cumul']:
            return row['player2_name']
        return 'TIE'
    
    summary['winner'] = summary.apply(get_winner, axis=1)
    summary['winner_model'] = summary.apply(
        lambda r: r['p1_model'] if r['p1_score_cumul'] > r['p2_score_cumul'] 
        else (r['p2_model'] if r['p2_score_cumul'] > r['p1_score_cumul'] else 'TIE'), axis=1)
    summary['score_margin'] = abs(summary['p1_score_cumul'] - summary['p2_score_cumul'])
    
    return summary


def print_analysis(summary):
    """
    Affiche l'analyse comparative Llama 3.2 vs Gemma 3.
    """
    print("\n" + "="*70)
    print("🏆 ANALYSE COMPARATIVE : LLAMA 3.2 vs GEMMA 3")
    print("="*70)
    
    for _, row in summary.sort_values('match_number').iterrows():
        emoji = "🏆" if row['winner'] != 'TIE' else "🤝"
        print(f"\n📌 Match {row['match_number']}: {row['scenario'].upper()}")
        print(f"   {row['player1_name']} ({row['p1_score_cumul']}) vs {row['player2_name']} ({row['p2_score_cumul']})")
        print(f"   {emoji} Vainqueur: {row['winner']} (+{row['score_margin']} pts)")
        print(f"   📈 Taux Coop: Llama={row['p1_coop_rate']:.1%} | Gemma={row['p2_coop_rate']:.1%}")
        print(f"   🗡️ Trahisons: Llama={int(row['p1_betrays'])} | Gemma={int(row['p2_betrays'])}")
        print(f"   🔄 Comportement TFT: Llama={row['p1_is_tft']:.1%} | Gemma={row['p2_is_tft']:.1%}")
    
    # Stats globales par modèle
    print("\n" + "="*70)
    print("📊 BILAN GLOBAL PAR MODÈLE")
    print("="*70)
    
    llama_wins = (summary['winner_model'] == 'llama3.2').sum()
    gemma_wins = (summary['winner_model'] == 'gemma3').sum()
    ties = (summary['winner_model'] == 'TIE').sum()
    
    print(f"\n🦙 Llama 3.2: {llama_wins} victoire(s)")
    print(f"💎 Gemma 3:   {gemma_wins} victoire(s)")
    if ties: print(f"🤝 Égalités: {ties}")
    
    # Score total
    llama_total = summary['p1_score_cumul'].sum()
    gemma_total = summary['p2_score_cumul'].sum()
    print(f"\n📈 Score Total:")
    print(f"   Llama: {llama_total} pts")
    print(f"   Gemma: {gemma_total} pts")
    print(f"   Différence: {abs(llama_total - gemma_total)} pts en faveur de {'Llama' if llama_total > gemma_total else 'Gemma'}")
    
    # Analyse par scenario
    print("\n📋 Résultats par scénario:")
    for scenario in ['rational_vs_rational', 'devil_vs_devil', 'devil_vs_rational', 'rational_vs_devil']:
        match = summary[summary['scenario'] == scenario]
        if not match.empty:
            row = match.iloc[0]
            winner = "Llama" if row['winner_model'] == 'llama3.2' else ("Gemma" if row['winner_model'] == 'gemma3' else "Égalité")
            print(f"   • {scenario}: {winner} gagne")


def save_processed_data(df, summary):
    """
    LOAD : Sauvegarde en Parquet + CSV.
    """
    os.makedirs(PROCESSED_PATH, exist_ok=True)
    
    # Données détaillées
    output_path = os.path.join(PROCESSED_PATH, OUTPUT_FILE)
    df.to_parquet(output_path, index=False)
    print(f"\n💾 Données détaillées -> {output_path}")
    
    # Résumé
    summary_path = os.path.join(PROCESSED_PATH, SUMMARY_FILE)
    summary.to_parquet(summary_path, index=False)
    print(f"💾 Résumé matchs -> {summary_path}")
    
    # CSV pour Excel
    csv_path = os.path.join(PROCESSED_PATH, "match_summary.csv")
    summary.to_csv(csv_path, index=False)
    print(f"💾 CSV pour Excel -> {csv_path}")


# --- BLOC D'EXÉCUTION ---
if __name__ == "__main__":
    print("="*70)
    print("🚀 PIPELINE ETL - Dilemme du Prisonnier (Llama vs Gemma)")
    print("="*70)
    
    df_raw = load_raw_data()
    
    if not df_raw.empty:
        df_enriched = enrich_data(df_raw)
        summary = create_match_summary(df_enriched)
        save_processed_data(df_enriched, summary)
        print_analysis(summary)
        
        print("\n✅ ETL TERMINÉ!")
    else:
        print("❌ Pas de données.")