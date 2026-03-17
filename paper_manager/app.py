import argparse
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "papers.db"


@dataclass
class Paper:
    id: int
    title: str
    authors: str
    year: int | None
    venue: str
    status: str
    tags: str
    notes: str
    pdf_url: str
    created_at: str
    updated_at: str


class PaperManager:
    def __init__(self, db_path: Path | str = DATABASE):
        self.db_path = Path(db_path)
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS papers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    authors TEXT DEFAULT '',
                    year INTEGER,
                    venue TEXT DEFAULT '',
                    status TEXT NOT NULL DEFAULT '未阅读',
                    tags TEXT DEFAULT '',
                    notes TEXT DEFAULT '',
                    pdf_url TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def add_paper(self, title: str, authors: str = "", year: int | None = None, venue: str = "", status: str = "未阅读", tags: str = "", notes: str = "", pdf_url: str = "") -> int:
        now = datetime.utcnow().isoformat(timespec="seconds")
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO papers(title, authors, year, venue, status, tags, notes, pdf_url, created_at, updated_at)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (title.strip(), authors.strip(), year, venue.strip(), status, tags.strip(), notes.strip(), pdf_url.strip(), now, now),
            )
            return int(cur.lastrowid)

    def list_papers(self, keyword: str = "", status: str = "") -> list[Paper]:
        sql = "SELECT * FROM papers WHERE 1=1"
        params: list[str] = []
        if keyword:
            sql += " AND (title LIKE ? OR authors LIKE ? OR venue LIKE ? OR tags LIKE ?)"
            like = f"%{keyword}%"
            params.extend([like, like, like, like])
        if status:
            sql += " AND status = ?"
            params.append(status)
        sql += " ORDER BY updated_at DESC"

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [Paper(**dict(r)) for r in rows]

    def update_status(self, paper_id: int, status: str) -> bool:
        now = datetime.utcnow().isoformat(timespec="seconds")
        with self._connect() as conn:
            cur = conn.execute("UPDATE papers SET status = ?, updated_at = ? WHERE id = ?", (status, now, paper_id))
            return cur.rowcount > 0

    def delete_paper(self, paper_id: int) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM papers WHERE id = ?", (paper_id,))
            return cur.rowcount > 0


def _print_table(papers: Iterable[Paper]):
    papers = list(papers)
    if not papers:
        print("暂无论文记录")
        return
    print(f"{'ID':<4} {'标题':<30} {'状态':<8} {'年份':<6} {'作者':<20} {'会议/期刊'}")
    print("-" * 90)
    for p in papers:
        print(f"{p.id:<4} {p.title[:28]:<30} {p.status:<8} {(p.year or ''):<6} {p.authors[:18]:<20} {p.venue}")


def main():
    parser = argparse.ArgumentParser(description="论文管理系统（CLI）")
    parser.add_argument("--db", default=str(DATABASE), help="数据库文件路径")
    sub = parser.add_subparsers(dest="cmd", required=True)

    add = sub.add_parser("add", help="新增论文")
    add.add_argument("--title", required=True)
    add.add_argument("--authors", default="")
    add.add_argument("--year", type=int)
    add.add_argument("--venue", default="")
    add.add_argument("--status", default="未阅读")
    add.add_argument("--tags", default="")
    add.add_argument("--notes", default="")
    add.add_argument("--pdf-url", default="")

    ls = sub.add_parser("list", help="列出论文")
    ls.add_argument("--keyword", default="")
    ls.add_argument("--status", default="")

    done = sub.add_parser("status", help="更新论文状态")
    done.add_argument("paper_id", type=int)
    done.add_argument("status")

    rm = sub.add_parser("delete", help="删除论文")
    rm.add_argument("paper_id", type=int)

    args = parser.parse_args()
    manager = PaperManager(args.db)

    if args.cmd == "add":
        paper_id = manager.add_paper(args.title, args.authors, args.year, args.venue, args.status, args.tags, args.notes, args.pdf_url)
        print(f"新增成功，论文ID: {paper_id}")
    elif args.cmd == "list":
        _print_table(manager.list_papers(args.keyword, args.status))
    elif args.cmd == "status":
        ok = manager.update_status(args.paper_id, args.status)
        print("更新成功" if ok else "未找到对应论文")
    elif args.cmd == "delete":
        ok = manager.delete_paper(args.paper_id)
        print("删除成功" if ok else "未找到对应论文")


if __name__ == "__main__":
    main()
