"""检查文章正文与配图文字：免责套词、段落长度与节奏、无视觉块长小节、手动段首缩进。规则见 docs/writing.md。"""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BASELINE = Path(__file__).with_suffix(".baseline")

END = "。！？!?\n"
DISCLAIMER_PATTERNS = [
    ("不承诺", re.compile(r"不(?:作|做)?(?:任何)?承诺")),
    ("不代表…也不…", re.compile(rf"不代表[^{END}]*?也不(?:表示|代表|意味着|等于|说明)")),
    (
        "类比或图只用来…不代表…",
        re.compile(
            rf"(?:类比|比喻|例子|示例|本文|这篇|文章|本图|这张图|示意图|流程图|图中|上图|下图)[^{END}]{{0,30}}?"
            rf"只(?:用来|用于|是为了|为了|是)[^{END}]*?不(?:代表|表示|意味着|等于)"
        ),
    ),
    ("仅为示意", re.compile(r"仅(?:为|作|供|是)?示意|仅(?:供|作|为)参考")),
    ("概念示意", re.compile(r"(?:概念|流程|原理|结构)示意(?!图)")),
    ("不构成", re.compile(r"不构成")),
    ("免责", re.compile(r"免责")),
    ("不作任何保证", re.compile(r"不(?:作|做)任何(?:保证|担保)")),
]

COMMENT = re.compile(r"<!--.*?-->", re.S)
CODE = re.compile(r"^(```|~~~).*?^\1[^\n]*$|`[^`\n]*`", re.S | re.M)
SVG_SKIP = re.compile(r"<(style|metadata|script)\b.*?</\1\s*>", re.S | re.I)
HAN = re.compile(r"[\u4e00-\u9fff]")
FRONT = re.compile(r"\A(?:---\n.*?\n---|\+\+\+\n.*?\n\+\+\+)\n", re.S)
FENCE = re.compile(r"^(```|~~~)[^\n]*\n.*?^\1[^\n]*$", re.S | re.M)
FIGURE = re.compile(r"!\[[^\]]*\]\([^)]+\)|<!--\s*image:")
INDENT = re.compile(r"^[ \t]*(?:\u3000|&(?:emsp|ensp|nbsp|#12288|#x3000);)")
VISUAL = re.compile(r"\s*(?:!\[|<!--\s*image:|\||[-*+]\s|\d+[.)]\s|>|\{\{[<%]|```|~~~|<figure|<table|<img)")

MAX_HAN = 2800
PARA_MAX = 220
BARE_SECTION = 350
RUN_HAN = 100
RUN_LEN = 3


def markdown_text(md: str) -> str:
    return CODE.sub(" ", COMMENT.sub(" ", md))


def svg_text(svg: str) -> str:
    body = SVG_SKIP.sub(" ", COMMENT.sub(" ", svg))
    return "\n".join(t.strip() for t in re.split(r"<[^>]*>", body) if t.strip())


def check_disclaimers(text: str, where: str) -> list[str]:
    found: list[str] = []
    for name, pattern in DISCLAIMER_PATTERNS:
        for m in pattern.finditer(text):
            start = max(text.rfind(c, 0, m.start()) for c in END) + 1
            ends = [i for c in END if (i := text.find(c, m.end())) >= 0]
            sentence = " ".join(text[start : min(ends, default=len(text))].split())[:120]
            finding = f"{where}\tdisclaimer\t{name}: 「{sentence}」"
            if finding not in found:
                found.append(finding)
    return found


def blocks(md: str):
    body = FENCE.sub("\n\n```\n\n", FRONT.sub("", md.replace("\r\n", "\n")))
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        if m := re.match(r"##\s+(.*)", block):
            yield "section", m.group(1).splitlines()[0].strip()
            block = "\n".join(block.splitlines()[1:]).strip()
        if block.startswith("#"):
            yield "heading", ""
        elif VISUAL.match(block) or FIGURE.search(block):
            yield "visual", ""
        elif block and HAN.search(text := COMMENT.sub("", block).strip()):
            yield "para", text


