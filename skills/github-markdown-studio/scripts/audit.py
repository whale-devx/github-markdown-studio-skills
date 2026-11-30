#!/usr/bin/env python3
"""Read-only, offline Markdown checks. This is not GitHub's renderer."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

try:
    from markdown_it import MarkdownIt
    from markdown_it.rules_block import reference as reference_rule
    import yaml
except ImportError:
    raise SystemExit("Install audit dependencies: python -m pip install -r <skill>/scripts/requirements.txt")

# Load our exact sibling, not a similarly named module in the target repository.
_spec = importlib.util.spec_from_file_location("studio_advanced", Path(__file__).with_name("advanced_formatting.py"))
advanced = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(advanced)

MAX_BYTES = 2 * 1024 * 1024
EXCLUDED = {".git", ".venv", "venv", "node_modules", "vendor", "dist", "build", "__pycache__"}
LOCALE = re.compile(r"[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*\Z")
def reference_without_footnotes(state, start_line, end_line, silent):
    # CommonMark would mistake a one-word footnote definition for a link URL.
    # Keep it as prose for the audit; this does not implement footnote rendering.
    start = state.bMarks[start_line] + state.tShift[start_line]
    first = state.src[start:state.eMarks[start_line]]
    if re.match(r"\[\^[^\]\n]+\]:", first):
        return False
    return reference_rule(state, start_line, end_line, silent)


PARSER = MarkdownIt("commonmark", {"store_labels": True}).enable(["table", "strikethrough"])
PARSER.block.ruler.at("reference", reference_without_footnotes)


@dataclass
class Finding:
    severity: str
    code: str
    path: str
    line: int
    message: str


def contained(root: Path, path: Path) -> Path:
    """Reject traversal and symlinks that escape the explicitly selected root."""
    resolved = path.resolve()
    if not resolved.is_relative_to(root):
        raise ValueError("Path escapes repository root")
    return resolved


class DuplicateManifestKey(ValueError):
    pass


def manifest_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise DuplicateManifestKey(f"Repeated translation manifest key: {key!r}.")
        obj[key] = value
    return obj


def read_text(path: Path) -> str:
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("Expected a regular file no larger than 2 MiB")
    return path.read_text(encoding="utf-8-sig")


def local_destination(root: Path, source: Path, raw: str) -> Path:
    if "\x00" in raw or "\\" in raw:
        raise ValueError("Invalid local URL path")
    base = root if raw.startswith("/") else source.parent
    return contained(root, base / raw.lstrip("/")) if raw else source


def digest(path: Path) -> str:
    # Hash bytes, not normalized text: a changed source always needs review.
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("Expected a regular file no larger than 2 MiB")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def split_frontmatter(text: str) -> tuple[object, str, int]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return None, text, 0
    for index, line in enumerate(lines[1:], 1):
        if line.strip() in {"---", "..."}:
            header = yaml.safe_load("".join(lines[1:index]))
            return header, "".join(lines[index + 1:]), index + 1
    raise ValueError("Unclosed YAML frontmatter")


def slug(text: str) -> str:
    """Conservative Unicode heading approximation, not a GitHub parity claim."""
    value = "".join(c for c in text.lower() if c in " -_" or unicodedata.category(c)[0] in "LNM")
    return value.replace(" ", "-")


def heading_ids(tokens: list) -> set[str]:
    used: set[str] = set()
    next_suffix: dict[str, int] = {}
    for index, token in enumerate(tokens):
        if token.type != "heading_open" or index + 1 >= len(tokens):
            continue
        inline = tokens[index + 1]
        label = "".join(t.content for t in inline.children or [] if t.type in {"text", "code_inline", "image"})
        base = slug(label)
        candidate = base
        if candidate in used:
            suffix = next_suffix.get(base, 1)
            candidate = f"{base}-{suffix}"
            while candidate in used:
                suffix += 1
                candidate = f"{base}-{suffix}"
            next_suffix[base] = suffix + 1
        used.add(candidate)
    return used


class SelectorLinks(HTMLParser):
    """Extract anchor labels, including nested formatting and badge alternatives."""

    def __init__(self):
        super().__init__()
        self.href = None
        self.label = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "a":
            self.href = values.get("href")
            self.label = []
        elif tag == "img" and self.href is not None:
            self.label.append(values.get("alt") or "")

    def handle_data(self, data):
        if self.href is not None:
            self.label.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.href is not None:
            self.links.append(("".join(self.label).strip(), self.href))
            self.href = None


class HTMLChecks(HTMLParser):
    """Inspect HTML tokens only; never interpret comments or code examples."""
    def __init__(self, add, references):
        super().__init__(convert_charrefs=True)
        self.add = add
        self.references = references
        self.pictures: list[dict] = []
        self.anchors: set[str] = set()
        self.base = 1
        self.start = 1

    def fragment(self, content: str, line: int) -> None:
        self.base, self.start = line, self.getpos()[0]
        self.feed(content)

    def handle_starttag(self, tag: str, attrs: list) -> None:
        values = dict(attrs)
        line = self.base + self.getpos()[0] - self.start
        if tag in {"script", "iframe", "style", "object", "embed"}:
            self.add("error", "UNSAFE_HTML", line, f"Remove unsupported or active <{tag}> content.")
        if any(key.startswith("on") for key in values):
            self.add("error", "EVENT_HANDLER", line, "Remove HTML event-handler attributes.")
        if "style" in values:
            self.add("warning", "INLINE_STYLE", line, "GitHub sanitizes inline styles; use native Markdown/HTML features.")
        if tag == "a":
            if values.get("name"):
                self.anchors.add(values["name"])
            if values.get("href"):
                self.references.append((values["href"], line))
        if tag == "picture":
            self.pictures.append({"line": line, "fallback": False, "themes": set()})
        if tag == "source":
            if self.pictures:
                media = values.get("media") or ""
                for theme in ("dark", "light"):
                    if re.search(r"prefers-color-scheme\s*:\s*" + theme + r"\b", media):
                        self.pictures[-1]["themes"].add(theme)
            srcset = values.get("srcset") or ""
            if srcset.lower().lstrip().startswith("data:"):
                self.add("error", "UNSAFE_URL", line, "Do not embed data URLs in GitHub documentation.")
            else:
                for item in srcset.split(","):
                    parts = item.strip().split()
                    if parts:
                        self.references.append((parts[0], line))
        if tag == "img":
            src = values.get("src") or ""
            if src:
                self.references.append((src, line))
            else:
                self.add("error", "IMAGE_SRC", line, "Image is missing a non-empty src.")
            decorative = values.get("role") == "presentation" or values.get("aria-hidden") == "true"
            if not (values.get("alt") or "").strip() and not decorative:
                self.add("warning", "IMAGE_ALT", line, "Provide meaningful alt text, or explicitly mark a decorative HTML image.")
            if self.pictures and src:
                self.pictures[-1]["fallback"] = True

    def handle_startendtag(self, tag: str, attrs: list) -> None:
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        if tag == "picture" and self.pictures:
            picture = self.pictures.pop()
            if not picture["fallback"]:
                self.add("error", "PICTURE_FALLBACK", picture["line"], "Add an <img src=... alt=...> fallback inside <picture>.")
            if picture["themes"] and picture["themes"] != {"dark", "light"}:
                self.add("warning", "PICTURE_THEMES", picture["line"], "Declare both dark and light sources for a theme-aware picture.")

    def finish(self) -> None:
        self.close()
        for picture in self.pictures:
            self.add("error", "PICTURE_UNCLOSED", picture["line"], "Close the <picture> element.")


class Auditor:
    def __init__(self, root: Path, surface: str = "repository", pr_target: str = "unknown", *,
                 external_references: list | None = None):
        if surface not in advanced.SURFACES or pr_target not in advanced.TARGETS:
            raise ValueError("Invalid rendering surface or pull-request target")
        self.surface, self.pr_target = surface, pr_target
        self.root = root.resolve()
        self.findings: list[Finding] = []
        self.documents: dict[Path, tuple[list, set[str]]] = {}
        self.external_links = 0
        self.external_references = external_references
        self.checked = 0

    def add(self, path: Path, severity: str, code: str, line: int, message: str) -> None:
        name = str(path.relative_to(self.root)) if path.is_relative_to(self.root) else str(path)
        self.findings.append(Finding(severity, code, name, line, message))

    def load(self, path: Path) -> tuple[list, set[str]]:
        if path in self.documents:
            return self.documents[path]
        metadata, body, offset = split_frontmatter(read_text(path))
        env = {}
        tokens = PARSER.parse(body, env)
        definitions = env.get("references", {})
        for token in tokens:
            if token.map:
                token.map = [number + offset for number in token.map]
        anchors = heading_ids(tokens)
        html = HTMLChecks(lambda *args: None, [])
        for token in tokens:
            if token.type == "html_block":
                html.fragment(token.content, 1)
            for child in token.children or []:
                definition = definitions.get(child.meta.get("label"))
                if definition:
                    child.meta["definition_line"] = definition["map"][0] + offset + 1
                if child.type == "html_inline":
                    html.fragment(child.content, 1)
        anchors.update(html.anchors)
        self.documents[path] = (tokens, anchors)
        return tokens, anchors

    def check_skill(self, path: Path, metadata: object) -> None:
        def error(message):
            self.add(path, "error", "SKILL_METADATA", 1, message)
        if not isinstance(metadata, dict):
            error("SKILL.md needs YAML frontmatter containing name and description.")
            return
        name = metadata.get("name")
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64 or name != path.parent.name:
            error("name must match the parent directory and use 1-64 lowercase letters/digits with single hyphens.")
        description = metadata.get("description")
        if not isinstance(description, str) or not 1 <= len(description.strip()) <= 1024:
            error("description must be a non-empty string of at most 1024 characters.")
        compatibility = metadata.get("compatibility")
        if compatibility is not None and (not isinstance(compatibility, str) or not 1 <= len(compatibility) <= 500):
            error("compatibility must be a string of 1-500 characters.")
        extra = metadata.get("metadata", {})
        if not isinstance(extra, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in extra.items()):
            error("metadata must map strings to strings; quote version numbers.")

    def check_link(self, source: Path, url: str, use_line: int, definition_line: int | None = None) -> None:
        line = definition_line or use_line
        try:
            parsed = urlsplit(url)
            scheme = parsed.scheme.lower()
            if scheme or parsed.netloc:
                if scheme and scheme not in {"http", "https", "mailto", "tel"}:
                    self.add(source, "error", "UNSAFE_URL", line, "Use repository-relative paths or ordinary web/contact URLs.")
                else:
                    self.external_links += 1
                    if self.external_references is not None:
                        location = {"path": source.relative_to(self.root).as_posix(), "line": use_line}
                        if definition_line is not None:
                            location["definition_line"] = definition_line
                        self.external_references.append((location, url))
                return
            raw = unquote(parsed.path)
            if "\x00" in raw or "\\" in raw:
                raise ValueError("Invalid local URL path")
            if self.surface != "repository":
                self.add(source, "warning", "RELATIVE_SURFACE_REVIEW", line, "Relative URLs outside repository files need actual-surface review; local filesystem resolution is not equivalent.")
                return
            target = local_destination(self.root, source, raw)
            if not target.exists():
                self.add(source, "error", "BROKEN_LOCAL_LINK", line, f"Local target does not exist: {raw}")
            elif parsed.fragment and target.is_file() and target.suffix.lower() in {".md", ".markdown"}:
                _, anchors = self.load(target)
                if unquote(parsed.fragment) not in anchors:
                    self.add(source, "warning", "ANCHOR_REVIEW", line, "Fragment not found by the local heading approximation; verify on GitHub.")
        except (ValueError, OSError, UnicodeError, yaml.YAMLError) as exc:
            self.add(source, "error", "LINK_PATH", line, f"Cannot safely resolve local link ({type(exc).__name__}).")

    def check_document(self, path: Path) -> None:
        try:
            text = read_text(path)
            metadata, _, _ = split_frontmatter(text)
            if path.name == "SKILL.md":
                self.check_skill(path, metadata)
                if len(text.splitlines()) >= 500:
                    self.add(path, "warning", "SKILL_LENGTH", 1, "Move detailed material to references; keep SKILL.md under 500 lines.")
            tokens, _ = self.load(path)
        except (ValueError, OSError, UnicodeError, yaml.YAMLError) as exc:
            self.add(path, "error", "DOCUMENT_PARSE", 1, f"Cannot read/parse document ({type(exc).__name__}).")
            return
        self.checked += 1
        references: list[tuple[str, int] | tuple[str, int, int | None]] = []
        html = HTMLChecks(lambda severity, code, line, message: self.add(path, severity, code, line, message), references)
        previous = 0
        for token in tokens:
            line = token.map[0] + 1 if token.map else 1
            if token.type == "heading_open":
                level = int(token.tag[1:])
                if previous and level > previous + 1:
                    self.add(path, "warning", "HEADING_JUMP", line, "Avoid skipping heading levels.")
                previous = level
            if token.type == "html_block":
                html.fragment(token.content, line)
            for child in token.children or []:
                if child.type == "link_open":
                    references.append((child.attrGet("href") or "", line, child.meta.get("definition_line")))
                elif child.type == "image":
                    references.append((child.attrGet("src") or "", line, child.meta.get("definition_line")))
                    if not child.content.strip():
                        self.add(path, "warning", "IMAGE_ALT", line, "Describe meaningful images; review empty alt text manually.")
                elif child.type == "html_inline":
                    html.fragment(child.content, line)
        html.finish()
        advanced.check(text, tokens, lambda severity, code, line, message: self.add(path, severity, code, line, message), self.surface, self.pr_target)
        for reference in references:
            self.check_link(path, *reference)

    def check_locale_links(self, pages: dict[str, Path]) -> None:
        for active, page in pages.items():
            expected = set(pages) - {active}
            tokens, _ = self.load(page)
            found = set()
            for token in tokens:
                if token.type not in {"inline", "html_block"}:
                    continue
                selector = SelectorLinks()
                markup = (token.content if token.type == "html_block" else
                          PARSER.renderer.renderInline(token.children or [], PARSER.options, {}))
                selector.feed(markup)
                selector.close()
                links = [(name, href) for name, href in selector.links if name in pages]
                if not links:
                    continue
                for name, href in links:
                    destination = None
                    try:
                        parsed = urlsplit(href)
                        if not parsed.scheme and not parsed.netloc:
                            destination = local_destination(self.root, page, unquote(parsed.path))
                    except (ValueError, OSError):
                        pass
                    if destination != pages[name]:
                        self.add(page, "warning", "TRANSLATION_NAVIGATION", token.map[0] + 1 if token.map else 1,
                                 f"Language link {name!r} should point to {pages[name].relative_to(self.root).as_posix()}.")
                    found.add(name)
                break
            for missing in sorted(expected - found):
                self.add(page, "warning", "TRANSLATION_NAVIGATION", 1,
                         f"Missing language link {missing!r} to {pages[missing].relative_to(self.root).as_posix()}.")

    def check_translations(self, manifest: Path) -> bool:
        try:
            manifest = contained(self.root, manifest)
            data = json.loads(read_text(manifest), object_pairs_hook=manifest_object)
            if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("translations"), list):
                raise ValueError("Expected version 1 and a translations array")
            labels = data.get("navigation_labels")
            groups = {}
            if labels is not None:
                if (not isinstance(labels, dict) or data.get("source_language") not in labels
                        or not all(isinstance(v, str) and v and v == v.strip() for v in labels.values())
                        or len(set(labels.values())) != len(labels)):
                    raise ValueError("Navigation requires unique language labels and a source language")
            require_readme = data.get("require_all_readme_locales", False)
            if not isinstance(require_readme, bool) or (require_readme and labels is None):
                raise ValueError("README locale coverage requires a boolean flag and navigation labels")
            for item in data["translations"]:
                if not isinstance(item, dict) or not LOCALE.fullmatch(str(item.get("language", ""))):
                    raise ValueError("Invalid translation entry/language tag")
                source = contained(self.root, self.root / item["source"])
                target = contained(self.root, self.root / item["target"])
                if source == target:
                    raise ValueError("Source and translation must be different files")
                if labels is not None:
                    pages = groups.setdefault(source, {labels[data["source_language"]]: source})
                    label = labels[item["language"]]
                    if label in pages or target in pages.values():
                        raise ValueError("Repeated language or page in translation group")
                    pages[label] = target
                current_source, current_target = digest(source), digest(target)
                if current_source != item.get("source_sha256"):
                    self.add(target, "warning", "TRANSLATION_STALE", 1, "Source bytes changed or have not been recorded after translation review.")
                if current_target != item.get("target_sha256"):
                    self.add(target, "warning", "TRANSLATION_REVIEW", 1, "Translation bytes changed or have not been recorded after review.")
                def code(path):
                    tokens, _ = self.load(path)
                    return [(t.info, t.content) for t in tokens if t.type == "fence" and t.info.split(maxsplit=1)[0:1] not in [[], ["text"], ["plaintext"], ["mermaid"]]]
                if code(source) != code(target):
                    self.add(target, "warning", "TRANSLATION_CODE", 1, "Executable/configuration examples differ from the source; review intentionally localized exceptions.")
            if require_readme:
                readme = self.root / "README.md"
                translated = groups.get(readme, {})
                for language, label in labels.items():
                    if language != data["source_language"] and label not in translated:
                        self.add(manifest, "error", "TRANSLATION_COVERAGE", 1,
                                 f"Missing README.md translation entry for {language!r}.")
            for pages in groups.values():
                self.check_locale_links(pages)
            return True
        except DuplicateManifestKey as exc:
            self.add(manifest, "error", "TRANSLATION_MANIFEST", 1, str(exc))
        except (ValueError, OSError, UnicodeError, KeyError, TypeError, yaml.YAMLError) as exc:
            self.add(manifest, "error", "TRANSLATION_MANIFEST", 1, f"Invalid or unreadable translation manifest ({type(exc).__name__}).")
        return False

    def run(self, scopes: list[str], manifest: str | None = None) -> dict:
        files: set[Path] = set()
        for scope in scopes or ["."]:
            try:
                chosen = contained(self.root, self.root / scope)
                if not chosen.exists():
                    raise ValueError("Scope does not exist")
                if chosen.is_file():
                    files.add(chosen)
                else:
                    for directory, dirs, names in os.walk(chosen, followlinks=False):
                        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED and not (Path(directory) / d).is_symlink())
                        for name in names:
                            candidate = Path(directory) / name
                            if candidate.suffix.lower() in {".md", ".markdown"}:
                                files.add(contained(self.root, candidate))
            except (ValueError, OSError) as exc:
                self.add(self.root, "error", "SCOPE", 1, f"Invalid or unsafe scan scope ({type(exc).__name__}).")
        for path in sorted(files):
            if path.suffix.lower() not in {".md", ".markdown"}:
                self.add(path, "warning", "UNSUPPORTED_DOCUMENT", 1, "Only .md and .markdown are parsed; MDX needs its own toolchain.")
            else:
                self.check_document(path)
        translation_status = "not-run"
        if manifest:
            translation_status = "checked" if self.check_translations(self.root / manifest) else "incomplete"
        counts = {level: sum(f.severity == level for f in self.findings) for level in ("error", "warning")}
        return {
            "version": 1, "surface": self.surface, "pr_target": self.pr_target, "files_checked": self.checked, "counts": counts,
            "findings": [asdict(f) for f in self.findings],
            "verification": {
                "local_static_checks": "fail" if counts["error"] else "pass",
                "translation_hashes": translation_status,
                "translation_semantics": "not-run", "external_links": "not-run",
                "github_render": "not-run", "visual_accessibility": "not-run",
                "advanced_structure": "checked", "math_render": "not-run",
                "map_render": "not-run", "stl_render": "not-run", "workflow_effects": "not-run",
                "mermaid_render": "not-run", "quick_start_execution": "not-run",
            },
            "external_references_skipped": self.external_links,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Repository boundary; never read linked files outside it")
    parser.add_argument("paths", nargs="*", help="Files/directories relative to root (default: entire repository)")
    parser.add_argument("--translations", help="Root-relative JSON translation manifest")
    parser.add_argument("--surface", choices=advanced.SURFACES, default="repository", help="Rendering destination, not inferred from a filename")
    parser.add_argument("--pr-target", choices=advanced.TARGETS, default="unknown", help="Declared PR target; not verified against GitHub")
    parser.add_argument("--json", action="store_true", help="Write a JSON report to stdout")
    parser.add_argument("--strict", action="store_true", help="Return exit 1 for warnings as well as errors")
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error("root must be an existing directory")
    report = Auditor(args.root, args.surface, args.pr_target).run(args.paths, args.translations)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for item in report["findings"]:
            print(f'{item["path"]}:{item["line"]}: {item["severity"]} {item["code"]}: {item["message"]}')
        print(f'{report["files_checked"]} files; {report["counts"]["error"]} errors; {report["counts"]["warning"]} warnings')
        print("Not run: remote links, GitHub rendering, visual/accessibility review, translation semantics, Mermaid/math/map/STL rendering, workflow effects, quick-start execution.")
    return int(bool(report["counts"]["error"] or (args.strict and report["counts"]["warning"])))


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())
