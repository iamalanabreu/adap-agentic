"""Every relative link in the repo's own Markdown points at a file that exists."""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\]\(([^)\s]+)\)")
VENDORED = (".agents/", "graphify-out/", ".projectmem/")


def test_relative_links_resolve():
    files = subprocess.run(["git", "ls-files", "*.md"], cwd=ROOT, capture_output=True, text=True, check=True)
    broken = []
    for name in files.stdout.split():
        if name.startswith(VENDORED):
            continue
        for target in LINK.findall((ROOT / name).read_text()):
            path = target.split("#")[0]
            if path and "://" not in path and not path.startswith("mailto:"):
                if not (ROOT / name).parent.joinpath(path).exists():
                    broken.append(f"{name}: {target}")
    assert not broken, "\n".join(broken)
