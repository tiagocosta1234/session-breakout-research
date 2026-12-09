import sys
from pathlib import Path

# lets `pytest` from the repo root find this study's own package (src/sbs)
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
