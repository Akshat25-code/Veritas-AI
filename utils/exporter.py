from fpdf import FPDF
import tempfile

class ReportGenerator:
    @staticmethod
    def create_pdf(query, verdict, truth_score, sources):
        pdf = FPDF()
        pdf.add_page()
        
        # Title
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, "Veritas Investigation Report", ln=True, align='C')
        pdf.ln(10)
        
        # Query
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, f"Query: {query}", ln=True)
        pdf.ln(5)
        
        # Truth Score
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, f"Truth Score: {truth_score}/100", ln=True)
        pdf.ln(5)
        
        # Verdict
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, "Verdict:", ln=True)
        pdf.set_font("Arial", '', 11)
        pdf.multi_cell(0, 10, verdict.replace("**", "").replace("###", "")) # Simple cleanup
        pdf.ln(10)
        
        # Sources
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, "Sources:", ln=True)
        pdf.set_font("Arial", '', 10)
        for s in sources:
            pdf.cell(0, 8, f"- [{s.get('tier', '?')}] {s.get('name', 'Unknown')}: {s.get('reason', '')}", ln=True)
            
        # Save to temp file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        pdf.output(temp_file.name)
        return temp_file.name
