"""
PDF Parser Module for Real Estate Reports

Uses PyMuPDF (fitz) for PDF text extraction.
Provides utilities for parsing different report types.
"""

import fitz  # PyMuPDF
import re
from pathlib import Path
from typing import Optional


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    """
    Extract all text from a PDF file.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        Extracted text as a string
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    doc = fitz.open(pdf_path)
    text_parts = []

    for page_num, page in enumerate(doc, 1):
        text = page.get_text()
        text_parts.append(f"\n--- Page {page_num} ---\n{text}")

    doc.close()
    return "\n".join(text_parts)


def extract_text_by_pages(pdf_path: str | Path) -> list[tuple[int, str]]:
    """
    Extract text from PDF, returning list of (page_number, text) tuples.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        List of tuples (page_number, page_text)
    """
    pdf_path = Path(pdf_path)
    doc = fitz.open(pdf_path)
    pages = []

    for page_num, page in enumerate(doc, 1):
        pages.append((page_num, page.get_text()))

    doc.close()
    return pages


def get_pdf_metadata(pdf_path: str | Path) -> dict:
    """
    Get PDF metadata (title, author, creation date, etc.)

    Args:
        pdf_path: Path to the PDF file

    Returns:
        Dictionary of metadata
    """
    pdf_path = Path(pdf_path)
    doc = fitz.open(pdf_path)
    metadata = doc.metadata
    metadata['page_count'] = len(doc)
    doc.close()
    return metadata


def extract_tables_from_pdf(pdf_path: str | Path) -> list[list[list[str]]]:
    """
    Attempt to extract tabular data from PDF.

    This is a basic extraction - for complex tables, Claude should
    analyze the raw text intelligently.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        List of tables, each table is a list of rows
    """
    pdf_path = Path(pdf_path)
    doc = fitz.open(pdf_path)
    tables = []

    for page in doc:
        # Get text blocks with position info
        blocks = page.get_text("dict")["blocks"]

        # Group text by approximate y-position to form rows
        rows = {}
        for block in blocks:
            if "lines" in block:
                for line in block["lines"]:
                    y_pos = round(line["bbox"][1] / 10) * 10  # Round to nearest 10
                    if y_pos not in rows:
                        rows[y_pos] = []
                    for span in line["spans"]:
                        rows[y_pos].append({
                            'x': span["bbox"][0],
                            'text': span["text"].strip()
                        })

        # Sort rows by y position and cells by x position
        if rows:
            sorted_rows = []
            for y in sorted(rows.keys()):
                row_cells = sorted(rows[y], key=lambda c: c['x'])
                row_text = [c['text'] for c in row_cells if c['text']]
                if row_text:
                    sorted_rows.append(row_text)
            if sorted_rows:
                tables.append(sorted_rows)

    doc.close()
    return tables


def search_text(pdf_path: str | Path, pattern: str, case_insensitive: bool = True) -> list[dict]:
    """
    Search for a pattern in PDF text, returning matches with context.

    Args:
        pdf_path: Path to the PDF file
        pattern: Regex pattern to search for
        case_insensitive: Whether to ignore case

    Returns:
        List of match dictionaries with page, match, and context
    """
    pdf_path = Path(pdf_path)
    doc = fitz.open(pdf_path)
    matches = []

    flags = re.IGNORECASE if case_insensitive else 0
    compiled = re.compile(pattern, flags)

    for page_num, page in enumerate(doc, 1):
        text = page.get_text()
        for match in compiled.finditer(text):
            # Get context around match
            start = max(0, match.start() - 100)
            end = min(len(text), match.end() + 100)
            context = text[start:end].replace('\n', ' ')

            matches.append({
                'page': page_num,
                'match': match.group(),
                'context': context
            })

    doc.close()
    return matches


def find_value_near_label(text: str, label: str, value_pattern: str = r'[\$\d,\.]+') -> Optional[str]:
    """
    Find a value that appears near a label in text.

    Useful for extracting values like:
    "As-Is Value: $1,500,000" -> extracts "$1,500,000"

    Args:
        text: Text to search
        label: Label to find
        value_pattern: Regex pattern for the value

    Returns:
        Matched value or None
    """
    # Look for label followed by value
    pattern = rf'{re.escape(label)}[:\s]*({value_pattern})'
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        return match.group(1)
    return None


def parse_currency(value: str) -> Optional[float]:
    """
    Parse a currency string to float.

    Args:
        value: Currency string like "$1,500,000"

    Returns:
        Float value or None
    """
    if not value:
        return None
    # Remove currency symbols and commas
    cleaned = re.sub(r'[$,\s]', '', value)
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_percentage(value: str) -> Optional[float]:
    """
    Parse a percentage string to float.

    Args:
        value: Percentage string like "5.25%" or "5.25"

    Returns:
        Float value (as decimal, e.g., 0.0525) or None
    """
    if not value:
        return None
    cleaned = value.replace('%', '').strip()
    try:
        pct = float(cleaned)
        # If already in decimal form (< 1), return as-is
        # Otherwise, convert from percentage
        return pct / 100 if pct > 1 else pct
    except ValueError:
        return None


def identify_report_type(pdf_path: str | Path) -> Optional[str]:
    """
    Attempt to identify the type of report based on content.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        Report type identifier or None
    """
    text = extract_text_from_pdf(pdf_path).lower()

    # Keywords that indicate report type
    type_indicators = {
        'appraisal': ['appraisal', 'market value', 'as-is value', 'highest and best use'],
        'phase_i_esa': ['phase i', 'environmental site assessment', 'recognized environmental condition', 'astm e1527'],
        'radon': ['radon', 'pci/l', 'picocuries', 'radon test'],
        'tax_analysis': ['tax analysis', 'assessed value', 'property tax', 'millage rate'],
        'zoning': ['zoning', 'land use', 'permitted use', 'setback', 'zoning compliance'],
        'cost_to_complete': ['cost to complete', 'remaining costs', 'construction budget', 'percent complete'],
        'plan_cost_review': ['plan and cost', 'budget review', 'scope review', 'cost adequacy'],
        'pca': ['property condition', 'pca', 'immediate repairs', 'deferred maintenance', 'capital needs']
    }

    scores = {}
    for report_type, keywords in type_indicators.items():
        score = sum(1 for kw in keywords if kw in text)
        if score > 0:
            scores[report_type] = score

    if scores:
        return max(scores, key=scores.get)
    return None


if __name__ == "__main__":
    # Test with a sample file
    import sys
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
        print(f"Analyzing: {pdf_path}")

        print(f"\nReport Type: {identify_report_type(pdf_path)}")

        metadata = get_pdf_metadata(pdf_path)
        print(f"\nMetadata: {metadata}")

        text = extract_text_from_pdf(pdf_path)
        print(f"\nText length: {len(text)} characters")
        print(f"\nFirst 500 chars:\n{text[:500]}")
