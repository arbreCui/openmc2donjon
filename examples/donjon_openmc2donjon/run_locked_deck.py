"""Run a locked example deck with its library inputs from the current installation."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from handoff_deck import data_relative_path, deck_file_literals, replace_deck_input


def run_locked_deck(donjon_dir: Path, deck: Path) -> None:
    donjon_dir = donjon_dir.resolve()
    data_root = donjon_dir / "data"
    library_dir = data_root / "openmc2donjon"
    source = data_root / deck
    text = source.read_text(encoding="utf-8")
    # CLE-2000 reads fixed-width lines. A short alias works with long install paths.
    with TemporaryDirectory(prefix="o2d-", dir="/tmp") as aliases:
        for index, literal in enumerate(sorted(deck_file_literals(text))):
            declared = Path(literal)
            if not declared.is_absolute() or declared.suffix != ".mco":
                continue
            if declared.is_file():
                source_library = declared
            else:
                relative = data_relative_path(literal, library_dir)
                if relative is None:
                    continue
                source_library = library_dir / relative
            alias = Path(aliases) / f"{index}.mco"
            alias.symlink_to(source_library.resolve(strict=True))
            text = replace_deck_input(text, library_dir, declared, str(alias))

        # Keep the basename for rdonjon's listing and per-case hooks.
        with TemporaryDirectory(prefix="o2d-", dir=data_root) as stage:
            staged = Path(stage) / source.name
            staged.write_text(text, encoding="utf-8")
            subprocess.run(
                ["./rdonjon", "-q", str(staged.relative_to(data_root))],
                cwd=donjon_dir,
                check=True,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("donjon_dir", type=Path, help="DONJON directory containing rdonjon")
    parser.add_argument("deck", type=Path, help="deck path relative to the DONJON data directory")
    args = parser.parse_args()
    run_locked_deck(args.donjon_dir, args.deck)
