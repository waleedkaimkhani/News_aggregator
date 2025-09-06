import logging
import uuid

from sqlalchemy import Column, DateTime, ForeignKey, String, Text, create_engine
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

from backend.config.settings import AppSettings
from backend.logging_config import setup_logging

settings = AppSettings()

setup_logging()
logger = logging.getLogger(__name__)

DATABASE_URL = settings.database.url

Base = declarative_base()


class Source(Base):
    __tablename__ = "sources"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, index=True)
    website = Column(String, unique=True, nullable=True)
    feed_url = Column(String, unique=True, nullable=True)
    articles = relationship("Article", back_populates="source")


class Article(Base):
    __tablename__ = "articles"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_id = Column(UUID(as_uuid=True), ForeignKey("sources.id"))
    title = Column(String, index=True)
    snippet = Column(Text)
    published_at = Column(DateTime)
    url = Column(String, unique=True)
    bias_score = Column(JSONB, nullable=True)
    category = Column(String, nullable=True)
    embedding = Column(JSONB, nullable=True)
    source = relationship("Source", back_populates="articles")
    cluster_id = Column(UUID(as_uuid=True), ForeignKey("clusters.id"), nullable=True)
    cluster = relationship("Cluster", back_populates="articles")


class Cluster(Base):
    __tablename__ = "clusters"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    canonical_title = Column(String)
    canonical_summary = Column(Text)
    articles = relationship("Article", back_populates="cluster")


# REMOVED: Global engine is no longer created here to avoid serialization issues.
# engine = create_engine(DATABASE_URL)

# REMOVED: Global SessionLocal is no longer created here.
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# NEW: Create a variable to hold the engine, which will be created once per process.
_engine = None


def get_db():
    """
    Creates a database session.
    It will also create the engine if it doesn't exist in the current process.
    """
    global _engine
    if _engine is None:
        # Create the engine if it doesn't exist for this process
        _engine = create_engine(DATABASE_URL)

    # Create a new session using the process-local engine
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
    db = SessionLocal()
    return db


def init_db():
    """
    Initializes the database by creating all tables.
    """
    logger.info("Initializing database...")
    # CHANGED: Use get_db to get a session and engine for table creation.
    db = get_db()
    try:
        Base.metadata.create_all(bind=db.get_bind())
        logger.info("Database initialized.")
    finally:
        db.close()


# REMOVED: The old get_db generator is replaced by the new get_db() function.