def check_density(md: str, where: str) -> list[str]:
    paras: list[tuple[int, str]] = []
    sections: list[list] = []
    for kind, text in blocks(md):
        if kind == "section":
            sections.append([text, 0, False])
        elif kind == "visual" and sections:
            sections[-1][2] = True
        elif kind == "para":
            n = len(HAN.findall(text))
            paras.append((n, text))
            if sections:
                sections[-1][1] += n
    found: list[str] = []
    total = sum(n for n, _ in paras)
    if total > MAX_HAN:
        found.append(f"{where}\tdensity\t正文段落共 {total} 汉字，超过 {MAX_HAN} 上限")
    for n, text in paras:
        if n > PARA_MAX:
            found.append(f"{where}\tdensity\t单段 {n} 汉字，超过 {PARA_MAX}：「{text[:24]}…」")
    for title, n, visual in sections:
        if n > BARE_SECTION and not visual:
            found.append(f"{where}\tdensity\t小节「{title}」有 {n} 汉字且缺少表格/列表/代码块/引用")
    return found


def check_flow(md: str, where: str) -> list[str]:
    runs: list[list[tuple[int, str]]] = []
    run: list[tuple[int, str]] = []
    short = 0
    paras = 0
    for kind, text in [*blocks(md), ("end", "")]:
        if kind == "para":
            paras += 1
        if kind == "para" and (n := len(HAN.findall(text))) < RUN_HAN:
            run.append((n, text))
            short += 1
        elif kind != "para" or run:
            if len(run) >= RUN_LEN:
                runs.append(run)
            run = []
    found = [
        f"{where}\tparagraphs\t连续 {len(r)} 段不足 {RUN_HAN} 汉字（{', '.join(str(n) for n, _ in r)}），起于「{r[0][1][:24]}…」"
        for r in runs
    ]
    if paras >= RUN_LEN and short * 2 > paras:
        found.append(f"{where}\tparagraphs\t{short}/{paras} 段不足 {RUN_HAN} 汉字，超过一半")
    return found


def check_indent(md: str, where: str) -> list[str]:
    body = FENCE.sub("", FRONT.sub("", md.replace("\r\n", "\n")))
    return [
        f"{where}\tindent\t手动段首缩进：「{line.strip()[:24]}…」"
        for line in body.splitlines()
        if INDENT.match(line)
    ]


def check_file(file: Path, root: Path = ROOT) -> list[str]:
    rel = file.relative_to(root).as_posix() if file.is_relative_to(root) else file.as_posix()
    text = file.read_text(encoding="utf-8", errors="replace")
    if file.suffix.lower() == ".svg":
        return check_disclaimers(svg_text(text), rel)
    if file.suffix.lower() != ".md" or file.name.endswith(".en.md") or file.name == "_index.md":
        return []
    return (
        check_disclaimers(markdown_text(text), rel)
        + check_density(text, rel)
        + check_flow(text, rel)
        + check_indent(text, rel)
    )


def find_issues(posts_root: Path = ROOT / "content" / "posts", root: Path = ROOT) -> list[str]:
    issues: list[str] = []
    if not posts_root.exists():
        return issues
    for file in sorted(posts_root.rglob("*")):
        if file.is_file() and file.suffix.lower() in (".md", ".svg"):
            issues.extend(check_file(file, root))
    return issues


def main(argv: list[str]) -> int:
    update = "--update-baseline" in argv
    paths = [a for a in argv if not a.startswith("-")]
    if paths:
        issues: list[str] = []
        for raw in paths:
            target = Path(raw).resolve()
            if target.is_dir():
                issues.extend(find_issues(target, ROOT))
            elif target.is_file():
                issues.extend(check_file(target, ROOT))
        for issue in issues:
            print(issue)
        return 1 if issues else 0

    issues = find_issues()
    if update:
        BASELINE.write_text("".join(f"{issue}\n" for issue in sorted(set(issues))), encoding="utf-8")
        print(f"已写入 {len(set(issues))} 条存量问题到 {BASELINE.relative_to(ROOT)}")
        return 0
    known = set(BASELINE.read_text(encoding="utf-8").splitlines()) if BASELINE.exists() else set()
    new = sorted(set(issues) - known)
    stale = sorted(known - set(issues))
    for issue in new:
        print(f"新增问题：{issue}")
    for issue in stale:
        print(f"基线里的问题已修复，从 {BASELINE.name} 删除这一行：{issue}")
    print(f"正文检查：存量 {len(known & set(issues))} 条，新增 {len(new)} 条，已修复未删 {len(stale)} 条", file=sys.stderr)
    return 1 if new or stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
