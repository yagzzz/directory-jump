# Directory Jump

Directory Jump finds frequently used folders from a local history. It is a GPL-3.0-or-later fork of [autojump](https://github.com/wting/autojump) for Python 3.10 and newer.

## Install and try

```sh
python -m pip install .
directory-jump --add "$PWD"
directory-jump --stat
directory-jump project
```

The examples use a POSIX shell. In PowerShell, use `directory-jump --add (Get-Location).Path`. The standalone command prints a matched path. Shell integration is needed to change the calling shell's directory.

### Track visits in Bash or Zsh

Run these in a shell or put them in its startup file:

```sh
# Bash
source /path/to/directory-jump/bin/autojump.bash
# Zsh
source /path/to/directory-jump/bin/autojump.zsh
```

Open a project with `cd` once. Next time, use `j project` to jump back. Existing autojump history stays in its original location.

## Changes from upstream

- Serialize concurrent history updates and replace the history file atomically.
- Recover a damaged history file from a readable backup and preserve valid rows from partially damaged files.
- Deduplicate results across matching methods and handle stale completion selections.
- Install from a Python wheel even when the shell integration is absent.

See upstream reports [#391](https://github.com/wting/autojump/issues/391), [#593](https://github.com/wting/autojump/issues/593), [#642](https://github.com/wting/autojump/issues/642), [#348](https://github.com/wting/autojump/issues/348) and [#488](https://github.com/wting/autojump/issues/488).

Directory paths are stored locally. See [LICENSE](LICENSE) and [AUTHORS](AUTHORS) for the original license and contributors.

Source baseline: [ee21082751da](https://github.com/wting/autojump/commit/ee21082751da).
