"""Tests for failure reporting and the destination-overlap guard."""

import runpy

import pytest

from ap_move_light_to_data import move_lights_to_data


def _run(source, dest):
    return move_lights_to_data.process_light_directories(
        str(source), str(dest), ".*", dry_run=True, quiet=True
    )


@pytest.mark.parametrize("dest_rel", ["", "20_Data"])
def test_dest_inside_or_equal_source_is_rejected(tmp_path, mocker, dest_rel):
    source = tmp_path / "source"
    source.mkdir()
    get_metadata = mocker.patch("ap_common.get_metadata")

    results = _run(source, source / dest_rel)

    assert results["errors"] == 1
    get_metadata.assert_not_called()


def test_sibling_dest_is_accepted(tmp_path, mocker):
    source = tmp_path / "source"
    source.mkdir()
    mocker.patch("ap_common.get_metadata", return_value={})

    assert _run(source, tmp_path / "dest")["errors"] == 0


def test_module_entry_propagates_exit_code(tmp_path, mocker):
    mocker.patch("sys.argv", ["prog", str(tmp_path / "nope"), str(tmp_path / "d")])

    with pytest.raises(SystemExit) as exc:
        runpy.run_module("ap_move_light_to_data", run_name="__main__")

    assert exc.value.code != 0
