#!/usr/bin/env python3
"""Read-only preflight checks for HarmonyOS PC / 2in1 ArkTS projects."""

import json
import re
import sys
from pathlib import Path


def read_text(path):
    return path.read_text(encoding="utf-8")


def strip_comments(text):
    """Remove comments while preserving line numbers for diagnostics."""
    def preserve_lines(match):
        return "\n" * match.group(0).count("\n")

    without_blocks = re.sub(r"/\*.*?\*/", preserve_lines, text, flags=re.DOTALL)
    return "\n".join(line.split("//", 1)[0] for line in without_blocks.splitlines())


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 check_harmony_pc.py <project-root>")
        return 2

    root = Path(sys.argv[1]).expanduser().resolve()
    errors = []
    warnings = []
    checked_ets = 0

    if not root.is_dir():
        print(f"[ERROR] Project directory does not exist: {root}")
        return 1

    module_path = root / "entry/src/main/module.json5"
    if not module_path.is_file():
        errors.append(f"Missing module config: {module_path}")
    else:
        module_text = read_text(module_path)
        if '"2in1"' not in module_text:
            errors.append('entry module.json5 does not declare "2in1" in deviceTypes')
        if '"supportWindowMode"' not in module_text:
            warnings.append("supportWindowMode is not declared; verify the intended window modes")
        elif '"floating"' not in module_text:
            warnings.append("floating is not enabled; free-window APIs may not behave as expected")

    pages_path = root / "entry/src/main/resources/base/profile/main_pages.json"
    if not pages_path.is_file():
        errors.append(f"Missing page registry: {pages_path}")
    else:
        try:
            pages = json.loads(read_text(pages_path)).get("src", [])
            for route in pages:
                page_path = root / "entry/src/main/ets" / f"{route}.ets"
                if not page_path.is_file():
                    errors.append(f"Registered page is missing: {route} -> {page_path}")
        except (json.JSONDecodeError, AttributeError, TypeError) as exc:
            errors.append(f"Cannot parse {pages_path}: {exc}")

    search_roots = [
        root / "entry/src/main/ets",
        root / "windowkit/src/main/ets",
    ]
    arbitrary_throw = re.compile(r"\bthrow\s+[A-Za-z_$][\w$]*\s*;")
    unsafe_restore = re.compile(r"\b(?:win|mainWindow|child)\.restore\s*\(")

    for search_root in search_roots:
        if not search_root.is_dir():
            continue
        for ets_path in search_root.rglob("*.ets"):
            checked_ets += 1
            relative = ets_path.relative_to(root)
            text = strip_comments(read_text(ets_path))
            for line_number, line in enumerate(text.splitlines(), 1):
                if arbitrary_throw.search(line):
                    errors.append(
                        f"{relative}:{line_number}: possible arkts-limited-throw; "
                        "use 'throw err as Error' or 'throw new Error(...)'"
                    )
                if unsafe_restore.search(line):
                    warnings.append(
                        f"{relative}:{line_number}: restore() does not replace recover() "
                        "when leaving maximize/split mode"
                    )
            if "setWindowLayoutFullScreen" in text and "setWindowDecorVisible" in text:
                warnings.append(
                    f"{relative}: mixes fullscreen layout and floating-window decor APIs; "
                    "verify that they are not used interchangeably"
                )

    for message in errors:
        print(f"[ERROR] {message}")
    for message in warnings:
        print(f"[WARN] {message}")

    print(
        f"[INFO] Checked {checked_ets} ArkTS files; "
        f"{len(errors)} error(s), {len(warnings)} warning(s)."
    )
    if not errors:
        print("[OK] Static preflight passed. DevEco compilation and device testing are still required.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
