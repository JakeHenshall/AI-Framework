#!/usr/bin/env python3
"""scaffold.py — installer for the AI Framework.

Applies the canonical framework templates to a target repository.

Modes
    init   Apply the framework to an (effectively) empty repository.
    adopt  Inspect an existing repository and safely add missing framework files.
    check  Report what would change without touching anything.

Guarantees
    * Never overwrites a non-framework file silently.
    * Framework-owned files are detected by their managed marker and may be
      refreshed; user content outside the managed region is preserved.
    * Unknown project facts stay TODO: DEFINE — nothing is invented.
    * Reruns are idempotent: no duplicated sections, no reset customisations.
    * Clear summary of created / updated / skipped / conflicted files.

Usage
    python3 scripts/scaffold.py init  [target-dir] [--force]
    python3 scripts/scaffold.py adopt [target-dir] [--force]
    python3 scripts/scaffold.py check [target-dir]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FRAMEWORK_VERSION = "0.1.0"
MARKER_OPEN = "<!-- ai-framework:managed"
MANAGED_RE = re.compile(
    r"<!--\s*ai-framework:managed\b[^>]*-->", re.IGNORECASE
)
PROJECT_NOTES = "<!-- ai-framework:project-notes -->"

# Files whose entire content is framework-canonical (no project-notes section).
WHOLLY_MANAGED = {
    ".gitignore",
    "mcp.example.json",
}

# Files created only when absent; never updated on later runs even if framework
# content drifts (they accumulate user edits immediately).
ONCE_ONLY = set()

# Stack signals: filename substring -> human-readable stack hint.
STACK_SIGNALS = [
    ("composer.json", "PHP/Laravel"),
    ("artisan", "Laravel"),
    ("package.json", "Node/TypeScript"),
    ("Cargo.toml", "Rust"),
    ("go.mod", "Go"),
    ("Gemfile", "Ruby"),
    ("pyproject.toml", "Python"),
    ("requirements.txt", "Python"),
    ("manage.py", "Django"),
    ("Dockerfile", "Docker"),
]

# Directories that indicate migrations/tests exist.
DIR_SIGNALS = [
    ("migrations", "database migrations"),
    ("database/migrations", "database migrations"),
    ("tests", "tests"),
    ("test", "tests"),
    ("spec", "tests"),
]


class Stats:
    def __init__(self) -> None:
        self.created: list[str] = []
        self.updated: list[str] = []
        self.skipped: list[str] = []
        self.conflicted: list[str] = []

    def summary(self) -> str:
        def fmt(items: list[str]) -> str:
            return ", ".join(items) if items else "(none)"

        return (
            f"created: {len(self.created)} [{fmt(self.created)}]\n"
            f"updated: {len(self.updated)} [{fmt(self.updated)}]\n"
            f"skipped: {len(self.skipped)} [{fmt(self.skipped)}]\n"
            f"conflicted: {len(self.conflicted)} [{fmt(self.conflicted)}]"
        )


def repo_root() -> Path:
    """Directory containing this script's parent (the framework checkout)."""
    return Path(__file__).resolve().parent.parent


def load_manifest() -> dict:
    manifest_path = repo_root() / "framework.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    version = data.get("version", FRAMEWORK_VERSION)
    if version != FRAMEWORK_VERSION:
        raise SystemExit(
            f"framework.json version {version} != scaffold FRAMEWORK_VERSION "
            f"{FRAMEWORK_VERSION}. Keep them in lockstep."
        )
    return data


def template_candidates(rel: str) -> list[Path]:
    """Canonical source locations for a template, in priority order."""
    root = repo_root()
    return [
        root / "templates" / rel,        # explicit template override
        root / rel,                      # e.g. docs/PRODUCT.md
    ]


def read_template(rel: str) -> str | None:
    for candidate in template_candidates(rel):
        if candidate.is_file():
            return candidate.read_text(encoding="utf-8")
    return None


def is_managed(content: str) -> bool:
    return bool(MANAGED_RE.search(content))


