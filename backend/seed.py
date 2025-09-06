import logging

from backend.crud.sources import get_or_create_source
from backend.database import get_db

logger = logging.getLogger(__name__)

RSS_FEEDS = [
    {
        "name": "BBC News",
        "feed_url": "http://feeds.bbci.co.uk/news/rss.xml",
        "website": "http://www.bbc.co.uk/news",
    },
    {
        "name": "NPR",
        "feed_url": "https://feeds.npr.org/1001/rss.xml",
        "website": "https://www.npr.org",
    },
    {
        "name": "CNN",
        "feed_url": "http://rss.cnn.com/rss/edition.rss",
        "website": "http://www.cnn.com",
    },
    {
        "name": "New York Times",
        "feed_url": "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml",
        "website": "https://www.nytimes.com",
    },
    {
        "name": "Washington Post",
        "feed_url": "https://feeds.washingtonpost.com/rss/world",
        "website": "https://www.washingtonpost.com",
    },
    {
        "name": "Reuters",
        "feed_url": "https://www.reuters.com/rss/topNews",
        "website": "https://www.reuters.com",
    },
    {
        "name": "CBS News",
        "feed_url": "https://www.cbsnews.com/latest/rss/main",
        "website": "https://www.cbsnews.com",
    },
    {
        "name": "Euronews",
        "feed_url": "https://www.euronews.com/rss?format=xml",
        "website": "https://www.euronews.com",
    },
    {
        "name": "Politico Europe",
        "feed_url": "https://www.politico.eu/feed/rss",
        "website": "https://www.politico.eu",
    },
    {
        "name": "The Guardian",
        "feed_url": "https://www.theguardian.com/world/europe/rss",
        "website": "https://www.theguardian.com",
    },
    {
        "name": "Asia Times",
        "feed_url": "https://asiatimes.com/feed/",
        "website": "https://asiatimes.com",
    },
    {
        "name": "The Diplomat",
        "feed_url": "https://thediplomat.com/feed/",
        "website": "https://thediplomat.com",
    },
    {
        "name": "Channel News Asia",
        "feed_url": "https://www.channelnewsasia.com/rssfeeds/8395986",
        "website": "https://www.channelnewsasia.com",
    },
    {
        "name": "South China Morning Post",
        "feed_url": "https://www.scmp.com/rss/91/feed",
        "website": "https://www.scmp.com",
    },
]


def seed_sources():
    db = get_db()
    try:
        for feed in RSS_FEEDS:
            source = get_or_create_source(
                db,
                source_name=feed["name"],
                source_website=feed["website"],
                feed_url=feed["feed_url"],
            )
            logger.info(f"Seeded source: {source.name}")
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Error seeding sources: {e}", exc_info=True)
    finally:
        db.close()


if __name__ == "__main__":
    seed_sources()
