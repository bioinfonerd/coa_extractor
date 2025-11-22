"""
Kaycha Labs COA parser (Massachusetts flower format).

This is based on example COAs from Kaycha (Natick, MA) and is tuned for
flower / plant material matrices. It should be relatively robust across
similar layouts but may need tweaks if Kaycha changes their template.
"""

import re
from typing import Dict

LAB_KEY = "kaycha"
LAB_NAME = "Kaycha Labs"

def matches(text: str) -> bool:
    """
    Return True if this text looks like a Kaycha Labs COA.
    """
    return "Kaycha Labs" in text and "Certificate of Analysis" in text


def _search(text: str, pattern: str, flags: int = re.MULTILINE | re.DOTALL):
    m = re.search(pattern, text, flags)
    return m.group(1).strip() if m else None


def _panel_status(text: str, label: str):
    # E.g. "Pesticide\nPASSED" or "Microbial\nFAILED"
    m = re.search(label + r"\s+(PASSED|FAILED|NOT TESTED)", text)
    return m.group(1) if m else None


def parse(text: str, file_name: str) -> Dict[str, str]:
    """
    Parse a Kaycha Labs COA into a flat dict of summary fields.

    Parameters
    ----------
    text : str
        Full PDF text.
    file_name : str
        Original PDF file name, for traceability.

    Returns
    -------
    dict
        Flat dictionary ready to become a row in a DataFrame.
    """

    data: Dict[str, str] = {}

    data["file_name"] = file_name
    data["lab_key"] = LAB_KEY
    data["lab_name"] = LAB_NAME

    # Header line: M-number + product descriptor
    # e.g. "M00004227956: Blue Dream | Buds | Bulk"
    data["lab_m_number"] = _search(text, r"(M\d{8,}):")
    data["product_line"] = _search(text, r"(M\d{8,}:.*)")
    data["strain"] = _search(text, r"Strain:\s*(.+)")
    data["matrix"] = _search(text, r"Matrix:\s*(.+)")
    data["classification"] = _search(text, r"Classification:\s*(.+)")
    data["product_type"] = _search(text, r"Type:\s*(.+)")

    # Batch / logistics block
    data["batch"] = _search(text, r"Batch #:\s*([^\n]+)")
    data["lab_id"] = _search(text, r"Lab ID:\s*([^\n]+)")
    data["metrc_package"] = _search(text, r"Metrc Package #:\s*([^\n]+)")
    data["metrc_source_package"] = _search(text, r"Metrc Source Package #\s*:\s*([^\n]+)")
    data["sample_size_gram"] = _search(text, r"Sample Size:\s*([\d\.]+)\s*gram")
    data["ordered_date"] = _search(text, r"Ordered:\s*([0-9/]+)")
    data["sampled_date"] = _search(text, r"Sampled(?: Date)?:\s*([0-9/]+)")
    data["completed_date"] = _search(text, r"Completed:\s*([0-9/]+)")
    data["manifest"] = _search(text, r"Manifest #:\s*([^\n]+)")
    data["client_name"] = _search(text, r"\n([A-Za-z0-9 ].+?LLC)\n")

    # Overall status: there are many "PASSED"/"FAILED" strings; the top-level one
    # appears near the top of the document. We take the FIRST FAILED/PASSED we see.
    m_status = re.search(r"\b(FAILED|PASSED)\b", text)
    data["overall_status"] = m_status.group(1) if m_status else None

    # Potency gauges
    data["total_thc_pct"] = _search(text, r"Total THC\s*([\d\.]+)%")
    data["total_cbd_pct"] = _search(text, r"Total CBD\s*([\d\.]+|ND)%?")
    data["total_cannabinoids_pct"] = _search(text, r"Total Cannabinoids\s*([\d\.]+)%")

    # Total terpenes from the first line of the terpene table:
    # "TOTAL TERPENES 0.02 0.02 TESTED 1.324 13.240"
    terp = re.search(
        r"TOTAL TERPENES.*?TESTED\s+([\d\.]+)\s+([\d\.]+)",
        text,
        re.DOTALL,
    )
    if terp:
        data["total_terpenes_pct"] = terp.group(1)
        data["total_terpenes_mg_g"] = terp.group(2)
    else:
        data["total_terpenes_pct"] = None
        data["total_terpenes_mg_g"] = None

    # Safety panel statuses
    data["pesticide_status"] = _panel_status(text, "Pesticide")
    data["heavy_metals_status"] = _panel_status(text, "Heavy Metals")
    data["microbial_status"] = _panel_status(text, "Microbial")
    data["mycotoxins_status"] = _panel_status(text, "Mycotoxins")
    data["solvents_status"] = _panel_status(text, "Solvents")
    data["water_activity_status"] = _panel_status(text, "Water Activity")
    data["moisture_content_status"] = _panel_status(text, "Moisture\s*Content")
    data["vitamin_e_status"] = _panel_status(text, "Vitamin E")
    data["terpenes_status"] = _panel_status(text, "Terpenes")
    data["cannabinoid_status"] = _panel_status(text, "Cannabinoid")

    return data
