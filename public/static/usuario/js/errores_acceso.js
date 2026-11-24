document.addEventListener("DOMContentLoaded", () => {
  const error = document.querySelector("[data-errores-acceso]")
    || document.querySelector('.auth-login .auth-form [aria-invalid="true"]');
  error?.focus();
});
