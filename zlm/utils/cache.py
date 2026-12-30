"""Local cache for a single user's CLI runs."""

import hashlib
import json
import logging
import os
import tempfile
import time
from pathlib import Path

logger = logging.getLogger(__name__)


class ResultCache:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.hits = self.misses = 0

    def get_or_compute(self, key, compute):
        digest = hashlib.sha256(json.dumps(key, sort_keys=True).encode()).hexdigest()
        path = self.directory / f"{digest}.json"
        try:
            if 0 <= time.time() - path.stat().st_mtime < 86400:
                value = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(value, dict):
                    self.hits += 1
                    return value
        except (OSError, ValueError):
            pass

        self.misses += 1
        value = compute()
        if not isinstance(value, dict):
            return value

        try:
            self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=self.directory) as staging:
                temporary = Path(staging) / "result.json"
                temporary.write_text(json.dumps(value), encoding="utf-8")
                temporary.chmod(0o600)
                os.replace(temporary, path)
        except (OSError, TypeError, ValueError):
            logger.warning("Could not save cached result")
        return value
