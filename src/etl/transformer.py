import pandas as pd
import numpy as np
import glob
import os

# --- CONFIGURATION ROBUSTE ---
# Calcul automatique des chemins pour éviter les erreurs de "File Not Found"
current_dir = os.path.dirname(os.path.abspath(__file__)) # D:\ipd-ai-project\src\etl
project_root = os.path.dirname(os.path.dirname(current_dir)) # D:\ipd-ai-project
RAW_PATH = os.path.join(project_root, "data", "raw")
PROCESSED_PATH = os.path.join(project_root, "data", "processed")
OUTPUT_FILE = "tournament_results_enriched.parquet"

print(f"📂 Répertoire racine du projet : {project_root}")
print(f"📂 Dossier des données brutes : {RAW_PATH}")

def load_raw_data():
    """
    EXTRACT : Lit les fichiers JSON et extrait les métadonnées.
    """
    # Recherche de tous les fichiers .json dans le dossier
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
            
            # 1. Création de l'ID unique
            filename = os.path.basename(file).replace(".json", "")
            df['game_id'] = filename
            
            # 2. Parsing intelligent du nom de fichier pour trouver les stratégies
            # Cas 1 : "tinyllama VS GrimAlgo" (vu dans ton screenshot)
            if " VS " in filename:
                parts = filename.split(" VS ")
                df['scenario'] = "Manual_Match"
                df['p1_strategy'] = parts[0].strip()
                df['p2_strategy'] = parts[1].strip()
            # Cas 2 : "ModelDuel_TinyLlama_vs_Qwen..." (généré par le script bonus)
            elif "_vs_" in filename:
                parts = filename.split("_vs_")
                df['scenario'] = parts[0].split('_')[0] if '_' in parts[0] else "Auto_Match"
                df['p1_strategy'] = parts[0]
                df['p2_strategy'] = parts[1].split('_')[0]
            # Cas par défaut
            else:
                df['scenario'] = "Unknown"
                df['p1_strategy'] = "Player1"
                df['p2_strategy'] = "Player2"
            
            all_games.append(df)
            # print(f"   - Chargé : {filename}") # Décommenter pour voir chaque fichier
            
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

    return df

def save_processed_data(df):
    """
    LOAD : Sauvegarde en Parquet.
    """
    os.makedirs(PROCESSED_PATH, exist_ok=True)
    output_path = os.path.join(PROCESSED_PATH, OUTPUT_FILE)
    
    df.to_parquet(output_path, index=False)
    print(f"💾 SUCCÈS : Fichier Parquet créé -> {output_path}")
    
    # Aperçu final pour confirmer
    print("\n--- Aperçu des données finales ---")
    print(df[['game_id', 'p1_strategy', 'p1_rolling_coop', 'p1_forgiveness_score']].tail(3))

# --- BLOC D'EXÉCUTION (C'est ce qui manquait !) ---
if __name__ == "__main__":
    print("--- Démarrage ETL ---")
    df_raw = load_raw_data()
    if not df_raw.empty:
        df_enriched = enrich_data(df_raw)
        save_processed_data(df_enriched)
    else:
        print("Fin prématurée : Pas de données.")