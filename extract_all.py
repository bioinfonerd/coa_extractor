"""
Main entrypoint: walk a folder of COA PDFs, detect the lab, parse with
the appropriate parser, and emit CSVs.

Example:

    python extract_all.py --input ./coas --output ./output
"""

import argparse
from pathlib import Path
from typing import List, Dict

import pandas as pd

from utils.pdf_utils import extract_text_from_pdf
from labs import find_parser


def process_pdf(path: Path) -> Dict[str, str]:
    text = extract_text_from_pdf(path)
    parser = find_parser(text)

    if parser is None:
        return {{
            "file_name": path.name,
            "lab_key": "unknown",
            "lab_name": "Unknown",
            "parse_status": "no_matching_parser",
        }}

    row = parser.parse(text, file_name=path.name)
    if "parse_status" not in row:
        row["parse_status"] = "ok"
    return row


def main(input_dir: str, output_dir: str):
    in_path = Path(input_dir)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    pdf_files: List[Path] = sorted(in_path.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDF files found in {in_path}")
        return

    rows: List[Dict[str, str]] = []
    raw_rows: List[Dict[str, str]] = []

    for pdf in pdf_files:
        print(f"Processing {pdf.name}")
        text = extract_text_from_pdf(pdf)
        parser = find_parser(text)

        if parser is None:
            row = {{
                "file_name": pdf.name,
                "lab_key": "unknown",
                "lab_name": "Unknown",
                "parse_status": "no_matching_parser",
            }}
        else:
            row = parser.parse(text, file_name=pdf.name)
            if "parse_status" not in row:
                row["parse_status"] = "ok"

        rows.append(row)
        raw_rows.append({{"file_name": pdf.name, "text": text}})

    summary_df = pd.DataFrame(rows)
    raw_df = pd.DataFrame(raw_rows)

    summary_path = out_path / "coa_summary.csv"
    raw_path = out_path / "coa_raw_text.csv"

    summary_df.to_csv(summary_path, index=False)
    raw_df.to_csv(raw_path, index=False)

    print(f"Saved summary to {summary_path}")
    print(f"Saved raw text to {raw_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract COA data from PDFs.")
    parser.add_argument("--input", "-i", required=True, help="Input folder containing PDF COAs.")
    parser.add_argument("--output", "-o", required=True, help="Output folder for CSVs.")
    args = parser.parse_args()
    main(args.input, args.output)
