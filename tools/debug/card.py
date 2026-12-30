"""Run emu.py in the PlayStation BIOS memory card manager, with no disc."""
import sys
from pathlib import Path
from subprocess import Popen
from unittest.mock import patch

sys.path.append(str(Path(__file__).resolve().parents[1]))
from skill import SCRIPTS

sys.path.append(SCRIPTS)
import emu


def bios_command(cmd, *args, **kwargs):
    # emu.py uses the CUE to select the PS1 driver and always enables
    # fast boot. Keep its slots and isolated save copy, but leave the tray empty.
    if isinstance(cmd, list) and "-loadiso" in cmd:
        i = cmd.index("-loadiso")
        cmd = ["-no-fastboot" if arg == "-fastboot" else arg for arg in cmd[:i]] + cmd[i+2:]
    return Popen(cmd, *args, **kwargs)


if __name__ == "__main__":
    with patch.object(emu.subprocess, "Popen", bios_command):
        sys.exit(emu.main())
