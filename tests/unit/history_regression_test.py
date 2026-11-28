import math
import os
from pathlib import Path
import subprocess
import sys

import pytest

from autojump_data import Entry, load, save, write_lock
from directory_jump import find_matches


def paths(tmp_path):
    return {
        "data_path": str(tmp_path / "autojump.txt"),
        "backup_path": str(tmp_path / "autojump.txt.bak"),
    }


def test_corrupt_or_missing_primary_recovers_backup(tmp_path):
    config = paths(tmp_path)
    primary = Path(config["data_path"])
    backup = Path(config["backup_path"])
    backup.write_text("10.0\t/restored directory \n", encoding="utf-8")
    for broken in (None, "nan\t/corrupt\n", "a damaged line\n"):
        if broken is not None:
            primary.write_text(broken, encoding="utf-8")
        assert load(config) == {"/restored directory ": 10.0}
    primary.write_text("broken\n4.0\t/valid\tpath \n", encoding="utf-8")
    assert load(config) == {"/valid\tpath ": 4.0}
    primary.write_text("", encoding="utf-8")
    assert load(config) == {}


def test_failed_replace_keeps_existing_data(tmp_path, monkeypatch):
    config = paths(tmp_path)
    with write_lock(config):
        save(config, {"/prior": 10})
    def reject(source, destination):
        raise OSError("replace interrupted")
    monkeypatch.setattr(os, "replace", reject)
    with write_lock(config), pytest.raises(OSError):
        save(config, {"/new": 10})
    assert load(config) == {"/prior": 10}
    assert {path.suffix for path in tmp_path.iterdir()} == {".txt", ".bak", ".lock"}


def test_concurrent_commands_keep_every_update(tmp_path):
    root = Path(__file__).resolve().parents[2]
    directory = tmp_path / "Visited folder"
    directory.mkdir()
    env = {**os.environ, "APPDATA": str(tmp_path), "XDG_DATA_HOME": str(tmp_path),
           "HOME": str(tmp_path), "PYTHONUTF8": "1"}
    cli = [sys.executable, str(root / "bin/autojump")]
    processes = [subprocess.Popen([*cli, "--add", str(directory)], env=env) for _ in range(14)]
    assert all(process.wait(timeout=12) == 0 for process in processes)
    data_home = tmp_path / "Library" if sys.platform == "darwin" else tmp_path
    expected = 10 * math.sqrt(len(processes))
    assert load(paths(data_home / "autojump"))[str(directory)] == pytest.approx(expected)


def test_ranking_deduplicates_matching_methods():
    entry = Entry(os.path.join("archive", "project"), 10)
    assert list(find_matches([entry], ["project"], check_entries=False)) == [entry]