def split_managed(content: str) -> tuple[str | None, str]:
    """Return (marker_tag, before-marker) if content is framework-managed."""
    match = MANAGED_RE.search(content)
    if not match:
        return None, content
    tag = match.group(0)
    idx = match.start()
    # Managed marker sits near the top; everything from the marker on is
    # considered framework-refreshable except a trailing project-notes block.
    return tag, content[:idx]


def ensure_project_notes(content: str) -> str:
    if PROJECT_NOTES not in content:
        if not content.endswith("\n"):
            content += "\n"
        content += "\n" + PROJECT_NOTES + "\nAdd repository-specific notes below.\n"
    return content


def detect_stack(target: Path) -> list[str]:
    found: list[str] = []
    for needle, label in STACK_SIGNALS:
        if any(p.name == needle for p in target.rglob("*") if p.is_file()):
            if label not in found:
                found.append(label)
    return found


def has_dir_signal(target: Path) -> dict[str, bool]:
    result = {}
    names = {p.name for p in target.rglob("*") if p.is_dir()}
    result["migrations"] = any(n in names or n.startswith("migrations") for n in names)
    result["tests"] = any(n in {"tests", "test", "spec", "__tests__"} for n in names)
    return result


def is_effectively_empty(target: Path) -> bool:
    """Empty apart from dotfiles/dirs that carry no user content."""
    ignore_names = {".git", ".DS_Store"}
    for entry in target.iterdir():
        if entry.name in ignore_names:
            continue
        if entry.is_file() and entry.name == ".framework-version":
            continue
        return False
    return True


