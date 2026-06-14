import os


class RawFileSystem:
    def __init__(self):
        pass

    def load_all_markdown_files(self, file_path: str) -> dict:
        """Recursively load all .md files from source_path.

        Args:
            file_path (str): The path to the file to load.

        Returns:
            dict: Dictionary mapping relative file paths to file contents
        """
        markdown_files = {}
        
        for root, dirs, files in os.walk(file_path):
            for file in files:
                if file.endswith('.md'):
                    full_path = os.path.join(root, file)
                    relative_path = os.path.relpath(full_path, file_path)
                    try:
                        with open(full_path, 'r', encoding='utf-8') as f:
                            markdown_files[relative_path] = f.read()
                    except Exception as e:
                        print(f"Error reading {relative_path}: {e}")
        
        return markdown_files
    
    def move_to_ingested(self, file_path: str, ingested_dir: str):
        """Move a raw file to an ingested/archive directory.

        Args:
            file_path: relative path under `raw_dir` pointing to the file.
            ingested_dir: destination directory for ingested files.
        """
        os.makedirs(ingested_dir, exist_ok=True)

        # Treat `file_path` as the source path (either absolute or already
        # joined with the raw directory by the caller).
        src = file_path
        if os.path.exists(src):
            dest = os.path.join(ingested_dir, os.path.basename(src))
            os.rename(src, dest)
        else:
            print(f"File {src} does not exist and cannot be moved to {ingested_dir}.")