import logging
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.crud import clusters as crud_clusters
from backend.database import get_db
from backend.schemas import clusters as schemas_clusters

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/clusters", response_model=List[schemas_clusters.ClusterOut])
def get_clusters(db: Session = Depends(get_db)):
    logger.info("Fetching clusters...")
    try:
        return crud_clusters.get_all_clusters(db)
    except Exception as e:
        logger.error(f"Error fetching clusters: {e}", exc_info=True)
        return []
