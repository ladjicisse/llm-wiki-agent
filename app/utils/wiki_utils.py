"""Wiki-related utility functions."""

from app.tools.wiki_fs import WikiFileSystem


def load_wiki_pages() -> dict[str, str]:
    """Load all wiki pages from the configured wiki directory."""
    wiki_fs = WikiFileSystem()
    pages: dict[str, str] = {}

    try:
        for page in wiki_fs.list_pages(""):
            try:
                pages[page] = wiki_fs.load_page(page)
            except FileNotFoundError:
                continue
    except FileNotFoundError:
        # Return empty dict if wiki directory doesn't exist yet
        pass

    return pages
