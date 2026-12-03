import unittest
from configure import proposed


class ConfigTest(unittest.TestCase):
    def test_existing_values_preserved(self):
        settings = {"theme": "custom", "compaction": {"keepRecentTokens": 9999}}
        agents = {"maxSubagentDepth": 2}
        s, a = proposed(settings, agents)
        self.assertEqual(s["theme"], "custom")
        self.assertEqual(s["compaction"]["keepRecentTokens"], 9999)
        self.assertEqual(s["compaction"]["reserveTokens"], 16384)
        self.assertEqual(a["maxSubagentDepth"], 2)
        self.assertTrue(a["reportUsage"])
        self.assertEqual(settings["compaction"], {"keepRecentTokens": 9999})
