---
name: markdown-frontmatter-audit
description: "离线检查 Markdown 文档的 YAML frontmatter：是否缺少或未闭合 ---、顶层键是否重复、是否有非法行/未加引号的冒号/Tab 缩进、必填键是否缺失。当用户说「frontmatter 报错」「YAML 头坏了」「文档元数据检查」「static site 构建报 frontmatter」时使用。Offline audit of Markdown YAML frontmatter structure, required keys, duplicate keys and common syntax mistakes."
metadata:
  version: "1.0.0"
license: Apache-2.0
---

# Markdown Frontmatter Audit

## When to use

Use when Markdown files have YAML frontmatter and a static-site generator,
documentation tool, or publishing pipeline reports metadata errors, or when
you want to check a docs folder before publishing.

## What it checks

- File starts with `---` and has a closing `---` or `...`.
- Top-level `key: value` lines are structurally valid.
- Duplicate top-level keys.
- Bare colons in scalar values that should be quoted.
- Unclosed single/double quotes.
- Tab indentation (YAML forbids tabs).
- Missing required keys when `--require` is supplied.

## Workflow

```bash
python3 scripts/markdown_frontmatter_audit.py /path/to/docs
python3 scripts/markdown_frontmatter_audit.py /path/to/docs --require title,description
python3 scripts/markdown_frontmatter_audit.py /path/to/docs --json
```

Review each reported file and line, fix the frontmatter, then rerun until the
report is clean. The tool is read-only and never edits files.

## Boundaries

- This is a lightweight structural checker, not a full YAML parser or schema
  validator. Complex YAML features (anchors, aliases, multi-line block
  scalars, nested mappings) are not fully validated.
- It only checks the frontmatter block; body content is ignored.
- It does not check external links, Markdown tables, or factual correctness.
- Offline, standard library only, no file writes.
