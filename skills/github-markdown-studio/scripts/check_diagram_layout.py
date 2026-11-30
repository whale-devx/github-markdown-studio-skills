"""Check localized diagram label bounds using an installed Chrome and Playwright."""
import argparse
from pathlib import Path
import json

from playwright.sync_api import sync_playwright
from render_diagram import build_assets, unique_object


# Coordinates are SVG user units, independent of the embedded image scale.
MEASURE = """() => {
  const svg = document.querySelector('svg');
  const labels = [...svg.querySelectorAll('text')];
  const canvas = svg.viewBox.baseVal;
  const cards = [...svg.querySelectorAll('g rect')];
  const circles = [...svg.querySelectorAll('circle')];
  const errors = [];
  for (const label of labels) {
    const box = label.getBBox();
    const card = cards.find(r => r.y.baseVal.value <= label.y.baseVal[0].value &&
        label.y.baseVal[0].value < r.y.baseVal.value + r.height.baseVal.value);
    const bounds = card ? card.getBBox() : canvas;
    if (box.x < bounds.x || box.x + box.width > bounds.x + bounds.width ||
        box.y < bounds.y || box.y + box.height > bounds.y + bounds.height) {
      errors.push({label: label.textContent, issue: 'outside ' + (card ? 'step card' : 'canvas')});
    }
    if (card && label.getAttribute('text-anchor') !== 'middle') {
      const badge = circles[cards.indexOf(card)].getBBox();
      if (box.x < badge.x + badge.width && box.x + box.width > badge.x &&
          box.y < badge.y + badge.height && box.y + box.height > badge.y) {
        errors.push({label: label.textContent, issue: 'overlaps number badge'});
      }
    }
  }
  return {labels: labels.length, errors};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    args = parser.parse_args()
    if args.spec.stat().st_size > 256 * 1024:
        parser.error("Specification must not exceed 256 KiB")
    assets = build_assets(json.loads(args.spec.read_text(encoding="utf-8"),
                                     object_pairs_hook=unique_object))
    results = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        page = browser.new_page()
        for name, svg in assets.items():
            if name.endswith(".svg"):
                page.set_content(svg)
                page.evaluate("document.fonts.ready")
                results[name] = page.evaluate(MEASURE)
        browser.close()
    print(json.dumps(results, indent=2))
    return int(any(result["errors"] for result in results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
