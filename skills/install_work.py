#!/usr/bin/env python3
"""Install the business skill set or selected categories from pinned upstream commits."""
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlopen

sys.dont_write_bytecode = True
from work_adapters import adapt

ROOT = Path(__file__).resolve().parent
HOME = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
HELPER = HOME / "skills/.system/skill-installer/scripts/install-skill-from-github.py"


def digest(folder):
    """Hash sorted relative UTF-8 paths, NUL separators and raw SHA-256 file digests."""
    result = hashlib.sha256()
    for p in sorted(folder.rglob("*"), key=lambda x: x.relative_to(folder).as_posix()):
        if p.is_symlink():
            raise ValueError(f"技能含符号链接，停止安装 {p.name}")
        if p.is_file():
            result.update(p.relative_to(folder).as_posix().encode() + b"\0")
            result.update(hashlib.sha256(p.read_bytes()).digest())
    return result.hexdigest()


def fetch(source, items, stage):
    if not HELPER.is_file():
        raise FileNotFoundError(f"未找到 Codex 的 skill-installer，请检查 CODEX_HOME 和 {HELPER}")
    repo, ref = source["repo"], source["ref"]
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("来源或提交版本无效")
    print(f"获取 {repo} @ {ref[:12]}  共 {len(items)} 项", flush=True)
    with urlopen(f"https://raw.githubusercontent.com/{repo}/{ref}/LICENSE", timeout=30) as response:
        license_bytes = response.read()
    if hashlib.sha256(license_bytes).hexdigest() != source["license_sha256"]:
        raise ValueError(f"许可文件与固定版本不一致 {repo}")
    command = [sys.executable, "-B", str(HELPER), "--repo", repo, "--ref", ref,
               "--method", "download", "--dest", str(stage), "--path"]
    subprocess.run(command + [item["path"] for item in items], check=True, stdout=subprocess.DEVNULL)
    for item in items:
        folder = stage / item["name"]
        if digest(folder) != item["sha256"]:
            raise ValueError(f"技能文件与固定版本不一致 {item['name']}")
        (folder / "LICENSE").write_bytes(license_bytes)
        adapt(folder, item, source)


def prepare(items, sources, stage):
    groups = defaultdict(list)
    for item in items:
        if item["source"] == "local":
            shutil.copytree(ROOT / item["path"], stage / item["name"],
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
        else:
            groups[item["source"]].append(item)
    for key, group in groups.items():
        fetch(sources[key], group, stage)
    for item in items:
        folder = stage / item["name"]
        if not (folder / "SKILL.md").is_file() or not (folder / "agents/openai.yaml").is_file():
            raise ValueError(f"缺少技能入口或界面配置 {folder.name}")


def main(category=None):
    data = json.loads((ROOT / "work-skills.json").read_text(encoding="utf-8"))
    catalog = data["skills"]
    choices = [i["name"] for i in catalog if not category or i["category"] == category]
    # Keep the former business-thinking --only example working after the move.
    if category == "business-thinking":
        choices.append("business-decision-assistant")
    parser = argparse.ArgumentParser(description="安装商务与工作技能，跳过已有目录。")
    parser.add_argument("--only", nargs="+", choices=choices, metavar="NAME",
                        help="只安装列出的调用名，多个名称用空格分隔")
    parser.add_argument("--dest", type=Path, default=HOME / "skills", help="目标技能目录")
    parser.add_argument("--dry-run", action="store_true", help="只显示计划，不联网、不写入")
    args = parser.parse_args()
    dest = args.dest.expanduser().resolve()
    print(f"目标目录 {dest}")
    pending = []
    for item in catalog:
        name = item["name"]
        if args.only:
            if name not in args.only:
                continue
        elif category and item["category"] != category:
            continue
        if not re.fullmatch("[a-z0-9-]+", name) or Path(item["path"]).name != name:
            parser.error(f"清单路径错误 {name}")
        exists = os.path.lexists(dest / name)
        print("跳过" if exists else "待装", name, item["title"])
        if not exists:
            pending.append(item)
    if args.dry_run or not pending:
        return
    try:
        dest.mkdir(parents=True, exist_ok=True)
        # Stage on the destination filesystem. A failed download leaves no partial skill.
        with tempfile.TemporaryDirectory(prefix=".work-skills-", dir=dest) as tmp:
            stage = Path(tmp)
            prepare(pending, data["sources"], stage)
            for item in pending:
                name = item["name"]
                if os.path.lexists(dest / name):
                    print("跳过已存在项", name)
                    continue
                (stage / name).rename(dest / name)
                print("已安装", name)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"安装中断，重试将跳过已有项。{exc}\n")


if __name__ == "__main__":
    main()
