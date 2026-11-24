from django import template


register = template.Library()


@register.inclusion_tag("componentes/tablas/columna_ordenable.html", takes_context=True)
def columna_ordenable(context, etiqueta, campo):
    consulta = context["request"].GET.copy()
    activa = consulta.get("orden") == campo
    ascendente = consulta.get("direccion") != "desc"
    consulta.pop("page", None)
    consulta["orden"] = campo
    consulta["direccion"] = "desc" if activa and ascendente else "asc"
    return {
        "etiqueta": etiqueta,
        "consulta": consulta,
        "activa": activa,
        "ascendente": ascendente,
    }


@register.inclusion_tag("componentes/tablas/paginacion.html", takes_context=True)
def paginacion_tabla(context, pagina):
    return {
        "pagina": pagina,
        "consulta": context["request"].GET,
        "rango": pagina.paginator.get_elided_page_range(pagina.number, on_each_side=1),
        "elipsis": pagina.paginator.ELLIPSIS,
    }
