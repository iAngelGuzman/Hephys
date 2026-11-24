CicloPagina.registrar(function (signal) {
  if (typeof DataTable !== "function") return;

  document.querySelectorAll("table[data-tabla-interactiva]").forEach((elemento) => {
    const cuerpo = elemento.tBodies[0];
    const filaVacia = cuerpo.rows.length === 1 && cuerpo.rows[0].cells[0].colSpan > 1
      ? cuerpo.rows[0]
      : null;
    const mensajeVacio = filaVacia?.textContent.trim() || "No hay registros.";
    filaVacia?.remove();
    const filas = Array.from(cuerpo.rows);
    const buscar = document.getElementById("buscarSolicitud");
    const tipo = document.getElementById("filtroTipo");
    const estado = document.getElementById("filtroEstado");
    const limpiar = document.getElementById("btnLimpiar");

    const tabla = new DataTable(elemento, {
      layout: { topStart: null, topEnd: buscar ? null : "search" },
      order: [],
      columnDefs: [{ targets: -1, orderable: false, searchable: false }],
      language: {
        search: "Buscar:",
        emptyTable: mensajeVacio,
        zeroRecords: "No se encontraron resultados.",
        info: "Mostrando _START_ a _END_ de _TOTAL_ registros",
        infoEmpty: "0 registros",
        infoFiltered: "(filtrados de _MAX_)",
        aria: {
          orderable: ": ordenar",
          orderableReverse: ": invertir el orden",
          orderableRemove: ": quitar el orden",
          paginate: {
            first: "Primera página",
            last: "Última página",
            next: "Página siguiente",
            previous: "Página anterior",
          },
        },
        paginate: { first: "«", last: "»", next: "›", previous: "‹" },
      },
    });
    signal.addEventListener("abort", () => tabla.destroy(), { once: true });
    elemento.closest(".tabla-interactiva").classList.add("tabla-interactiva--activa");

    if (!buscar) return;

    const tipoInicial = new URLSearchParams(window.location.search).get("tipo");
    if (tipo && Array.from(tipo.options).some((opcion) => opcion.value === tipoInicial)) {
      tipo.value = tipoInicial;
    }

    function aplicarFiltros() {
      const texto = buscar.value.toLocaleLowerCase("es").trim();
      tabla.search.fixed("filtros", (contenido, _datos, indice) => {
        const fila = filas[indice];
        const matricula = (fila.dataset.matricula || "").toLocaleLowerCase("es");
        return (!texto || contenido.toLocaleLowerCase("es").includes(texto) || matricula.includes(texto))
          && (!tipo?.value || fila.dataset.tipo === tipo.value)
          && (!estado?.value || fila.dataset.estado === estado.value);
      }).draw();
    }

    buscar.addEventListener("input", aplicarFiltros);
    tipo?.addEventListener("change", aplicarFiltros);
    estado?.addEventListener("change", aplicarFiltros);
    limpiar?.addEventListener("click", () => {
      for (const campo of [buscar, tipo, estado]) {
        if (campo) campo.value = "";
      }
      aplicarFiltros();
    });
    aplicarFiltros();
  });
});
