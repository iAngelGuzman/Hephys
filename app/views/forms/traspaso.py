"""Formularios de Equivalencia/Revalidación de EE (HEP-11 y HEP-12)."""

from decimal import Decimal

from django import forms


class TraspasoForm(forms.Form):
    institucion_origen = forms.CharField(
        label="Institución de origen",
        max_length=200,
        error_messages={
            "required": "Indica la institución de donde provienen las materias."
        },
    )
    carrera_origen = forms.CharField(
        label="Carrera de origen",
        max_length=200,
        error_messages={
            "required": "Indica la carrera que cursaste en la institución de origen."
        },
    )
    promedio_origen = forms.DecimalField(
        label="Promedio de origen (opcional)",
        max_digits=5,
        decimal_places=2,
        min_value=Decimal("0"),
        max_value=Decimal("100"),
        required=False,
        error_messages={
            "invalid": "Escribe un promedio válido.",
            "min_value": "El promedio no puede ser negativo.",
            "max_value": "El promedio no puede ser mayor a 100.",
        },
    )
    semestre_origen = forms.IntegerField(
        label="Semestre de origen (opcional)",
        min_value=1,
        max_value=12,
        required=False,
        error_messages={
            "invalid": "Escribe un semestre válido.",
            "min_value": "El semestre debe ser al menos 1.",
            "max_value": "El semestre no puede ser mayor a 12.",
        },
    )
    observaciones = forms.CharField(
        label="Observaciones (opcional)",
        max_length=300,
        required=False,
        widget=forms.Textarea(
            attrs={
                "rows": 3,
                "maxlength": "300",
                "placeholder": "Información adicional del expediente.",
            }
        ),
        error_messages={
            "max_length": "Las observaciones deben tener máximo 300 caracteres."
        },
    )

    def _limpiar(self, nombre):
        return (self.cleaned_data.get(nombre) or "").strip()

    def clean_institucion_origen(self):
        valor = self._limpiar("institucion_origen")
        if not valor:
            raise forms.ValidationError(
                "Indica la institución de donde provienen las materias."
            )
        return valor

    def clean_carrera_origen(self):
        valor = self._limpiar("carrera_origen")
        if not valor:
            raise forms.ValidationError(
                "Indica la carrera que cursaste en la institución de origen."
            )
        return valor

    def clean_observaciones(self):
        return self._limpiar("observaciones")


class DetalleTraspasoForm(forms.Form):
    materia_origen = forms.CharField(
        label="Materia de origen",
        max_length=200,
        error_messages={"required": "Escribe el nombre de la materia de origen."},
    )
    clave_origen = forms.CharField(
        label="Clave de origen (opcional)",
        max_length=50,
        required=False,
    )
    creditos_origen = forms.IntegerField(
        label="Créditos",
        min_value=1,
        max_value=60,
        error_messages={
            "required": "Indica los créditos de la materia.",
            "invalid": "Escribe un número válido de créditos.",
            "min_value": "Los créditos deben ser al menos 1.",
            "max_value": "Los créditos no pueden ser mayores a 60.",
        },
    )
    calificacion_origen = forms.DecimalField(
        label="Calificación",
        max_digits=5,
        decimal_places=2,
        min_value=Decimal("0"),
        max_value=Decimal("100"),
        error_messages={
            "required": "Indica la calificación de la materia.",
            "invalid": "Escribe una calificación válida.",
            "min_value": "La calificación no puede ser negativa.",
            "max_value": "La calificación no puede ser mayor a 100.",
        },
    )
    materia_destino_nombre = forms.CharField(
        label="Materia equivalente en Hephys (opcional)",
        max_length=200,
        required=False,
    )
    observaciones = forms.CharField(
        label="Observaciones (opcional)",
        max_length=300,
        required=False,
        widget=forms.Textarea(attrs={"rows": 2, "maxlength": "300"}),
        error_messages={
            "max_length": "Las observaciones deben tener máximo 300 caracteres."
        },
    )

    def _limpiar(self, nombre):
        return (self.cleaned_data.get(nombre) or "").strip()

    def clean_materia_origen(self):
        valor = self._limpiar("materia_origen")
        if not valor:
            raise forms.ValidationError(
                "Escribe el nombre de la materia de origen."
            )
        return valor

    def clean_clave_origen(self):
        return self._limpiar("clave_origen")

    def clean_materia_destino_nombre(self):
        return self._limpiar("materia_destino_nombre")

    def clean_observaciones(self):
        return self._limpiar("observaciones")
