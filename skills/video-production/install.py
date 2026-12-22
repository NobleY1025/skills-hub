"""Install the video collection with Python 3.10+ and Codex's skill-installer."""

import argparse
import hashlib
import os
import re
import urllib.request
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
HOME = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
INSTALLER = HOME / "skills/.system/skill-installer/scripts/install-skill-from-github.py"
LOCAL = ("video-script-zh", "video-storyboard", "video-subtitle-qc")
UPSTREAM = {
    "hyperframes": ("heygen-com/hyperframes", "d4248ebb82aca870c6b205ec47e21f371e0969e8", "skills/hyperframes"),
    "video-use": ("browser-use/video-use", "43cfc566833548093455c9d4a46bd69913b7e552", "."),
    "remotion-best-practices": ("remotion-dev/skills", "2d814248b8204fd4ee081ec67a8d334f020a3b88", "skills/remotion-best-practices"),
    "muapi-media-generation": ("SamurAIGPT/Generative-Media-Skills", "66b55e2a27ee554667ec255782922bae72882cc8", "core/media"),
    "yh-chatcut-edit": ("yihui-dev/yh-chatcut-skills", "8dc9ce611484e93e736594dade4fd5e7b635249f", "skills/yh-chatcut-edit"),
    "seedance-video": ("tuihou123321/seedance-video-skill", "7e8c711b9883d99f9e9d39e72cb4e2b72670c74d", "."),
    "speech": ("openai/skills", "49f948faa9258a0c61caceaf225e179651397431", "skills/.curated/speech"),
    "transcribe": ("openai/skills", "49f948faa9258a0c61caceaf225e179651397431", "skills/.curated/transcribe"),
}
ARTICLE = ("hyperframes", "video-use", "remotion-best-practices",
           "muapi-media-generation", "yh-chatcut-edit", "seedance-video")
SCHEMA_SHA256 = "cfbb74043487f7618f44d6f209a1154fcab55aeb75fcf8cfcb63a55c9b5251fb"
RUNTIME = """
On Windows, if available, prepend the Scripts directory of
~/.codex/skills-hub-runtime/video to PATH for this process only. Use its python.exe
for Python tools. Never request API keys in chat. Check local configuration without
printing values. Confirm the intended service and material before cloud uploads
or paid jobs unless the user has already authorized them.
"""


def download(name, temp):
    repo, ref, path = UPSTREAM[name]
    if name == "hyperframes":
        # Avoid extracting long unrelated fixture paths on Windows.
        checkout = temp / "repo"
        subprocess.run(["git", "init", "-q", str(checkout)], check=True)
        for args in (
            ["sparse-checkout", "set", "--no-cone", f"/{path}/"],
            ["remote", "add", "origin", f"https://github.com/{repo}.git"],
            ["fetch", "--depth=1", "--filter=blob:none", "origin", ref],
            ["checkout", "--detach", ref],
        ):
            subprocess.run(["git", "-C", str(checkout), *args], check=True)
        return checkout / path
    if not INSTALLER.is_file():
        raise RuntimeError("Codex skill-installer missing. Check CODEX_HOME.")
    subprocess.run([
        sys.executable, "-B", "-X", "utf8", str(INSTALLER),
        "--repo", repo, "--ref", ref, "--method", "download",
        "--dest", str(temp), "--path", path, "--name", name,
    ], check=True)
    folder = temp / name
    if name == "muapi-media-generation":
        url = f"https://raw.githubusercontent.com/{repo}/{ref}/schema_data.json"
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read(2_000_000)
        if hashlib.sha256(data).hexdigest() != SCHEMA_SHA256:
            raise ValueError("Unexpected MuAPI schema")
        (folder / "schema_data.json").write_bytes(data)
    return folder


