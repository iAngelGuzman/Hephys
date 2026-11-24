"""
Modelo del módulo Traspaso de Asignaturas (HEP-12).

Un expediente de traspaso se apoya en una ``Solicitud`` de tipo
``TipoTramite.TRASPASO`` para reutilizar el folio, la bitácora y el flujo de
estados. ``Traspaso`` guarda la procedencia y el dictamen; cada
``DetalleTraspaso`` guarda una materia de origen y su equivalencia propuesta.
"""

from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from app.models.solicitud import Solicitud


class EstadoEquivalencia(models.TextChoices):
    PENDIENTE = "pendiente", "Pendiente de dictamen"
    EQUIVALENTE = "equivalente", "Equivalente"
    NO_EQUIVALENTE = "no_equivalente", "No equivalente"


class Traspaso(models.Model):
    solicitud = models.OneToOneField(
        Solicitud,
        on_delete=models.CASCADE,
        related_name="traspaso",
        verbose_name="Solicitud de traspaso",
    )
    institucion_origen = models.CharField(
        max_length=200, verbose_name="Institución de origen"
    )
    carrera_origen = models.CharField(
        max_length=200, verbose_name="Carrera de origen"
    )
    promedio_origen = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(Decimal("0")),
            MaxValueValidator(Decimal("100")),
        ],
        verbose_name="Promedio de origen",
    )
    semestre_origen = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(12)],
        verbose_name="Semestre de origen",
    )
    revisor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="traspasos_revisados",
        verbose_name="Responsable de la revisión",
    )
    fecha_dictamen = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Fecha del dictamen",
    )
    dictamen = models.TextField(
        blank=True,
        null=True,
        verbose_name="Dictamen",
    )
    motivo_rechazo = models.TextField(
        blank=True,
        null=True,
        verbose_name="Motivo del rechazo",
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "traspasos"
        verbose_name = "traspaso de asignaturas"
        verbose_name_plural = "traspasos de asignaturas"
        ordering = ["-fecha_creacion"]
        indexes = [
            models.Index(
                fields=["solicitud"], name="idx_traspasos_solicitud"
            ),
        ]

    def __str__(self):
        return f"Traspaso {self.solicitud.folio or self.solicitud_id}"

    @property
    def estado(self):
        return self.solicitud.estado


class DetalleTraspaso(models.Model):
    traspaso = models.ForeignKey(
        Traspaso,
        on_delete=models.CASCADE,
        related_name="detalles",
        verbose_name="Traspaso",
    )
    materia_origen = models.CharField(
        max_length=200, verbose_name="Materia de origen"
    )
    clave_origen = models.CharField(
        max_length=50, blank=True, verbose_name="Clave de origen"
    )
    creditos_origen = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Créditos de origen",
    )
    calificacion_origen = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0")),
            MaxValueValidator(Decimal("100")),
        ],
        verbose_name="Calificación de origen",
    )
    materia_destino_nombre = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Materia equivalente en Hephys",
    )
    materia_equivalente = models.ForeignKey(
        "app.ExperienciaEducativa",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="traspasos_equivalentes",
        verbose_name="Experiencia Educativa equivalente",
    )
    creditos_destino = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        verbose_name="Créditos en Hephys",
    )
    estado_equivalencia = models.CharField(
        max_length=20,
        choices=EstadoEquivalencia.choices,
        default=EstadoEquivalencia.PENDIENTE,
        verbose_name="Estado de la equivalencia",
    )
    observaciones = models.TextField(
        blank=True, verbose_name="Observaciones"
    )

    class Meta:
        db_table = "detalles_traspaso"
        verbose_name = "detalle de traspaso"
        verbose_name_plural = "detalles de traspaso"
        ordering = ["id"]
        # Dentro de un mismo expediente no puede repetirse la materia de
        # origen: evita duplicados por doble envío o por edición manual.
        constraints = [
            models.UniqueConstraint(
                fields=["traspaso", "materia_origen"],
                name="uq_detalle_traspaso_materia",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    calificacion_origen__gte=0,
                    calificacion_origen__lte=100,
                ),
                name="ck_detalle_traspaso_calificacion",
            ),
            models.CheckConstraint(
                condition=models.Q(creditos_origen__gte=1),
                name="ck_detalle_traspaso_creditos",
            ),
        ]

    def __str__(self):
        return f"{self.materia_origen} ({self.traspaso})"
