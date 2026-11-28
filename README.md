# Directory Jump

Directory Jump learns the folders you visit and finds a match from a short query. It combines shell integration with an ordinary local history file, so it works without an account or network connection. The project is derived from [autojump](https://github.com/wting/autojump).

![Directory Jump resolving a project from a short terminal query](docs/screenshots/terminal.png)

## Quick start

Use Python 3.10 or later. From the checked-out repository:

```sh
python -m pip install .
directory-jump --add "$PWD"
directory-jump --stat
directory-jump project
```

For PowerShell, add the current path with `directory-jump --add (Get-Location).Path`. The standalone command prints the matching path. Shell integration lets the `j` function change the directory of the calling shell.

## Bash and Zsh integration

Load the integration script from your clone:

```sh
source /path/to/directory-jump/bin/autojump.bash
```

Zsh users can source `bin/autojump.zsh` instead. Add the relevant line to your shell startup file for automatic tracking. Visit a project with `cd`, then use `j project` to go back.

| Command | Purpose |
| --- | --- |
| `directory-jump --add PATH` | Add a directory or increase its weight. |
| `directory-jump QUERY` | Print a matching directory. |
| `directory-jump --stat` | Show the local history and directory weights. |
| `directory-jump --purge` | Remove paths that no longer exist. |

## History behavior

Directory Jump serializes simultaneous writes, atomically replaces the history file and falls back to a readable backup when the primary data is unusable. It reuses the standard autojump history location. Search ranks consecutive, fuzzy and partial matches and returns each directory once in completion results.

This release addresses history loss, packaged import failures, duplicate completions and Windows path matching. [Upstream history issue](https://github.com/wting/autojump/issues/391) · [Upstream completion issue](https://github.com/wting/autojump/issues/348)

## Development

```sh
python -m pip install . pytest mock
python -m pytest -q tests/unit
```

The CLI and ranking logic are in `bin/`. The regression tests exercise concurrent updates, backup recovery and matching.

Directory Jump is distributed under GPL-3.0-or-later. [License](LICENSE) · [Upstream authors](AUTHORS)
