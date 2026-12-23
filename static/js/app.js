const PATRON_CARRO = /^[A-Z]{3}[0-9]{3}$/;
const PATRON_MOTO = /^[A-Z]{3}[0-9]{2}[A-Z]$/;

// reloj del menu
function iniciarReloj() {
  const reloj = document.getElementById("reloj");
  if (!reloj) return;
  const pintar = () => {
    reloj.textContent = new Date().toLocaleTimeString("es-CO", { hour: "2-digit", minute: "2-digit" });
  };
  pintar();
  setInterval(pintar, 1000);
}

// atajos de teclado (E entrada, S salida...)
function iniciarAtajos() {
  document.addEventListener("keydown", (evento) => {
    const etiqueta = evento.target.tagName;
    if (["INPUT", "TEXTAREA", "SELECT"].includes(etiqueta)) return;
    if (evento.ctrlKey || evento.altKey || evento.metaKey) return;
    const enlace = document.querySelector(`[data-atajo="${evento.key.toLowerCase()}"]`);
    if (enlace) window.location.href = enlace.href;
  });
}

function normalizarPlaca(texto) {
  return texto.toUpperCase().replace(/[\s-]/g, "");
}

function tipoSegunPlaca(placa) {
  if (PATRON_CARRO.test(placa)) return "carro";
  if (PATRON_MOTO.test(placa)) return "moto";
  return null;
}

// muestra la placa mientras se escribe y detecta si es carro o moto
function iniciarPlacaEnVivo() {
  document.querySelectorAll("[data-placa-vivo]").forEach((campo) => {
    const vista = document.getElementById(campo.dataset.vista);
    const pista = document.getElementById(campo.dataset.pista);

    const actualizar = () => {
      const placa = normalizarPlaca(campo.value);
      if (vista) {
        vista.textContent = placa || "ABC123";
        vista.classList.toggle("vacia", placa === "");
      }
      if (!pista) return;
      const tipo = tipoSegunPlaca(placa);
      if (placa === "") {
        pista.textContent = "Carro: ABC123 · Moto: ABC12D";
        pista.className = "pista text-secondary";
      } else if (tipo) {
        pista.textContent = `✓ Formato de ${tipo}`;
        pista.className = "pista ok";
        const radio = document.querySelector(`input[name="tipo"][value="${tipo}"]`);
        if (radio && !radio.checked) {
          radio.checked = true;
          radio.dispatchEvent(new Event("change"));
        }
      } else if (placa.length >= 6) {
        pista.textContent = "✗ Así no es una placa válida (ej. ABC123 o ABC12D)";
        pista.className = "pista mal";
      } else {
        pista.textContent = `Faltan ${6 - placa.length} caracter(es)`;
        pista.className = "pista text-secondary";
      }
    };

    campo.addEventListener("input", actualizar);
    actualizar();
  });
}

// filtros con un clic
function iniciarChips() {
  document.querySelectorAll("[data-auto-enviar]").forEach((radio) => {
    radio.addEventListener("change", () => radio.form.submit());
  });
}

function iniciarRellenar() {
  document.querySelectorAll("[data-rellenar]").forEach((boton) => {
    boton.addEventListener("click", () => {
      const campo = document.getElementById("placa");
      campo.value = boton.dataset.rellenar;
      campo.dispatchEvent(new Event("input"));
      campo.focus();
    });
  });
}

// zonas y espacios segun el tipo de vehiculo
function iniciarZonas() {
  const chips = document.getElementById("chipsZona");
  if (!chips) return;
  const caja = document.getElementById("cajaEspacio");
  const lista = document.getElementById("espacio");
  const automatico = document.getElementById("zona-auto");

  const tipoActual = () => document.querySelector('input[name="tipo"]:checked').value;
  const zonaActual = () => document.querySelector('input[name="zona"]:checked').value;

  const filtrarZonas = () => {
    const tipo = tipoActual();
    chips.querySelectorAll("[data-tipo]").forEach((el) => {
      el.hidden = el.dataset.tipo !== tipo;
    });
    const marcada = chips.querySelector('input[name="zona"]:checked');
    if (marcada.hidden) automatico.checked = true;
    filtrarEspacios();
  };

  const filtrarEspacios = () => {
    const zona = zonaActual();
    caja.hidden = zona === "";
    lista.querySelectorAll("option[data-zona]").forEach((opcion) => {
      const visible = opcion.dataset.zona === zona;
      opcion.hidden = !visible;
      opcion.disabled = !visible;
    });
    const elegida = lista.selectedOptions[0];
    if (elegida && elegida.disabled) lista.value = "";
  };

  document.querySelectorAll('input[name="tipo"]').forEach((r) => r.addEventListener("change", filtrarZonas));
  document.querySelectorAll('input[name="zona"]').forEach((r) => r.addEventListener("change", filtrarEspacios));
  filtrarZonas();
}

document.addEventListener("DOMContentLoaded", () => {
  iniciarReloj();
  iniciarAtajos();
  iniciarPlacaEnVivo();
  iniciarChips();
  iniciarRellenar();
  iniciarZonas();
});
