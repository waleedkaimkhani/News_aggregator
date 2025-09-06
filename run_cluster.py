import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'backend')))

from database import SessionLocal
from services import clustering
import logging

# Configure basic logging for the script
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def run_manual_clustering():
    logger.info("Manually starting clustering task...")
    db = SessionLocal()
    try:
        clustering.cluster_articles(db)
        logger.info("Manual clustering task finished successfully.")
    except Exception as e:
        logger.error(f"Error during manual clustering: {e}", exc_info=True)
    finally:
        db.close()

if __name__ == "__main__":
    run_manual_clustering()