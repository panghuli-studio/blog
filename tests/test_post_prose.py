import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_post_prose as prose  # noqa: E402


class PostProseChecks(unittest.TestCase):
    def test_accepts_well_paced_post(self):
        para = "这是一段围绕单一主题展开的中文正文，包含足够的背景、原因和做法说明，用来验证正常的中文博客段落不会被误判为过短或者过长。" * 2
        md = f"---\ntitle: test\n---\n\n{para}\n\n## 第一节\n\n{para}\n\n- 列表项一\n- 列表项二\n\n{para}\n"
        self.assertEqual(prose.check_disclaimers(prose.markdown_text(md), "p.md"), [])
        self.assertEqual(prose.check_density(md, "p.md"), [])
        self.assertEqual(prose.check_flow(md, "p.md"), [])
        self.assertEqual(prose.check_indent(md, "p.md"), [])

    def test_flags_disclaimer_boilerplate(self):
        md = "流程概念示意，仅供参考，不承诺审核时长。"
        issues = prose.check_disclaimers(prose.markdown_text(md), "p.md")
        self.assertTrue(any("不承诺" in i for i in issues))
        self.assertTrue(any("仅为示意" in i for i in issues))
        self.assertTrue(any("概念示意" in i for i in issues))

    def test_flags_consecutive_short_paragraphs_and_ratio(self):
        md = "---\ntitle: test\n---\n\n短段落一。\n\n短段落二。\n\n短段落三。\n"
        issues = prose.check_flow(md, "p.md")
        self.assertTrue(any("连续 3 段" in i for i in issues))
        self.assertTrue(any("3/3 段" in i for i in issues))

    def test_flags_overlong_paragraph_and_bare_section(self):
        long_para = "字" * 230
        bare_para = "字" * 180
        md = f"---\ntitle: test\n---\n\n{long_para}\n\n## 长节\n\n{bare_para}\n\n{bare_para}\n"
        issues = prose.check_density(md, "p.md")
        self.assertTrue(any("单段 230 汉字" in i for i in issues))
        self.assertTrue(any("小节「长节」" in i for i in issues))

    def test_flags_typed_indentation(self):
        md = "---\ntitle: test\n---\n\n\u3000手动全角缩进的段落。\n"
        issues = prose.check_indent(md, "p.md")
        self.assertEqual(len(issues), 1)
        self.assertIn("手动段首缩进", issues[0])


if __name__ == "__main__":
    unittest.main()
