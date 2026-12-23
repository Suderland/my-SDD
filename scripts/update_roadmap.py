"""Regenerate the board using project-owned plan and state."""
from project import ROOT, main

if __name__ == "__main__":
    raise SystemExit(main(ROOT, ["update"]))
