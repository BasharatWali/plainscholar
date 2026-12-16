#!/usr/bin/env python3
"""Build the ZIP files for web chats into dist/.

python3 build_packages.py           write both files
python3 build_packages.py --check   only say whether they are up to date

plainscholar-skill.zip   one folder with the skill, for "upload a skill"
plainscholar-plugin.zip  the plugin files, for "upload a plugin"

claude.ai accepts descriptions of at most 200 characters, so both packages get
the short one below in place of the long one in SKILL.md.
"""
import io
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = "plainscholar"
SHORT = ("Edits papers, theses, reports, READMEs and docs to read like careful human work, with every claim "
         "and citation intact. Use to write, polish, humanize or check academic and technical text.")
PLUGIN_FILES = ["plugin.json", ".claude-plugin/plugin.json", "README.md", "LICENSE", "LICENSE-CC-BY-SA-4.0.txt", "NOTICE"]


def skill_files():
    folder = ROOT / "skills" / NAME
    for path in sorted(folder.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            data = path.read_bytes()
            if path.name == "SKILL.md":
                text, count = re.subn(r"^description: .*$", "description: " + SHORT, data.decode("utf-8"), count=1, flags=re.M)
                if not count:
                    sys.exit("SKILL.md has no description line")
                data = text.encode("utf-8")
            yield path.relative_to(folder).as_posix(), data


def pack(entries):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in entries:
            # a fixed date keeps the file the same until its contents change
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)
    return buffer.getvalue()


def packages():
    licenses = [(f, (ROOT / f).read_bytes()) for f in ("LICENSE", "LICENSE-CC-BY-SA-4.0.txt", "NOTICE")]
    skill = [(f"{NAME}/{f}", d) for f, d in list(skill_files()) + licenses]
    plugin = [(f, (ROOT / f).read_bytes()) for f in PLUGIN_FILES]
    plugin += [(f"skills/{NAME}/{f}", d) for f, d in skill_files()]
    return {f"{NAME}-skill.zip": pack(skill), f"{NAME}-plugin.zip": pack(plugin)}


def contents(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return {name: archive.read(name) for name in archive.namelist()}


def main():
    if len(SHORT) > 200:
        sys.exit(f"The short description has {len(SHORT)} characters; the limit is 200")
    old = False
    for name, data in packages().items():
        target = ROOT / "dist" / name
        if "--check" in sys.argv[1:]:
            same = target.is_file() and contents(target.read_bytes()) == contents(data)
            old |= not same
            print(f"{'up to date' if same else 'out of date'}: dist/{name}")
        else:
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(data)
            print(f"wrote dist/{name} ({len(data) // 1024} KB)")
    return 1 if old else 0


if __name__ == "__main__":
    sys.exit(main())
