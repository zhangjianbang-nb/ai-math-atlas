#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify a list of arXiv IDs (argv) against the official API. Run on spark8a24."""
import urllib.request, json, sys, time
import xml.etree.ElementTree as ET

IDS = sys.argv[1:]
out = {}
for i in range(0, len(IDS), 20):
    chunk = IDS[i:i+20]
    url = "https://export.arxiv.org/api/query?id_list=" + ",".join(chunk) + "&max_results=50"
    req = urllib.request.Request(url, headers={"User-Agent": "atlas-verify/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        xml = r.read().decode("utf-8", "replace")
    ns = {"a": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(xml)
    for e in root.findall("a:entry", ns):
        aid = e.find("a:id", ns).text.split("/abs/")[-1]
        title = " ".join(e.find("a:title", ns).text.split())
        authors = [a.find("a:name", ns).text for a in e.findall("a:author", ns)]
        pub = e.find("a:published", ns).text[:10]
        out[aid] = {"title": title, "authors": authors[:4], "published": pub}
    time.sleep(3)

missing = [x for x in IDS if x not in out and x.split("v")[0] not in out]
print(json.dumps({"found": out, "missing": missing, "requested": len(IDS), "returned": len(out)}, ensure_ascii=False, indent=1))
