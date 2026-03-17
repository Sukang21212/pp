from pathlib import Path

from paper_manager.app import PaperManager


def test_add_and_list(tmp_path: Path):
    db = tmp_path / "papers.db"
    manager = PaperManager(db)

    manager.add_paper(
        title="Attention Is All You Need",
        authors="Vaswani et al.",
        year=2017,
        venue="NeurIPS",
        status="已读",
        tags="transformer,nlp",
    )

    papers = manager.list_papers(keyword="Attention")
    assert len(papers) == 1
    assert papers[0].authors == "Vaswani et al."
    assert papers[0].status == "已读"


def test_update_status_and_delete(tmp_path: Path):
    db = tmp_path / "papers.db"
    manager = PaperManager(db)
    paper_id = manager.add_paper(title="Paper A")

    assert manager.update_status(paper_id, "在读") is True
    filtered = manager.list_papers(status="在读")
    assert len(filtered) == 1
    assert filtered[0].id == paper_id

    assert manager.delete_paper(paper_id) is True
    assert manager.list_papers() == []
