"""Show what changed in prompt blocks by stable ID and role."""

from __future__ import annotations

import argparse
import json
import math
import sys
from difflib import unified_diff
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError(f"number out of range: {value}")
    return parsed


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "RolePatchMap"
TAGLINE = "Show what changed in prompt blocks by stable ID and role."


def _crossed(before, after):
    """Mark both ends of every order inversion, including a stationary middle ID."""
    positions = {key: i for i, key in enumerate(after)}
    crossed = set()
    maximum = -1
    for key in before:
        index = positions[key]
        if index < maximum:
            crossed.add(key)
        maximum = max(maximum, index)
    minimum = len(after)
    for key in reversed(before):
        index = positions[key]
        if index > minimum:
            crossed.add(key)
        minimum = min(minimum, index)
    return crossed


def analyze(data, base_dir):
    def parse(k):
        out = {}
        for r in rows(data, k):
            i = r["id"]
            role = r["role"]
            txt = r["text"]
            v = r["variables"]
            if (
                not isinstance(i, str)
                or not i
                or i in out
                or role not in ("system", "developer", "user", "assistant")
                or not isinstance(txt, str)
                or not isinstance(v, list)
                or any(not isinstance(x, str) or not x for x in v)
                or len(set(v)) != len(v)
            ):
                raise ValueError("invalid block")
            out[i] = (role, txt, set(v))
        return out

    a = parse("before")
    b = parse("after")
    pr = data.get("protected_roles", ["system", "developer"])
    if not isinstance(pr, list) or any(
        x not in ("system", "developer", "user", "assistant") for x in pr
    ):
        raise ValueError("invalid role policy")
    common = a.keys() & b.keys()
    aa = [i for i in a if i in common]
    bb = [i for i in b if i in common]
    moved = _crossed(aa, bb)
    review_additions = data.get("review_protected_additions", False)
    if not isinstance(review_additions, bool):
        raise ValueError("review_protected_additions must be a boolean")
    include_diff = data.get("include_diff", False)
    if not isinstance(include_diff, bool):
        raise ValueError("include_diff must be boolean")
    edits = []
    issues = []
    for i in sorted(common):
        ar, at, av = a[i]
        br, bt, bv = b[i]
        e = {
            "id": i,
            "role_before": ar,
            "role_after": br,
            "text_changed": at != bt,
            "removed_variables": sorted(av - bv),
            "added_variables": sorted(bv - av),
            "relative_position_changed": i in moved,
        }
        if ar != br or at != bt or av != bv or i in moved:
            if include_diff and at != bt:
                if (
                    max(len(at), len(bt)) > 100000
                    or max(len(at.splitlines()), len(bt.splitlines())) > 500
                ):
                    raise ValueError("diff exceeds 500 lines or 100000 characters")
                e["line_diff"] = list(
                    unified_diff(
                        at.splitlines(keepends=True),
                        bt.splitlines(keepends=True),
                        fromfile="before",
                        tofile="after",
                    )
                )
            edits.append(e)
            if ar != br or av - bv or (ar in pr and (at != bt or av != bv or i in moved)):
                issues.append(i)
    removed = sorted(a.keys() - b.keys())
    added = sorted(b.keys() - a.keys())
    issues.extend(removed)
    if review_additions:
        issues.extend(key for key in added if b[key][0] in pr)
    return report(
        not issues,
        {
            "added": len(added),
            "removed": len(removed),
            "edited": len(edits),
            "review_blocks": len(set(issues)),
        },
        {"added": added, "removed": removed, "edits": edits, "review_ids": sorted(set(issues))},
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
            parse_float=_finite_float,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
