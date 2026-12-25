# RolePatchMap

**Show what changed in prompt blocks by stable ID and role.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Align blocks by explicit stable identity, detect content edits, changed role authority, variable contract changes, additions/deletions and relative order changes among retained IDs. Move detection is based on relative ordering, not shifted absolute indexes.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
rolepatchmap examples/clean.json
rolepatchmap examples/flagged.json --json
```

Or run without installing: `python rolepatchmap.py examples/clean.json`.

## Input contract

before and after lists of {id,role,text,variables:[unique str]}; protected_roles defaults to system/developer. Variable names supplied explicitly, not inferred from template syntax. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from rolepatchmap import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
added: 1
removed: 0
edited: 1
review_blocks: 0
exit: 0
```
### Flagged fixture

```text
added: 0
removed: 0
edited: 2
review_blocks: 2
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Not a semantic comparison or an instruction precedence engine. Edits to protected-role blocks and removals from any block require review; added blocks are allowed.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.

Set `include_diff: true` in the input object to receive a unified text diff for edited blocks (bounded to 500 lines and 100,000 characters per block). It is off by default so report files do not expose text. See [difflib](https://docs.python.org/3/library/difflib.html).
