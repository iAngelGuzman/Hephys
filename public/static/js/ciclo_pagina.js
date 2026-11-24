const CicloPagina = (() => {
  const inicializadores = new Map();
  let eventos = new AbortController();

  return {
    registrar(inicializar) {
      inicializadores.set(document.currentScript.src, inicializar);
      if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", () => inicializar(eventos.signal), { once: true });
      }
    },

    salir() {
      eventos.abort();
      eventos = new AbortController();
    },

    iniciar(scripts) {
      for (const src of scripts) {
        inicializadores.get(src)?.(eventos.signal);
      }
    },
  };
})();
