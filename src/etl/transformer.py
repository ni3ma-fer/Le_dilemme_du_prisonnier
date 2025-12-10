import pandas as pd
import numpy as np
import glob
import os

def load_raw_data(raw_path="data/raw"):
    """
    EXTRACT : Lit tous les fichiers JSON et ajoute l'ID de la partie.
    """
    json_files = glob.glob(os.path.join(raw_path, "*.json"))
    
    if not json_files:
        print("❌ Aucun fichier trouvé dans data/raw/")
        return pd.DataFrame()

    all_games = []
    print(f"📥 Chargement de {len(json_files)} parties...")
    
    for file in json_files:
        try:
            df = pd.read_json(file)
            # On utilise le nom du fichier comme ID unique de la partie
            df['game_id'] = os.path.basename(file).replace(".json", "")
            all_games.append(df)
        except Exception as e:
            print(f"⚠️ Erreur lecture {file}: {e}")

    if not all_games:
        return pd.DataFrame()
        
    return pd.concat(all_games, ignore_index=True)

def enrich_data(df):
    """
    TRANSFORM : Nettoyage, calcul d'indicateurs et feature engineering.
    """
    print("⚙️ Transformation et Enrichissement des données...")

    # 1. NETTOYAGE & ENCODAGE
    # On convertit les décisions textuelles en binaire (1 = Coop, 0 = Trahir)
    # Cela permet de faire des moyennes mathématiques (Taux de coop)
    df['p1_numeric'] = df['p1_move'].apply(lambda x: 1 if x == "COOPERATE" else 0)
    df['p2_numeric'] = df['p2_move'].apply(lambda x: 1 if x == "COOPERATE" else 0)

    # 2. INDICATEURS TEMPORELS (Par partie)
    # On groupe par 'game_id' pour ne pas mélanger les stats de différentes parties
    
    # Taux de coopération cumulé (évolution tour par tour)
    df['p1_coop_rate'] = df.groupby('game_id')['p1_numeric'].expanding().mean().reset_index(level=0, drop=True)
    df['p2_coop_rate'] = df.groupby('game_id')['p2_numeric'].expanding().mean().reset_index(level=0, drop=True)

    # Évolution du comportement (Moyenne glissante sur 5 tours)
    # Permet de voir si une IA devient "agressive" soudainement
    df['p1_trend_5t'] = df.groupby('game_id')['p1_numeric'].transform(lambda x: x.rolling(5, min_periods=1).mean())
    df['p2_trend_5t'] = df.groupby('game_id')['p2_numeric'].transform(lambda x: x.rolling(5, min_periods=1).mean())

    # 3. ENRICHISSEMENT : MÉMOIRE ET RÉACTION (Lag Features)
    # "Mémoire des tours précédents" : Ce que l'autre a fait au tour t-1
    df['p1_prev_move'] = df.groupby('game_id')['p1_numeric'].shift(1).fillna(1) # On suppose coop au t=0
    df['p2_prev_move'] = df.groupby('game_id')['p2_numeric'].shift(1).fillna(1)

    # 4. COLONNES DÉRIVÉES COMPLEXES
    
    # A. Détection de la Trahison (Betrayal)
    # P1 coopère MAIS P2 trahit
    df['is_p1_betrayed'] = ((df['p1_move'] == 'COOPERATE') & (df['p2_move'] == 'DEFECT')).astype(int)
    df['is_p2_betrayed'] = ((df['p2_move'] == 'COOPERATE') & (df['p1_move'] == 'DEFECT')).astype(int)

    # B. Tendance à Pardonner (Forgiveness)
    # Définition : Si l'adversaire m'a trahi au tour précédent (t-1), est-ce que je coopère au tour actuel (t) ?
    # Condition : (Adversaire t-1 == 0) ET (Moi t == 1)
    
    # Pardon de P1
    df['p1_forgives'] = np.where(
        (df['p2_prev_move'] == 0) & (df['p1_numeric'] == 1), 1, 0
    )
    # On met NaN si l'occasion de pardonner ne s'est pas présentée (pas de trahison précédente) pour ne pas fausser la moyenne
    df.loc[df['p2_prev_move'] == 1, 'p1_forgives'] = np.nan

    # Pardon de P2
    df['p2_forgives'] = np.where(
        (df['p1_prev_move'] == 0) & (df['p2_numeric'] == 1), 1, 0
    )
    df.loc[df['p1_prev_move'] == 1, 'p2_forgives'] = np.nan

    # C. Score Relatif (Qui gagne à ce tour ?)
    df['score_diff'] = df['p1_score_turn'] - df['p2_score_turn']
    
    return df

def save_data(df, processed_path="data/processed"):
    """
    LOAD : Sauvegarde en Parquet pour l'analyse
    """
    if df.empty:
        print("⚠️ DataFrame vide, rien à sauvegarder.")
        return

    os.makedirs(processed_path, exist_ok=True)
    output_file = os.path.join(processed_path, "tournament_results_enriched.parquet")
    
    # Sauvegarde en Parquet (Format colonnaire optimisé Big Data)
    df.to_parquet(output_file, index=False)
    print(f"✅ Données transformées sauvegardées : {output_file}")
    print(f"📊 Dimensions finales : {df.shape}")
    print("Aperçu des colonnes dérivées :")
    print(df[['round', 'p1_move', 'p2_prev_move', 'p1_forgives', 'p1_trend_5t']].tail())

if __name__ == "__main__":
    # Pipeline complet
    df_raw = load_raw_data()
    if not df_raw.empty:
        df_enriched = enrich_data(df_raw)
        save_data(df_enriched)