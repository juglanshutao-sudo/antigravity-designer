#!/usr/bin/env python3
"""Standalone Antigravity Designer toolkit (zero external APIs).

Provides three deterministic helpers for Antigravity working natively on UI/UX design:
1. `prepare`  — Assemble stateless prompt packets (for `diverge`, `direction`, `ui`,
                `ux`, `ui,ux`, `critique`, `html`, `svg`) with optional `--seed auto`.
2. `validate` — Verify standalone HTML/SVG structural & XML integrity.
3. `audit`    — Run static visual/CSS QA checks distilled from 196 real site audits
                (Tailwind v4 `@layer base` cascade trap, unlayered background video
                occlusion, placeholder copy leaks, root-relative asset paths,
                missing image `onError` fallbacks, and advisory AI-cliche smells).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import secrets
import struct
import sys
import xml.etree.ElementTree as ET
from typing import Iterable

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from design_prompts import (  # noqa: E402
    ASSET_OUTPUT_TYPES,
    COMMAND_PROMPTS,
    COMMON_RULES,
    READABLE_OUTPUT_REQUIRED_COMMANDS,
    SYSTEM_ROLES,
    VALID_COMMANDS,
)

DEFAULT_OUTPUT_DIR = pathlib.Path(".antigravity-designer")
DEFAULT_MAX_CHARS = 260_000
DEFAULT_MAX_IMAGE_BYTES = 8_000_000

AUDIT_EXTENSIONS = frozenset({".html", ".htm", ".css", ".tsx", ".jsx", ".ts", ".js", ".vue", ".svelte"})
SKIP_DIR_NAMES = frozenset({"node_modules", ".git", "dist", "build", ".next", "__pycache__", ".antigravity-designer"})

SUPPORTED_IMAGE_MIME_BY_EXT = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}

HTML_FORBIDDEN_PATTERNS = (
    (
        "file_url",
        re.compile(r"file://", re.IGNORECASE),
        "Generated HTML contains a local file:// URL.",
        "Replace local file:// links with relative web/data URLs.",
    ),
    (
        "markdown_fence",
        re.compile(r"```"),
        "Generated HTML contains Markdown code fences.",
        "Output raw HTML source only without ``` fences.",
    ),
)

UNLAYERED_RESET_RE = re.compile(
    r"(?:^|\n)[ \t]*(?:\*\s*,\s*\*::before\s*,\s*\*::after|\*)\s*\{[^}]*(?:margin\s*:\s*0|padding\s*:\s*0)",
    re.IGNORECASE,
)
BG_MEDIA_RE = re.compile(r"<(?:video|canvas)\b([^>]*)>", re.IGNORECASE | re.DOTALL)
Z_CLASS_RE = re.compile(r"(?:^|[\s'\"`])-?z-(?:\d+|\[[^\]]+\])")
IMG_TAG_RE = re.compile(r"<img\b([^>]*)>", re.IGNORECASE | re.DOTALL)
ROOT_ASSET_RE = re.compile(r"""(?:src|href)\s*=\s*["']/(?!/)([^"']+\.(?:svg|png|jpe?g|webp|gif|woff2?|mp4|webm|css|js))["']""", re.IGNORECASE)


def fail(error: str, message: str, hint: str | None = None, code: int = 1) -> None:
    """Emit structured key=value failure output to stderr and exit."""
    print(f"error={error}", file=sys.stderr)
    print(f"message={message}", file=sys.stderr)
    if hint:
        print(f"hint={hint}", file=sys.stderr)
    raise SystemExit(code)


class DesignerArgumentParser(argparse.ArgumentParser):
    """ArgumentParser that formats CLI errors using stable key=value lines."""

    def error(self, message: str) -> None:
        fail(
            "invalid_args",
            message,
            f"Run `{self.prog} --help` for usage.",
            code=2,
        )


def resolve_input_path(path_text: str) -> pathlib.Path:
    """Resolve user path or file:// URI into a pathlib.Path."""
    cleaned = path_text.strip()
    if cleaned.lower().startswith("file:///"):
        cleaned = cleaned[8:] if os.name == "nt" else cleaned[7:]
    elif cleaned.lower().startswith("file://"):
        cleaned = cleaned[7:]
    return pathlib.Path(cleaned).expanduser()


