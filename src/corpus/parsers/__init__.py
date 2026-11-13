"""Parser registry. Each official document format gets one parser.

Phase A: "constitution"; Indian Acts (BNS/BNSS/BSA) will add "india_code_act".
Phase B: judgments, state Acts, uploaded documents register here the same way.
A parser exposes `parse(source, path) -> List[Provision]`.
"""

from .constitution import ConstitutionParser
from .india_code_act import IndiaCodeActParser

PARSERS = {
    ConstitutionParser.name: ConstitutionParser(),
    IndiaCodeActParser.name: IndiaCodeActParser(),
}


def get_parser(name: str):
    try:
        return PARSERS[name]
    except KeyError:
        raise KeyError(f"No parser registered for '{name}'. Known: {sorted(PARSERS)}") from None
