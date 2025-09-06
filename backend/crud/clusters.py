import logging

from sqlalchemy.orm import Session

from backend.database import Cluster

logger = logging.getLogger(__name__)


def get_all_clusters(db: Session):
    logger.info("Fetching all clusters from the database.")
    return db.query(Cluster).all()
