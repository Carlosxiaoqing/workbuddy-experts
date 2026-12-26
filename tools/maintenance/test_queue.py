"""Offline queue tests. No publishing or uploads."""
import json
from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[2]
sync = runpy.run_path(str(ROOT/"tools/sync_package.py"))
queue = sync["submission_queue"]


class Submission(unittest.TestCase):
    def setUp(self):
        row = next(x for x in json.loads((ROOT/"index.json").read_text())["skills"]
                   if x["slug"] == "excel-merge-review")
        self.index = {"experts": [], "skills": [row], "automation": {"paused": False}}
        self.row = row
        self.release = row["release"]
        self.release.update(account="enterprise", auto_submit=True, approved_sha256=row["sha256"],
                            stage="not_submitted_not_published")
        self.release.pop("published_version",None)
        row["notes"]["state"]["marketplace"] = self.release["stage"]

    def test_create_or_update(self):
        self.assertEqual(queue(self.index)[0]["action"],"create")
        self.release["published_version"]="0.9.0"
        self.assertEqual(queue(self.index)[0]["action"],"update")

    def test_paused_even_when_individually_approved(self):
        self.index["automation"]["paused"] = True
        self.assertEqual(queue(self.index), [])
        del self.index["automation"]
        self.assertEqual(queue(self.index), [])

    def test_no_default_submission(self):
        self.release.pop("auto_submit")
        self.assertEqual(queue(self.index),[])

    def test_reject_unverified_or_duplicate(self):
        for field, value in [("stage","under_review"), ("stage","pending_release"), ("stage","published"),
                             ("account",None), ("version","0.1"), ("approved_sha256","old"),
                             ("published_version",self.row["version"])]:
            with self.subTest(field=field,value=value):
                before = self.release.copy()
                self.release[field] = value
                with self.assertRaises(SystemExit):
                    queue(self.index)
                self.release.clear()
                self.release.update(before)

    def test_retired(self):
        for slug in sync["CONSOLIDATED"]:
            self.row["slug"] = slug
            with self.assertRaises(SystemExit):
                queue(self.index)

    def test_hash_mismatch(self):
        self.row["sha256"] = self.release["approved_sha256"] = "0"*64
        with self.assertRaises(SystemExit):
            queue(self.index)


if __name__=="__main__":
    unittest.main()
