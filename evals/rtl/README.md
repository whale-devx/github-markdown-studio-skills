# Arabic process diagram

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/report.ar.dark.svg">
  <img src="assets/report.ar.light.svg" alt="إعداد التقرير: احفظ التقرير ثم راجع الملف." lang="ar" dir="rtl">
</picture>

The first step embeds the literal flag `--output` inside an Arabic sentence using left-to-right isolate and pop directional isolate. Both theme variants come from [the same specification](report.json).

On Windows, Chrome 158.0.8127.37 laid out each generated SVG in containers 320 and 960 CSS pixels wide. The rendered SVG widths were 320 and 640 pixels respectively. In all four layouts every text bounding box was inside the horizontal viewBox. Using SVGTextContentElement.getStartPositionOfChar, the x coordinates for the eight characters of the flag increased from approximately 432 to 480 SVG units, including both leading hyphens. These measurements cover text position in this fixture. A native Arabic reader still needs to assess wording and legibility.

Regenerate the two assets and their checksum manifest from the repository root:

```sh
python skills/github-markdown-studio/scripts/render_diagram.py evals/rtl/report.json --output evals/rtl/assets --force
```
