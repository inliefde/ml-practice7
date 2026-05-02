# Batch Prediction Pipeline (Practice 7)

## Overview
This project implements a fully automated, production-ready batch prediction pipeline. It periodically reads unprocessed data from an SQLite database, applies a trained machine learning model (Logistic Regression on the Iris dataset), and securely stores the generated predictions back into the database.

## Architecture

The system is decoupled into four main components:
1. **Database Setup (`setup_db.py`)**: Initializes `pipeline.db` with an `input_data` table for raw features and a `predictions` table for model outputs. Seeds the database with sample data.
2. **Model Training (`train.py`)**: Trains a simple classification model and serializes it to `model.joblib`.
3. **Pipeline Logic (`pipeline.py`)**: The core inference engine. It fetches unprocessed records, generates predictions, and saves them. It ensures data consistency by using strict SQLite transactions.
4. **Scheduler (`main.py`)**: A lightweight daemon that triggers the pipeline logic at regular intervals (defaulted to 10 seconds for testing purposes).

## Key Design Decisions
- **`processed` Flag:** Instead of performing expensive SQL `JOIN` operations to find new records, the `input_data` table uses a simple boolean `processed` flag. This allows for extremely fast indexed queries.
- **Transactional Safety:** Database operations (inserting predictions and updating the processed flag) are executed within a single transaction (`BEGIN TRANSACTION` and `COMMIT`). If the pipeline crashes mid-run, changes are rolled back automatically, preventing partial writes and duplicate predictions.
- **Traceability:** Every prediction in the `predictions` table retains an `input_id` that explicitly references the original raw data row in `input_data`.
- **Batch Processing:** The pipeline uses row-by-row insertion for simplicity in this example. For larger datasets, batch inserts (`executemany`) would be used for efficiency.

## Prerequisites
Ensure you have Python installed. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## How to Run

Follow these steps in order to execute the pipeline from scratch:

**1. Initialize the Database**
Creates `pipeline.db` and inserts 20 sample rows.
```bash
python setup_db.py
```

**2. Train the Model**
Trains the model and saves it as `model.joblib`.
```bash
python train.py
```

**3. Start the Scheduler**
Starts the automated batch prediction process. The pipeline will immediately process the 20 sample rows and log its progress to `pipeline.log`.
*(Note: The first run happens immediately upon execution, after which the scheduler takes over for subsequent runs.)*
```bash
python main.py
```

## Monitoring
You can monitor the pipeline's real-time execution by tailing the log file:
```bash
tail -f pipeline.log
```
