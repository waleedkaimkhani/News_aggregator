import os
import sys

# Add the backend directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "backend")))

import logging

from flows import re_categorize_and_cluster_flow

# Configure basic logging for the script
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def run_manual_reprocessing():
    logger.info("Manually starting reprocessing task...")
    try:
        re_categorize_and_cluster_flow()
        logger.info("Manual reprocessing task finished successfully.")
    except Exception as e:
        logger.error(f"Error during manual reprocessing: {e}", exc_info=True)


if __name__ == "__main__":
    run_manual_reprocessing()
