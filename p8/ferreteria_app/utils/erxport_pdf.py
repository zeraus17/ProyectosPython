from reportlab.pdfgen import canvas

def generar_pdf(ventas, filename='reporte.pdf'):
    c = canvas.Canvas(filename)
    c.drawString(100, 800, "Reporte de Ventas")
    y = 760
    for v in ventas:
        c.drawString(100, y, f"{v.fecha.strftime('%d/%m/%Y')} - Cliente: {v.cliente.nombre} - Total: ${v.total}")
        y -= 20
    c.save()