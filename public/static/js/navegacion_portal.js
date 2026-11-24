const NavegacionPortal = (() => {
  const selectorContenido = "#contenido-principal";
  const selectorScripts = "#scripts-pagina";
  const selectorEstilos = '#ultimo-estilo-compartido ~ link[rel="stylesheet"]:not(#estilos-institucionales, [data-estilo-pendiente])';
  const archivosEstaticos = new URL("../", document.currentScript.src);
  const contenedorScripts = document.querySelector(selectorScripts);
  const estilosInstitucionales = document.getElementById("estilos-institucionales");
  const panelMenu = document.getElementById("menuLateral");
  const opcionesMenu = Array.from(panelMenu.querySelectorAll(".menu-item"));
  const cuenta = document.querySelector(selectorContenido).dataset.cuenta;
  const scriptsCargados = new Map(
    Array.from(contenedorScripts.querySelectorAll("script[src]"), (script) => [script.src, Promise.resolve()]),
  );
  let solicitud;

  function recursoLocal(ruta, pagina) {
    const url = new URL(ruta, pagina);
    if (url.origin !== archivosEstaticos.origin || !url.pathname.startsWith(archivosEstaticos.pathname)) {
      throw new Error("Recurso fuera de los archivos estáticos de Hephys.");
    }
    return url.href;
  }

  function cargarScript(src) {
    if (!scriptsCargados.has(src)) {
      const carga = new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = src;
        script.addEventListener("load", resolve, { once: true });
        script.addEventListener("error", () => {
          script.remove();
          scriptsCargados.delete(src);
          reject(new Error(`No se pudo cargar ${src}`));
        }, { once: true });
        contenedorScripts.append(script);
      });
      scriptsCargados.set(src, carga);
    }
    return scriptsCargados.get(src);
  }

  async function cargarScripts(scripts, signal) {
    for (const src of scripts) {
      signal.throwIfAborted();
      await cargarScript(src);
    }
  }

  function prepararEstilo(href, media, nuevos, signal) {
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = href;
    link.media = "not all";
    link.dataset.estiloPendiente = "";
    nuevos.push(link);
    return new Promise((resolve, reject) => {
      link.addEventListener("load", () => resolve({ link, media }), { once: true });
      link.addEventListener("error", () => reject(new Error(`No se pudo cargar ${href}`)), { once: true });
      signal.addEventListener("abort", () => reject(signal.reason), { once: true });
      estilosInstitucionales.before(link);
    });
  }

  async function navegar(destino, { desdeHistorial = false, desplazamiento = 0 } = {}) {
    solicitud?.abort();
    const controlador = new AbortController();
    solicitud = controlador;
    const { signal } = controlador;
    const nuevosEstilos = [];
    const contenido = document.querySelector(selectorContenido);
    contenido.setAttribute("aria-busy", "true");
    let urlFinal = destino.href;

    try {
      const respuesta = await fetch(destino, {
        signal,
        headers: { Accept: "text/html", "X-Hephys-Navegacion": "1" },
      });
      if (respuesta.redirected) urlFinal = respuesta.url;
      if (!respuesta.ok || !respuesta.headers.get("Content-Type")?.includes("text/html")) {
        throw new Error("La respuesta requiere navegación completa.");
      }
      const final = new URL(urlFinal);
      if (final.origin !== location.origin) throw new Error("El destino tiene otro origen.");

      const pagina = new DOMParser().parseFromString(await respuesta.text(), "text/html");
      const destinoContenido = pagina.querySelector(`body.hephys-app ${selectorContenido}`);
      const destinoScripts = pagina.querySelector(selectorScripts);
      const destinoMenu = Array.from(pagina.querySelectorAll("#menuLateral .menu-item"));
      if (!destinoContenido || !destinoScripts
        || !cuenta || destinoContenido.dataset.cuenta !== cuenta
        || destinoMenu.length !== opcionesMenu.length
        || opcionesMenu.some((opcion, i) => opcion.getAttribute("href") !== destinoMenu[i].getAttribute("href"))) {
        throw new Error("Cambió la estructura del portal.");
      }

      signal.throwIfAborted();
      const scripts = Array.from(destinoScripts.querySelectorAll("script[src]"), (script) =>
        recursoLocal(script.getAttribute("src"), final),
      );
      const estilosActuales = new Map(Array.from(document.querySelectorAll(selectorEstilos), (link) => [link.href, link]));
      const [estilos] = await Promise.all([
        Promise.all(Array.from(pagina.querySelectorAll(selectorEstilos), (origen) => {
          const href = recursoLocal(origen.getAttribute("href"), final);
          const media = origen.getAttribute("media") || "";
          const link = estilosActuales.get(href);
          return link ? { link, media } : prepararEstilo(href, media, nuevosEstilos, signal);
        })),
        cargarScripts(scripts, signal),
      ]);
      signal.throwIfAborted();

      if (!desdeHistorial && location.href !== final.href) {
        history.replaceState({ ...history.state, hephysScroll: window.scrollY }, "");
        history.pushState({}, "", final);
      } else if (location.href !== final.href) {
        history.replaceState(history.state, "", final);
      }

      CicloPagina.salir();
      document.body.classList.remove("modal-abierto");
      bootstrap.Offcanvas.getInstance(panelMenu)?.hide();

      const usados = new Set(estilos.map(({ link }) => link));
      for (const link of estilosActuales.values()) {
        if (!usados.has(link) && link.media !== "not all") link.media = "not all";
      }
      for (const { link, media } of estilos) {
        if (link.media !== media) link.media = media;
        delete link.dataset.estiloPendiente;
      }
      const ordenActual = Array.from(document.querySelectorAll(selectorEstilos)).filter((link) => usados.has(link));
      if (estilos.some(({ link }, i) => link !== ordenActual[i])) {
        for (const { link } of estilos) estilosInstitucionales.before(link);
      }

      contenido.replaceWith(destinoContenido);
      document.title = pagina.title;
      opcionesMenu.forEach((opcion, i) => {
        const actual = destinoMenu[i].getAttribute("aria-current");
        opcion.classList.toggle("activo", destinoMenu[i].classList.contains("activo"));
        if (actual) opcion.setAttribute("aria-current", actual);
        else opcion.removeAttribute("aria-current");
      });
      CicloPagina.iniciar(scripts);
      destinoContenido.focus({ preventScroll: true });
      window.scrollTo(0, desplazamiento);
    } catch {
      if (!signal.aborted) {
        if (desdeHistorial || location.href === urlFinal) location.replace(urlFinal);
        else location.assign(urlFinal);
      }
    } finally {
      for (const link of nuevosEstilos) {
        if ("estiloPendiente" in link.dataset) link.remove();
      }
      if (solicitud === controlador) {
        document.querySelector(selectorContenido).removeAttribute("aria-busy");
        solicitud = null;
      }
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    history.scrollRestoration = "manual";

    document.addEventListener("click", (event) => {
      if (event.defaultPrevented || event.button !== 0
        || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      const enlace = event.target.closest("a[href]");
      if (!enlace || enlace.matches('[download], [data-bs-toggle], [target]:not([target="_self"])')) return;
      const destino = new URL(enlace.href, location.href);
      if (destino.origin !== location.origin || destino.protocol !== location.protocol
        || destino.hash || enlace.getAttribute("href").startsWith("#")) return;
      event.preventDefault();
      navegar(destino);
    });

    document.addEventListener("submit", (event) => {
      const formulario = event.target;
      const boton = event.submitter;
      if (event.defaultPrevented || (boton?.getAttribute("formmethod") || formulario.method).toLowerCase() !== "get") return;
      const destino = new URL(boton?.getAttribute("formaction") || formulario.action, location.href);
      const objetivo = boton?.getAttribute("formtarget") || formulario.target;
      if (destino.origin !== location.origin || (objetivo && objetivo !== "_self")) return;
      destino.search = new URLSearchParams(new FormData(formulario, boton));
      event.preventDefault();
      navegar(destino);
    });

    window.addEventListener("popstate", (event) => {
      navegar(new URL(location.href), {
        desdeHistorial: true,
        desplazamiento: event.state?.hephysScroll ?? 0,
      });
    });
  }, { once: true });

  return {
    recargar() {
      if (!solicitud) {
        return navegar(new URL(location.href), { desdeHistorial: true, desplazamiento: window.scrollY });
      }
    },
  };
})();
