"""On-disk store of parsed provisions for exact lookup and verification.

The vector index finds *candidate* passages; this store returns the complete
official text of a provision by its exact citation, so answers can quote and
verify the real Article/Section rather than a 400-character fragment.
"""

import json
import re
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from .models import Provision

STORE_FILE = "provisions.json"


def normalise_number(number: str) -> str:
    return re.sub(r"\s+", "", str(number)).upper()


class ProvisionStore:
    def __init__(self, provisions: Iterable[Provision] = ()):
        self._by_key: Dict[str, Provision] = {}
        for provision in provisions:
            self.add(provision)

    def add(self, provision: Provision) -> None:
        self._by_key[self._key(provision.source_id, provision.unit, provision.number)] = provision

    @staticmethod
    def _key(source_id: str, unit: str, number: str) -> str:
        return f"{source_id}:{unit.lower()}:{normalise_number(number)}"

    def get(self, source_id: str, unit: str, number: str) -> Optional[Provision]:
        return self._by_key.get(self._key(source_id, unit, number))

    def by_key(self, key: str) -> Optional[Provision]:
        source_id, unit, number = key.split(":", 2)
        return self.get(source_id, unit, number)

    def all(self) -> List[Provision]:
        return list(self._by_key.values())

    def __len__(self) -> int:
        return len(self._by_key)

    # ------------------------------------------------------------------
    def save(self, directory: Path) -> None:
        path = Path(directory) / STORE_FILE
        data = [p.to_dict() for p in self._by_key.values()]
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, directory: Path) -> "ProvisionStore":
        path = Path(directory) / STORE_FILE
        if not path.exists():
            return cls()
        return cls(Provision.from_dict(item) for item in json.loads(path.read_text(encoding="utf-8")))
