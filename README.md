# 论文管理系统

一个基于 Python + SQLite 的轻量级论文管理系统（命令行版本），支持：

- 新增论文
- 列出论文（可按关键词、状态筛选）
- 更新论文状态
- 删除论文

## 快速开始

```bash
python paper_manager/app.py add --title "Attention Is All You Need" --authors "Vaswani et al." --year 2017 --venue "NeurIPS" --status 已读 --tags transformer,nlp
python paper_manager/app.py list
python paper_manager/app.py status 1 在读
python paper_manager/app.py delete 1
```

默认数据库在 `paper_manager/papers.db`，也可以通过 `--db` 参数指定路径。
