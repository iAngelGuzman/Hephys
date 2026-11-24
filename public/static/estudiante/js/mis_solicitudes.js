/*
 * "Mis solicitudes" del alumno: los filtros y la paginación se resuelven en
 * el servidor. Al cambiar un filtro se pide la misma página con fetch y se
 * reemplazan la tabla, la paginación, el texto de resultados y el JSON del
 * modal de detalle, sin recargar toda la página.
 */
CicloPagina.registrar(function (signal) {
  const formulario = document.getElementById("filtros");
  if (!formulario) return;

  const busqueda = document.getElementById("busqueda");
  const tipo = document.getElementById("tipo");
  const estado = document.getElementById("estado");
  const url = formulario.action;

  // Partes de la página que cambian con cada búsqueda.
  const IDS_A_REEMPLAZAR = [
    "cabecera-solicitudes",
    "tabla-solicitudes",
    "paginacion-contenedor",
    "texto-resultados",
    "solicitudes-data",
  ];

  let temporizador;
  let solicitud;

  signal.addEventListener("abort", () => {
    clearTimeout(temporizador);
    solicitud?.abort();
  }, { once: true });

  function parametros(pagina) {
    const datos = new URLSearchParams();
    if (busqueda.value.trim()) datos.set("busqueda", busqueda.value.trim());
    if (tipo.value) datos.set("tipo", tipo.value);
    if (estado.value) datos.set("estado", estado.value);
    const orden = formulario.elements.orden?.value;
    if (orden) {
      datos.set("orden", orden);
      datos.set("direccion", formulario.elements.direccion.value);
    }
    if (pagina > 1) datos.set("page", pagina);
    return datos.toString();
  }

  function filtrar(pagina = 1) {
    clearTimeout(temporizador);
    solicitud?.abort();
    temporizador = setTimeout(function () {
      const consulta = parametros(pagina);
      const destino = consulta ? url + "?" + consulta : url;

      solicitud = new AbortController();
      fetch(destino, { headers: { "X-Requested-With": "XMLHttpRequest" }, signal: solicitud.signal })
        .then((response) => response.text())
        .then(function (html) {
          if (signal.aborted) return;
          const nuevo = new DOMParser().parseFromString(html, "text/html");
          for (const id of IDS_A_REEMPLAZAR) {
            const actual = document.getElementById(id);
            const reemplazo = nuevo.getElementById(id);
            if (actual && reemplazo) actual.innerHTML = reemplazo.innerHTML;
          }
          DetalleSolicitud.recargarDatos();
          window.history.pushState({}, "", destino);
        })
        .catch((error) => {
          if (error.name !== "AbortError") console.error("Error al filtrar:", error);
        });
    }, 300);
  }

  busqueda.addEventListener("input", () => filtrar(1));
  tipo.addEventListener("change", () => filtrar(1));
  estado.addEventListener("change", () => filtrar(1));
  formulario.addEventListener("submit", function (event) {
    event.preventDefault();
    filtrar(1);
  });

  document.getElementById("paginacion-contenedor").addEventListener("click", function (event) {
    const enlace = event.target.closest("a.page-link");
    if (!enlace || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    filtrar(Number(new URL(enlace.href).searchParams.get("page")));
  });
});
