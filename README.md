**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/RolePatchMap/actions/workflows/ci.yml)

<img src="assets/banner.svg" alt="RolePatchMap · The middle block never moved. Did it?" width="100%">

**Review role, text, variable and ordering changes in structured prompts, including edits that cross protected blocks.**

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

## One-minute demo

Reversing `a, s, b` leaves the system block `s` in the middle. Both user blocks now sit on the opposite side of it. A new developer block `p` also needs approval under this policy.

From the checkout with Python 3.11 or later

```bash
python rolepatchmap.py examples/crossings.json --json
```

[Input](examples/crossings.json) → [Full report](examples/crossings.report.json) · `REVIEW` · exit `1`.

<img src="assets/concept.svg" alt="Block s stays in position 2 while both user blocks cross it. The added developer block p also requires review." width="100%">

> Review s and p. An absolute line number would miss the change in which user instruction precedes the system block.

<details>
<summary>Inspect the JSON example</summary>

Reported `summary`

```json
{"added":1,"removed":0,"edited":3,"review_blocks":2}
```

</details>

## Why two IDs need review

The checker compares the order of retained IDs. A block moved relative to another when their order reverses. Two linear scans find all such blocks without listing every pair. Adding a block before the retained sequence alone does not count as movement.

Set `review_protected_additions: true` to include new blocks whose role appears in `protected_roles` (default `system`, `developer`). In the example `details.review_ids` is `["p","s"]`. Insertions remain allowed by default. Text is excluded from reports unless `include_diff` is enabled. The check cannot infer prompt meaning.

## Why RolePatchMap?

- A system block changes role.
- A required variable disappears.
- A reorder changes relative precedence.

## How it works

Align blocks by explicit stable identity, detect content edits, changed role authority, variable contract changes, additions/deletions and relative order changes among retained IDs. Move detection is based on relative ordering, not shifted absolute indexes.

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python rolepatchmap.py examples/clean.json
python -m pip install .
rolepatchmap examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
rolepatchmap examples/flagged.json
```

<img src="assets/demo.svg" alt="RolePatchMap terminal runs, clean.json exits 0 and flagged.json exits 1" width="100%">

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from rolepatchmap import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["after"][0]["role"] = "user"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "added": 1,
  "removed": 0,
  "edited": 2,
  "review_blocks": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
rolepatchmap examples/clean.json --json > report.json
```

## Input and output

Each block in `before` and `after` has a unique `id`, `role`, `text` and a `variables` array. Choose `system`, `developer`, `user` or `assistant` as the role. Supply unique variable names explicitly. The checker does not infer them from templates. The default `protected_roles` are `system` and `developer`.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `before` | array (2) | array (2) |
| `after` | array (3) | array (2) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `added` | `1` | `0` |
| `removed` | `0` | `0` |
| `edited` | `1` | `2` |
| `review_blocks` | `0` | `2` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
rolepatchmap [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Not a semantic comparison or an instruction precedence engine. Removing a block, changing its role or removing variables always requires review. Edits and relative moves in protected roles also require review. Additions are allowed unless the protected-addition check is enabled.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, standard library, v0.1.0, 0BSD" width="490">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
