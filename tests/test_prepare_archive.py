import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.prepare_archive import ArchiveError, get_archive


class PrepareArchiveTests(unittest.TestCase):
    def test_reports_unhydrated_lfs_pointer(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "source.zip"
            archive.write_text(
                "version https://git-lfs.github.com/spec/v1\n"
                "oid sha256:abc\nsize 42\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ArchiveError, "git lfs pull"):
                get_archive(archive)

    def test_accepts_and_lists_valid_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "valid.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("project/README.md", "hello")
            with get_archive(path) as archive:
                self.assertEqual([item.filename for item in archive.infolist()], ["project/README.md"])

    def test_rejects_parent_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "unsafe.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("../outside.txt", "unsafe")
            with self.assertRaisesRegex(ArchiveError, "traversal"):
                get_archive(path)

    def test_rejects_windows_style_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "unsafe.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr(r"..\outside.txt", "unsafe")
            with self.assertRaisesRegex(ArchiveError, "traversal"):
                get_archive(path)


if __name__ == "__main__":
    unittest.main()
