# Multilingual documentation

## Policy before translation

Read existing locale conventions. Define the canonical source only when the repository lacks one; do not assume the chat language is the source. Translate only the requested languages and paths. Use language labels such as English, ไทย, 日本語, العربية, not flags.

The bundled README workflow starter includes English, Thai and Simplified Chinese. Other languages can use the same workflow and locale schema, but their linguistic quality, glyph coverage, line breaking and reading order still require review. Do not advertise all languages as tested.

For a few introductory pages, `README.md` and `README.th.md` are sufficient. For a larger corpus, retain the existing layout or use linked locale directories. Do not migrate a working structure just to match this example. Language selection is explicit navigation; GitHub Markdown does not automatically translate the page.

## Preserve contracts

Translate explanations, captions, alt text and user-facing diagram labels. Preserve command names, flags, file paths, environment variables, API identifiers, frontmatter keys, versions and literals whose exact value matters. Localize code comments only when appropriate and review any difference in executable examples. Avoid translating a canonical `SKILL.md` into an incompatible machine contract.

For an English README with Thai and Simplified Chinese editions, start with the [Thai glossary](../assets/glossary.en-th.json) and [Simplified Chinese glossary](../assets/glossary.en-zh-CN.json). Check the suggested terms against the repository’s vocabulary. For example, use 图示 for a diagram in the Chinese edition and preserve Mermaid when naming the renderer. Prefer natural domain language over literal word substitution. Check that warnings, defaults, constraints and feature maturity retain their original meaning.

## Drift manifest

The optional root-relative manifest has version 1 and a translations array. Each entry contains `source`, `target`, `language`, `source_sha256`, and `target_sha256`. Hash the exact UTF-8 file bytes after a translation has been reviewed. This metadata records a review snapshot, not semantic proof of translation quality.

A changed source produces `TRANSLATION_STALE`. A changed target produces `TRANSLATION_REVIEW`. Different fenced executable/configuration examples produce `TRANSLATION_CODE`. These are review signals; examples containing intentional localization may differ legitimately.

Use each JSON field name once per object. If the audit reports a repeated key, reconcile its values before rerunning the check.

Never refresh hashes just to make a check green. Review the source diff, update the target, verify navigation and examples, then record new hashes. For CI, `--strict` makes drift warnings fail the command. Audit mode never writes the manifest.

For pages with a Markdown language selector, set `source_language` and add
`"navigation_labels": {"en": "English", "th": "ไทย", "zh-CN": "简体中文"}` to the manifest.
To require every declared language on the root README, set `require_all_readme_locales` to `true`. A missing translation entry for `README.md` produces `TRANSLATION_COVERAGE` even if another document exists in that language. Other documents may use a subset of the locales.

Use the exact visible labels from your project. On each page the audit reads the first
inline or HTML block containing a link with a declared label. Keep the selector together in
that block and link each other language to its page in the same translation group.
The active language can be plain text. A missing label or a label pointing to a
different page produces `TRANSLATION_NAVIGATION`, even when that file exists.
This check supports repository-local Markdown links, reference links and HTML anchors, including
linked image badges whose alt text names the language. For example,
`[![ไทย](assets/th.svg)](README.th.md)` uses the Thai label for the destination
check. Keep the alt text meaningful when the badge image is unavailable. Review HTML
selectors, external language sites and the rendered placement separately.

## Visual localization

Use a single canonical diagram topology and translate labels into locale-specific assets. Keep theme variants derived from that locale's same layout. Prefer short labels and a text explanation outside the image. For RTL, inspect text direction, numbering, arrows, mixed Latin identifiers and alignment. Do not mirror a causal flow without checking its meaning.

The bundled SVG renderer accepts locale tags and an explicit `ltr` or `rtl` direction, but it is a fixed process-card layout, not a universal typography engine. It rejects long labels rather than silently clipping them. Browser/font review is still necessary.

Use one spelling for each locale tag throughout the diagram specification. For example, entries for both `zh-CN` and `zh-cn` refer to the same locale and the renderer rejects the specification before writing files.

In an RTL label, isolate a left-to-right command-line option so its leading
hyphens stay on the left. Write the Unicode escapes directly in the diagram
JSON. This step keeps the flag visible as `--output`.

```json
{"title":"حفظ التقرير","detail":"استخدم \u2066--output\u2069 لحفظ التقرير."}
```

`\u2066` begins the left-to-right span and `\u2069` ends it. The renderer
preserves both characters in the SVG and excludes them from the label width.
Check a rendered asset in both themes when punctuation carries meaning.
[W3C guidance on direction isolates](https://www.w3.org/International/questions/qa-bidi-unicode-controls.en)
