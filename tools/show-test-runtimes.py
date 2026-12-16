#!/usr/bin/env python3
"""Summarise Surefire test time per package as a Markdown table.
Usage: show_test_runtimes.py [reports_dir] [depth]   (depth = package segments after the base package)"""
import glob, sys, os, xml.etree.ElementTree as ET
from collections import defaultdict

reports = sys.argv[1] if len(sys.argv) > 1 else "target/surefire-reports"
depth = int(sys.argv[2]) if len(sys.argv) > 2 else 1
base = os.environ.get("BASE_PACKAGE", "com.zepben.commons")

time, tests, classes = defaultdict(float), defaultdict(int), defaultdict(int)
for f in glob.glob(f"{reports}/TEST-*.xml"):
    s = ET.parse(f).getroot()
    name = s.get("name", "")
    rel = name[len(base) + 1:] if name.startswith(base + ".") else name
    pkg = [p for p in rel.split(".")[:-1]][:depth]
    key = ".".join(pkg) or "(root)"
    time[key] += float(s.get("time", "0").replace(",", ""))
    tests[key] += int(s.get("tests", 0))
    classes[key] += 1

total = sum(time.values()) or 1
print(f"### Test time per package (`{base}`, depth {depth})\n")
print("| Package | Time (s) | % | Classes | Tests |\n|---|---:|---:|---:|---:|")
for k in sorted(time, key=time.get, reverse=True):
    print(f"| {k} | {time[k]:.1f} | {100*time[k]/total:.0f}% | {classes[k]} | {tests[k]} |")
print(f"| **Total** | **{total:.1f}** | | **{sum(classes.values())}** | **{sum(tests.values())}** |")
