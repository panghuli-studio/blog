from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://blog.panghuli.tech"


def robots_allows(robots, agent, path):
    """按 RFC 9309 和 Google 的解析方式判断：同名 user-agent 的组合并，最长规则胜出，等长时 allow 胜出。
    标准库 urllib.robotparser 按先后取第一条规则，空行还会截断分组，和 Google 不一致。"""
    groups, agents, rules, in_rules = {}, [], [], False
    for line in robots.splitlines():
        key, _, value = line.split("#", 1)[0].partition(":")
        key, value = key.strip().lower(), value.strip()
        if key == "user-agent":
            if in_rules:
                agents, rules, in_rules = [], [], False
            agents.append(value.lower())
            for name in agents:
                groups.setdefault(name, rules)
            rules = groups[agents[0]]
            for name in agents:
                groups[name] = rules
        elif key in ("allow", "disallow") and agents:
            in_rules = True
            if value:
                rules.append((key == "allow", value))
    matched = groups.get(agent.lower(), groups.get("*", []))
    best = (-1, True)
    for allow, pattern in matched:
        regex = "".join(".*" if c == "*" else "$" if c == "$" and i == len(pattern) - 1 else re.escape(c)
                        for i, c in enumerate(pattern))
        if re.match(regex, path) and (len(pattern), allow) > best:
            best = (len(pattern), allow)
    return best[1]


class HeadParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals, self.json_ld, self.h1, self.meta = [], [], 0, {}
        self.canonical_modifiers = set()
        self._json_ld = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href"))
            self.canonical_modifiers.update(attrs.keys() & {"type", "media", "lang", "hreflang"})
        elif tag == "meta" and attrs.get("name"):
            self.meta[attrs["name"]] = attrs.get("content")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "script" and attrs.get("type") == "application/ld+json":
            self._json_ld = ""

    def handle_data(self, data):
        if self._json_ld is not None:
            self._json_ld += data

    def handle_endtag(self, tag):
        if tag == "script" and self._json_ld is not None:
            self.json_ld.append(self._json_ld)
            self._json_ld = None


class HomeParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = None
        self.summaries = 0
        self.graph = self.fullscreen = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if tag == "html":
            self.lang = attrs.get("lang")
        if "summary" in classes:
            self.summaries += 1
        if "contribution-graph" in classes:
            self.graph = True
        if "home-profile" in classes and "data-fullscreen" in attrs:
            self.fullscreen = True


class SeoChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="blog-seo-")
        cls.public = Path(cls.tmp.name)
        environment = dict(os.environ, PATH=str(ROOT / "node_modules/.bin") + os.pathsep + os.environ["PATH"])
        subprocess.run(
            ["hugo", "--environment", "production", "--minify", "--destination", cls.tmp.name],
            cwd=ROOT, env=environment, text=True, capture_output=True, check=True, timeout=120,
        )

        sitemap = (cls.public / "sitemap.xml").read_text()
        sitemap_urls = []
        if "<sitemapindex" in sitemap:
            for sub in re.findall(r"<loc>([^<]+)</loc>", sitemap):
                sub_path = cls.public / unquote(sub.removeprefix(SITE + "/"))
                sitemap_urls.extend(re.findall(r"<loc>([^<]+)</loc>", sub_path.read_text()))
        else:
            sitemap_urls = re.findall(r"<loc>([^<]+)</loc>", sitemap)
        cls.pages = {}
        for url in sitemap_urls:
            path = cls.public / unquote(url.removeprefix(SITE + "/")) / "index.html"
            parser = HeadParser()
            parser.feed(path.read_text())
            cls.pages[url] = parser

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_renamed_taxonomy_urls_redirect_to_existing_topics(self):
        redirects = {
            "/series/page/2/": "/series/",
            "/tags/page/3/": "/tags/",
            "/categories/optimism/": "/tags/optimism/",
            "/categories/cryptography/": "/categories/密码学/",
            "/categories/raspi/": "/tags/raspberry-pi/",
            "/categories/distribute-storage/": "/tags/distributed-storage/",
            "/categories/grpc/": "/tags/grpc/",
            "/categories/protocol/": "/tags/protobuf/",
            "/categories/solidity/": "/tags/solidity/",
            "/tags/share/": "/tags/file-sharing/",
            "/tags/k8s/": "/tags/kubernetes/",
            "/tags/raspi/": "/tags/raspberry-pi/",
            "/tags/brew/": "/tags/homebrew/",
            "/tags/explorer/": "/tags/block-explorer/",
        }
        for old, current in redirects.items():
            with self.subTest(old=old):
                alias = self.public / old.lstrip("/") / "index.html"
                self.assertTrue(alias.is_file(), f"Missing legacy URL: {old}")
                parser = HeadParser()
                parser.feed(alias.read_text())
                self.assertEqual([unquote(url) for url in parser.canonicals], [SITE + current])
                self.assertRegex(alias.read_text(), r'http-equiv=[\"\']?refresh')
                self.assertTrue((self.public / current.lstrip("/") / "index.html").is_file())
                self.assertNotIn(SITE + old, self.pages)

    def test_unfinished_posts_are_accessible_but_not_submitted_for_indexing(self):
        paths = [
            "/posts/brew/",
            "/posts/ethereum/optimism/bedrock/op-sequencer-batch-submitter/",
            "/posts/ethereum/optimism/bedrock/op-l2-output-submitter/",
            "/posts/understanding-plonk/",
        ]
        for path in paths:
            with self.subTest(path=path):
                parser = HeadParser()
                parser.feed((self.public / path.lstrip("/") / "index.html").read_text())
                self.assertEqual(parser.meta.get("robots"), "noindex, follow")
                self.assertEqual(parser.canonicals, [SITE + path])
                self.assertNotIn(SITE + path, self.pages)

    def test_site_icons_are_small_and_present(self):
        # 图标和头像每页都加载，原图 2850px、4.7 MB 时首页移动端 LCP 4.1 s。
        for name in ["images/logo.webp", "images/profile.webp", "apple-touch-icon.png"]:
            with self.subTest(name=name):
                self.assertLess((self.public / name).stat().st_size, 100_000)

    def test_robots_lets_google_fetch_assets_and_find_sitemap(self):
        robots = (self.public / "robots.txt").read_text()
        for path in ["/css/main.min.css", "/js/main.min.js", "/images/profile.webp", "/tags/chainlink/", "/posts/"]:
            with self.subTest(path=path):
                self.assertTrue(robots_allows(robots, "Googlebot", path))
        self.assertFalse(robots_allows(robots, "Googlebot", "/posts/antlr/index.md"))
        self.assertIn(f"\nSitemap: {SITE}/sitemap.xml", robots)

    def test_sitemap_pages_have_one_https_canonical_and_one_h1(self):
        self.assertGreater(len(self.pages), 100)
        for url, page in self.pages.items():
            with self.subTest(url=url):
                self.assertTrue(url.startswith(SITE + "/"))
                self.assertEqual(page.canonicals, [url])
                self.assertFalse(page.canonical_modifiers)
                self.assertEqual(page.h1, 1)
                self.assertNotIn("noindex", page.meta.get("robots", ""))

    def test_home_metadata_and_structure(self):
        html = (self.public / "index.html").read_text()
        home = HomeParser()
        home.feed(html)
        self.assertEqual(home.lang, "zh-CN")
        self.assertIn("<title>phenix3443's blog</title>", html)
        self.assertEqual(self.pages[SITE + "/"].canonicals, [SITE + "/"])
        self.assertEqual(home.summaries, 10)
        self.assertTrue(home.graph)
        self.assertTrue(home.fullscreen)

    def test_archives_canonical_is_itself(self):
        parser = HeadParser()
        parser.feed((self.public / "archives/index.html").read_text())
        self.assertEqual(parser.canonicals, [f"{SITE}/archives/"])
        self.assertEqual(parser.json_ld, [])

    def test_structured_data_parses_and_posts_have_article_and_breadcrumbs(self):
        for url, page in self.pages.items():
            with self.subTest(url=url):
                items = [json.loads(block) for block in page.json_ld]
                types = [item["@type"] for item in items]
                if "/posts/" in url and not url.endswith("/posts/"):
                    self.assertEqual(types, ["BlogPosting", "BreadcrumbList"])
                    article, breadcrumbs = items
                    self.assertEqual(article["url"], url)
                    self.assertTrue(article["author"]["url"].startswith("https://"))
                    self.assertTrue(article["datePublished"] and article["dateModified"])
                    trail = breadcrumbs["itemListElement"]
                    expected_home = SITE + "/en/" if url.startswith(SITE + "/en/") else SITE + "/"
                    self.assertEqual(trail[0]["item"], expected_home)
                    self.assertEqual(trail[-1]["name"], article["headline"])
                    self.assertEqual([item["position"] for item in trail], list(range(1, len(trail) + 1)))
                elif url in (SITE + "/", SITE + "/en/"):
                    self.assertEqual(types, ["WebSite"])

    def test_list_pages_have_their_own_description(self):
        site_description = self.pages[SITE + "/"].meta["description"]
        for url, page in self.pages.items():
            if re.search(r"/(tags|categories|series)/", url):
                with self.subTest(url=url):
                    self.assertNotEqual(page.meta["description"], site_description)

    def test_internal_links_resolve(self):
        broken = set()
        for html in self.public.glob("**/*.html"):
            page_url = SITE + "/" + html.relative_to(self.public).as_posix()
            for href in re.findall(r"<a\s[^>]*?href=(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+))", html.read_text()):
                url = urlsplit(urljoin(page_url, next(part for part in href if part) if any(href) else ""))
                if url.netloc != urlsplit(SITE).netloc or url.path.startswith("/cdn-cgi/"):
                    continue
                target = self.public / unquote(url.path).lstrip("/")
                if not (target.is_file() or (target / "index.html").is_file()):
                    broken.add(f"{html.relative_to(self.public)} -> {url.path}")
        self.assertEqual(sorted(broken), [])

    def test_sitemap_pages_have_unique_titles(self):
        titles_by_lang = {"zh": {}, "en": {}}
        for url in self.pages:
            lang = "en" if url.startswith(SITE + "/en/") else "zh"
            html = (self.public / unquote(url.removeprefix(SITE + "/")) / "index.html").read_text()
            title = re.search(r"<title>([^<]*)</title>", html).group(1)
            titles_by_lang[lang].setdefault(title, []).append(url)
        for lang, titles in titles_by_lang.items():
            with self.subTest(lang=lang):
                self.assertEqual({title: urls for title, urls in titles.items() if len(urls) > 1}, {})
