[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/RolePatchMap/actions/workflows/ci.yml)

<img src="assets/banner.zh-CN.svg" alt="RolePatchMap · 中间的块没挪位，顺序却变了" width="100%">

**比较结构化提示词的角色、文本、变量和顺序，找出跨过受保护块的调整。**

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

## 一分钟试跑

将 `a, s, b` 反转，系统块 `s` 仍在中间，但两个用户块都跨过了它。新加入的开发者块 `p` 也需要按策略复核。

在仓库根目录用 Python 3.11 或更高版本运行

```bash
python rolepatchmap.py examples/crossings.json --json
```

[输入](examples/crossings.json) → [完整报告](examples/crossings.report.json)，`REVIEW`，退出码 `1`。

<img src="assets/concept.zh-CN.svg" alt="s 仍在第 2 位，两个用户块却都越过了它。新增的开发者块 p 同样需要复核。" width="100%">

> 复核 s 和 p。只比较绝对行号，会漏掉系统块前后用户指令的对调。

<details>
<summary>查看 JSON 示例</summary>

报告中的 `summary`

```json
{"added":1,"removed":0,"edited":3,"review_blocks":2}
```

</details>

## 为什么要复核两个 ID

只对两版共有的 ID 比较先后顺序。任意两个块的顺序反转时，两者都发生了相对移动。两次线性扫描就能找出所有这类块，无须枚举全部组合。只在开头插入一块不会导致其余块被判移动。

设置 `review_protected_additions: true` 可复核 `protected_roles` 中角色的新增块，默认角色为 `system` 和 `developer`。示例中的 `details.review_ids` 为 `["p","s"]`。默认允许新增。只有开启 `include_diff` 才会在报告中显示文本差异，工具不判断指令语义。

## 为什么用 RolePatchMap

- 系统块的角色改变。
- 必需变量消失。
- 重排改变了相对顺序。

## 工作原理

按稳定 ID 对齐两版内容，分别记录新增、删除、文本修改、角色和变量变化。只比较两版共有块的相对顺序，避免把单纯的下标变化误判为移动。

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python rolepatchmap.py examples/clean.json
python -m pip install .
rolepatchmap examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
rolepatchmap examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="RolePatchMap 终端实录，clean.json 退出码 0，flagged.json 退出码 1" width="100%">

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "added": 1,
  "removed": 0,
  "edited": 2,
  "review_blocks": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
rolepatchmap examples/clean.json --json > report.json
```

## 输入与输出

`before` 与 `after` 的每项包含唯一 `id`、`role`、`text` 和变量名数组 `variables`。角色可选 `system`、`developer`、`user` 或 `assistant`。变量名须显式提供且不能重复，工具不会从模板语法推断变量。`protected_roles` 默认包含 `system` 和 `developer`。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `before` | 数组 (2) | 数组 (2) |
| `after` | 数组 (3) | 数组 (2) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `added` | `1` | `0` |
| `removed` | `0` | `0` |
| `edited` | `1` | `2` |
| `review_blocks` | `0` | `2` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
rolepatchmap [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

删除任意块、更换角色或移除变量均需复核。受保护角色的文本、变量或相对顺序有变时也需复核。新增块默认允许。结构对比不能判断语义或指令优先级。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，仅用标准库，版本 0.1.0，0BSD" width="490">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
