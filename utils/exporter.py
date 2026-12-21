from fpdf import FPDF
import tempfile


def _source_display_name(s: dict) -> str:
    return s.get("name") or s.get("title") or s.get("work") or "Unknown"


def _source_display_detail(s: dict) -> str:
    return (
        s.get("reason")
        or s.get("translation")
        or s.get("reference")
        or s.get("edition")
        or s.get("url")
        or ""
    )


def _safe_latin(text: str) -> str:
    """FPDF core fonts are latin-1 only; transliterate gracefully."""
    if not text:
        return ""
    return (
        text.replace("**", "")
        .replace("###", "")
        .encode("latin-1", errors="replace")
        .decode("latin-1")
    )


class ReportGenerator:
    @staticmethod
    def create_pdf(query=None, verdict="", truth_score=50, sources=None, claim=None):
        # Backwards-compatible: main.py historically passed claim=
        query_text = claim if claim is not None else (query or "")
        sources = sources or []
        pdf = FPDF()
        pdf.add_page()
        
        # Title
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, "Tattvya AI Investigation Dossier", ln=True, align='C')
        pdf.ln(10)
        
        # Query
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, _safe_latin(f"Query: {query_text}")[:180], ln=True)
        pdf.ln(5)
        
        # Truth Score
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, f"Truth Score: {truth_score}/100", ln=True)
        pdf.ln(5)
        
        # Verdict
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, "Verdict:", ln=True)
        pdf.set_font("Arial", '', 11)
        pdf.multi_cell(0, 10, _safe_latin(str(verdict))) # Simple cleanup
        pdf.ln(10)
        
        # Sources
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, "Sources:", ln=True)
        pdf.set_font("Arial", '', 10)
        for s in sources:
            line = f"- [{s.get('tier', '?')}] {_source_display_name(s)}: {_source_display_detail(s)}"
            pdf.multi_cell(0, 8, _safe_latin(line)[:300])
            
        # Save to temp file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        pdf.output(temp_file.name)
        return temp_file.name