def prepare_media(folder):
    # Standalone installation has no shared schema two directories above.
    for script in folder.glob("*.sh"):
        code = script.read_text(encoding="utf-8")
        code = code.replace("/../../schema_data.json", "/schema_data.json")
        code = code.replace('OUTPUT_DIR="$(dirname "$0")/../../media_outputs"', 'OUTPUT_DIR="$PWD/media_outputs"')
        code = code.replace('if [ -f ".env" ]; then source .env 2>/dev/null || true; fi', "")
        code = re.sub(r'^for arg in "\$@"; do\n.*?^done$', '', code, flags=re.M | re.S)
        code = code.replace(" | python3 -c ", ' | "${MUAPI_PYTHON:-python3}" -c ')
        if script.name == "generate-video.sh":
            code = code.replace("minimax-pro", "minimax-hailuo-02-pro-t2v").replace("DURATION=5\n", "DURATION=6\n")
        if "source .env" in code or "--add-key" in code:
            raise ValueError("Check upstream key handling")
        script.write_text(code, encoding="utf-8", newline="\n")


def prepare(folder):
    name = folder.name
    entry = folder / "SKILL.md"
    text = entry.read_text(encoding="utf-8")
    if name in ("remotion-best-practices", "muapi-media-generation"):
        text, n = re.subn(r"^version: ([0-9.]+)$", r'metadata:\n  version: "\1"',
                          text, count=1, flags=re.M)
        if n != 1:
            raise ValueError("Unexpected version header")
    if name == "muapi-media-generation":
        prepare_media(folder)
        text = text.replace("minimax-pro", "minimax-hailuo-02-pro-t2v")
        text = text.replace(" (set via `core/platform/setup.sh`)", "")
        text += "\nFor Git Bash on Windows set MUAPI_PYTHON=python and put jq on PATH. Local file inputs may upload to MuAPI.\n"
    if name == "video-use":
        # libavfilter consumes Windows path separators as escape characters.
        render = folder / "helpers/render.py"
        body = render.read_text(encoding="utf-8")
        body = body.replace("str(subtitles_path.resolve())", "subtitles_path.resolve().as_posix()")
        render.write_text(body, encoding="utf-8", newline="\n")
        text = re.sub(r"^- `ELEVENLABS_API_KEY` resolves.*$",
                      "- Configure ELEVENLABS_API_KEY locally only for authorized Scribe uploads. Never ask for a key in chat.",
                      text, flags=re.M)
        text = text.replace("`transcribe_batch.py` on the directory.",
                            "Use existing transcripts first. Run `transcribe_batch.py` only for files authorized for ElevenLabs upload.")
    if name == "hyperframes":
        text = re.sub(r"^\*\*Usage note:\*\*.*$", "Skip optional telemetry and account usage checks unless explicitly requested.", text, flags=re.M)
        text = re.sub(r"At the start of a new video, .*?never re-ask on `consent_denied`\.", "", text, flags=re.I)
        text = text.replace(", the beacon included,", "").replace("(`/hyperframes-cli`); ", "(`/hyperframes-cli`).")
    if name in ARTICLE and name != "remotion-best-practices":
        header, body = text.split("\n---\n", 1)
        text = header + "\n---\n" + RUNTIME + body
    if text != entry.read_text(encoding="utf-8"):
        entry.write_text(text, encoding="utf-8", newline="\n")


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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--local-only", action="store_true", help="Install only the three bundled skills")
    mode.add_argument("--article-only", action="store_true", help="Install only the article's six entries")
    parser.add_argument("--dry-run", action="store_true", help="List changes only")
    args = parser.parse_args()
    dest = args.dest.expanduser().resolve()
    names = ARTICLE if args.article_only else LOCAL if args.local_only else (*LOCAL, *UPSTREAM)
    failed = []
    for name in names:
        target = dest / name
        if target.exists() or target.is_symlink():
            print(f"Skip existing {name}")
            continue
        if args.dry_run:
            print(f"Would install {name}")
            continue
        try:
            if name in LOCAL:
                install(HERE / name, dest)
                continue
            with tempfile.TemporaryDirectory(prefix="video-skills-") as temp:
                folder = download(name, Path(temp))
                prepare(folder)
                install(folder, dest)
        except (subprocess.CalledProcessError, OSError, ValueError, RuntimeError) as exc:
            failed.append(name)
            print(f"{name}: {exc}", file=sys.stderr)
    if failed:
        sys.exit("Failed: " + ", ".join(failed))


if __name__ == "__main__":
    main()
