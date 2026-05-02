import sqlite3
import pandas as pd
from sklearn.datasets import load_iris

def setup_database(db_path="pipeline.db"):
    print(f"Setting up database at {db_path}...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS input_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sepal_length REAL NOT NULL,
            sepal_width REAL NOT NULL,
            petal_length REAL NOT NULL,
            petal_width REAL NOT NULL,
            processed BOOLEAN DEFAULT 0
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            input_id INTEGER NOT NULL,
            prediction INTEGER NOT NULL,
            prediction_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(input_id) REFERENCES input_data(id)
        )
    ''')

    conn.commit()


    cursor.execute('SELECT COUNT(*) FROM input_data')
    count = cursor.fetchone()[0]

    if count == 0:
        print("Seeding database with sample Iris data...")
        iris = load_iris()
        df = pd.DataFrame(iris.data, columns=['sepal_length', 'sepal_width', 'petal_length', 'petal_width'])
        
        
        df = df.sample(n=20, random_state=42).reset_index(drop=True)
        
        for _, row in df.iterrows():
            cursor.execute('''
                INSERT INTO input_data (sepal_length, sepal_width, petal_length, petal_width)
                VALUES (?, ?, ?, ?)
            ''', (row['sepal_length'], row['sepal_width'], row['petal_length'], row['petal_width']))
        
        conn.commit()
        print(f"Inserted {len(df)} sample records.")
    else:
        print(f"Database already contains {count} records in input_data. Skipping seed.")

    conn.close()
    print("Database setup complete.")

if __name__ == "__main__":
    setup_database()
