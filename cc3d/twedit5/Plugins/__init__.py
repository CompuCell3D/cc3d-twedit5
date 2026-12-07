import importlib
import os
import subprocess
import sys
import tempfile


def _player_is_importable():
    try:
        importlib.import_module("cc3d.player5")
        return True
    except Exception:
        # When Twedit is run from a source checkout, the local ``cc3d``
        # package can shadow the installed CompuCell3D package. Retry from a
        # neutral working directory so the test reflects the actual runtime
        # environment rather than the checkout layout.
        try:
            result = subprocess.run(
                [sys.executable, "-c", "import cc3d.player5"],
                cwd=tempfile.gettempdir(),
                env=os.environ.copy(),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=15,
                check=False,
            )
        except Exception:
            return False
        return result.returncode == 0


installed_player = _player_is_importable()
