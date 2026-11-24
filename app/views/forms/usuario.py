import re

from django import forms
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from app.models.estudiante import Estudiante
from app.models.secretaria import Secretaria
from app.models.usuario import User

PATRON_SOLO_LETRAS = r"^[A-Za-zÁÉÍÓÚáéíóúÑñÜü\s]+$"
PATRON_SOLO_LETRAS_HTML = "[A-Za-zÁÉÍÓÚáéíóúÑñÜü\\s]+"

# La matrícula es "S" + año de ingreso (2 dígitos) + 6 dígitos. Se aceptan
# años desde MATRICULA_ANIO_MINIMO hasta el año actual, así no hay que
# tocar el código cada año nuevo.
MATRICULA_ANIO_MINIMO = 20
SEMESTRE_MINIMO = 1
SEMESTRE_MAXIMO = 10


def _anio_actual_dos_digitos():
    return timezone.localdate().year % 100


def validar_formato_matricula(matricula):
    coincidencia = re.fullmatch(r"S(\d{2})\d{6}", matricula)
    if not coincidencia:
        raise ValidationError(
            "La matrícula debe tener 9 caracteres: la letra 'S' seguida de "
            "8 dígitos (Ej. S24000000)."
        )
    anio_maximo = _anio_actual_dos_digitos()
    if not MATRICULA_ANIO_MINIMO <= int(coincidencia.group(1)) <= anio_maximo:
        raise ValidationError(
            f"El año de ingreso de la matrícula debe estar entre "
            f"{MATRICULA_ANIO_MINIMO} y {anio_maximo:02d}."
        )


def _widget_solo_letras(placeholder, autocomplete):
    return forms.TextInput(
        attrs={
            "class": "form-control",
            "pattern": PATRON_SOLO_LETRAS_HTML,
            "placeholder": placeholder,
            "autocomplete": autocomplete,
            # static/js/solo_letras.js quita lo que no sea letra mientras se escribe.
            "data-solo-letras": "",
            "title": "Solo se permiten letras y espacios",
        }
    )


class InicioSesionForm(forms.Form):
    matricula = forms.CharField(
        label="Matrícula o usuario",
        max_length=150,
        error_messages={"required": "Escribe tu matrícula o usuario."},
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Ej. S24000000 o tu usuario",
            "autocomplete": "username",
            "autocapitalize": "none",
        }),
    )
    password = forms.CharField(
        label="Contraseña",
        strip=False,
        error_messages={"required": "Escribe tu contraseña."},
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Escribe tu contraseña",
            "autocomplete": "current-password",
        }),
    )
    recordar_usuario = forms.BooleanField(
        label="Recordar usuario",
        required=False,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input fs-6 m-0 float-none flex-shrink-0"}),
    )


class RecuperarContrasenaForm(PasswordResetForm):
    matricula = forms.CharField(
        label="Matrícula o usuario",
        max_length=150,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "autocomplete": "username",
            "autocapitalize": "none",
            "placeholder": "Ej. S24000000 o tu usuario",
        }),
    )
    email = forms.EmailField(
        label="Correo registrado",
        max_length=254,
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "autocomplete": "email",
            "placeholder": "nombre@ejemplo.com",
        }),
    )

    def get_users(self, email):
        identificador = self.cleaned_data["matricula"]
        alumno_id = (
            Estudiante.objects.filter(matricula__iexact=identificador)
            .values_list("user_id", flat=True)
            .first()
        )
        return (
            usuario
            for usuario in super().get_users(email)
            if usuario.pk == alumno_id
            or (alumno_id is None and usuario.username.casefold() == identificador.casefold())
        )


class NuevaContrasenaForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["new_password1"].help_text = (
            "Usa al menos 8 caracteres y evita datos de tu cuenta o contraseñas comunes."
        )
        for nombre, etiqueta in (
            ("new_password1", "Nueva contraseña"),
            ("new_password2", "Confirma la nueva contraseña"),
        ):
            campo = self.fields[nombre]
            campo.label = etiqueta
            campo.widget.attrs.update({"class": "form-control", "placeholder": etiqueta})


