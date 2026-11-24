"""Ordenación de listados de Django antes de paginar."""


def ordenar_tabla(consulta, parametros, columnas, predeterminado):
    campos = columnas.get(parametros.get("orden"))
    if campos is None:
        return consulta.order_by(*predeterminado, "pk")

    prefijo = "-" if parametros.get("direccion") == "desc" else ""
    return consulta.order_by(*(prefijo + campo for campo in campos), "pk")
