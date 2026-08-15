import os
import logging
import pdfplumber
import fitz  # PyMuPDF

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

class IMDPDFParser:
    """
    Parser for historical India Meteorological Department (IMD) archives,
    supporting both native vector PDFs and OCR placeholders for legacy scans.
    """
    def __init__(self, filepath: str):
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Source document not found: {filepath}")
        self.filepath = filepath

    def extract_text_plumber(self) -> str:
        """
        Extracts structured text layout using pdfplumber, optimal for multi-column monographs.
        """
        logger.info(f"Parsing PDF with pdfplumber: {self.filepath}")
        extracted_pages = []
        with pdfplumber.open(self.filepath) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text(layout=True)
                if text:
                    extracted_pages.append(f"--- PAGE {page_num} ---\n{text}")
        return "\n\n".join(extracted_pages)

    def extract_text_fitz(self) -> str:
        """
        Extracts native vector text using PyMuPDF (fitz), which is very fast.
        """
        logger.info(f"Parsing PDF with fitz: {self.filepath}")
        doc = fitz.open(self.filepath)
        extracted_pages = []
        for page_num, page in enumerate(doc, 1):
            text = page.get_text("text")
            if text:
                extracted_pages.append(f"--- PAGE {page_num} ---\n{text}")
        return "\n\n".join(extracted_pages)

    def to_markdown(self, raw_text: str) -> str:
        """
        Converts extracted text structure to standardized clean Markdown.
        """
        lines = raw_text.split("\n")
        markdown_lines = []
        for line in lines:
            stripped = line.strip()
            # Simple clean up rules for headers and structural sections
            if stripped.startswith("--- PAGE"):
                markdown_lines.append(f"\n## {stripped.replace('---', '').strip()}\n")
            elif stripped.isupper() and len(stripped) > 5 and len(stripped) < 60:
                markdown_lines.append(f"\n### {stripped}\n")
            else:
                markdown_lines.append(line)
        return "\n".join(markdown_lines)

    def process(self, use_plumber: bool = True) -> str:
        """
        Executes ingestion pipeline and returns markdown structured content.
        """
        raw_text = self.extract_text_plumber() if use_plumber else self.extract_text_fitz()
        if not raw_text.strip():
            logger.warning(f"No text extracted. Document may be scanned/image-only PDF: {self.filepath}")
            # In a production environment, this would hook into DeepDoc / Tesseract OCR engine
            return "# OCR REQUIRED\nThis document appears to contain scanned image-only content."
        return self.to_markdown(raw_text)
