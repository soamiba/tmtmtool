import unittest

from sanitizer.keyword_store import normalize_keyword
from sanitizer.replacer import replace_keywords


class ReplacerTests(unittest.TestCase):
    def test_replace_keywords_with_initials(self):
        keywords = [normalize_keyword("秘密项目")]

        result = replace_keywords("秘密项目需要脱敏，秘密项目不能外传。", keywords)

        self.assertEqual(result.text, "MMXM需要脱敏，MMXM不能外传。")
        self.assertEqual(result.counts, {"秘密项目": 2})

    def test_longer_keywords_are_replaced_first(self):
        keywords = [normalize_keyword("项目"), normalize_keyword("秘密项目")]

        result = replace_keywords("秘密项目", keywords)

        self.assertEqual(result.text, "MMXM")
        self.assertEqual(result.counts, {"秘密项目": 1})


if __name__ == "__main__":
    unittest.main()

