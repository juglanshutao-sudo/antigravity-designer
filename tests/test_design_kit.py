"""Offline unit and hygiene tests for antigravity-designer."""

from __future__ import annotations

import pathlib
import struct
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import design_kit as dk  # noqa: E402


def make_minimal_png(width: int, height: int) -> bytes:
    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + ihdr_data + b"\x00\x00\x00\x00"


class PrepareAndValidationTests(unittest.TestCase):
    def test_prepare_diverge_critique_ui_ux_and_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            shot = root / "screen.png"
            shot.write_bytes(make_minimal_png(1440, 900))
            src = root / "App.tsx"
            src.write_text("export function App() { return <main>Hi</main>; }\n", encoding="utf-8")

            self.assertEqual(
                dk.main(
                    ["prepare", "diverge", "设计一个极简音频工具首页", "--seed", "auto", "--project", str(root), "-o", "div.md"]
                ),
                0,
            )
            div_text = (root / ".antigravity-designer" / "div.md").read_text(encoding="utf-8")
            self.assertIn("Hidden Inspiration Seed", div_text)
            self.assertIn("Antigravity Designer Prompt Packet (diverge)", div_text)
            self.assertIn("Negative Checklist", div_text)
            self.assertIn("Positive Checklist", div_text)
            self.assertIn("image-generator", div_text)

            self.assertEqual(
                dk.main(["prepare", "critique", "盲审渲染截图", "-i", str(shot), "--project", str(root), "-o", "crit.md"]),
                0,
            )
            crit_text = (root / ".antigravity-designer" / "crit.md").read_text(encoding="utf-8")
            self.assertIn("1440x900", crit_text)
            self.assertIn("read_file", crit_text)
            self.assertIn("9/10", crit_text)

            self.assertEqual(
                dk.main(["prepare", "ui,ux", "评审首页", "-f", str(src), "--project", str(root), "-o", "rev.md"]),
                0,
            )
            self.assertTrue((root / ".antigravity-designer" / "rev-ui.md").is_file())
            self.assertTrue((root / ".antigravity-designer" / "rev-ux.md").is_file())

            self.assertEqual(dk.main(["prepare", "html", "概念页", "--project", str(root)]), 0)
            html_packets = list((root / ".antigravity-designer").glob("*-html.md"))
            self.assertEqual(len(html_packets), 1)
            html_text = html_packets[0].read_text(encoding="utf-8")
            self.assertIn("@layer base", html_text)
            self.assertIn("cubic-bezier(0.22, 1, 0.36, 1)", html_text)

    def test_validate_html_and_svg_strict_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            good = root / "ok.html"
            good.write_text(
                "<!doctype html><html><head><title>A</title></head><body><h1>Studio</h1></body></html>",
                encoding="utf-8",
            )
            self.assertEqual(dk.main(["validate", "html", str(good)]), 0)

            for name, bad_html in [
                ("lorem.html", "<!doctype html><html><head></head><body>Lorem ipsum dolor</body></html>"),
                ("logoipsum.html", "<!doctype html><html><head></head><body><span>Logoipsum</span></body></html>"),
                ("fileurl.html", "<!doctype html><html><head></head><body><img src='file:///tmp/a.png'></body></html>"),
                ("fence.html", "<!doctype html><html><head></head><body><pre>```</pre></body></html>"),
            ]:
                bad_path = root / name
                bad_path.write_text(bad_html, encoding="utf-8")
                with self.assertRaises(SystemExit, msg=name):
                    dk.main(["validate", "html", str(bad_path)])

            svg = root / "mark.svg"
            svg.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><text>A & B</text></svg>',
                encoding="utf-8",
            )
            with self.assertRaises(SystemExit):
                dk.main(["validate", "svg", str(svg)])
            self.assertEqual(dk.main(["validate", "svg", str(svg), "--fix-amp"]), 0)
            self.assertIn("A &amp; B", svg.read_text(encoding="utf-8"))


