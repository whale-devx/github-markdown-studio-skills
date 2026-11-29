# Arabic process diagram

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/report.ar.dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/report.ar.light.svg">
  <img src="assets/report.ar.light.svg" alt="إعداد التقرير: احفظ التقرير ثم راجع الملف." lang="ar" dir="rtl">
</picture>

The first step embeds the literal flag `--output` inside an Arabic sentence using left-to-right isolate and pop directional isolate. Both theme variants come from [the same specification](report.json).

On Windows, Chrome 158.0.8127.37 laid out each generated SVG in containers 320 and 960 CSS pixels wide. The rendered SVG widths were 320 and 640 pixels respectively. In all four layouts every text bounding box was inside the horizontal viewBox. Using SVGTextContentElement.getStartPositionOfChar, the x coordinates for the eight characters of the flag increased from approximately 432 to 480 SVG units, including both leading hyphens. These measurements cover text position in this fixture. A native Arabic reader still needs to assess wording and legibility.

On the [GitHub-rendered fixture](https://github.com/whale-devx/github-markdown-studio-skills/blob/8dbe9b5d399cee003bc8825fee8a685c642904f4/evals/rtl/README.md), Chrome loaded the matching palette for each emulated color scheme. The image rendered about 279 CSS pixels wide at a 360-pixel viewport and 640 pixels wide at a 960-pixel viewport. Both SVG files reported a natural width of 640.

Regenerate the two assets and their checksum manifest from the repository root:

```sh
python skills/github-markdown-studio/scripts/render_diagram.py evals/rtl/report.json --output evals/rtl/assets --force
```
