"""Offline checks for issue forms and workflows. Run with Python 3 and PyYAML."""
from pathlib import Path
import unittest
from unittest.mock import patch

import yaml
import issues


ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


class Forms(unittest.TestCase):
    def test_catalog_and_forms(self):
        labels = read(ROOT / "labels.yml")
        names = {label["name"] for label in labels}
        self.assertEqual(len(names), len(labels))
        for label in labels:
            self.assertRegex(label["color"], r"^[a-fA-F0-9]{6}$")
            self.assertLessEqual(len(label["description"]), 100)
        self.assertTrue(set(issues.AREAS.values()) - {None} <= names)
        self.assertTrue(set().union(*issues.CHANNELS.values()) <= names)
        templates = ROOT / "ISSUE_TEMPLATE"
        self.assertFalse(read(templates / "config.yml")["blank_issues_enabled"])
        forms = [read(path) for path in templates.glob("*.yml") if path.name != "config.yml"]
        self.assertEqual(len(forms), 6)
        for form in forms:
            with self.subTest(form=form["name"]):
                self.assertTrue(set(form["labels"]) <= names)
                self.assertIn("status: needs triage", form["labels"])
                self.assertFalse(any(name.startswith("priority:") for name in form["labels"]))
                fields = {item.get("id"): item["attributes"] for item in form["body"]}
                self.assertTrue(all(option["required"] for option in fields["checks"]["options"]))
                if "enhancement" in form["labels"]:
                    self.assertEqual(fields["category"]["label"], "Feature category")
                else:
                    self.assertEqual(fields["channel"]["label"], "Installation channel")
                    self.assertEqual(set(fields["channel"]["options"]), set(issues.CHANNELS))
                    if "area: installer" not in form["labels"]:
                        self.assertEqual(fields["area"]["label"], "Affected area")
                for key in ("area", "category"):
                    if key in fields:
                        self.assertTrue(set(fields[key]["options"]) <= issues.AREAS.keys())

    def test_selections(self):
        for channel, expected in issues.CHANNELS.items():
            body = f"### Installation channel\r\n\r\n{channel}\r\n\r\n### Affected area\r\n\r\nLogin screen"
            self.assertEqual(issues.form_labels(body), set(expected) | {"area: login"})
        self.assertEqual(issues.form_labels("### Feature category\n\nAccessibility"), {"accessibility"})
        self.assertEqual(issues.form_labels("### Community Applications version\n\nBeta\n\n"
                                            "### Problem type\n\nIncorrect theme conflict detection"),
                         {"area: app-store", "area: conflict-detection"})

    def test_ignore_unknown_and_repeated_values(self):
        self.assertEqual(issues.form_labels(None), set())
        self.assertEqual(issues.form_labels("### Affected area\n\npriority: critical\n\n"
                                            "### Affected area\n\nLogin screen"), set())


class Automation(unittest.TestCase):
    def setUp(self):
        self.issue = {"number": 5, "user": {"login": "reporter", "type": "User"},
                      "labels": [{"name": "bug"}, {"name": "channel: dev"}],
                      "body": "### Installation channel\n\nDev\n\n### Affected area\n\nLogin screen"}

    @patch("issues.post")
    def test_additive_labels(self, post):
        issues.handle("label", self.issue, "org/repo")
        post.assert_called_once_with("repos/org/repo/issues/5/labels", labels=["area: login"])
        self.issue["labels"].append({"name": "area: login"})
        issues.handle("label", self.issue, "org/repo")
        post.assert_called_once()

    @patch("issues.post")
    @patch("issues.pages")
    def test_first_report_and_rerun(self, pages, post):
        history = [{"number": 4, "pull_request": {}}, self.issue, {"number": 6}]
        pages.side_effect = [history, [], history, [{"user": {"login": "github-actions[bot]"},
                                                    "body": issues.MARKER}]]
        for _ in range(2):
            issues.handle("welcome", self.issue, "org/repo")
        post.assert_called_once()
        self.assertIn("recovery guide", post.call_args.kwargs["body"])
        self.assertIn("state=all", pages.call_args_list[0].args[0])

    @patch("issues.post")
    @patch("issues.pages", return_value=[{"number": 1, "state": "closed"}])
    def test_repeat_reporter_and_bot(self, pages, post):
        issues.handle("welcome", self.issue, "org/repo")
        self.issue["user"]["type"] = "Bot"
        issues.handle("welcome", self.issue, "org/repo")
        pages.assert_called_once()
        post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
