import schedule
import time
import logging
from pipeline import run_pipeline

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("pipeline.log"),
        logging.StreamHandler()
    ]
)

def scheduled_job():
    logging.info("Scheduler triggered pipeline run.")
    try:
        run_pipeline()
    except Exception as e:
        logging.error(f"Pipeline execution failed: {e}")

def start_scheduler():
    logging.info("Starting the batch prediction pipeline scheduler.")
    logging.info("A short interval (10 seconds) is used here for testing purposes.")
    logging.info("In a real-world production environment, this would typically be set to 5–10 minutes.")

    schedule.every(10).seconds.do(scheduled_job)

    scheduled_job()

    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logging.info("Scheduler stopped by user.")

if __name__ == "__main__":
    start_scheduler()
