import uuid

import pytest
from fastapi.testclient import TestClient

from backend.database import Article, Base, Cluster, SessionLocal, Source, engine
from backend.main import app


@pytest.fixture(name="client")
def client_fixture():
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as client:
        yield client
    Base.metadata.drop_all(bind=engine)


def test_get_clusters(client):
    db = SessionLocal()
    try:
        # Create a source
        source_id = uuid.uuid4()
        source = Source(id=source_id, name="Test Source", website="http://test.com")
        db.add(source)
        db.commit()
        db.refresh(source)

        # Create a cluster
        cluster_id = uuid.uuid4()
        cluster = Cluster(
            id=cluster_id,
            canonical_title="Test Cluster",
            canonical_summary="Summary of test cluster",
        )
        db.add(cluster)
        db.commit()
        db.refresh(cluster)

        # Create an article and associate it with the cluster and source
        article_id = uuid.uuid4()
        article = Article(
            id=article_id,
            source_id=source_id,
            title="Test Article",
            snippet="This is a test snippet.",
            published_at="2023-01-01T12:00:00Z",
            url="http://testarticle.com",
            cluster_id=cluster_id,
        )
        db.add(article)
        db.commit()
        db.refresh(article)

        response = client.get("/clusters")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["id"] == str(cluster_id)
        assert data[0]["canonical_title"] == "Test Cluster"
        assert len(data[0]["articles"]) == 1
        assert data[0]["articles"][0]["title"] == "Test Article"

    finally:
        db.close()