class AuditTests(unittest.TestCase):
    def test_audit_detects_real_css_and_visual_qa_traps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)

            bad_css = root / "bad.css"
            bad_css.write_text('@import "tailwindcss";\n* { margin: 0; padding: 0; }\n', encoding="utf-8")
            good_css = root / "good.css"
            good_css.write_text(
                '@import "tailwindcss";\n@layer base { *, *::before, *::after { margin: 0; padding: 0; } }\n',
                encoding="utf-8",
            )
            self.assertEqual(dk.main(["audit", str(bad_css)]), 1)
            self.assertEqual(dk.main(["audit", str(good_css)]), 0)

            bad_tsx = root / "HeroBad.tsx"
            bad_tsx.write_text(
                '<section className="bg-gradient-to-r from-purple-500 rounded-3xl">'
                '<video className="absolute inset-0 object-cover" />'
                '<img src="https://example.com/a.jpg" /></section>',
                encoding="utf-8",
            )
            good_tsx = root / "HeroGood.tsx"
            good_tsx.write_text(
                '<section><video className="absolute inset-0 z-0 object-cover" />'
                '<div className="relative z-10">OK</div></section>',
                encoding="utf-8",
            )
            self.assertEqual(dk.main(["audit", str(bad_tsx)]), 1)
            bad_rules = {f["rule"] for f in dk.audit_single_file(bad_tsx)}
            self.assertIn("unlayered_bg_media", bad_rules)
            self.assertIn("external_img_no_onerror", bad_rules)
            self.assertIn("ai_cliche_smell", bad_rules)
            self.assertEqual(dk.main(["audit", str(good_tsx)]), 0)

            bad_html = root / "page.html"
            bad_html.write_text(
                '<!doctype html><html><head></head><body>'
                '<p>Logoipsum</p><img src="/logo.svg" onerror="this.hidden=true"></body></html>',
                encoding="utf-8",
            )
            html_rules = {f["rule"] for f in dk.audit_single_file(bad_html)}
            self.assertIn("placeholder_copy_leak", html_rules)
            self.assertIn("root_relative_asset_in_html", html_rules)


class SkillHygieneTests(unittest.TestCase):
    def test_runtime_skill_is_pure_antigravity_and_private_free(self) -> None:
        forbidden = (
            "codex",
            "zenmux",
            "grok-4.5",
            "$imagegen",
            "view_image",
            "state_5.sqlite",
            "89" + "100",
            "d:\\" + "dev",
            "cloudfront.net",
            "higgs.ai",
        )
        runtime_files = [
            REPO_ROOT / "SKILL.md",
            REPO_ROOT / "scripts" / "design_kit.py",
            REPO_ROOT / "scripts" / "design_prompts.py",
            *sorted((REPO_ROOT / "references").glob("*.md")),
            *sorted((REPO_ROOT / "examples").glob("*.md")),
        ]
        for path in runtime_files:
            lowered = path.read_text(encoding="utf-8").lower()
            for token in forbidden:
                self.assertNotIn(token, lowered, msg=f"Found `{token}` in {path.relative_to(REPO_ROOT)}")

        skill_text = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = skill_text.split("---", 2)[1]
        self.assertIn("name: antigravity-designer", frontmatter)
        self.assertIn("description:", frontmatter)

        templates = sorted((REPO_ROOT / "examples").glob("0*.md"))
        self.assertEqual(len(templates), 5)
        for path in templates:
            text = path.read_text(encoding="utf-8")
            self.assertIn("## Palette & Tokens", text, msg=path.name)
            self.assertIn("## Typography", text, msg=path.name)
            self.assertIn("## Explicit Prohibitions", text, msg=path.name)
            self.assertIn("## Copyable Spec Prompt Skeleton", text, msg=path.name)


if __name__ == "__main__":
    unittest.main()
