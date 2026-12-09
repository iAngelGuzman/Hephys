from datetime import datetime, time, timedelta

from django import forms
from django.core.paginator import Paginator
from django.db.models import Count, OuterRef, Subquery, Value
from django.db.models.functions import Coalesce, NullIf
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from app.controllers.decoradores import rol_requerido
from app.models.solicitud import BitacoraTransaccional, Solicitud
from app.models.usuario import User


TIPOS_DEL_INFORME = (Solicitud.TipoTramite.INGLES, Solicitud.TipoTramite.TRASPASO)
SIN_ESTADO = "Sin registro al corte"


class PeriodoInformeForm(forms.Form):
    desde = forms.DateField(
        label="Desde",
        widget=forms.DateInput(
            format="%Y-%m-%d", attrs={"type": "date", "class": "form-control"}
        ),
    )
    corte = forms.DateField(
        label="Fecha de corte",
        widget=forms.DateInput(
            format="%Y-%m-%d", attrs={"type": "date", "class": "form-control"}
        ),
    )

    def clean(self):
        datos = super().clean()
        desde, corte = datos.get("desde"), datos.get("corte")
        if corte and corte > timezone.localdate():
            self.add_error("corte", "La fecha de corte no puede estar en el futuro.")
        elif desde and corte and desde > corte:
            self.add_error("corte", "La fecha de corte debe ser igual o posterior a la fecha inicial.")
        return datos


@never_cache
@rol_requerido(User.Rol.ADMINISTRADOR)
@require_GET
def resultados_estudiantes(request):
    hoy = timezone.localdate()
    parametros = request.GET
    if "desde" not in parametros and "corte" not in parametros:
        parametros = {"desde": hoy.replace(day=1).isoformat(), "corte": hoy.isoformat()}
    periodo = PeriodoInformeForm(parametros)
    contexto = {"periodo": periodo}
    if periodo.is_valid():
        desde = periodo.cleaned_data["desde"]
        corte = periodo.cleaned_data["corte"]
        inicio = timezone.make_aware(datetime.combine(desde, time.min))
        fin = timezone.make_aware(datetime.combine(corte + timedelta(days=1), time.min))
        movimientos = BitacoraTransaccional.objects.filter(
            solicitud_id=OuterRef("pk"), fecha_movimiento__lt=fin
        )
        solicitudes = Solicitud.objects.filter(
            tipo_tramite__in=TIPOS_DEL_INFORME,
            fecha_solicitud__gte=inicio,
            fecha_solicitud__lt=fin,
        ).annotate(
            estatus_corte=Coalesce(
                NullIf(Subquery(movimientos.values("estatus_nuevo")[:1]), Value("")),
                Value(SIN_ESTADO),
            )
        )
        resumen = list(
            solicitudes.values("estatus_corte").annotate(total=Count("pk")).order_by("estatus_corte")
        )
        detalle = solicitudes.select_related("estudiante").order_by("-fecha_solicitud", "-pk")
        contexto.update(
            desde=desde,
            corte=corte,
            total_solicitudes=sum(fila["total"] for fila in resumen),
            total_estudiantes=solicitudes.values("estudiante_id").distinct().count(),
            resumen=resumen,
            pagina=Paginator(detalle, 25).get_page(request.GET.get("page")),
        )
    return render(request, "administrador/resultados_estudiantes.html", contexto)
