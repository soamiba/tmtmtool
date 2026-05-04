import tempfile
import unittest
from pathlib import Path

from sanitizer.file_processor import export_file, preview_file
from sanitizer.keyword_store import normalize_keyword


class FileProcessorTests(unittest.TestCase):
    def test_text_file_export(self):
        keywords = [normalize_keyword("客户名单")]
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "source.txt"
            target = Path(temp_dir) / "target.txt"
            source.write_text("客户名单已确认", encoding="utf-8")

            preview = preview_file(source, keywords)
            exported = export_file(source, target, keywords)

            self.assertEqual(preview.total, 1)
            self.assertEqual(exported.total, 1)
            self.assertEqual(target.read_text(encoding="utf-8"), "KHMD已确认")


if __name__ == "__main__":
    unittest.main()

