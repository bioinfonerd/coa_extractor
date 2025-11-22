# COA Extractor (Massachusetts Labs)

This repo provides a Python-based pipeline to extract structured data from
Cannabis Certificates of Analysis (COAs), starting with Kaycha Labs and
easily extendable to other Massachusetts labs (MCR Labs, ProVerde, Nova,
ACS, etc.).

## Features

- Walks a folder of COA PDFs.
- Detects lab format by text signature.
- Parses Kaycha Labs flower COAs into a structured CSV:
  - High-level metadata (strain, batch, lab ID, Metrc IDs, dates, etc.).
  - Key potency metrics (Total THC, Total CBD, Total Cannabinoids).
  - Total terpenes.
  - Safety panel statuses (pesticides, microbial, mycotoxins, heavy metals, etc.).
- Extensible plugin architecture for additional labs.

## Usage

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Place your COA PDFs into a folder, e.g.:

   ```bash
   mkdir coas
   # copy PDFs into ./coas
   ```

3. Run the extractor:

   ```bash
   python extract_all.py --input ./coas --output ./output
   ```

4. Outputs:

   - `output/coa_summary.csv` – one row per COA with summary fields.
   - `output/coa_raw_text.csv` – one row per COA with raw extracted text (useful for debugging or building new parsers).

## Adding New Labs

Each lab gets its own module under `labs/` that implements:

- `LAB_KEY` – a short identifier (e.g. `"kaycha"`).
- `LAB_NAME` – human-readable name.
- `matches(text: str) -> bool` – return True if this parser should handle the COA.
- `parse(text: str, file_name: str) -> dict` – return a flat dict of fields.

See `labs/kaycha.py` for a complete example, and `labs/mcr_stub.py` / `labs/proverde_stub.py`
for starter templates.

Once you implement a parser for another lab, just register it in `labs/__init__.py`
inside the `PARSERS` list.
