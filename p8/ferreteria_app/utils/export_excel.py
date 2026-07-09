from openpyxl import Workbook

def generar_excel(ventas, filename='reporte.xlsx'):
    wb = Workbook()
    ws = wb.active
    ws.append(['Fecha', 'Cliente', 'Total'])
    for v in ventas:
        ws.append([v.fecha.strftime('%d/%m/%Y'), v.cliente.nombre, v.total])
    wb.save(filename)