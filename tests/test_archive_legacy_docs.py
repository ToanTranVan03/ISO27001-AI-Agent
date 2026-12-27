from pathlib import Path

from scripts.archive_legacy_docs import rewrite_target


def test_archive_rewrites_links_from_kept_and_moved_documents():
    docs = Path("D:/repo/docs")
    kept = docs / "INDEX.md"
    moved = docs / "OLD.md"
    mapping = {moved.resolve(): (docs / "archive" / "OLD.md").resolve()}
    assert rewrite_target("OLD.md#section", kept, mapping) == "archive/OLD.md#section"
    assert rewrite_target("kept-target.md", moved, mapping) == "../kept-target.md"
    assert (
        rewrite_target("https://example.test/OLD.md", kept, mapping)
        == "https://example.test/OLD.md"
    )
