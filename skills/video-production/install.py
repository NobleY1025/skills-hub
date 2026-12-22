"""Install the video collection with Python 3.10+ and Codex's skill-installer."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
HOME = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
INSTALLER = HOME / "skills/.system/skill-installer/scripts/install-skill-from-github.py"
LOCAL = ("video-script-zh", "video-storyboard", "video-subtitle-qc")
UPSTREAM = (
    ("openai/skills", "49f948faa9258a0c61caceaf225e179651397431",
     ("skills/.curated/speech", "skills/.curated/transcribe")),
    ("remotion-dev/skills", "2d814248b8204fd4ee081ec67a8d334f020a3b88",
     ("skills/remotion-best-practices",)),
)


def prepare_remotion(folder):
    # Keep the upstream version in a field accepted by Codex quick_validate.py.
    source = folder / "SKILL.md"
    text = source.read_text(encoding="utf-8")
    before = "\nversion: 4.0.551\n---\n"
    after = '\nmetadata:\n  version: "4.0.551"\n---\n'
    if text.count(before) != 1:
        raise ValueError("Remotion header changed. Review the pinned version.")
    source.write_text(text.replace(before, after, 1), encoding="utf-8", newline="\n")


def install(src, dest):
    if not (src / "SKILL.md").is_file() or src.is_symlink():
        raise ValueError(f"Invalid skill folder: {src}")
    if any(item.is_symlink() for item in src.rglob("*")):
        raise ValueError(f"Unexpected link inside {src}")
    shutil.copytree(src, dest / src.name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    print(f"Installed {src.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=HOME / "skills")
    parser.add_argument("--local-only", action="store_true", help="Skip all downloads")
    parser.add_argument("--dry-run", action="store_true", help="List changes only")
    args = parser.parse_args()
    dest = args.dest.expanduser().resolve()

    def wanted(name):
        target = dest / name
        if target.exists() or target.is_symlink():
            print(f"Skip existing {name}")
            return False
        if args.dry_run:
            print(f"Would install {name}")
        return True

    for name in LOCAL:
        if wanted(name) and not args.dry_run:
            install(HERE / name, dest)
    if args.local_only:
        return
    for repo, ref, paths in UPSTREAM:
        pending = [p for p in paths if wanted(Path(p).name)]
        if args.dry_run or not pending:
            continue
        if not INSTALLER.is_file():
            sys.exit("Codex skill-installer not found. Check CODEX_HOME.")
        with tempfile.TemporaryDirectory(prefix="video-skills-") as temp:
            subprocess.run([
                sys.executable, "-B", "-X", "utf8", str(INSTALLER),
                "--repo", repo, "--ref", ref, "--method", "download",
                "--dest", temp, "--path", *pending,
            ], check=True)
            for path in pending:
                src = Path(temp) / Path(path).name
                if src.name == "remotion-best-practices":
                    prepare_remotion(src)
                install(src, dest)


if __name__ == "__main__":
    main()
