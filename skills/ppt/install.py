"""Install the pinned Gorden PPT skills without replacing existing directories."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

HOME = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
INSTALLER = HOME / "skills/.system/skill-installer/scripts/install-skill-from-github.py"
NATIVE = "gorden-ppt-skill"
NATIVE_REPO = ("GordenSun/GordenPPTSkill", "7d4a61cbd8363b92e4a30784f8ca460a0a2b0a33")
SUITE_REPO = ("GordenSun/GordenSuperPPTSkills", "8c05583dab8334182b71738e8dfbbec5c56a1951")
NAMES = {
    "GordenImagePPTGen": "gorden-image-ppt-gen",
    "GordenImage2PPTX": "gorden-image-to-pptx",
    "GordenSuperPPTSkill": "gorden-super-ppt-skill",
}


def download(repo, dest, paths, name=None):
    cmd = [sys.executable, "-B", "-X", "utf8", str(INSTALLER),
           "--repo", repo[0], "--ref", repo[1], "--method", "download",
           "--dest", str(dest), "--path", *paths]
    if name:
        cmd.extend(["--name", name])
    subprocess.run(cmd, check=True)


def patch_native(folder):
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    for filename, meta in manifest["files"].items():
        if filename == ".gitignore":  # Upstream Office lock-file rule postdates the index.
            continue
        item = (folder / filename).resolve()
        if not item.is_relative_to(folder.resolve()) or not item.is_file():
            raise ValueError(f"Missing or invalid file: {filename}")
        if hashlib.sha256(item.read_bytes()).hexdigest() != meta["sha256"]:
            raise ValueError(f"Unexpected contents: {filename}")
    templates = list(folder.glob("templates/*/template.pptx"))
    if len(templates) != 21 or not all(zipfile.is_zipfile(p) for p in templates):
        raise ValueError("Missing templates or unresolved LFS pointers")
    entry = folder / "SKILL.md"
    text = entry.read_text(encoding="utf-8")
    # Keep the pinned copy stable between sessions. Retain the upstream notice.
    start = text.index("## 🚨")
    end = text.index("> **⚠️ 非商业使用", start)
    text = text[:start] + (
        "此版本由 Skills Hub 固定。仅在用户要求更新技能时检查新版本。"
        "日常制作幻灯片时跳过联网更新。\n\n"
    ) + text[end:]
    text = text[:text.index("## 更新机制说明")] + text[text.index("## 三种模式"):]
    text = text.replace("可以用 `build_pptx.py --chart-data` 同步更新",
                        "本版本不支持 `--chart-data`，请单独处理图表数据")
    entry.write_text(text, encoding="utf-8", newline="\n")


def patch_suite(folder):
    old = folder.name
    for doc in folder.rglob("*.md"):
        source = doc.read_text(encoding="utf-8")
        text = source
        for upstream, local in NAMES.items():
            text = text.replace("../" + upstream + "/", "../" + local + "/")
        if doc == folder / "SKILL.md":
            text = text.replace("name: " + old + "\n", "name: " + NAMES[old] + "\n", 1)
            text = text.replace("description: >-\n  ", "description: >-\n  " + old + "。", 1)
            text += ("\n\n来源：[Gorden Sun · GordenSuperPPTSkills]"
                     "(https://github.com/GordenSun/GordenSuperPPTSkills)。"
                     "商用时请按原作者要求标明 GitHub 出处或署名 @Gorden Sun。\n")
        if text != source:
            doc.write_text(text, encoding="utf-8", newline="\n")


def install(src, target):
    if src.is_symlink() or any(f.is_symlink() for f in src.rglob("*")):
        raise ValueError(f"Unexpected symbolic link: {src}")
    text = (src / "SKILL.md").read_text(encoding="utf-8")
    if not text.startswith(f"---\nname: {target.name}\n"):
        raise ValueError(f"Invalid skill identifier: {target.name}")
    shutil.copytree(src, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    print("Installed", target.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=HOME / "skills")
    parser.add_argument("--dry-run", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--suite-only", action="store_true", help="Only the three image workflow skills")
    mode.add_argument("--native-only", action="store_true", help="Only the native template skill")
    args = parser.parse_args()
    dest = args.dest.expanduser().resolve()
    skills = {} if args.native_only else dict(NAMES)
    if not args.suite_only:
        skills[NATIVE] = NATIVE
    pending = {}
    for old, name in skills.items():
        target = dest / name
        if target.exists() or target.is_symlink():
            print("Skip existing", name)
        elif old != name and (dest / old).exists():
            sys.exit(f"Existing upstream directory {old}. Resolve it before mixing folder names.")
        else:
            pending[old] = name
            if args.dry_run:
                print("Would install", name)
    if args.dry_run or not pending:
        return
    if not INSTALLER.is_file():
        sys.exit("Codex skill-installer missing. Check CODEX_HOME.")
    with tempfile.TemporaryDirectory(prefix="gorden-") as temp:
        root = Path(temp)
        suite = [name for name in NAMES if name in pending]
        if suite:
            download(SUITE_REPO, root, suite)
            for name in suite:
                patch_suite(root / name)
        if NATIVE in pending:
            download(NATIVE_REPO, root, ["."], NATIVE)
            patch_native(root / NATIVE)
        for old, name in pending.items():
            install(root / old, dest / name)


if __name__ == "__main__":
    main()
