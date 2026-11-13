"""Registry of official legal sources, loaded from data/corpus.json.

Adding a law = add its official PDF to data/, add an entry to corpus.json
(with checksum and official URL), and point "parser" at a parser in
src/corpus/parsers. Sources with "enabled": false are kept but not indexed.
"""

import hashlib
import json
from pathlib import Path
from typing import Dict, List

from ..config import CORPUS_MANIFEST, DATA_DIR
from .models import LegalSource

_FIELDS = set(LegalSource.__dataclass_fields__)


def load_sources(manifest_path: Path = CORPUS_MANIFEST, include_disabled: bool = False) -> List[LegalSource]:
    with open(manifest_path, encoding="utf-8") as handle:
        manifest = json.load(handle)
    sources = []
    for doc in manifest["documents"]:
        fields = {k: v for k, v in doc.items() if k in _FIELDS}
        fields["aliases"] = tuple(a.lower() for a in doc.get("aliases", ()))
        sources.append(LegalSource(**fields))
    return [s for s in sources if include_disabled or s.enabled]


def sources_by_id(**kwargs) -> Dict[str, LegalSource]:
    return {source.id: source for source in load_sources(**kwargs)}


def source_path(source: LegalSource) -> Path:
    return DATA_DIR / source.file


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_source_file(source: LegalSource) -> Path:
    """Return the file path, raising if it is missing or not the recorded official file."""
    path = source_path(source)
    if not path.exists():
        raise FileNotFoundError(
            f"Legal corpus file missing: data/{source.file}. Download it from {source.official_source_page}."
        )
    actual = sha256_of(path)
    if actual != source.sha256:
        raise ValueError(
            f"Checksum mismatch for data/{source.file} (expected {source.sha256[:12]}…, got {actual[:12]}…). "
            "Update data/corpus.json only if you intentionally replaced it with a newer official edition."
        )
    return path