def parse_command_list(command_text: str) -> list[str]:
    """Parse single or comma/plus-separated design commands."""
    parts = [part.strip().lower() for part in re.split(r"[,+]", command_text) if part.strip()]
    if not parts:
        fail(
            "invalid_args",
            "Missing command.",
            "Use diverge, direction, ui, ux, ui,ux, critique, html, or svg.",
            code=2,
        )
    unknown = [cmd for cmd in parts if cmd not in VALID_COMMANDS]
    if unknown:
        fail(
            "invalid_args",
            f"Unknown design command: {', '.join(unknown)}",
            f"Valid commands: {', '.join(sorted(VALID_COMMANDS))}.",
            code=2,
        )
    unique: list[str] = []
    seen: set[str] = set()
    for cmd in parts:
        if cmd not in seen:
            unique.append(cmd)
            seen.add(cmd)
    if len(unique) > 1 and any(cmd in ASSET_OUTPUT_TYPES for cmd in unique):
        fail(
            "invalid_args",
            "Multiple commands are only supported for markdown review commands (e.g. ui,ux).",
            "Run html or svg as a separate command.",
            code=2,
        )
    return unique


def read_text_file(path_text: str) -> tuple[pathlib.Path, str]:
    """Read a UTF-8 text file for context bundling."""
    path = resolve_input_path(path_text)
    if not path.exists():
        fail("file_not_found", f"File does not exist: {path}", "Check the file path.")
    if not path.is_file():
        fail("not_a_file", f"Path is not a file: {path}", "Pass a file path with -f.")
    try:
        return path.resolve(), path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        fail(
            "not_utf8",
            f"File is not UTF-8 text: {path}",
            "Pass UTF-8 source, style, markup, or markdown files.",
        )


