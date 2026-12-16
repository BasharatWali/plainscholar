#!/usr/bin/env python3
"""Copy the plainscholar skill to where a coding agent looks for skills.

python3 install.py claude                     install for your user account
python3 install.py codex cursor               several tools at once
python3 install.py claude --project ~/mysite  install inside one project
python3 install.py claude --uninstall         remove it again

Add --dry-run to see the folders without changing anything.
"""
import argparse
import shutil
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "skills" / "plainscholar"

# tool: (user folder, project folder)
TOOLS = {
    "claude": ("~/.claude/skills", ".claude/skills"),
    "codex": ("~/.agents/skills", ".agents/skills"),
    "cursor": ("~/.agents/skills", ".agents/skills"),
    "gemini": ("~/.agents/skills", ".agents/skills"),
    "copilot": ("~/.copilot/skills", ".github/skills"),
    "opencode": ("~/.config/opencode/skills", ".opencode/skills"),
    "windsurf": ("~/.codeium/windsurf/skills", ".windsurf/skills"),
}


def is_ours(folder):
    skill = folder / "SKILL.md"
    return skill.is_file() and "\nname: plainscholar\n" in skill.read_text(encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tools", nargs="+", choices=sorted(TOOLS), metavar="tool", help=", ".join(sorted(TOOLS)))
    parser.add_argument("--project", type=Path, help="install inside this project folder")
    parser.add_argument("--uninstall", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.project and not args.project.expanduser().is_dir():
        sys.exit(f"No such folder: {args.project}")

    targets = {}
    for tool in args.tools:
        user, project = TOOLS[tool]
        base = args.project.expanduser().resolve() / project if args.project else Path(user).expanduser()
        targets.setdefault(base / "plainscholar", []).append(tool)

    for target, tools in targets.items():
        label = f"{target} ({', '.join(tools)})"
        present = target.exists() or target.is_symlink()
        if present and (target.is_symlink() or not is_ours(target)):
            sys.exit(f"{target} is a link or isn't a plainscholar install. Move it away first.")
        if args.uninstall and not present:
            print(f"not installed: {label}")
            continue
        action = "remove" if args.uninstall else "update" if present else "install"
        if args.dry_run:
            print(f"would {action}: {label}")
            continue
        if present:
            shutil.rmtree(target)
        if not args.uninstall:
            shutil.copytree(SOURCE, target, ignore=shutil.ignore_patterns("__pycache__"))
        print(f"{action}: {label}")


if __name__ == "__main__":
    main()
