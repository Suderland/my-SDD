"""Read-only report preflight. The Harness gate executes checks separately."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "harness"))
from config import load
from validator import feature_state
from review import review
from common import HarnessError

if __name__ == "__main__":
    try:
        root = Path.cwd().resolve()
        feature, rid = sys.argv[1:]
        folder, _, _, info = feature_state(root, feature, rid)
        result = review(folder, rid, info["workflow"], load(root))
        print(result or "No applicable controls recorded")
    except (HarnessError, ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(str(exc))