def parse_image_dimensions(data: bytes, mime: str) -> tuple[int, int] | None:
    """Read pixel width and height from PNG, GIF, JPEG, or WebP headers in pure Python."""
    try:
        if mime == "image/png" and len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if mime == "image/gif" and len(data) >= 10 and data[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack("<HH", data[6:10])
        if mime == "image/webp" and len(data) >= 30 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            chunk = data[12:16]
            if chunk == b"VP8 " and len(data) >= 30:
                w, h = struct.unpack("<HH", data[26:30])
                return w & 0x3FFF, h & 0x3FFF
            if chunk == b"VP8L" and len(data) >= 25:
                b0, b1, b2, b3 = data[21:25]
                w = 1 + (b0 | ((b1 & 0x3F) << 8))
                h = 1 + (((b1 & 0xC0) >> 6) | (b2 << 2) | ((b3 & 0x0F) << 10))
                return w, h
            if chunk == b"VP8X" and len(data) >= 30:
                w = 1 + int.from_bytes(data[24:27], "little")
                h = 1 + int.from_bytes(data[27:30], "little")
                return w, h
        if mime == "image/jpeg" and len(data) >= 4 and data[:2] == b"\xff\xd8":
            idx = 2
            while idx + 4 < len(data):
                if data[idx] != 0xFF:
                    break
                marker = data[idx + 1]
                idx += 2
                if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                    continue
                if idx + 2 > len(data):
                    break
                seg_len = struct.unpack(">H", data[idx : idx + 2])[0]
                if marker in {
                    0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                    0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
                } and idx + 7 <= len(data):
                    h, w = struct.unpack(">HH", data[idx + 3 : idx + 7])
                    return w, h
                idx += seg_len
    except (OSError, struct.error, IndexError):
        return None
    return None


def inspect_image(path_text: str, max_image_bytes: int = DEFAULT_MAX_IMAGE_BYTES) -> dict[str, object]:
    """Validate an image file and collect dimensions, MIME, and byte size."""
    path = resolve_input_path(path_text)
    if not path.exists():
        fail("image_not_found", f"Image does not exist: {path}", "Check the screenshot/reference path.")
    if not path.is_file():
        fail("not_an_image_file", f"Path is not a file: {path}", "Pass an image file with -i.")
    ext = path.suffix.lower()
    mime = SUPPORTED_IMAGE_MIME_BY_EXT.get(ext)
    if not mime:
        fail(
            "unsupported_image",
            f"Unsupported image extension: {path}",
            "Supported formats: PNG, JPEG, WebP, GIF.",
        )
    data = path.read_bytes()
    if len(data) > max_image_bytes:
        fail(
            "image_too_large",
            f"Image exceeds size limit: {path} ({len(data)} bytes > {max_image_bytes} bytes).",
            "Compress or crop the screenshot before referencing.",
        )
    dims = parse_image_dimensions(data, mime)
    return {
        "path": path.resolve(),
        "mime": mime,
        "bytes": len(data),
        "dimensions": dims,
    }


def build_files_text(files: Iterable[tuple[pathlib.Path, str]], max_chars: int) -> str:
    """Format included files while enforcing the character budget."""
    file_list = list(files)
    total = 0
    for _, content in file_list:
        total += len(content)
        if total > max_chars:
            fail(
                "context_too_large",
                f"Included files exceed limit ({total} > {max_chars} chars).",
                "Pass fewer files, raise --max-chars, or pass representative design-system files.",
            )
    if len(file_list) == 1:
        path, content = file_list[0]
        return f"--- FILE: {path} ---\n\n{content}"
    parts: list[str] = []
    for path, content in file_list:
        parts.append(f"--- FILE: {path} ---\n\n{content}\n")
    return "\n".join(parts)


def build_image_manifest(images: Iterable[dict[str, object]]) -> str:
    """Render readable metadata lines for referenced images."""
    lines: list[str] = []
    for image in images:
        dims = image.get("dimensions")
        dim_text = f", {dims[0]}x{dims[1]}" if dims else ""
        lines.append(f"- {image['path']} ({image['mime']}, {image['bytes']} bytes{dim_text})")
    return "\n".join(lines)


def resolve_seed(seed_arg: str | None) -> str | None:
    """Resolve optional creative inspiration seed ('auto' generates a fresh token)."""
    if not seed_arg:
        return None
    cleaned = seed_arg.strip()
    if cleaned.lower() == "auto":
        return secrets.token_hex(8)
    return cleaned


def build_prompt_packet(
    command: str,
    task: str,
    files: list[tuple[pathlib.Path, str]],
    images: list[dict[str, object]],
    max_chars: int = DEFAULT_MAX_CHARS,
    seed: str | None = None,
) -> str:
    """Build a standalone, stateless design prompt packet for one command."""
    parts = [
        f"# Antigravity Designer Prompt Packet ({command})",
        f"System Role: {SYSTEM_ROLES[command]}",
        COMMON_RULES.strip(),
        COMMAND_PROMPTS[command].strip(),
    ]
    if seed:
        parts.append(
            "Hidden Inspiration Seed (do NOT render or mention this string in any visible UI, copy, or output):\n"
            f"`{seed}`\n"
            "Use the rhythm, hidden letter/digit patterns, and unexpected combinations in this seed purely to spark non-obvious layout geometry, color contrast, and typography pairing."
        )
    if files:
        parts.extend(
            [
                "Reference and context files:",
                "Use these files as reference context only; do not modify them unless explicitly tasked with implementation.",
                build_files_text(files, max_chars),
            ]
        )
    if images:
        parts.extend(["Image context (inspect directly via multimodal read_file):", build_image_manifest(images)])
    parts.extend(
        [
            "Final user goal:",
            task.strip(),
        ]
    )
    return "\n\n".join(parts).rstrip() + "\n"


def suffix_output_path(path: pathlib.Path, command: str) -> pathlib.Path:
    """Insert -<command> before the suffix when running multiple review commands."""
    suffix = path.suffix or ".md"
    return path.with_name(f"{path.stem}-{command}{suffix}")


def resolve_output_path(
    out_arg: str | None,
    command: str,
    output_dir: pathlib.Path,
    multiple: bool,
    force_ext: str | None = None,
) -> pathlib.Path:
    """Resolve bare filenames inside output_dir and explicit paths directly."""
    ext = force_ext or ASSET_OUTPUT_TYPES.get(command, "md")
    if not out_arg:
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        return output_dir / f"{stamp}-{command}.{ext}"
    requested = pathlib.Path(out_arg).expanduser()
    has_dir = (
        requested.is_absolute()
        or "/" in out_arg
        or (os.altsep is not None and os.altsep in out_arg)
    )
    target = requested if has_dir else (output_dir / requested)
    return suffix_output_path(target, command) if multiple else target


def strip_code_fence(content: str) -> str:
    """Strip an outer Markdown fenced block if wrapped."""
    stripped = content.strip()
    match = re.fullmatch(r"```(?:[A-Za-z0-9_-]+)?\s*\n([\s\S]*?)\n```", stripped)
    return match.group(1).strip() if match else stripped


def escape_bare_xml_ampersands(content: str) -> str:
    """Escape unescaped ampersands so SVG parses as strict XML."""
    return re.sub(
        r"&(?!#\d+;|#x[0-9A-Fa-f]+;|[A-Za-z][A-Za-z0-9._:-]*;)",
        "&amp;",
        content,
    )


def validate_html_content(content: str) -> str:
    """Validate structural integrity of a standalone HTML design draft."""
    stripped = content.strip()
    if not stripped.startswith("<"):
        fail(
            "invalid_generated_output",
            "HTML has unexpected text before the opening tag.",
            "Remove leading prose and start with <!doctype html> or <html>.",
        )
    if not re.match(r"(?is)\A\s*(<!doctype\s+html\b|<html\b)", stripped):
        fail(
            "invalid_generated_output",
            "HTML does not start with <!doctype html> or <html>.",
            "Ensure a complete standalone HTML document.",
        )
    if not re.search(r"(?is)</html\s*>\s*\Z", stripped):
        fail(
            "invalid_generated_output",
            "HTML does not end with </html>.",
            "Ensure the HTML document is complete.",
        )
    lowered = stripped.lower()
    for required in ("<head", "</head>", "<body", "</body>"):
        if required not in lowered:
            fail(
                "invalid_generated_output",
                f"Incomplete HTML: missing `{required}`.",
                "Include complete <head> and <body> elements.",
            )
    for err, pattern, msg, hint in HTML_FORBIDDEN_PATTERNS:
        if pattern.search(stripped):
            fail(f"invalid_generated_output_{err}", msg, hint)
    if re.search(r"(?is)\blorem\s+ipsum\b", stripped):
        fail(
            "invalid_generated_output_lorem_ipsum",
            "HTML contains lorem ipsum placeholder text.",
            "Replace lorem ipsum with realistic domain copy.",
        )
    if re.search(r"(?is)\blogoipsum\b", stripped):
        fail(
            "invalid_generated_output_logoipsum",
            "HTML contains Logoipsum placeholder brand text.",
            "Replace Logoipsum with the actual brand name or bespoke SVG mark.",
        )
    return stripped + "\n"


def validate_svg_content(content: str, fix_amp: bool = False) -> str:
    """Validate strict XML integrity and root <svg> element."""
    stripped = content.strip()
    if fix_amp:
        stripped = escape_bare_xml_ampersands(stripped)
    if not stripped.startswith("<svg"):
        fail(
            "invalid_generated_output",
            "SVG does not start with <svg.",
            "Remove wrapper text or markdown fences before <svg>.",
        )
    if "```" in stripped or "file://" in stripped.lower():
        fail(
            "invalid_generated_output",
            "SVG contains markdown fences or local file:// URLs.",
            "Output raw SVG XML only.",
        )
    try:
        root = ET.fromstring(stripped)
    except ET.ParseError as error:
        fail(
            "invalid_generated_output",
            f"SVG is not valid XML: {error}",
            "Fix malformed XML tags or run with --fix-amp.",
        )
    if not root.tag.endswith("svg"):
        fail(
            "invalid_generated_output",
            "XML root element is not <svg>.",
            "Ensure <svg> is the top-level element.",
        )
    return stripped + "\n"


def strip_at_layer_blocks(css_text: str) -> str:
    """Remove `@layer ... { ... }` blocks so remaining text exposes unlayered rules."""
    out: list[str] = []
    idx = 0
    length = len(css_text)
    lowered = css_text.lower()
    while idx < length:
        pos = lowered.find("@layer", idx)
        if pos == -1:
            out.append(css_text[idx:])
            break
        out.append(css_text[idx:pos])
        brace = css_text.find("{", pos)
        semi = css_text.find(";", pos)
        if semi != -1 and (brace == -1 or semi < brace):
            idx = semi + 1
            continue
        if brace == -1:
            out.append(css_text[pos:])
            break
        depth = 0
        cursor = brace
        while cursor < length:
            ch = css_text[cursor]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    cursor += 1
                    break
            cursor += 1
        idx = cursor
    return "".join(out)


def collect_audit_targets(raw_paths: list[str]) -> list[pathlib.Path]:
    """Collect frontend source/markup/style files from files or directories."""
    targets: list[pathlib.Path] = []
    seen: set[pathlib.Path] = set()
    for raw in raw_paths:
        path = resolve_input_path(raw)
        if not path.exists():
            fail("path_not_found", f"Audit path does not exist: {path}", "Pass valid file or directory paths.")
        if path.is_file():
            resolved = path.resolve()
            if resolved not in seen:
                targets.append(resolved)
                seen.add(resolved)
        elif path.is_dir():
            for child in sorted(path.rglob("*")):
                if any(part in SKIP_DIR_NAMES for part in child.parts):
                    continue
                if child.is_file() and child.suffix.lower() in AUDIT_EXTENSIONS:
                    resolved = child.resolve()
                    if resolved not in seen:
                        targets.append(resolved)
                        seen.add(resolved)
    return targets


def audit_single_file(path: pathlib.Path) -> list[dict[str, object]]:
    """Run static visual/CSS QA detectors against one frontend file."""
    findings: list[dict[str, object]] = []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return findings

    ext = path.suffix.lower()
    rel = str(path)

    if ext in {".css", ".html", ".htm"}:
        uses_tailwind = ("@import \"tailwindcss\"" in text) or ("@import 'tailwindcss'" in text) or ("@tailwind utilities" in text)
        if uses_tailwind:
            outside_layers = strip_at_layer_blocks(text)
            if UNLAYERED_RESET_RE.search(outside_layers):
                findings.append(
                    {
                        "severity": "error",
                        "rule": "unlayered_tailwind_reset",
                        "file": rel,
                        "message": "Unlayered universal reset (* { margin: 0; padding: 0; }) overrides Tailwind @layer utilities and zeroes out p-*/m-* spacing.",
                        "fix": "Wrap the reset inside `@layer base { ... }`.",
                    }
                )

    if ext in {".html", ".htm", ".tsx", ".jsx", ".vue", ".svelte"}:
        for match in BG_MEDIA_RE.finditer(text):
            attrs = match.group(1)
            is_positioned = ("inset-0" in attrs or "position: fixed" in attrs or "position: absolute" in attrs) and (
                "fixed" in attrs or "absolute" in attrs
            )
            if is_positioned and not Z_CLASS_RE.search(attrs) and "z-index" not in attrs.lower():
                findings.append(
                    {
                        "severity": "error",
                        "rule": "unlayered_bg_media",
                        "file": rel,
                        "message": "Full-bleed positioned <video>/<canvas> lacks an explicit z-index (`z-0` / `-z-10`), which can occlude static foreground UI.",
                        "fix": "Add `z-0` (or `z-index: 0`) on the media element and `relative z-10` on foreground sections.",
                    }
                )

        for match in IMG_TAG_RE.finditer(text):
            attrs = match.group(1)
            if re.search(r"""src\s*=\s*["']https?://""", attrs, re.IGNORECASE) and not re.search(r"\bonerror\b", attrs, re.IGNORECASE):
                findings.append(
                    {
                        "severity": "warn",
                        "rule": "external_img_no_onerror",
                        "file": rel,
                        "message": "External <img> URL has no `onError` fallback; broken CDN URLs will leak raw alt text.",
                        "fix": "Keep the primary URL and add an `onError` initial/placeholder fallback.",
                    }
                )

    if re.search(r"(?is)\b(?:lorem\s+ipsum|logoipsum)\b", text):
        findings.append(
            {
                "severity": "error",
                "rule": "placeholder_copy_leak",
                "file": rel,
                "message": "Found `lorem ipsum` or `Logoipsum` placeholder text.",
                "fix": "Replace with realistic domain copy or custom brand mark.",
            }
        )

    if ext in {".html", ".htm"}:
        if "file://" in text.lower():
            findings.append(
                {
                    "severity": "error",
                    "rule": "local_file_url",
                    "file": rel,
                    "message": "HTML contains a local `file://` URL.",
                    "fix": "Use relative `./` paths or data/web URLs.",
                }
            )
        root_assets = ROOT_ASSET_RE.findall(text)
        if root_assets:
            findings.append(
                {
                    "severity": "warn",
                    "rule": "root_relative_asset_in_html",
                    "file": rel,
                    "message": f"Standalone HTML references root-relative path `/{root_assets[0]}`, which breaks under `file://` or nested paths.",
                    "fix": "Switch to `./` relative path (or `import.meta.env.BASE_URL`).",
                }
            )

    if re.search(r"(?:from|via|to)-(?:purple|violet|fuchsia)-", text) and re.search(r"\brounded-(?:2xl|3xl)\b", text):
        findings.append(
            {
                "severity": "advisory",
                "rule": "ai_cliche_smell",
                "file": rel,
                "message": "Detected purple/violet gradient classes alongside rounded-2xl/3xl card tokens (Negative Checklist signal).",
                "fix": "Verify this reflects intentional brand styling rather than default AI template drift.",
            }
        )

    return findings


def handle_prepare(args: argparse.Namespace) -> int:
    """Assemble stateless prompt packet(s) under .antigravity-designer/ or -o path."""
    commands = parse_command_list(args.command)
    multiple = len(commands) > 1
    missing_out = [c for c in commands if c in READABLE_OUTPUT_REQUIRED_COMMANDS]
    if missing_out and not args.out:
        fail(
            "missing_output",
            f"`{', '.join(missing_out)}` requires -o with a readable filename.",
            f"Example: design_kit.py prepare {args.command} \"...\" -o review.md",
        )
    files = [read_text_file(p) for p in args.file]
    images = [inspect_image(p, args.max_image_bytes) for p in args.image]
    project_dir = pathlib.Path(args.project).resolve()
    out_dir = project_dir / DEFAULT_OUTPUT_DIR
    seed = resolve_seed(getattr(args, "seed", None))

    for cmd in commands:
        packet = build_prompt_packet(cmd, args.task, files, images, max_chars=args.max_chars, seed=seed)
        out_path = resolve_output_path(args.out, cmd, out_dir, multiple, force_ext="md")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(packet, encoding="utf-8")
        label = f"[{cmd}]" if multiple else ""
        print(f"prompt_path{label}={out_path}")
    return 0


def handle_validate(args: argparse.Namespace) -> int:
    """Validate HTML or SVG output integrity."""
    path = resolve_input_path(args.path)
    if not path.is_file():
        fail("file_not_found", f"File does not exist: {path}", "Provide a valid HTML or SVG file.")
    raw = strip_code_fence(path.read_text(encoding="utf-8"))
    if args.kind == "html":
        validate_html_content(raw)
    else:
        normalized = validate_svg_content(raw, fix_amp=args.fix_amp)
        if args.fix_amp:
            path.write_text(normalized, encoding="utf-8")
    print("integrity=passed")
    print(f"validated_path={path.resolve()}")
    return 0


def handle_audit(args: argparse.Namespace) -> int:
    """Run static CSS/HTML/TSX visual QA checks across files or directories."""
    targets = collect_audit_targets(args.paths)
    if not targets:
        fail("no_audit_targets", "No supported frontend files found under provided path(s).", "Pass .html, .css, .tsx, or a source folder.")
    all_findings: list[dict[str, object]] = []
    for target in targets:
        all_findings.extend(audit_single_file(target))

    errors = [f for f in all_findings if f["severity"] == "error"]
    if args.json:
        print(json.dumps({"files_scanned": len(targets), "errors": len(errors), "findings": all_findings}, ensure_ascii=False, indent=2))
    else:
        print(f"files_scanned={len(targets)}")
        print(f"errors={len(errors)} findings={len(all_findings)}")
        for item in all_findings:
            print(f"[{item['severity'].upper()}] {item['rule']} :: {item['file']}")
            print(f"  detail: {item['message']}")
            print(f"  fix:    {item['fix']}")
    return 1 if errors else 0


def build_parser() -> DesignerArgumentParser:
    """Build top-level argparse specification."""
    parser = DesignerArgumentParser(
        prog="design_kit",
        description="Antigravity Designer local toolkit: prompt packets, HTML/SVG validation, and CSS/visual QA lint.",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_prep = sub.add_parser("prepare", help="Bundle files, screenshots, and design prompt for isolated review or drafting.")
    p_prep.add_argument("command", help="Design mode: diverge, direction, ui, ux, ui,ux, critique, html, or svg.")
    p_prep.add_argument("task", nargs="?", default="Please complete this design task.", help="Design goal.")
    p_prep.add_argument("-f", "--file", action="append", default=[], help="Context file path.")
    p_prep.add_argument("-i", "--image", action="append", default=[], help="Screenshot or visual reference path.")
    p_prep.add_argument("-o", "--out", help="Output prompt filename or path.")
    p_prep.add_argument("--seed", help="Optional hidden inspiration seed (pass 'auto' to generate a fresh random token).")
    p_prep.add_argument("--project", default=".", help="Workspace root for default .antigravity-designer/ output.")
    p_prep.add_argument("--max-chars", type=int, default=DEFAULT_MAX_CHARS)
    p_prep.add_argument("--max-image-bytes", type=int, default=DEFAULT_MAX_IMAGE_BYTES)
    p_prep.set_defaults(func=handle_prepare)

    p_val = sub.add_parser("validate", help="Validate HTML or SVG structural integrity.")
    p_val.add_argument("kind", choices=["html", "svg"], help="Artifact type to validate.")
    p_val.add_argument("path", help="Path to HTML or SVG file.")
    p_val.add_argument("--fix-amp", action="store_true", help="Escape bare & to &amp; in SVG before validating.")
    p_val.set_defaults(func=handle_validate)

    p_aud = sub.add_parser("audit", help="Scan HTML/CSS/TSX for Tailwind reset, z-index occlusion, placeholder, and path traps.")
    p_aud.add_argument("paths", nargs="+", help="Files or directories to scan.")
    p_aud.add_argument("--json", action="store_true", help="Emit JSON output.")
    p_aud.set_defaults(func=handle_audit)

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
