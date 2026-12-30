"""Offline review for trusted, local prototypes. Requires Playwright and Chromium."""
import argparse
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("file", type=Path)
parser.add_argument("--baseline", type=Path, help="Directory of approved screenshots")
args = parser.parse_args()
root = Path.cwd().resolve()
file = args.file.resolve(strict=True)
if file.suffix != ".html" or not file.is_relative_to(root / ".agents/specs/ux/prototypes"):
    parser.error("Expected a local prototype under .agents/specs/ux/prototypes")
out = root / ".agents/.harness-state/visual" / file.stem
if out.resolve() != out:
    parser.error("Symlinked output is not allowed")
if args.baseline and args.baseline.resolve() == out:
    parser.error("Keep approved baselines separate from output")
out.mkdir(parents=True, exist_ok=True)
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    for width in (360, 768, 1440):
        page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce",
                                service_workers="block", offline=True)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(file.as_uri())
        if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
            errors.append(f"Horizontal overflow at {width}")
        if not page.title() or not page.locator("main").count():
            errors.append("Missing title or main")
        if page.locator("img:not([alt])").count():
            errors.append("Image without alt attribute")
        target = out / f"{width}.png"
        if target.is_symlink():
            parser.error("Unsafe screenshot destination")
        img = page.screenshot(full_page=True, animations="disabled", path=target)
        if args.baseline:
            reference = args.baseline / target.name
            if not reference.is_file() or reference.read_bytes() != img:
                errors.append(f"Missing or different baseline at {width}")
        page.close()
    browser.close()
print(out)
if errors:
    sys.exit("\n".join(errors))
