"""Query the local plan without network access."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/harness"))
from planning import main

if __name__ == "__main__":
    raise SystemExit(main(ROOT))
