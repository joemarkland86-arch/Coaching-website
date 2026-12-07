#!/usr/bin/env python3
"""Dependency-free PR quality gate. Run with --self-test or --base REF --allow PATH."""
import argparse
import collections
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unittest
from urllib.parse import urlsplit, parse_qsl

URL = re.compile(r'https?://[^\s<>"\x27\x60\\]+', re.I)
TRACKING = {"source", "utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "fbclid", "gclid"}
ATTR = re.compile(r'\b(?:href|src|action)\s*=\s*["\x27]([^"\x27]+)', re.I)
SCOPE = re.compile(r'^\s*(?:[-*+]\s+)?(?:\*\*|__)?Scope:(?:\*\*|__)?\s*`?([^`\s]+)`?\s*$')
JSONLD = re.compile(r'<script\b[^>]*type=["\x27]application/ld\+json["\x27][^>]*>(.*?)</script\s*>', re.I | re.S)

def git(*args):
    return subprocess.check_output(["git", *args], text=True, encoding="utf-8")

def tracked_urls(source):
    bad = collections.Counter()
    source = html.unescape(source)
    # Absolute URLs anywhere, plus relative links in href/src/action attributes.
    relative = [v for v in ATTR.findall(source) if not v.lower().startswith(("http://", "https://"))]
    for match in URL.findall(source) + relative:
        try:
            url = urlsplit(match.rstrip(").,;"))
            for key, value in parse_qsl(url.query, keep_blank_values=True):
                if key.lower() in TRACKING or key.lower().startswith("utm_"):
                    bad[(url.netloc, url.path, key.lower(), value)] += 1
        except ValueError:
            continue
    return bad

def content_checks(before, after):
    errors = []
    for (host, path, key, _), count in (tracked_urls(after) - tracked_urls(before)).items():
        errors.append(f"New tracking parameter {key} on {host}{path} ({count})")
    for block in JSONLD.findall(after):
        try:
            json.loads(block)
        except ValueError as e:
            errors.append(f"Invalid JSON-LD: {e}")
    return errors

def scope_checks(changed, allowed):
    if not allowed:
        return ["No scope declared: supply exact --allow paths or PR body lines 'Scope: path'."]
    return [f"Outside declared scope: {p}" for p in sorted(set(changed) - set(allowed))]

def declared_scope(body):
    # Accepts plain, indented, bulleted, bold or backticked lines, e.g. "- **Scope:** `index.html`".
    return [m.group(1) for m in map(SCOPE.match, body.splitlines()) if m]

def run(base, allowed):
    # Disable rename detection: renames require approval of both paths.
    changed = git("diff", "--name-only", "--no-renames", "-z", base, "HEAD").split("\0")
    changed = [p for p in changed if p]
    errors = scope_checks(changed, allowed)
    for path in changed:
        if Path(path).suffix.lower() not in {".html", ".js", ".jsx", ".ts", ".tsx"}:
            continue
        try:
            after = git("show", f"HEAD:{path}")
        except subprocess.CalledProcessError:
            continue  # deleted file: still covered by scope
        try:
            before = git("show", f"{base}:{path}")
        except subprocess.CalledProcessError:
            before = ""
        errors.extend(f"{path}: {e}" for e in content_checks(before, after))
    for error in errors:
        print("FAIL:", error)
    if errors:
        return 1
    print(f"PASS: declared file scope and static checks ({len(changed)} changed files).")
    print("NOT TESTED: factual claims, pricing, browser behaviour, accessibility, live links, payment, deployment.")
    return 0

class Tests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(content_checks("", '<a href="https://example.com/a">x</a>'), [])
    def test_tracking(self):
        self.assertTrue(content_checks("", "https://example.com/?source=chatgpt"))
    def test_utm(self):
        self.assertTrue(content_checks("", "https://example.com/?a=1&amp;utm_source=x"))
    def test_case(self):
        self.assertTrue(content_checks("", "https://example.com/?UTM_SOURCE=x"))
    def test_legacy(self):
        s = "https://example.com/?utm_source=x"
        self.assertEqual(content_checks(s, s), [])
        self.assertTrue(content_checks(s, s + " " + s))
    def test_jsonld_valid(self):
        self.assertEqual(content_checks("", '<script type="application/ld+json">{"x":1}</script>'), [])
    def test_jsonld_invalid(self):
        self.assertTrue(content_checks("", '<script type="application/ld+json">{oops}</script>'))
    def test_scope_pass(self):
        self.assertEqual(scope_checks(["index.html"], ["index.html"]), [])
    def test_scope_fail(self):
        self.assertTrue(scope_checks(["CNAME"], ["index.html"]))
    def test_scope_empty(self):
        self.assertTrue(scope_checks([], []))
    def test_scope_exact(self):
        self.assertTrue(scope_checks(["about/index.html"], ["about/"]))
    def test_scope_body(self):
        self.assertEqual(declared_scope("Scope: index.html\nScope: about/index.html\nother"), ["index.html","about/index.html"])
    def test_scope_body_markdown(self):
        body = "    Scope: a.html\n- Scope: b.html\n**Scope:** `c.html`\nNo Scope: here"
        self.assertEqual(declared_scope(body), ["a.html", "b.html", "c.html"])
    def test_relative_tracking(self):
        self.assertTrue(content_checks("", '<a href="/about/?utm_source=x">x</a>'))
    def test_absolute_href_counted_once(self):
        s = '<a href="https://example.com/?utm_source=x">x</a>'
        self.assertEqual(content_checks(s, s), [])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--base")
    parser.add_argument("--allow", action="append", default=[])
    args = parser.parse_args()
    if args.self_test:
        unittest.main(argv=[sys.argv[0]])
    elif args.base:
        sys.exit(run(args.base, args.allow))
    elif os.getenv("GITHUB_EVENT_PATH"):
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
        pr = event["pull_request"]
        base = git("merge-base", pr["base"]["sha"], "HEAD").strip()
        sys.exit(run(base, declared_scope(pr.get("body") or "")))
    else:
        parser.error("Provide --self-test or --base with --allow paths.")
