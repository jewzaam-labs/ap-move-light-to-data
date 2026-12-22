"""Tests for dry-run output and the quiet-mode skip log."""

import logging

from ap_move_light_to_data import move_lights_to_data


def _run(tmp_path, mocker, *, quiet):
    source = tmp_path / "source"
    source.mkdir()
    light_dir = str(source / "M31" / "accept")
    mocker.patch("ap_common.get_metadata", return_value={})
    mocker.patch(
        "ap_move_light_to_data.move_lights_to_data.find_all_light_directories",
        return_value=[light_dir],
    )
    mocker.patch(
        "ap_move_light_to_data.move_lights_to_data.check_light_directories",
        return_value={
            light_dir: {
                "is_complete": False,
                "missing": ["flats"],
                "calibration_files": set(),
            }
        },
    )
    return move_lights_to_data.process_light_directories(
        str(source), str(tmp_path / "dest"), ".*", dry_run=True, quiet=quiet
    )


def test_dry_run_summary_printed_even_when_quiet(tmp_path, mocker, capsys):
    _run(tmp_path, mocker, quiet=True)

    assert "DRY RUN: Would move" in capsys.readouterr().out


def test_skipped_directories_logged_even_when_quiet(tmp_path, mocker, caplog):
    with caplog.at_level(logging.INFO):
        _run(tmp_path, mocker, quiet=True)

    assert "missing: flats" in caplog.text
