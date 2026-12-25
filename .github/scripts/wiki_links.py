"""Check documentation links against a local checkout of the public wiki."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote

import issues

REPO = "https://github.com/alexphillips-dev/Crimson-Core"
WIKI = REPO + "/wiki"
ROOT = Path(__file__).resolve().parents[2]


def check(wiki):
    pages = {p.stem: p.read_text(encoding="utf-8") for p in wiki.glob("*.md")}
    documents = set(pages) - {"_Sidebar", "_Footer"}
    errors = []
    count = 0
    for name in sorted(documents):
        if name != "Home" and f"({WIKI}/{name})" not in pages["_Sidebar"]:
            errors.append(f"Missing sidebar entry for {name}")
    for name in ("Home", "_Sidebar", "_Footer"):
        if not pages.get(name):
            errors.append(f"Missing {name}")
    sources = dict(pages)
    for pattern in ("*.md", "docs/*.md", ".github/*.md", ".github/ISSUE_TEMPLATE/*.yml", "ca/*.xml"):
        for path in ROOT.glob(pattern):
            if path.name != "CODEX_HANDOFF.md":
                sources[str(path.relative_to(ROOT))] = path.read_text(encoding="utf-8")
    for label in ("enhancement", "performance", "compatibility", "area: login", "question"):
        sources["welcome " + label] = issues.welcome_text({label})

    for source, text in sources.items():
        if re.search(re.escape(REPO) + r"/blob/(?:main|dev)/(?:docs/|README\.md)", text):
            errors.append(f"{source} still links to a repository guide")
        targets = re.findall(re.escape(WIKI) + r"([/\w.#%-]*)", text)
        if source in pages:
            targets += re.findall(r"\]\((#[^)]+)\)", text)
        for target in targets:
            name, _, anchor = unquote(target).lstrip("/").partition("#")
            name = name or (source if source in pages and target.startswith("#") else "Home")
            count += 1
            if name not in documents:
                errors.append(f"{source} links to a missing page {name}")
            elif anchor:
                headings = re.findall(r"^#{1,6} +(.+)", pages[name], re.M)
                if anchor not in {re.sub(r"[^\w -]", "", h.strip().lower()).replace(" ", "-") for h in headings}:
                    errors.append(f"{source} links to a missing heading {name}#{anchor}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Verified {count} wiki links across {len(documents)} wiki pages and repository references")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
