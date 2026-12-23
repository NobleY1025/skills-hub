"""Install Huashu's Nuwa skill without registering the example skills."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HOME = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
INSTALLER = HOME / "skills/.system/skill-installer/scripts/install-skill-from-github.py"
NAME = "huashu-nuwa"
REPO = "alchaincyf/nuwa-skill"
REF = "c012a1adc62fe545d1d78119e75df0a96c12dd84"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=HOME / "skills")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    dest = args.dest.expanduser().resolve()
    target = dest / NAME
    if target.exists() or target.is_symlink():
        print("Skip existing", target)
        return
    if args.dry_run:
        print(f"Would install {REPO}@{REF} to {target}")
        return
    if not INSTALLER.is_file():
        sys.exit("Codex skill-installer missing. Check CODEX_HOME.")

    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest, prefix=".nuwa-") as temp:
        subprocess.run([
            sys.executable, "-B", "-X", "utf8", str(INSTALLER),
            "--repo", REPO, "--ref", REF, "--method", "download",
            "--path", ".", "--name", NAME, "--dest", temp,
        ], check=True, stdout=subprocess.DEVNULL)
        source = Path(temp) / NAME
        entry = (source / "SKILL.md").read_text(encoding="utf-8")
        if not entry.startswith(f"---\nname: {NAME}\n"):
            sys.exit("Unexpected Nuwa skill identifier.")

        # Keep only the files used by Nuwa, excluding nested example SKILL.md files.
        package = Path(temp) / "package"
        package.mkdir()
        for item in ("SKILL.md", "LICENSE", "references", "scripts"):
            (source / item).rename(package / item)
        if os.name == "posix":
            (package / "scripts/download_subtitles.sh").chmod(0o755)
        package.rename(target)
    print("Installed", target)


if __name__ == "__main__":
    main()
