/*
 * Control de usuarios (administrador/control_usuarios.html): modales de cuentas.
 * Las validaciones del servidor están en
 * CrearSecretariaForm y EditarUsuarioForm.
 */
CicloPagina.registrar(function (signal) {
  const SOLO_LETRAS = /^[A-Za-zÁÉÍÓÚáéíóúÑñÜü\s]+$/;
  const REGEX_CORREO = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;

  const modalUsuario = document.getElementById("modalUsuario");
  const formulario = document.getElementById("formUsuario");
  const formEstado = document.getElementById("formDesactivarUsuario");
  const errorUsuario = document.getElementById("errorUsuario");
  const urlCrear = formulario.action;
  const guardar = formulario.querySelector('button[type="submit"]');
  const iconoUsuario = modalUsuario.querySelector(".dialogo-usuarios__icono");
  const {
    first_name: nombres,
    last_name: apellidos,
    apellido_paterno: apellidoPaterno,
    apellido_materno: apellidoMaterno,
    username: identificador,
    email: correo,
    password: contrasena,
  } = formulario.elements;
  let creando = true;

  function abrirModal(modal) {
    modal.showModal();
    document.body.classList.add("modal-abierto");
  }

  document.querySelectorAll("[data-cerrar-modal]").forEach(function (boton) {
    boton.addEventListener("click", () => boton.closest("dialog").close());
  });
  document.querySelectorAll(".dialogo-usuarios").forEach(function (modal) {
    modal.addEventListener("close", () => {
      document.body.classList.toggle("modal-abierto", Boolean(document.querySelector(".dialogo-usuarios[open]")));
    });
  });
  modalUsuario.addEventListener("close", () => {
    if (!modalUsuario.open) limpiarContrasena();
  });


  document.querySelectorAll("[data-cambiar-estado]").forEach(function (boton) {
    boton.addEventListener("click", function () {
      const activo = boton.dataset.estado === "activo";
      const titulo = activo ? "Desactivar usuario" : "Activar usuario";
      const confirmar = document.getElementById("btnConfirmarAccion");
      document.getElementById("tituloEstadoUsuario").textContent = titulo;
      confirmar.textContent = activo ? "Desactivar" : "Activar";
      confirmar.classList.toggle("btn-danger", activo);
      confirmar.classList.toggle("btn-primary", !activo);
      formEstado.action = urlConId(
        formEstado.dataset.urlBase,
        boton.dataset.userid,
      );

      const accion = document.createElement("strong");
      accion.textContent = activo ? "desactivar" : "activar";
      const usuario = document.createElement("strong");
      usuario.textContent = boton.dataset.identificador;
      document
        .getElementById("mensajeModalConfirmacion")
        .replaceChildren(
          "¿Estás seguro de que deseas ",
          accion,
          " al usuario ",
          usuario,
          activo
            ? "? Perderá acceso temporal al sistema."
            : "? Recuperará su acceso al sistema.",
        );

      abrirModal(document.getElementById("modalDesactivarUsuario"));
    });
  });


  function limpiarContrasena() {
    modalUsuario.querySelector('[data-mostrar-password][aria-pressed="true"]')?.click();
    contrasena.value = "";
  }

  function abrirFormulario(datos, esEstudiante = false) {
    if (guardar.disabled) return;
    creando = !datos;
    formulario.reset();
    limpiarContrasena();
    errorUsuario.replaceChildren();

    formulario.action = datos?.urlEditar ?? urlCrear;
    formulario.classList.toggle("es-estudiante", esEstudiante);
    document.getElementById("tituloUsuario").textContent =
      creando ? "Nueva secretaría de grupo" : "Editar usuario";
    document.getElementById("contextoUsuario").textContent =
      creando ? "" : `${datos.username} · ${datos.rolEtiqueta}`;
    iconoUsuario.classList.toggle("fa-user-plus", creando);
    iconoUsuario.classList.toggle("fa-user-pen", !creando);
    guardar.textContent = creando ? "Crear cuenta" : "Guardar cambios";

    nombres.value = datos?.firstname ?? "";
    nombres.required = creando || esEstudiante;
    nombres.maxLength = esEstudiante ? 50 : 150;
    nombres.toggleAttribute("data-solo-letras", creando);
    apellidos.value = esEstudiante ? "" : (datos?.lastname ?? "");
    apellidos.required = creando;
    apellidos.disabled = esEstudiante;
    apellidos.toggleAttribute("data-solo-letras", creando);
    apellidoPaterno.value = datos?.apellidoPaterno ?? "";
    apellidoMaterno.value = datos?.apellidoMaterno ?? "";
    apellidoPaterno.disabled = apellidoMaterno.disabled = !esEstudiante;
    mostrarElemento(document.getElementById("apellidosUsuario"), !esEstudiante);
    mostrarElemento(document.getElementById("apellidosEstudiante"), esEstudiante);

    identificador.value = datos?.username ?? "";
    identificador.labels[0].textContent = esEstudiante ? "Matrícula" : "Usuario";
    identificador.maxLength = creando ? 15 : 150;
    document.getElementById("usuario_identificador_ayuda").hidden = !creando;
    correo.value = datos?.email ?? "";
    correo.required = creando;
    correo.placeholder = creando ? "correo@uv.mx" : "";
    contrasena.required = creando;
    contrasena.labels[0].textContent = creando ? "Contraseña temporal" : "Nueva contraseña";
    document.getElementById("usuario_contrasena_ayuda").textContent = creando
      ? "De 8 a 15 caracteres."
      : "Déjala en blanco para conservar la contraseña actual.";

    if (creando) {
      identificador.minLength = 8;
      identificador.setAttribute("aria-describedby", "usuario_identificador_ayuda");
      contrasena.maxLength = 15;
    } else {
      identificador.removeAttribute("minlength");
      identificador.removeAttribute("aria-describedby");
      contrasena.removeAttribute("maxlength");
    }

    abrirModal(modalUsuario);
  }

  document.querySelector("[data-crear-usuario]").addEventListener("click", () => abrirFormulario());
  document.querySelectorAll("[data-editar-usuario]").forEach(function (boton) {
    boton.addEventListener("click", () =>
      abrirFormulario(boton.dataset, boton.hasAttribute("data-perfil-estudiante")),
    );
  });


  function mostrarError(texto) {
    const aviso = document.createElement("div");
    aviso.className = "mensaje mensaje--error";
    aviso.setAttribute("role", "alert");
    aviso.textContent = texto;
    errorUsuario.replaceChildren(aviso);
    errorUsuario.focus();
  }

  async function guardarUsuario() {
    errorUsuario.replaceChildren();
    if (guardar.disabled) return;
    guardar.disabled = true;
    let error;
    try {
      const respuesta = await fetch(formulario.action, {
        method: "POST",
        body: new FormData(formulario),
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
      const datos = await leerRespuestaJson(respuesta);
      if (signal.aborted) return;
      if (datos.success) {
        NavegacionPortal.recargar();
        return;
      }
      error = datos.error;
    } catch {
      error = "Ocurrió un error al procesar la solicitud.";
    }
    if (!signal.aborted) {
      guardar.disabled = false;
      if (modalUsuario.open) mostrarError(error);
    }
  }

  formulario.addEventListener("submit", function (event) {
    event.preventDefault();

    if (creando) {
      if (!REGEX_CORREO.test(correo.value.trim())) {
        mostrarError("Ingresa un correo electrónico válido.");
        return;
      }

      const longitud = identificador.value.trim().length;
      if (longitud < 8 || longitud > 15) {
        mostrarError("El usuario debe tener entre 8 y 15 caracteres.");
        return;
      }

      if (!SOLO_LETRAS.test(nombres.value.trim()) || !SOLO_LETRAS.test(apellidos.value.trim())) {
        mostrarError("El nombre y los apellidos solo deben contener letras.");
        return;
      }
    }

    guardarUsuario();
  });
});
