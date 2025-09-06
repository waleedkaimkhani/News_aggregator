import logging
import re
import uuid
from datetime import datetime

import feedparser
import requests
from newspaper import Article as NewspaperArticle
from newspaper import ArticleException
from newspaper import Config as NewspaperConfig

logger = logging.getLogger(__name__)

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/91.0.4472.124 Safari/537.36"
)
REQUEST_TIMEOUT = 15  # in seconds

# Regex to remove invalid XML characters
# See: https://stackoverflow.com/questions/1707890/fast-way-to-filter-illegal-xml-characters-in-python
# Fixed: Properly escape the hyphen or put it at the end of the character class
_ILLEGAL_XML_CHARS_RE = re.compile(
    r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]"  # Control characters that are invalid in XML
)


def sanitize_xml_string(text):
    """Removes illegal XML characters from a string."""
    if text:
        return _ILLEGAL_XML_CHARS_RE.sub("", text)
    return text


def fetch_and_normalize_feed(feed_url, source_name):
    logger.info(f"Fetching and normalizing feed: {feed_url}")
    items = []

    website = None
    try:
        # Use requests to fetch the feed with our defined timeout and user-agent
        headers = {"User-Agent": USER_AGENT}
        response = requests.get(feed_url, headers=headers, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)

        d = feedparser.parse(response.content)
        website = d.feed.get("link")

        if d.bozo:
            logger.warning(
                f"Feed from {feed_url} is not well-formed. Reason: {d.bozo_exception}"
            )

        # Limit to 10 articles per source as requested
        for entry in d.entries[:10]:
            url = entry.get("link") or entry.get("id")
            if not url or not isinstance(url, str) or url.strip() == "":
                logger.warning(
                    f"Skipping article with missing or empty link from feed {feed_url}."
                )
                continue
            title = entry.get("title", "").strip()

            # Fallback to the current time if a published date isn't available
            published_date = entry.get("published_parsed", datetime.now().timetuple())
            published = datetime(*published_date[:6])

            snippet = ""

            try:
                config = NewspaperConfig()
                config.browser_user_agent = USER_AGENT
                config.request_timeout = REQUEST_TIMEOUT
                config.fetch_images = False  # Don't download images
                config.memoize_articles = False  # Disable caching

                article = NewspaperArticle(url, config=config)
                article.download()
                article.parse()

                if article.text:
                    snippet = sanitize_xml_string(article.text)
                else:
                    snippet = entry.get("summary") or title

            except ArticleException as e:
                logger.error(f"Newspaper failed to process article at {url}: {e}")
                snippet = entry.get("summary") or title
            except Exception as e:
                logger.error(
                    f"An unexpected error occurred scraping content from {url}: {e}"
                )
                snippet = entry.get("summary") or title

            items.append(
                {
                    "id": str(uuid.uuid4()),
                    "source": {"name": source_name, "website": website},
                    "title": title,
                    "snippet": snippet,
                    "published_at": published,
                    "url": url,
                }
            )
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to fetch feed from {feed_url}: {e}")
    except Exception as e:
        logger.error(f"Error processing feed entry from {feed_url}: {e}")
    return items, website
