function renderVentasChart(ventas) {
  const labels = ventas.map(v => new Date(v.fecha).toLocaleDateString());
  const data = ventas.map(v => v.total);

  new Chart(document.getElementById('graficoVentas'), {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Ventas',
        data: data,
        backgroundColor: 'rgba(54, 162, 235, 0.6)'
      }]
    }
  });
}