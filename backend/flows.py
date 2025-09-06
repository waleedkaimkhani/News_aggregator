import logging
from datetime import datetime, timedelta

from prefect import flow, task
from prefect.tasks import task_input_hash
from prefect_dask import DaskTaskRunner

from backend.config.settings import AppSettings
from backend.crud import sources as crud_sources
from backend.database import Article, Source, get_db
from backend.services import clustering, feed_parser, ml_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# NEW: The helper function is now a Prefect Task
@task
def get_source_ids_task() -> list[int]:
    """Task to get all source IDs from the database."""
    logger.info("Getting all source IDs...")
    db = get_db()
    try:
        sources = crud_sources.get_all_sources(db)
        source_ids = [source.id for source in sources]
        logger.info(f"Found {len(source_ids)} sources to process.")
        return source_ids
    finally:
        db.close()


@task(
    retries=3,
    retry_delay_seconds=10,
    cache_key_fn=task_input_hash,
    cache_expiration=timedelta(hours=1),
)
def fetch_articles_for_source(source_id: int):
    """Prefect task to fetch new articles for a specific source."""
    logger.info(f"Fetching articles for source_id: {source_id}")
    db = get_db()
    try:
        source = db.query(Source).filter_by(id=source_id).first()
        if not source or not source.feed_url:
            logger.warning(f"Source {source_id} not found or has no feed_url.")
            return []

        articles_data, website = feed_parser.fetch_and_normalize_feed(
            source.feed_url, source.name
        )
        if website and not source.website:
            source.website = website
            db.add(source)
            db.commit()

        new_article_ids = []
        for article_data in articles_data:
            if db.query(Article).filter_by(url=article_data["url"]).first():
                continue

            db_article = Article(
                id=article_data["id"],
                source_id=source.id,
                title=article_data["title"],
                snippet=article_data["snippet"],
                published_at=article_data.get("published", datetime.utcnow()),
                url=article_data["url"],
            )
            db.add(db_article)
            db.commit()
            new_article_ids.append(db_article.id)
        logger.info(
            f"Fetched {len(new_article_ids)} new articles for source {source_id}."
        )
        return new_article_ids
    finally:
        db.close()


@task
def process_articles_batch(article_ids: list[str]):
    """Prefect task to process a batch of articles for embeddings and bias."""
    if not article_ids:
        return
    logger.info(
        f"Processing batch of {len(article_ids)} articles for embeddings and bias."
    )
    settings = AppSettings()
    db = get_db()
    try:
        # Only compute embeddings and bias here
        ml_service.compute_embeddings_and_bias(db, article_ids, settings)
    finally:
        db.close()


@task(retries=3, retry_delay_seconds=20)
def categorize_articles_batch_task(article_ids: list[str]):
    """Prefect task to categorize a batch of articles."""
    if not article_ids:
        return
    logger.info(f"Categorizing batch of {len(article_ids)} articles.")
    settings = AppSettings()
    ml_service.categorize_articles(article_ids, settings)


@task
def cluster_articles_task():
    """Prefect task to cluster articles."""
    logger.info("Clustering articles.")
    db = get_db()
    try:
        clustering.cluster_articles(db)
    finally:
        db.close()


@flow
def process_and_cluster_articles_flow(article_ids: list[str]):
    """Subflow to process new articles in batches and then cluster them."""
    # Step 1: Process articles in batches for embeddings
    batch_size = 100
    article_id_batches = [
        article_ids[i : i + batch_size] for i in range(0, len(article_ids), batch_size)
    ]
    embedding_tasks = process_articles_batch.map(article_id_batches)

    # Step 2: Categorize articles in batches, after embeddings are done
    categorization_tasks = categorize_articles_batch_task.map(
        article_id_batches, wait_for=embedding_tasks
    )

    # Step 3: Cluster articles only after all categorization tasks are complete
    cluster_articles_task.submit(wait_for=categorization_tasks)


@flow(name="News Aggregator Flow", task_runner=DaskTaskRunner())
def news_aggregator_flow():
    """The main Prefect flow to orchestrate the news aggregation process."""
    logger.info("Starting the News Aggregator Flow...")

    # CHANGED: Call the new task to get source_ids
    source_ids_future = get_source_ids_task.submit()
    source_ids = source_ids_future.result()

    # Pass the result of the first task as a dependency to the next
    fetch_futures = fetch_articles_for_source.map(
        source_ids, wait_for=[source_ids_future]
    )

    new_article_ids = [
        str(item)
        for sublist in [res.result() for res in fetch_futures if res.result()]
        for item in sublist
    ]

    if new_article_ids:
        logger.info(f"Processing {len(new_article_ids)} new articles.")
        process_and_cluster_articles_flow(new_article_ids)
    else:
        logger.info("No new articles to process.")


@task
def get_all_article_ids_task() -> list[str]:
    """Task to get all article IDs from the database."""
    logger.info("Getting all article IDs...")
    db = get_db()
    try:
        articles = db.query(Article.id).all()
        article_ids = [str(article.id) for article in articles]
        logger.info(f"Found {len(article_ids)} articles to re-process.")
        return article_ids
    finally:
        db.close()


@flow(name="Re-process All Articles Flow")
def re_process_all_articles_flow():
    """Flow to re-categorize and re-cluster all existing articles."""
    logger.info("Starting the re-processing flow for all articles...")
    article_ids = get_all_article_ids_task()
    if article_ids:
        process_and_cluster_articles_flow(article_ids)
    else:
        logger.info("No articles found to re-process.")


@flow
def categorize_and_cluster_articles_flow(article_ids: list[str]):
    """Subflow to process new articles in batches and then cluster them."""
    # Step 1: Categorize articles in batches, after embeddings are done
    settings = AppSettings()
    batch_size = settings.ml.CATEGORIZE_BATCH_SIZE
    article_id_batches = [
        article_ids[i : i + batch_size] for i in range(0, len(article_ids), batch_size)
    ]
    categorization_tasks = categorize_articles_batch_task.map(
        article_id_batches
    )

    # Step 2: Cluster articles only after all categorization tasks are complete
    cluster_articles_task.submit(wait_for=categorization_tasks)


@flow(name="Re-categorize and Re-cluster Flow")
def re_categorize_and_cluster_flow():
    """Flow to re-categorize and re-cluster all existing articles."""
    logger.info("Starting the re-categorizing and re-clustering flow for all articles...")
    article_ids = get_all_article_ids_task()
    if article_ids:
        categorize_and_cluster_articles_flow(article_ids)
    else:
        logger.info("No articles found to re-process.")


if __name__ == "__main__":
    news_aggregator_flow()
