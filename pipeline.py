import sqlite3
import joblib
import pandas as pd
import logging
import os



def run_pipeline(db_path="pipeline.db", model_path="model.joblib"):
    logging.info("Starting batch prediction pipeline run.")
    

    if not os.path.exists(model_path):
        logging.error(f"Model file {model_path} is missing. Aborting run.")
        return

    try:
        model = joblib.load(model_path)
    except Exception as e:
        logging.error(f"Failed to load model from {model_path}: {e}")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
    except Exception as e:
        logging.error(f"Failed to connect to database {db_path}: {e}")
        return

    try:
        query = """
            SELECT id, sepal_length, sepal_width, petal_length, petal_width 
            FROM input_data 
            WHERE processed = 0
        """
        df = pd.read_sql_query(query, conn)
        
        if df.empty:
            logging.info("No new unprocessed records found. Exiting early.")
            conn.close()
            return
            
        logging.info(f"Found {len(df)} unprocessed records. Generating predictions...")

        required_cols = ['sepal_length', 'sepal_width', 'petal_length', 'petal_width']
        if not all(col in df.columns for col in required_cols):
            logging.error(f"Missing required columns. Expected: {required_cols}")
            conn.close()
            return

        features = df[required_cols]
        predictions = model.predict(features)

        df['prediction'] = predictions


        cursor.execute("BEGIN TRANSACTION")
        
        for _, row in df.iterrows():
            input_id = int(row['id'])
            pred_val = int(row['prediction'])
            

            cursor.execute("""
                INSERT INTO predictions (input_id, prediction)
                VALUES (?, ?)
            """, (input_id, pred_val))
            
        
            cursor.execute("""
                UPDATE input_data 
                SET processed = 1 
                WHERE id = ?
            """, (input_id,))

        conn.commit()
        logging.info(f"Successfully processed {len(df)} records and saved predictions.")

    except Exception as e:
        conn.rollback() 
        logging.error(f"An error occurred during the pipeline execution: {e}")
    finally:
        conn.close()
        
    logging.info("Pipeline run completed.")

if __name__ == "__main__":
    run_pipeline()
