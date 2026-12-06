"""Create a synthetic multipage PDF for testing document retrieval."""
from pathlib import Path
from reportlab.pdfgen import canvas

path = Path(__file__).resolve().parent / "synthetic-long-pdf-test.pdf"
pdf = canvas.Canvas(str(path))
for page in range(1, 13):
    pdf.setFont("Helvetica", 12)
    pdf.drawString(60, 760, f"Project notebook - page {page}")
    for line in range(14):
        pdf.drawString(60, 730 - line * 22, f"Routine meeting notes for page {page}; no special delivery code here.")
    if page == 11:
        pdf.drawString(60, 390, "The orchid launch delivery code is BEX-731 and the deadline is noon Friday.")
    pdf.showPage()
pdf.save()
print(path)
