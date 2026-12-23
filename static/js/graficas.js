const COLORES = {
  tinta: "#1c1a17",
  carro: "#ff6a3d",
  moto: "#12a594",
  amarillo: "#fac03b",
  vacio: "#ece6da",
};

Chart.defaults.font.family = '"Bricolage", "Segoe UI", sans-serif';
Chart.defaults.font.size = 12;
Chart.defaults.color = "#6f675b";

function aPesos(valor) {
  return "$" + Number(valor).toLocaleString("es-CO");
}

// graficas con chart.js
function graficaBarras(idCanvas, etiquetas, valores, nombre, esDinero = false, color = COLORES.carro) {
  const lienzo = document.getElementById(idCanvas);
  if (!lienzo) return;
  new Chart(lienzo, {
    type: "bar",
    data: {
      labels: etiquetas,
      datasets: [{
        label: nombre,
        data: valores,
        backgroundColor: color,
        borderColor: COLORES.tinta,
        borderWidth: 1.5,
        borderRadius: 6,
        borderSkipped: "bottom",
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: COLORES.tinta,
          callbacks: { label: (c) => (esDinero ? aPesos(c.raw) : c.raw + " " + nombre.toLowerCase()) },
        },
      },
      scales: {
        y: {
          beginAtZero: true,
          grid: { color: "#ece6da" },
          border: { display: false },
          ticks: { callback: (v) => (esDinero ? aPesos(v) : v) },
        },
        x: { grid: { display: false } },
      },
    },
  });
}

function graficaMedidor(idCanvas, ocupados, total, color) {
  const lienzo = document.getElementById(idCanvas);
  if (!lienzo) return;
  const libres = Math.max(total - ocupados, 0);
  new Chart(lienzo, {
    type: "doughnut",
    data: {
      labels: ["Ocupados", "Libres"],
      datasets: [{
        data: [ocupados, libres],
        backgroundColor: [color, COLORES.vacio],
        borderColor: COLORES.tinta,
        borderWidth: 2,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      rotation: -90,
      circumference: 180,
      cutout: "68%",
      plugins: { legend: { display: false }, tooltip: { backgroundColor: COLORES.tinta } },
    },
  });
}
