from flask import Blueprint, render_template
from app.models import Venta
from datetime import datetime
import calendar

bp = Blueprint('reportes', __name__, url_prefix='/reportes')

@bp.route('/')
def resumen():
    hoy = datetime.today()
    mes_actual = hoy.month
    ventas_mes = Venta.query.filter(Venta.fecha.month == mes_actual).all()
    total_mes = sum(v.total for v in ventas_mes)
    return render_template('reportes.html', total_mes=total_mes, ventas=ventas_mes)