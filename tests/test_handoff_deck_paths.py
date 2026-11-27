from pathlib import Path
import subprocess
import sys

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "examples/donjon_openmc2donjon/handoff_deck.py"


def render(template, output, data_dir, target, replacement):
    return subprocess.run(
        [sys.executable, str(SCRIPT), template, output, data_dir, target, replacement],
        text=True,
        capture_output=True,
    )


@pytest.mark.parametrize("use_archived_path", [True, False])
def test_render_relocated_input_keeps_custom_file(tmp_path, use_archived_path):
    data_dir = tmp_path / "current" / "Donjon/data/openmc2donjon"
    input_root = Path("/archive/Donjon/data/openmc2donjon") if use_archived_path else data_dir
    target = Path("subdir/example.mco")
    custom = tmp_path / "other" / target
    template = tmp_path / "template.x2m"
    output = tmp_path / "generated.x2m"
    new_path = tmp_path / "rebound.mco"
    new_path.write_text("test payload")
    original = f"""SEQ_ASCII A B :: FILE '{input_root / target}' "{custom}" ;
* Unused declaration :: FILE '{input_root / target}' ;
ECHO 'expected {input_root / target}' ;
"""
    template.write_text(original)

    result = render(template, output, data_dir, target, new_path)

    assert result.returncode == 0, result.stderr
    assert output.read_text() == original.replace(f"'{input_root / target}'", f"'{new_path}'", 1)
    assert Path(output.read_text().split("'")[1]).read_text() == "test payload"
    assert template.read_text() == original


@pytest.mark.parametrize(
    "references",
    [
        ["/unrelated/example.mco"],
        ["/old/Donjon/data/openmc2donjon/example.mco", "/other/Donjon/data/openmc2donjon/example.mco"],
    ],
)
def test_missing_or_ambiguous_input_leaves_output_untouched(tmp_path, references):
    template = tmp_path / "template.x2m"
    template.write_text("".join(f"SEQ_ASCII A :: FILE '{path}' ;\n" for path in references))
    output = tmp_path / "existing.x2m"
    output.write_text("preserved")

    result = render(template, output, tmp_path / "data", "example.mco", "/tmp/replacement.mco")

    assert result.returncode != 0
    assert "expected one FILE input" in result.stderr
    assert output.read_text() == "preserved"
