"""The prebuilt index in index/ must match the code and corpus, stay within
GitHub's limits, load into an empty folder, and never trigger a silent rebuild."""

import json
import time

import pytest

from src.config import BUNDLED_INDEX_DIR
from src.corpus.registry import sources_by_id
from src.embeddings import embedding_model_name
from src.engine import (INDEX_MARKER, INDEX_SCHEMA_VERSION, describe_mismatch, fingerprint_of,
                        index_components, read_marker)

GITHUB_WARN_BYTES = 50 * 1024 * 1024


@pytest.fixture(scope="module")
def manifest():
    data = read_marker(BUNDLED_INDEX_DIR)
    assert data, "index/ is missing: run python scripts/build_index.py"
    return data


def test_bundle_matches_current_code_and_corpus(manifest):
    current = index_components(sources_by_id(), embedding_model_name())
    assert manifest["fingerprint"] == fingerprint_of(current), describe_mismatch(manifest["components"], current)


def test_manifest_records_everything_needed_to_reproduce(manifest):
    components = manifest["components"]
    assert components["schema_version"] == INDEX_SCHEMA_VERSION
    assert components["embedding_model"] == "intfloat/multilingual-e5-small"
    assert set(components["chunking"]) == {"version", "chars", "overlap"}
    assert components["chromadb"] and components["chroma_hnswlib"]
    recorded = {d["id"]: d["sha256"] for d in components["documents"]}
    assert recorded == {sid: s.sha256 for sid, s in sources_by_id().items()}
    assert set(recorded) == {"coi", "bns", "bnss", "bsa", "rti", "cpa"}
    assert manifest["stats"]["provisions"] == 1701
    assert manifest["stats"]["chunks"] == sum(s["chunks"] for s in manifest["stats"]["per_source"].values())


def test_requirements_pin_the_index_libraries(manifest):
    requirements = (BUNDLED_INDEX_DIR.parent / "requirements.txt").read_text(encoding="utf-8")
    assert f"chromadb=={manifest['components']['chromadb']}" in requirements
    assert f"chroma-hnswlib=={manifest['components']['chroma_hnswlib']}" in requirements


def test_files_fit_github_limits():
    files = [p for p in BUNDLED_INDEX_DIR.rglob("*") if p.is_file()]
    assert files
    for path in files:
        assert path.stat().st_size < GITHUB_WARN_BYTES, path


def test_mismatch_is_explained():
    current = index_components(sources_by_id(), embedding_model_name())
    stale = json.loads(json.dumps(current))
    stale["embedding_model"] = "other-model"
    stale["documents"][0]["sha256"] = "0" * 64
    problems = describe_mismatch(stale, current)
    assert any("embedding_model" in p for p in problems)
    assert any("changed (PDF checksum or parser)" in p for p in problems)


# ---------------------------------------------------------------------------
@pytest.fixture()
def empty_index_dir(tmp_path, monkeypatch):
    """Point the engine at an empty folder, as on a fresh clone / cloud container."""
    import src.engine as engine_module
    target = tmp_path / "chroma"
    monkeypatch.setattr(engine_module, "CHROMA_DIR", target)
    monkeypatch.setattr(engine_module.restore_bundled_index, "__defaults__", (target, BUNDLED_INDEX_DIR))
    return target


@pytest.mark.slow
def test_fresh_folder_loads_prebuilt_index_and_retrieves_all_six_texts(empty_index_dir):
    from src.engine import NyayaEngine

    started = time.perf_counter()
    engine = NyayaEngine()
    result = engine.ensure_index()
    elapsed = time.perf_counter() - started

    assert engine.restored_bundle is True
    assert (empty_index_dir / INDEX_MARKER).exists()
    assert result == {"rebuilt": False, "origin": "prebuilt index (index/)", "chunks": 6515, "provisions": 1701}
    assert elapsed < 120, f"startup took {elapsed:.0f}s"

    exact = {
        "What does Article 21 say?": ("coi", "21"),
        "Explain BNS Section 103": ("bns", "103"),
        "What does Section 58 BNSS say?": ("bnss", "58"),
        "Section 63 of the Bharatiya Sakshya Adhiniyam": ("bsa", "63"),
        "What does Section 6 of the RTI Act say?": ("rti", "6"),
        "Consumer Protection Act Section 35": ("cpa", "35"),
    }
    for query, (source_id, number) in exact.items():
        top = engine.retrieve_provisions(query)[0]
        assert (top.source.id, top.provision.number, top.via) == (source_id, number, "exact citation"), query

    semantic = engine.provision_retriever.semantic
    assert any(e.source.id == "coi" and e.provision.number == "24"
               for e in semantic("child employed in a hazardous factory"))
    assert any(e.source.id == "bns" for e in semantic("punishment for cheating someone out of money"))
    assert any(e.source.id == "bnss" for e in semantic("police must produce an arrested person before a magistrate"))
    assert any(e.source.id == "bsa" for e in semantic("admissibility of electronic records as evidence"))
    assert any(e.source.id == "rti" for e in semantic("request information from a public authority"))
    assert any(e.source.id == "cpa" for e in semantic("complaint about defective goods to the district commission"))

    keyword = engine.provision_retriever.keyword
    assert ("rti", "19") in {(e.source.id, e.provision.number) for e in keyword("first appeal against the public information officer")}
    assert ("bnss", "482") in {(e.source.id, e.provision.number) for e in keyword("anticipatory bail")}


@pytest.mark.slow
def test_missing_index_raises_instead_of_rebuilding(empty_index_dir):
    from src.engine import IndexUnavailableError, NyayaEngine

    engine = NyayaEngine(use_bundle=False)   # simulates a deployment without index/
    with pytest.raises(IndexUnavailableError) as info:
        engine.ensure_index()
    assert "no index manifest found" in info.value.problems
    assert engine.index_count() == 0          # nothing was embedded
