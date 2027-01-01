#!/usr/bin/env python3
"""Refresh the Recent Writing block in README.md from https://lizliz.xyz/rss.xml."""
import email.utils, pathlib, re, urllib.request, xml.etree.ElementTree as ET

README = pathlib.Path(__file__).resolve().parents[1] / "README.md"
FEED = "https://lizliz.xyz/rss.xml"
MAX_POSTS = 6

with urllib.request.urlopen(urllib.request.Request(FEED, headers={"User-Agent": "profile-readme"}), timeout=20) as r:
    root = ET.fromstring(r.read())

lines = []
for item in root.findall("./channel/item")[:MAX_POSTS]:
    title = (item.findtext("title") or "").strip().replace("[", "\\[").replace("]", "\\]")
    link = (item.findtext("link") or "").strip()
    date = email.utils.parsedate_to_datetime(item.findtext("pubDate")).strftime("%Y-%m-%d")
    lines.append(f"- <samp>{date}</samp> — [{title}]({link})")
if not lines:
    raise SystemExit("empty feed; keep README unchanged")

text = README.read_text(encoding="utf-8")
new = re.sub(r"(<!-- WRITING:START -->\n).*?(<!-- WRITING:END -->)", lambda m: m.group(1) + "\n".join(lines) + "\n" + m.group(2), text, flags=re.S)
if new != text:
    README.write_text(new, encoding="utf-8")
