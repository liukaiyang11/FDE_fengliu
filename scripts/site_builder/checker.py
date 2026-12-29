# -*- coding: utf-8 -*-
"""Post-build integrity checker: zero forbidden leaks & zero broken local links/assets."""

import os
import re

from .config import ALLOWED_ROOT_PNGS, FORBIDDEN_EXTS, FORBIDDEN_NAMES

def run_checks(out_dir):
    leaks = []
    html_files = []
    for root, dirs, files in os.walk(out_dir):
        for d in dirs:
            if d in ("png", "raw", "FDE-01-revised"):
                leaks.append(os.path.relpath(os.path.join(root, d), out_dir))
        for fn in files:
            rel = os.path.relpath(os.path.join(root, fn), out_dir)
            if (fn.endswith(FORBIDDEN_EXTS) and rel not in ALLOWED_ROOT_PNGS) or fn in FORBIDDEN_NAMES:
                leaks.append(rel)
            if fn.endswith(".html"):
                html_files.append(os.path.join(root, fn))

    broken = []
    for hf in html_files:
        d = os.path.dirname(hf)
        with open(hf, "r", encoding="utf-8") as f:
            s = f.read()
        for attr in ("href", "src"):
            for link in re.findall(rf'{attr}="([^"]+)"', s):
                if link.startswith(("#", "http://", "https://", "mailto:", "javascript:", "data:")):
                    continue
                clean = link.split("#")[0].split("?")[0]
                if not clean:
                    continue
                target = os.path.normpath(os.path.join(d, clean))
                if clean.endswith("/") or os.path.isdir(target):
                    target = os.path.join(target, "index.html")
                if not os.path.exists(target):
                    broken.append((os.path.relpath(hf, out_dir), f"{attr}={link}"))

    print(f"Check dist/: HTML pages={len(html_files)} | Leaks={len(leaks)} | Broken links/assets={len(broken)}")
    if leaks:
        print("  LEAKS:", leaks[:10])
    if broken:
        print("  BROKEN:", broken[:10])
    return len(leaks) == 0 and len(broken) == 0


