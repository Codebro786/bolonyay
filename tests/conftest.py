import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Slow tests share one index built under .pytest_cache so it is reused across runs.
os.environ.setdefault("CHROMA_DIR", str(ROOT / ".pytest_cache" / "chroma_test"))


@pytest.fixture(scope="session")
def coi_source():
    from src.corpus.registry import sources_by_id
    return sources_by_id()["coi"]


@pytest.fixture(scope="session")
def coi_provisions(coi_source):
    from src.corpus.parsers import get_parser
    from src.corpus.registry import verify_source_file
    return get_parser(coi_source.parser).parse(coi_source, verify_source_file(coi_source))


@pytest.fixture(scope="session")
def articles(coi_provisions):
    return {p.number: p for p in coi_provisions if p.unit == "Article"}


@pytest.fixture(scope="session")
def sources():
    from src.corpus.registry import sources_by_id
    return sources_by_id()


@pytest.fixture(scope="session")
def all_provisions(sources, coi_provisions):
    """{source_id: {(unit, number): Provision}} for every registered source."""
    from src.corpus.parsers import get_parser
    from src.corpus.registry import verify_source_file
    result = {"coi": {(p.unit, p.number): p for p in coi_provisions}}
    for sid, source in sources.items():
        if sid != "coi":
            parsed = get_parser(source.parser).parse(source, verify_source_file(source))
            result[sid] = {(p.unit, p.number): p for p in parsed}
    return result


@pytest.fixture(scope="session")
def engine():
    from src.engine import NyayaEngine
    eng = NyayaEngine()
    eng.ensure_index()
    return eng
