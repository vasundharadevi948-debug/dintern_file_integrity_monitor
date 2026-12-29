import tempfile, unittest
from pathlib import Path
from integrity_monitor import save_baseline, compare_with_baseline, sha256_file

class MonitorTests(unittest.TestCase):
    def test_hash_length(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.txt"; p.write_text("hello")
            self.assertEqual(len(sha256_file(p)), 64)

    def test_added_modified_deleted(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "watched"; root.mkdir()
            (root / "keep.txt").write_text("old")
            (root / "remove.txt").write_text("remove")
            baseline = save_baseline(root, Path(d) / "baseline.json")
            (root / "keep.txt").write_text("new")
            (root / "remove.txt").unlink()
            (root / "added.txt").write_text("added")
            found = {(x["status"], x["file"]) for x in compare_with_baseline(root, baseline)}
            self.assertEqual(found, {("MODIFIED","keep.txt"),("DELETED","remove.txt"),("ADDED","added.txt")})

    def test_no_changes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "watched"; root.mkdir()
            (root / "x").write_text("same")
            baseline = save_baseline(root, Path(d) / "baseline.json")
            self.assertEqual(compare_with_baseline(root, baseline), [])

if __name__ == "__main__":
    unittest.main()
