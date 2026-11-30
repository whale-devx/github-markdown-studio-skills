# Document design

## Select structure by purpose

| Type | Reader's task | Suggested sequence |
| --- | --- | --- |
| README | Decide whether to try the project | Purpose, concrete example, setup, next steps, limitations |
| Tutorial | Reach a first successful outcome | Prerequisites, steps, expected result, recovery, next exercise |
| How-to | Complete a specific task | Goal, assumptions, commands, verification, troubleshooting |
| API/config reference | Find an exact contract | Identifier, type, default, constraints, example, version notes |
| Architecture | Understand boundaries and tradeoffs | Context, components, flow, evidence, decisions, limitations |
| ADR | Understand a decision | Status, context, decision, alternatives, consequences |
| Runbook | Recover safely | Symptoms, checks, actions, rollback, escalation, verification |
| Roadmap/changelog | Understand status or change | Explicit version/status, delivered versus planned, migration impact |
| Agent instructions | Preserve an execution contract | Required metadata, scope, rules, workflow, verification |

These are design prompts, not mandatory boilerplate. Keep concise documents concise. Do not impose an H1 on a deliberate fragment or expand a small changelog into a landing page.

## Reading design

Put the most useful concrete example near the concept it illustrates. Link to long reference material instead of copying it into several files. Use headings that answer a reader's question. Describe prerequisites and expected results explicitly. A command is not verified solely because its package name looks plausible.

Use a table when readers compare the same attributes across options. Do not use a table to imitate a responsive grid. Keep essential warnings outside collapsed sections. Use GitHub alerts selectively and avoid nesting them in other presentation containers.

A visual must explain a relationship, decision, state, or workflow more clearly than its replacement text. Avoid adding stock imagery to API references or emergency runbooks merely to satisfy a visual quota.

## Decide what to keep in an edit

Consider a README with installation commands and a worked example showing how to adapt a guide for two languages and both themes.

- If readers can install the skill but have to search for a first task, add a short prompt beside setup. The worked example still answers a different question about the scope of a real assignment.
- If the reader asks for a shorter README, a repeated explanation of the editing modes can be cut where the surviving explanation is easy to find. Keep the distinctive part of the worked example, and keep prerequisites beside the command that needs them.
- If only an installation argument is wrong, check the identifier against its source and correct that argument. Leave the surrounding introduction and example in place.

## Preserve the document set

Respect canonical pages, existing document IDs and stable links. When splitting a long file, update inbound and outbound paths within the authorized scope. Report references outside the scope rather than silently rewriting unrelated files. A source path is evidence only after reading its relevant content.

Do not measure writing quality with word count or an English readability formula alone. Thai, CJK and right-to-left scripts require language-aware review. Ask whether a reader can find the answer, perform the task, and distinguish fact from proposal.

## Multilingual README with motion

For an English landing page with Thai and Simplified Chinese editions, keep `README.md` in English. Put text links to all three editions directly below the title on every page. Reuse existing locale filenames. For a new set, use `README.th.md` and `README.zh-CN.md`.

Give readers one concrete example before the longer feature list. For a skill, show the original request and the artifact it returns. Place the first usable install or invocation nearby. Keep commands identical across editions, and translate the surrounding explanation, visual labels and alt text.

When motion is requested, choose a transition that explains the example, such as a line connecting a request, a clarifying question and the resulting prompt. Store the animation as a repository image. Keep every step visible in a static frame. Use a short animation that finishes on its own, and disable it with `prefers-reduced-motion` for an animated SVG. Confirm each GitHub-rendered page loads the intended image and test the reduced-motion setting in a browser.

The [English, Thai and Simplified Chinese Prompter READMEs](https://github.com/whale-devx/prompter-skills/tree/f43ffa850ecd04464caccea650ab39643d843234) show one implementation with a localized dialogue and a single-pass line animation.

### Start from an installed skill

For a project-local Codex install, run these commands from the project root. The input ships with the skill. An installation in another directory can use the same two files relative to its skill root.

```sh
python .agents/skills/github-markdown-studio/scripts/render_diagram.py .agents/skills/github-markdown-studio/assets/readme-workflow.json --output docs/assets/readme-workflow
```

This creates six SVGs and a manifest in the output directory. The starter describes the documentation workflow. For another project, copy the JSON to a project-owned path, replace its steps with that project's real example in all three languages, then run the renderer on your copy. Choose a new output directory for the first render.

On each README, put its language selector below the title. For example, the English page uses:

```markdown
**English** · [ไทย](README.th.md) · [简体中文](README.zh-CN.md)
```

On the Thai and Chinese pages, make the current language plain or bold text and link English to `README.md`. Embed the matching light and dark assets near the example. For the starter's English page:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme-workflow/workflow.en.dark.svg">
  <img src="docs/assets/readme-workflow/workflow.en.light.svg" alt="Read the source, choose a visual, localize it, and verify the result.">
</picture>
```

Use `workflow.th` and `workflow.zh-CN` as the filename prefixes in the other two pages and translate the alt text. When changing the diagram, review all six outputs before updating the README. Check the [embedded labels at reading size](visual-explanations.md#check-embedded-labels-at-reading-size) in each language.
