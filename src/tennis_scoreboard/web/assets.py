import hashlib
from pathlib import Path


class StaticAssets:
    def __init__(self, static_dir: Path):
        self.static_dir = static_dir
        self._cache = {}

    def url(self, path: str) -> str:
        path = path.lstrip("/")
        file_path = self.static_dir / path

        if not file_path.exists():
            return f"/{path}"

        stat = file_path.stat()
        key = (path, stat.st_mtime_ns, stat.st_size)

        if key not in self._cache:
            digest = hashlib.sha256(file_path.read_bytes()).hexdigest()[:12]
            self._cache[key] = f"/{path}?v={digest}"

        return self._cache[key]
