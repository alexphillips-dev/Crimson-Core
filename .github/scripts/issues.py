"""Handle issue-opened events. Only fixed label names and messages leave the runner."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlencode


CHANNELS = {"Main": ["channel: main"], "Dev": ["channel: dev"],
            "Both": ["channel: main", "channel: dev"], "Unknown": []}
AREAS = {
    **dict.fromkeys(("Dashboard", "Main", "Favorites", "Shares", "Users", "Settings",
                     "Plugins", "Docker", "Virtual Machines", "Tools"), "area: webgui"),
    "Apps / Community Applications": "area: app-store",
    "Navigation and header": "area: navigation",
    "Login screen": "area: login",
    "Header artwork": "area: artwork",
    "Artwork": "area: artwork",
    "Color palettes": "area: palettes",
    "Typography": "area: typography",
    "Animations and effects": "area: animations",
    "Holiday themes": "area: holidays",
    "Crimson Core settings": "area: settings",
    "Saved preferences": "area: configuration",
    "Plugin integration": "area: integrations",
    "Theme conflict detection": "area: conflict-detection",
    "Mobile layout": "area: mobile",
    "Offline preview": "area: preview",
    "Installation and updates": "area: installer",
    "Accessibility": "accessibility",
    "Customization": "area: settings",
    "Other": None,
}


def form_labels(body):
    # GitHub renders field labels as level-three headings. Keep the first answer
    # if a later free-text response repeats a form heading.
    fields = {}
    parts = re.split(r"^### (.+?)\r?$", body or "", flags=re.MULTILINE)
    for heading, value in zip(parts[1::2], parts[2::2]):
        fields.setdefault(heading, value.strip())
    labels = set(CHANNELS.get(fields.get("Installation channel"), []))
    for heading in ("Affected area", "Feature category"):
        area = AREAS.get(fields.get(heading))
        if area:
            labels.add(area)
    if fields.get("Community Applications version") in ("Stable", "Beta"):
        labels.add("area: app-store")
    if fields.get("Problem type") in ("Incorrect theme conflict detection", "Plugin automatically disabled"):
        labels.add("area: conflict-detection")
    return labels


def pages(url):
    data = subprocess.check_output(["gh", "api", "--paginate", "--slurp", url])
    return (item for page in json.loads(data) for item in page)


def post(url, **payload):
    subprocess.run(["gh", "api", "--silent", "--method", "POST", url, "--input", "-"],
                   input=json.dumps(payload).encode(), check=True)


MARKER = "<!-- crimson-core-first-issue -->"
DOCS = "https://github.com/alexphillips-dev/Crimson-Core/wiki"


def welcome_text(labels):
    if "enhancement" in labels:
        tip = f"Check the [appearance guide]({DOCS}/Appearance) and share an example of how you would use this feature."
    elif "performance" in labels:
        tip = f"If safe, compare the same action with [Reduce motion]({DOCS}/Performance) enabled and share any change in timing."
    elif "compatibility" in labels:
        tip = f"See the [integration guide]({DOCS}/Compatibility) and include the other plugin’s version."
    elif labels & {"area: login", "area: installer"}:
        tip = f"If access is affected, start with the [recovery guide]({DOCS}/Recovery)."
    else:
        tip = f"The [troubleshooting guide]({DOCS}/Troubleshooting) covers settings and recovery. Include the affected version and page if relevant."
    return (f"Welcome to Crimson Core! Thanks for opening your first issue here.\n\n{tip}\n\n"
            "Please redact private details from screenshots and logs. "
            "You can add any updates in this thread.\n" + MARKER)


def handle(action, issue, repo):
    number = issue["number"]
    base = f"repos/{repo}/issues"
    existing = {label["name"] for label in issue["labels"]}
    selected = form_labels(issue.get("body"))
    if action == "label":
        if selected - existing:
            post(f"{base}/{number}/labels", labels=sorted(selected - existing))
        return
    if action != "welcome" or issue["user"]["type"] != "User":
        return
    # Include closed reports. The issues endpoint also returns pull requests.
    query = urlencode({"creator": issue["user"]["login"], "state": "all", "per_page": 100})
    if any(row["number"] < number and "pull_request" not in row for row in pages(f"{base}?{query}")):
        return
    comments = f"{base}/{number}/comments"
    if any((row.get("user") or {}).get("login") == "github-actions[bot]" and MARKER in row["body"]
           for row in pages(f"{comments}?per_page=100")):
        return
    post(comments, body=welcome_text(existing | selected))


if __name__ == "__main__":
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    handle(sys.argv[1], event["issue"], os.environ["GITHUB_REPOSITORY"])
