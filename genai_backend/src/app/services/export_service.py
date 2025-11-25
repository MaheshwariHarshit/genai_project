# FILE: src/app/services/export_service.py
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from io import BytesIO
def export_dossier_pdf(dossier):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont('Helvetica-Bold', 16)
    c.drawString(72, 720, f"Employee Dossier: {dossier.get('employee_id')}")
    c.setFont('Helvetica', 12)
    y = 690
    c.drawString(72, y, f"KPIs: {dossier.get('kpis')}")
    y -= 20
    c.drawString(72, y, "Feedback:")
    y -= 20
    for f in dossier.get('feedback', [])[:10]:
        c.drawString(80, y, f"- [{f.get('source')}] { (f.get('comment') or '')[:120] }")
        y -= 16
        if y < 72:
            c.showPage()
            y = 720
    c.save()
    buffer.seek(0)
    return buffer.getvalue()
