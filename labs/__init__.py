"""
Lab-specific COA parsers.

Each module must define:
- LAB_KEY: short identifier (e.g. "kaycha")
- LAB_NAME: human-readable name
- matches(text: str) -> bool
- parse(text: str, file_name: str) -> dict
"""

from . import kaycha, mcr_stub, proverede_stub, nova_stub, acs_stub

# Registry of all available parsers. Order matters: first match wins.
PARSERS = [
    kaycha,
    mcr_stub,
    proverede_stub,
    nova_stub,
    acs_stub,
]

def find_parser(text: str):
    """
    Return the first parser module whose `matches` function returns True.
    If none match, return None.
    """
    for parser in PARSERS:
        try:
            if parser.matches(text):
                return parser
        except Exception:
            # If a buggy parser explodes, skip it rather than killing the run
            continue
    return None
