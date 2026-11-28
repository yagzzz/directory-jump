#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import print_function

import errno
import os
from collections import namedtuple
from contextlib import contextmanager
from math import isfinite
from tempfile import NamedTemporaryFile
from time import monotonic, sleep, time

from autojump_utils import create_dir
from autojump_utils import is_osx


BACKUP_THRESHOLD = 24 * 60 * 60
Entry = namedtuple('Entry', ['path', 'weight'])


def dictify(entries):
    """
    Converts a list of entries into a dictionary where
        key = path
        value = weight
    """
    result = {}
    for entry in entries:
        result[entry.path] = entry.weight
    return result


def entriefy(data):
    """Converts a dictionary into an iterator of entries."""
    return (Entry(path, weight) for path, weight in data.items())


def _read_data(path):
    entries = {}
    invalid = False
    with open(path, "r", encoding="utf-8") as source:
        for line in source:
            try:
                weight, directory = line.rstrip("\r\n").split("\t", 1)
                value = float(weight)
                if not directory or not isfinite(value) or value < 0:
                    raise ValueError("Invalid directory record")
            except ValueError:
                invalid = True
            else:
                entries[directory] = value
    if invalid and not entries:
        raise ValueError("No usable directory records")
    return entries


def load(config):
    """Read the primary data or fall back to the last readable backup."""
    paths = [config["data_path"], config["backup_path"]]
    if is_osx():
        old_location = os.path.expanduser("~/.local/share/autojump")
        paths.extend(os.path.join(old_location, name) for name in ("autojump.txt", "autojump.txt.bak"))
    for path in paths:
        try:
            return _read_data(path)
        except (FileNotFoundError, UnicodeError, ValueError):
            continue
    return {}


def migrate_osx_xdg_data(config):
    """Import the older macOS location without replacing an existing database."""
    if not is_osx():
        return
    previous = os.path.expanduser("~/.local/share/autojump")
    for name, destination in (
        ("autojump.txt", config["data_path"]),
        ("autojump.txt.bak", config["backup_path"]),
    ):
        if not os.path.exists(destination):
            try:
                _replace_data(destination, _read_data(os.path.join(previous, name)))
            except (FileNotFoundError, UnicodeError, ValueError):
                pass


@contextmanager
def write_lock(config):
    """Serialize appends, purges and weight changes across shell sessions."""
    data_path = config["data_path"]
    create_dir(os.path.dirname(data_path))
    with open(data_path + ".lock", "a+b") as lock:
        if os.name == "nt":
            import msvcrt
            deadline = monotonic() + 5
            while True:
                lock.seek(0)
                try:
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError as exc:
                    if exc.errno not in (errno.EACCES, errno.EAGAIN) or monotonic() >= deadline:
                        raise
                    sleep(0.02)
        else:
            import fcntl
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            migrate_osx_xdg_data(config)
            yield
        finally:
            if os.name == "nt":
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def _replace_data(destination, data):
    """Commit a complete file after flushing it to disk."""
    directory = os.path.dirname(destination)
    create_dir(directory)
    temporary = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=directory, delete=False
        ) as handle:
            temporary = handle.name
            for path, weight in data.items():
                if "\n" in path or "\r" in path:
                    continue
                handle.write(f"{weight}\t{path}\n")
            handle.flush()
            os.fsync(handle.fileno())
        deadline = monotonic() + 2
        while True:
            try:
                os.replace(temporary, destination)
                break
            except PermissionError as exc:
                # A Windows reader can briefly hold the destination open.
                if getattr(exc, "winerror", None) not in (5, 32) or monotonic() >= deadline:
                    raise
                sleep(0.02)
        temporary = None
    finally:
        if temporary is not None:
            os.unlink(temporary)


def save(config, data):
    """Replace the current database and refresh its backup periodically."""
    _replace_data(config["data_path"], data)
    backup = config["backup_path"]
    if not os.path.exists(backup) or time() - os.path.getmtime(backup) > BACKUP_THRESHOLD:
        _replace_data(backup, data)
