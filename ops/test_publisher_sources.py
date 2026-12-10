import unittest

from muskwire import classify, make_sources, parse_feed


class PublisherSourceTests(unittest.TestCase):
    def test_default_registry_uses_direct_publishers(self):
        sources = make_sources()
        self.assertGreaterEqual(len(sources), 18)
        self.assertEqual(len({source["id"] for source in sources}), len(sources))
        for source in sources:
            self.assertTrue(source["url"].startswith("https://"))
            self.assertNotIn("news.google.com", source["url"])
            self.assertIn("RSS", source["type"])

    def test_major_publisher_sources_are_present(self):
        names = {source["name"] for source in make_sources()}
        required = {
            "Bloomberg", "CNBC", "Financial Times", "The Wall Street Journal",
            "The Verge", "TechCrunch", "Ars Technica", "WIRED",
            "SpaceNews", "NASA", "Electrek", "InsideEVs",
        }
        self.assertTrue(required.issubset(names))

    def test_direct_feed_uses_registered_publisher_when_item_has_no_source(self):
        feed = b"""<?xml version="1.0"?>
        <rss version="2.0"><channel><item>
          <title>Tesla expands its charging network</title>
          <link>https://publisher.example/tesla-charging</link>
          <pubDate>Thu, 10 Dec 2026 10:00:00 GMT</pubDate>
          <description>Tesla announced a charging network update.</description>
        </item></channel></rss>"""
        items = parse_feed(feed, "en", "The Verge")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["publisher"], "The Verge")
        self.assertEqual(items[0]["url"], "https://publisher.example/tesla-charging")

    def test_non_musk_story_does_not_match_ecosystem(self):
        result = classify(
            "European bank reports quarterly profit",
            "The bank reported higher revenue this quarter.",
        )
        self.assertEqual(result["companies"], [])


if __name__ == "__main__":
    unittest.main()
