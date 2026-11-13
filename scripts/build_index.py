"""Build (or check) the prebuilt legal index committed in index/.

    python scripts/build_index.py           # rebuild index/ from data/*.pdf
    python scripts/build_index.py --check   # verify index/ matches code + corpus (no build)

Regenerate whenever a legal PDF, data/corpus.json, a parser (PARSER_VERSION),
chunking, the embedding model, HNSW settings, or the chromadb / chroma-hnswlib
versions change. `--check` (and the test suite) report exactly which one.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GITHUB_HARD_LIMIT = 100 * 1024 * 1024   # GitHub rejects files above 100 MB
GITHUB_WARN_LIMIT = 50 * 1024 * 1024    # and warns above 50 MB


def _child_build(target: str) -> None:
    """Runs in a separate process so Chroma closes every file before copying."""
    os.environ["CHROMA_DIR"] = target
    sys.path.insert(0, str(ROOT))
    from src.engine import NyayaEngine

    engine = NyayaEngine(use_bundle=False)
    result = engine.build_index(progress=lambda msg: print("  " + msg, flush=True))
    print(json.dumps(result))


def _sizes(directory: Path):
    files = [p for p in directory.rglob("*") if p.is_file()]
    return sum(p.stat().st_size for p in files), max(files, key=lambda p: p.stat().st_size)


def check() -> int:
    sys.path.insert(0, str(ROOT))
    from src.config import BUNDLED_INDEX_DIR
    from src.corpus.registry import sources_by_id
    from src.embeddings import embedding_model_name
    from src.engine import describe_mismatch, fingerprint_of, index_components, read_marker

    manifest = read_marker(BUNDLED_INDEX_DIR)
    current = index_components(sources_by_id(), embedding_model_name())
    if not manifest:
        print("index/ has no manifest: run python scripts/build_index.py")
        return 1
    if manifest.get("fingerprint") != fingerprint_of(current):
        print("index/ is out of date:")
        for problem in describe_mismatch(manifest.get("components", {}), current):
            print("  -", problem)
        return 1
    total, largest = _sizes(BUNDLED_INDEX_DIR)
    stats = manifest["stats"]
    print(f"index/ is valid: {stats['provisions']} provisions, {stats['chunks']} chunks, "
          f"{total / 1e6:.1f} MB (largest file {largest.name}: {largest.stat().st_size / 1e6:.1f} MB)")
    return 0


def build(output: Path) -> int:
    started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="bolonyay_index_") as tmp:
        target = Path(tmp) / "index"
        print(f"Building into {target} ...")
        subprocess.run([sys.executable, __file__, "--_child", str(target)], check=True)

        total, largest = _sizes(target)
        largest_name, largest_size = largest.name, largest.stat().st_size
        if largest_size > GITHUB_HARD_LIMIT:
            print(f"ERROR: {largest_name} is {largest_size / 1e6:.1f} MB (> GitHub's 100 MB limit)")
            return 1
        if output.exists():
            shutil.rmtree(output)
        shutil.copytree(target, output)

    print(f"Wrote {output} — {total / 1e6:.1f} MB total, largest file {largest_name} "
          f"{largest_size / 1e6:.1f} MB, {time.perf_counter() - started:.0f} s")
    if largest_size > GITHUB_WARN_LIMIT:
        print("WARNING: a file exceeds 50 MB; GitHub will warn on push.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="validate index/ without building")
    parser.add_argument("--output", default=str(ROOT / "index"), help="destination folder (default: index/)")
    parser.add_argument("--_child", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args._child:
        _child_build(args._child)
        return 0
    if args.check:
        return check()
    return build(Path(args.output))


if __name__ == "__main__":
    sys.exit(main())
