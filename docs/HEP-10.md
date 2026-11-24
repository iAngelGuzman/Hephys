# HEP-10 · Resolución de Acreditación de Inglés

## Alcance acordado

Secretaría Académica (rol interno `administrador`) revisa, aprueba o rechaza las solicitudes de Inglés. La secretaría del grupo mantiene la consulta autorizada del comprobante de sus alumnos, pero sus rutas de aprobación y rechazo excluyen Inglés.

El estudiante envía la solicitud con su comprobante. Secretaría Académica abre **Solicitudes pendientes**, filtra **Acreditación de Inglés** y revisa el detalle. La aprobación cambia el estado de pendiente a aceptada y registra dictamen, responsable, fecha y resolución PDF. El rechazo exige un motivo, queda como rechazo académico y se conserva en el historial. Las decisiones repetidas se rechazan. Si falla el guardado, se revierte la decisión y se retira el archivo emitido durante ese intento.

## Protección y gestión de la clave

El proyecto reutiliza el panel Django, los perfiles, la bitácora, el generador de PDF y el almacenamiento privado. Para Inglés incorpora cifrado autenticado AES-256-GCM antes de escribir el archivo y descifrado tras verificar los permisos de descarga. El archivo privado termina en `.pdf.enc` y contiene un nonce aleatorio de 12 bytes seguido del contenido cifrado con su etiqueta de autenticación. El identificador de la solicitud se autentica como dato asociado. Al entregar el PDF se comprueba además su huella SHA-256 registrada en MySQL. La protección acordada es el cifrado en reposo; la resolución se entrega como PDF normal al usuario autorizado.

Cada instalación debe configurar `HEPHYS_RESOLUTION_KEY` con 32 bytes aleatorios codificados en hexadecimal. El entorno local cuenta con una clave propia en el archivo privado `.env`. En producción, la persona responsable del despliegue debe suministrarla desde el gestor de secretos y custodiar una copia de recuperación separada de los archivos. Restaurar la misma clave junto con la base y los archivos permite recuperar los documentos. Para rotarla, preparar primero una migración que descifre con la clave anterior y vuelva a cifrar con la nueva. Cambiar solo la variable deja ilegibles las resoluciones existentes. La clave y los documentos de alumnos se excluyen de la evidencia de Trello.

La consulta de cierre sobre el MySQL local encontró cero resoluciones de Inglés anteriores sin cifrar. Otras instalaciones deben revisar sus archivos históricos antes de declarar que todo su acervo está cifrado.

## Evidencia

Las pruebas de `tests.test_ingles_panel` cubren el trámite desde la carga hasta la descarga, el rol responsable, rechazo con motivo, historial, bitácora, duplicados, accesos denegados, limpieza tras errores, el contenido cifrado en disco y la entrega del PDF verificado a su titular. El registro de la ejecución se guarda en [el informe de pruebas MySQL](../outputs/HEP-10-cierre-mysql.log). La corrida completa del 23 de noviembre de 2026 terminó con 128 pruebas correctas en MySQL; el registro está en [`outputs/suite-mysql-2026-11-23.log`](../outputs/suite-mysql-2026-11-23.log).

[Tarjeta HEP-10](https://trello.com/c/OM46EizH)
