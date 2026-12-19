# markdown-frontmatter-audit

[中文](#中文文档) | [English](#english-documentation)

---

## 中文文档

### 这个项目是什么

`markdown-frontmatter-audit` 是一个给 AI 助手（QwenPaw、AgentScope 等）使用的 Skill，同时附带一个可以直接运行的 Python 脚本。它专门检查 Markdown 文档开头的 YAML frontmatter（元数据块）有没有常见结构错误。

### 为什么需要它

很多静态网站生成器、文档工具和发布平台会读取 Markdown 文件开头的 frontmatter，例如：

```markdown
---
title: 我的文章
description: 文章摘要
tags:
  - docs
---
```

常见错误会让构建失败或元数据丢失：

- 忘记写开头的 `---` 或结束的 `---`；
- 同一个顶层键写了两遍；
- 值里出现未加引号的冒号，YAML 解析器把它当成嵌套结构；
- 引号没有闭合；
- 用了 Tab 缩进（YAML 不允许 Tab 缩进）；
- 缺少工具要求的必填键（如 `title`、`description`）。

这个工具会一次性扫描整个文档目录，列出文件、行号和问题类型，方便批量修复。

### 它做什么

1. 扫描指定目录（或单个文件）下的所有 `.md` 文件。
2. 检查文件是否以 `---` 开头，是否有结束的 `---` 或 `...`。
3. 检查顶层 `key: value` 行是否合法。
4. 检查顶层键是否重复。
5. 检查值中未加引号的冒号、未闭合引号、Tab 缩进。
6. 可选检查必填键是否缺失（`--require title,description`）。
7. 输出文本报告或 JSON 报告。

### 它不做什么

- 不是完整的 YAML 解析器，不校验锚点、别名、多行块标量、复杂嵌套结构。
- 不检查正文内容、链接、表格或事实正确性。
- 不修改任何文件，只读。
- 不联网。

### 快速开始

检查整个文档目录：

```bash
python3 scripts/markdown_frontmatter_audit.py "/path/to/docs"
```

检查必填键：

```bash
python3 scripts/markdown_frontmatter_audit.py "/path/to/docs" --require title,description
```

输出 JSON：

```bash
python3 scripts/markdown_frontmatter_audit.py "/path/to/docs" --json
```

### 看懂报告

```text
Root: /path/to/docs
Markdown files: 12
With frontmatter: 10
Issues: 2
- /path/to/docs/a.md:1: missing-frontmatter: 文件没有以 --- 开头的 frontmatter
- /path/to/docs/b.md:3: duplicate-key: 重复的顶层键 title（首次出现在第 2 行）
```

问题代码：

| 代码 | 含义 |
| --- | --- |
| `missing-frontmatter` | 文件没有以 `---` 开头 |
| `unclosed-frontmatter` | 没有结束的 `---` 或 `...` |
| `malformed-line` | 顶层行不是合法 `key: value` |
| `duplicate-key` | 顶层键重复 |
| `unquoted-colon` | 值包含未加引号的冒号 |
| `unclosed-quote` | 引号没有闭合 |
| `tab-indent` | 使用了 Tab 缩进 |
| `missing-required-key` | 缺少 `--require` 指定的键 |

### 安全与隐私

- 完全离线运行，不访问网络。
- 只使用 Python 标准库。
- 只读，不修改文件。
- 不上传、不收集、不记录你的数据。

### 仓库结构

```text
markdown-frontmatter-audit/
├── SKILL.md
├── README.md
├── CHANGELOG.md
├── VERSION
├── LICENSE
├── scripts/
│   └── markdown_frontmatter_audit.py
└── tests/
    └── test_markdown_frontmatter_audit.py
```

### 运行测试

```bash
cd markdown-frontmatter-audit
python3 -m unittest discover -s tests -v
```

预期 8 项测试全部通过。

### 版本与许可

- 当前版本：`1.0.0`
- 许可：Apache License 2.0（见 `LICENSE`）

---

## English Documentation

### What this project is

`markdown-frontmatter-audit` is a Skill for AI assistants (QwenPaw, AgentScope, etc.) and a standalone Python script. It checks Markdown files' YAML frontmatter for common structural errors.

### Why it is needed

Static-site generators, documentation tools, and publishing pipelines read the YAML frontmatter at the top of Markdown files, for example:

```markdown
---
title: My article
description: Article summary
tags:
  - docs
---
```

Common mistakes break builds or lose metadata:

- missing opening or closing `---`;
- duplicate top-level keys;
- unquoted colons in scalar values;
- unclosed quotes;
- tab indentation (YAML forbids tabs);
- missing required keys such as `title` or `description`.

This tool scans a whole docs directory and reports file, line number, and issue type.

### What it does

1. Scans all `.md` files under a directory (or a single file).
2. Checks that a file starts with `---` and has a closing `---` or `...`.
3. Checks top-level `key: value` lines.
4. Detects duplicate top-level keys.
5. Detects unquoted colons, unclosed quotes, and tab indentation.
6. Optionally checks required keys (`--require title,description`).
7. Prints a text or JSON report.

### What it does not do

- It is not a full YAML parser; anchors, aliases, multi-line block scalars, and complex nested mappings are not fully validated.
- It does not check body content, links, tables, or factual correctness.
- It never modifies files; it is read-only.
- It does not use the network.

### Quick start

```bash
python3 scripts/markdown_frontmatter_audit.py "/path/to/docs"
python3 scripts/markdown_frontmatter_audit.py "/path/to/docs" --require title,description
python3 scripts/markdown_frontmatter_audit.py "/path/to/docs" --json
```

### Reading the report

```text
Root: /path/to/docs
Markdown files: 12
With frontmatter: 10
Issues: 2
- /path/to/docs/a.md:1: missing-frontmatter: 文件没有以 --- 开头的 frontmatter
- /path/to/docs/b.md:3: duplicate-key: 重复的顶层键 title（首次出现在第 2 行）
```

| Code | Meaning |
| --- | --- |
| `missing-frontmatter` | File does not start with `---` |
| `unclosed-frontmatter` | No closing `---` or `...` |
| `malformed-line` | Top-level line is not a valid `key: value` |
| `duplicate-key` | Duplicate top-level key |
| `unquoted-colon` | Scalar value contains an unquoted colon |
| `unclosed-quote` | Quote is not closed |
| `tab-indent` | Tab indentation is used |
| `missing-required-key` | A key from `--require` is missing |

### Safety and privacy

- Fully offline; no network access.
- Python standard library only.
- Read-only; no file modifications.
- No upload, collection, or logging of your data.

### Repository layout

```text
markdown-frontmatter-audit/
├── SKILL.md
├── README.md
├── CHANGELOG.md
├── VERSION
├── LICENSE
├── scripts/
│   └── markdown_frontmatter_audit.py
└── tests/
    └── test_markdown_frontmatter_audit.py
```

### Running the tests

```bash
cd markdown-frontmatter-audit
python3 -m unittest discover -s tests -v
```

You should see 8 tests pass.

### Version and license

- Current version: `1.0.0`
- License: Apache License 2.0 (see `LICENSE`)
