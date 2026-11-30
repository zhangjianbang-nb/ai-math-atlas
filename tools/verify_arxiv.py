#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch-verify arXiv IDs against the official API. Run on spark8a24."""
import urllib.request, urllib.parse, json, sys, time

IDS = """1410.3831 1608.08225 2102.06701 2201.02177 2301.05217 1503.02406 1612.00410
1705.07809 1703.02910 2001.08361 2203.15556 2206.07682 2304.15004
1706.03762 1810.04805 2005.14165 2312.00752 2111.00396 1701.06538 2101.03961
2106.09685 2205.14135 2307.08691 2203.02155 2305.18290 2501.12948 2402.03300
2107.03374 2203.07814 2308.12950 2305.06161
1503.03585 2006.11239 2011.13456 2105.05233 2112.10752 2206.00364 2204.06125
2210.02747 2209.03003 2209.15571 2302.00482 2303.01469 2202.09778 1312.6114
1406.2661 1505.05770
1906.01563 2003.04630 1806.07366 2010.08895 1910.03193 2002.09405 1711.10566
1712.09707 1106.0665 1802.05957 1701.07875
2204.03458 2311.15127 2402.15391 1803.10122 1912.01603 2301.04104
2003.08934 2308.04079 2209.14988 2303.11328 2310.08528 2104.13478 2103.00020
1807.03748 1803.00567 1609.00893 1611.09347 2012.09265 1605.01735 1511.02476""".split()

out = {}
for i in range(0, len(IDS), 20):
    chunk = IDS[i:i+20]
    url = "https://export.arxiv.org/api/query?id_list=" + ",".join(chunk) + "&max_results=50"
    req = urllib.request.Request(url, headers={"User-Agent": "atlas-verify/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        xml = r.read().decode("utf-8", "replace")
    import xml.etree.ElementTree as ET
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
