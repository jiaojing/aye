"""Check the local plugin package and document links without network access."""

import json
import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/aye"
SKILLS = PLUGIN / "skills"


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_package():
    releases = set()
    for market, host in [(".agents/plugins", ".codex-plugin"), (".claude-plugin", ".claude-plugin")]:
        plugins = read_json(ROOT / market / "marketplace.json")["plugins"]
        [entry] = [p for p in plugins if p["name"] == PLUGIN.name]
        source = entry["source"]
        path = source if isinstance(source, str) else source["path"]
        require((ROOT / path).resolve() == PLUGIN, f"{market}: wrong source")
        manifest = read_json(PLUGIN / host / "plugin.json")
        require(manifest["name"] == PLUGIN.name, f"{host}: wrong name")
        releases.add(manifest["version"])
    require(len(releases) == 1, "manifest versions differ")
    return releases.pop()


def check_documents():
    files = [ROOT / name for name in ["README.md", "CHANGELOG.md", "evals/README.md"]]
    files.extend(p for p in sorted(SKILLS.rglob("*.md")) if "target" not in p.parts)
    anchors = {}
    links = []
    for path in files:
        anchors[path] = set()
        code = False
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith("```"):
                code = not code
            elif not code:
                if line.startswith("#"):
                    title = line.lstrip("# ").strip().lower().replace(" ", "-")
                    anchors[path].add("".join(c for c in title if c.isalnum() or c in "-_"))
                for link in re.findall(r"\]\(([^)]+)\)", line):
                    if "://" not in link:
                        links.append((path, number, link))
        require(not code, f"{path}: unclosed code block")
    for path, number, link in links:
        name, _, anchor = unquote(link).partition("#")
        target = (path.parent / name).resolve() if name else path
        require(target.exists() and (not anchor or anchor in anchors.get(target, ())),
                f"{path}:{number}: broken link {link}")
    return len(links)


def check_skills():
    entries = sorted(SKILLS.glob("*/SKILL.md"))
    require(entries, "no skills")
    for path in entries:
        metadata = path.read_text(encoding="utf-8").split("---", 2)
        require(len(metadata) == 3 and not metadata[0].strip(), f"{path}: frontmatter")
        fields = dict(line.split(": ", 1) for line in metadata[1].splitlines() if ": " in line)
        require(fields.get("name") == path.parent.name and fields.get("description", "").strip(),
                f"{path}: missing description or wrong skill name")
    return len(entries)


if __name__ == "__main__":
    print(f"Aye {check_package()} · {check_skills()} skills · {check_documents()} local links")
