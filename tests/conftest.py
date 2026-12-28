import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
BORDERS = ROOT / "data" / "borders" / "india_states_ne50m.geojson"
