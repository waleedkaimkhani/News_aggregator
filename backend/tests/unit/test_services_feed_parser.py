import unittest
from unittest.mock import MagicMock, patch

from backend.services import feed_parser


class TestFeedParser(unittest.TestCase):
    def test_fetch_and_normalize_feed(self):
        with (
            patch(
                "backend.services.feed_parser.feedparser.parse"
            ) as mock_feedparser_parse,
            patch("backend.services.feed_parser.requests.get") as mock_requests_get,
            patch("backend.services.feed_parser.Document") as mock_readability_document,
            patch("backend.services.feed_parser.BeautifulSoup") as mock_beautiful_soup,
        ):

            mock_feed_entry = MagicMock()
            mock_feed_entry.get.side_effect = lambda key, default="": {
                "link": "http://example.com/article1",
                "title": "Test Article 1",
                "published": "2023-01-01",
                "summary": "Summary 1",
            }.get(key, default)

            mock_parsed_feed = MagicMock()
            mock_parsed_feed.entries = [mock_feed_entry]
            mock_parsed_feed.feed.get.return_value = "Test Source"
            mock_feedparser_parse.return_value = mock_parsed_feed

            mock_requests_get.return_value.status_code = 200
            mock_requests_get.return_value.text = (
                "<html><body><article>Article content</article></body></html>"
            )

            mock_readability_document.return_value.summary.return_value = (
                "<p>Cleaned summary</p>"
            )
            mock_beautiful_soup.return_value.get_text.return_value = "Cleaned summary"

            articles = feed_parser.fetch_and_normalize_feed("http://example.com/feed")

            self.assertEqual(len(articles), 1)
            self.assertEqual(articles[0]["title"], "Test Article 1")
            self.assertEqual(articles[0]["snippet"], "Cleaned summary")
