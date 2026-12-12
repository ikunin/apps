"""Grouped output for `lingo check` (and merge's refusals)."""
from collections import Counter

from .gate import CATEGORIES


def line(f):
    form = f"[{f['form']}]" if f.get("form") else ""
    mark = "✗" if f["severity"] == "error" else "!"
    return f"  {mark} {f['surface']}: {f['language']}: {f['key']!r}{form}: {f['message']}"


def render(findings, shown=20):
    """Lines grouped by category (breakages first, missing last), each group capped at `shown` (0: all)."""
    lines = []
    errors = sum(f["severity"] == "error" for f in findings)
    lines.append(f"{errors} error(s), {len(findings) - errors} warning(s)")
    for category in CATEGORIES:
        group = sorted((f for f in findings if f["category"] == category),
                       key=lambda f: (f["severity"] != "error", f["surface"], f["language"], f["key"]))
        if not group:
            continue
        by = Counter(f"{f['surface']}/{f['language']}" for f in group)
        lines.append(f"\n{category}: {len(group)}  ({', '.join(f'{k} {v}' for k, v in sorted(by.items())[:12])}"
                     f"{', …' if len(by) > 12 else ''})")
        limit = len(group) if not shown else shown
        lines += [line(f) for f in group[:limit]]
        if len(group) > limit:
            lines.append(f"  … and {len(group) - limit} more (--all)")
    return lines


def failed(findings):
    return any(f["severity"] == "error" for f in findings)
