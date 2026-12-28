from django import template
from principal.models import Libro, Ejemplar, Socio, Prestamo

register = template.Library()


@register.simple_tag
def resumen_biblioteca():
    return {
        "libros": Libro.objects.count(),
        "ejemplares": Ejemplar.objects.count(),
        "socios": Socio.objects.count(),
        "prestamos_activos": Prestamo.objects.filter(
            fecha_devolucion__isnull=True
        ).count(),
    }