class RegistroAlumnoForm(forms.ModelForm):
    email = forms.EmailField(
        label="Correo electrónico (opcional)",
        max_length=254,
        required=False,
        help_text="Podrás usarlo para recuperar tu contraseña.",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "autocomplete": "email",
            "placeholder": "nombre@ejemplo.com",
        }),
    )
    password = forms.CharField(
        label="Contraseña",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "minlength": "8",
                "placeholder": "Crea una contraseña",
                "autocomplete": "new-password",
            }
        ),
        help_text="Mínimo 8 caracteres. No puede ser solo números ni una contraseña común.",
    )

    class Meta:
        model = Estudiante
        fields = [
            "nombres",
            "apellido_paterno",
            "apellido_materno",
            "matricula",
            "carrera",
            "semestre",
            "secretaria",
        ]
        labels = {
            "apellido_paterno": "Apellido paterno",
            "apellido_materno": "Apellido materno",
            "carrera": "Programa educativo",
            "secretaria": "Secretaría de grupo",
        }
        widgets = {
            "nombres": _widget_solo_letras("Ej. María Fernanda", "given-name"),
            "apellido_paterno": _widget_solo_letras("Ej. García", "family-name"),
            "apellido_materno": _widget_solo_letras("Ej. López", "off"),
            "matricula": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ej. S24000000",
                    "autocomplete": "username",
                    # usuario/js/registro.js deja solo "S" y dígitos, en mayúsculas.
                    "data-matricula": "",
                    "minlength": "9",
                    "maxlength": "9",
                }
            ),
            "carrera": forms.Select(attrs={"class": "form-select"}),
            "semestre": forms.Select(
                choices=[("", "Selecciona tu semestre")] + [
                    (i, f"{i}° Semestre")
                    for i in range(SEMESTRE_MINIMO, SEMESTRE_MAXIMO + 1)
                ],
                attrs={"class": "form-select"},
            ),
            "secretaria": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Solo se puede elegir una secretaria con la cuenta activa.
        self.fields["secretaria"].queryset = Secretaria.objects.filter(
            user__is_active=True
        ).select_related("user")
        self.fields["secretaria"].empty_label = "Selecciona tu secretaría de grupo"
        self.fields["carrera"].choices = [
            ("", "Selecciona tu programa educativo"),
            *Estudiante.ProgramaEducativo.choices,
        ]
        if self.instance.pk is None:
            self.initial["semestre"] = None

        anio_maximo = _anio_actual_dos_digitos()
        self.fields["matricula"].widget.attrs.update(
            {
                "pattern": "[Ss][0-9]{8}",
                "title": (
                    "Debe iniciar con S, seguido del año de ingreso "
                    f"({MATRICULA_ANIO_MINIMO} a {anio_maximo:02d}) y 6 dígitos "
                    "(9 caracteres en total)"
                ),
            }
        )

    # --- Nombres -----------------------------------------------------------

    def _validar_letras(self, campo, etiqueta):
        valor = (self.cleaned_data.get(campo) or "").strip()
        if valor and not re.match(PATRON_SOLO_LETRAS, valor):
            raise ValidationError(f"El campo {etiqueta} solo debe contener letras.")
        return valor

    def clean_nombres(self):
        return self._validar_letras("nombres", "Nombre(s)")

    def clean_apellido_paterno(self):
        return self._validar_letras("apellido_paterno", "Apellido Paterno")

    def clean_apellido_materno(self):
        return self._validar_letras("apellido_materno", "Apellido Materno")

    # --- Matrícula y semestre ----------------------------------------------

    def clean_matricula(self):
        matricula = (self.cleaned_data.get("matricula") or "").strip().upper()
        validar_formato_matricula(matricula)

        # La matrícula también es el usuario para iniciar sesión.
        if (
            Estudiante.objects.filter(matricula__iexact=matricula).exists()
            or User.objects.filter(username__iexact=matricula).exists()
        ):
            raise ValidationError("Ya existe una cuenta registrada con esta matrícula.")

        return matricula

    def clean_semestre(self):
        semestre = self.cleaned_data.get("semestre")
        if semestre is None or not SEMESTRE_MINIMO <= semestre <= SEMESTRE_MAXIMO:
            raise ValidationError(
                f"El semestre debe estar entre {SEMESTRE_MINIMO} y {SEMESTRE_MAXIMO}."
            )
        return semestre

    # --- Contraseña --------------------------------------------------------

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")

        if password:
            # Usuario temporal para que el validador de "parecido a tus datos"
            # compare la contraseña contra la matrícula y el nombre.
            usuario_temporal = User(
                username=cleaned_data.get("matricula", ""),
                first_name=cleaned_data.get("nombres", ""),
                last_name=cleaned_data.get("apellido_paterno", ""),
                email=cleaned_data.get("email", ""),
            )
            try:
                validate_password(password, user=usuario_temporal)
            except ValidationError as error:
                self.add_error("password", error)

        return cleaned_data

    # --- Guardado ----------------------------------------------------------

    def save(self, commit=True):
        """
        Crea el usuario (login = matrícula) y el perfil de estudiante en una
        sola transacción: si algo falla, no queda un usuario sin perfil.
        """
        if not commit:
            raise ValueError(
                "RegistroAlumnoForm siempre guarda el usuario y el perfil juntos; "
                "llama a save() sin commit=False."
            )

        datos = self.cleaned_data
        with transaction.atomic():
            usuario = User.objects.create_user(
                username=datos["matricula"],
                email=datos["email"],
                password=datos["password"],
                first_name=datos["nombres"],
                last_name=f"{datos['apellido_paterno']} {datos['apellido_materno']}".strip(),
                rol=User.Rol.ALUMNO,
            )
            estudiante = super().save(commit=False)
            estudiante.user = usuario
            estudiante.save()

        return estudiante