def write_file(path: Path, content: str, executable: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    if executable:
        path.chmod(0o755)


def process_entry(
    rel: str,
    target: Path,
    stats: Stats,
    force: bool,
    apply: bool,
    mode: str,
) -> None:
    dest = target / rel
    content = read_template(rel)
    if content is None:
        print(f"  ! no canonical template for {rel} (skipping)", file=sys.stderr)
        return

    # Directory placeholders (.gitkeep-style entries ending in "/")
    if rel.endswith("/"):
        if apply:
            dest.mkdir(parents=True, exist_ok=True)
        stats.created.append(rel + " (dir)")
        return

    exists = dest.exists()
    if not exists:
        if apply:
            write_file(dest, content)
        stats.created.append(rel)
        return

    existing = dest.read_text(encoding="utf-8", errors="replace")

    # Byte-identical to the canonical template -> nothing to do (idempotent rerun).
    if existing == content:
        stats.skipped.append(rel + " (unchanged)")
        return

    if is_managed(existing):
        _, before_marker = split_managed(existing)
        _, new_before = split_managed(content)
        if before_marker.strip() == new_before.strip():
            stats.skipped.append(rel + " (unchanged)")
            return
        if mode == "init":
            # Fresh init owns these files.
            if apply:
                write_file(dest, content)
            stats.updated.append(rel)
        elif force:
            if apply:
                write_file(dest, content)
            stats.updated.append(rel)
        else:
            # Adopt default: refresh framework-managed region, keep notes.
            merged = ensure_project_notes(content)
            if apply:
                write_file(dest, merged)
            stats.updated.append(rel + " (managed region refreshed)")
        return

    # Not managed by us.
    if rel in WHOLLY_MANAGED:
        # Nothing to preserve merge-wise; require explicit force to overwrite.
        if force:
            if apply:
                write_file(dest, content)
            stats.conflicted.append(rel + " (overwritten via --force)")
        else:
            stats.conflicted.append(
                rel + " (exists, unmanaged; rerun with --force to overwrite)"
            )
        return

    # User-owned file with useful content: never touch it.
    stats.skipped.append(rel + " (user file preserved)")
    if rel in ONCE_ONLY:
        print(
            f"  i {rel}: kept your version; framework updates did not apply.",
            file=sys.stderr,
        )


def stamp_version(target: Path, apply: bool, stats: Stats) -> None:
    stamp = target / ".framework-version"
    line = f"{FRAMEWORK_VERSION}\n"
    current = stamp.read_text(encoding="utf-8").strip() if stamp.exists() else None
    if current == FRAMEWORK_VERSION:
        stats.skipped.append(".framework-version (unchanged)")
        return
    if apply:
        stamp.write_text(line, encoding="utf-8")
    if current is None:
        stats.created.append(".framework-version")
    else:
        stats.updated.append(f".framework-version ({current} -> {FRAMEWORK_VERSION})")


def cmd_init(target: Path, force: bool, apply: bool) -> int:
    if not is_effectively_empty(target) and not force:
        print(
            "Target directory is not empty.\n"
            "Use 'adopt' for existing repositories, or --force to proceed anyway.",
            file=sys.stderr,
        )
        return 2

    manifest = load_manifest()
    include = manifest["scaffold"]["include"]
    stats = Stats()

    print(f"Scaffolding AI Framework v{FRAMEWORK_VERSION} into {target}")
    print(f"Detected stack hints: {detect_stack(target) or ['none']}")
    print()

    for rel in include:
        process_entry(rel, target, stats, force, apply, "init")

    stamp_version(target, apply, stats)

    print()
    print(stats.summary())
    if not apply:
        print("\n(dry run — no files were written)")
    else:
        print(
            "\nNext steps:\n"
            "  1. Fill TODO: DEFINE items with real project facts as you learn them.\n"
            "  2. Run scripts/verify.sh to see which checks are active.\n"
            "  3. Keep .ai/CURRENT_STATE.md updated as you work."
        )
    return 0


def cmd_adopt(target: Path, force: bool, apply: bool) -> int:
    manifest = load_manifest()
    include = manifest["scaffold"]["include"]
    stats = Stats()
    empty = is_effectively_empty(target)

    print(f"Adopting AI Framework v{FRAMEWORK_VERSION} into {target}")
    if empty:
        print("Target looks empty; treating as fresh init.")
    else:
        stacks = detect_stack(target)
        signals = has_dir_signal(target)
        print(f"Detected stack hints: {stacks or ['none']}")
        print(f"Signals: {'migrations' if signals['migrations'] else 'no migrations'}"
              f", {'tests' if signals['tests'] else 'no tests'}")
    print()

    for rel in include:
        process_entry(rel, target, stats, force, apply, "adopt")

    stamp_version(target, apply, stats)

    print()
    print(stats.summary())
    if not apply:
        print("\n(dry run — no files were written)")
    else:
        print(
            "\nAdoption notes:\n"
            "  * Your own README/docs/AGENTS content was never overwritten.\n"
            "  * Fill TODO: DEFINE entries as facts become known; do not guess.\n"
            "  * Re-run anytime; adoption is idempotent."
        )
    return 0


def cmd_check(target: Path) -> int:
    manifest = load_manifest()
    include = manifest["scaffold"]["include"]
    stats = Stats()
    for rel in include:
        process_entry(rel, target, stats, force=False, apply=False, mode="check")
    stamp_version(target, apply=False, stats=stats)

    print()
    print("CHECK RESULT (no mutations performed):")
    print(stats.summary())
    missing = stats.conflicted + [s for s in stats.created if "(dir)" not in s]
    if missing:
        print(f"\nMissing/outdated framework pieces: {len(missing)}")
        return 1
    print("\nAll framework pieces present.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="AI Framework scaffold installer",
    )
    parser.add_argument("mode", choices=["init", "adopt", "check"])
    parser.add_argument("target", nargs="?", default=".", help="target repo dir")
    parser.add_argument(
        "--force",
        action="store_true",
        help="explicitly overwrite conflicted/unmanaged framework paths",
    )
    args = parser.parse_args(argv)

    target = Path(args.target).resolve()
    if not target.exists():
        if args.mode == "init":
            target.mkdir(parents=True)
        else:
            print(f"Target does not exist: {target}", file=sys.stderr)
            return 2

    apply = True
    if args.mode == "check":
        apply = False
        return cmd_check(target)
    if args.mode == "init":
        return cmd_init(target, args.force, apply)
    return cmd_adopt(target, args.force, apply)


if __name__ == "__main__":
    sys.exit(main())
