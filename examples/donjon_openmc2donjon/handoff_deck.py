"""Rebind a quoted DONJON FILE input when a handoff workspace moves."""

from __future__ import annotations

import argparse
from pathlib import Path
import re


_LITERAL = re.compile(r"""(?:'[^'\r\n]*'|"[^"\r\n]*")""")
# Skip quoted prose and CLE-2000 comments while locating FILE declarations.
_TOKENS = re.compile(
    rf"(?P<files>::\s*FILE(?:\s+{_LITERAL.pattern})+)"
    rf"|^[ \t]*\*[^\r\n]*|\(\*.*?\*\)|{_LITERAL.pattern}",
    re.IGNORECASE | re.MULTILINE | re.DOTALL,
)


def deck_file_literals(text: str) -> set[str]:
    return {
        match[0][1:-1]
        for clause in _TOKENS.finditer(text)
        if clause["files"]
        for match in _LITERAL.finditer(clause[0])
    }


def data_relative_path(literal: str, data_dir: Path) -> Path | None:
    path = Path(literal)
    if not path.is_absolute() or ".." in path.parts:
        return None
    if path.is_relative_to(data_dir):
        return path.relative_to(data_dir)
    # Archived templates retain their original DRAGON checkout prefix.
    _, marker, relative = literal.rpartition("/Donjon/data/openmc2donjon/")
    return Path(relative) if marker and relative else None


def replace_deck_input(text: str, data_dir: Path, target: Path, replacement: str) -> str:
    target = data_dir / target
    literals = deck_file_literals(text)
    source = str(target)
    if source not in literals:
        matches = set()
        if target.is_relative_to(data_dir):
            relative = target.relative_to(data_dir)
            matches = {p for p in literals if data_relative_path(p, data_dir) == relative}
        if len(matches) != 1:
            raise ValueError(f"expected one FILE input for {target}, found {sorted(matches)}")
        source = matches.pop()

    def replace_literal(match: re.Match[str]) -> str:
        token = match[0]
        return token[0] + replacement + token[-1] if token[1:-1] == source else token

    return _TOKENS.sub(
        lambda token: _LITERAL.sub(replace_literal, token[0]) if token["files"] else token[0], text
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("data_dir", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("replacement")
    args = parser.parse_args()
    text = args.source.read_text(encoding="utf-8")
    rendered = replace_deck_input(text, args.data_dir, args.target, args.replacement)
    args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
