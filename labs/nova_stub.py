"""
Stub parser for Nova Analytic Labs.

This is a placeholder. Once you have example COAs for this lab, implement:

- `matches(text: str) -> bool` to detect the lab reliably.
- `parse(text: str, file_name: str) -> dict` to return structured fields.

For now, this parser only tags the lab and returns no parsed fields.
"""

from typing import Dict

LAB_KEY = "nova"
LAB_NAME = "Nova Analytic Labs"

def matches(text: str) -> bool:
    return "Nova Analytic" in text

def parse(text: str, file_name: str) -> Dict[str, str]:
    return {
        "file_name": file_name,
        "lab_key": LAB_KEY,
        "lab_name": LAB_NAME,
        "parse_status": "stub_parser_no_fields",
    }
