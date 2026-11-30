"""Copy web/ into the website repo as public/qaz-civ/ with versioned js/ and css/.

Cloudflare keeps .js/.css in browsers for at least 4 hours (zone Browser Cache TTL), and the ES modules
have no hash in their names, so after an update a returning visitor could mix old and new modules.
js/ and css/ go under v<commit>/ (css is loaded from js by a relative URL, so they move together);
index.html and data/ are not cached and stay at the top.

    python3 scripts/publish_site.py ~/Desktop/Claude/projects/jbs-finance/public/qaz-civ
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = {"dev", "us-reference", ".DS_Store"}


def publish(target: Path) -> str:
    version = (
        "v"
        + subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True
        ).strip()
    )
    if target.exists():
        shutil.rmtree(
            target
        )  # the target is a generated copy inside the website repo, git keeps its history
    target.mkdir(parents=True)
    web = ROOT / "web"
    for item in web.iterdir():
        if item.name in SKIP or item.name == "index.html":
            continue
        dest = (
            target / version / item.name
            if item.name in {"js", "css"}
            else target / item.name
        )
        if item.is_dir():
            shutil.copytree(item, dest, ignore=shutil.ignore_patterns(*SKIP))
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dest)
    html = (web / "index.html").read_text()
    for ref in ('href="css/', 'src="js/'):
        assert ref in html, f"index.html no longer contains {ref}"
        html = html.replace(ref, ref.replace('"', f'"{version}/', 1))
    (target / "index.html").write_text(html)
    shutil.copy2(ROOT / "LICENSE", target / "LICENSE.txt")
    return version


if __name__ == "__main__":
    print(publish(Path(sys.argv[1]).expanduser().resolve()))
