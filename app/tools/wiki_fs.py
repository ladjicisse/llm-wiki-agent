import os

from app.core.config import settings


class WikiFileSystem:
    """File system operations for wiki pages.

    Uses configured `settings.wiki_dir` as the target (wiki) directory and
    `settings.raw_dir` as the source (raw) directory for moving ingested files.
    """

    def __init__(self):
        self.wiki_dir = settings.wiki_dir
        self.raw_dir = settings.raw_dir

    def load_page(self, file_path: str) -> str:
        full_path = os.path.join(self.wiki_dir, file_path)
        with open(full_path, 'r', encoding='utf-8') as f:
            return f.read()

    def save_page(self, file_path: str, content: str):
        full_path = os.path.join(self.wiki_dir, file_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def list_pages(self, directory: str) -> list:
        full_directory = os.path.join(self.wiki_dir, directory)
        return [f for f in os.listdir(full_directory) if os.path.isfile(os.path.join(full_directory, f))]

    def search_pages(self, directory: str, keyword: str) -> list:
        full_directory = os.path.join(self.wiki_dir, directory)
        return [f for f in os.listdir(full_directory) if os.path.isfile(os.path.join(full_directory, f)) and keyword in f]
