"""leakwatch — Memory growth detector. `with leakwatch() as lw:` shows what grew."""
from .watcher import leakwatch, LeakReport
__version__ = "0.1.0"
__all__ = ["leakwatch", "LeakReport"]
