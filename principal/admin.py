from django.contrib import admin
from django.utils import timezone
from .models import Autor, Categoria, Libro, Ejemplar, Socio, Prestamo
from .forms import PrestamoForm

# Register your models here.
@admin.register(Autor)
class AutorAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)
    ordering = ("nombre",)

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre", "descripcion")
    ordering = ("nombre",)

@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    list_display = ("titulo", "isbn", "editorial", "anio_publicacion")
    search_fields = ("titulo", "isbn", "autores__nombre")
    list_filter = ("categorias",)
    ordering = ("titulo",)

@admin.register(Ejemplar)
class EjemplarAdmin(admin.ModelAdmin):
    def get_readonly_fields(self, request, obj=None):
        if obj:
            return ("codigo_inventario",)
        return ()
    list_display = ("codigo_inventario", "libro", "estado")
    list_filter = ("estado",)
    search_fields = ("codigo_inventario", "libro__titulo")

@admin.register(Socio)
class SocioAdmin(admin.ModelAdmin):
    list_display = ("apellidos", "nombre", "usuario","telefono", "fecha_alta")
    search_fields = ("apellidos", "nombre", "telefono", "usuario__username")
    ordering = ("apellidos", "nombre")

class EstadoPrestamoFilter(admin.SimpleListFilter):
    title = "Estado"
    parameter_name = "estado"

    def lookups(self, request, model_admin):
        return (
            ("activo", "Activo"),
            ("vencido", "Vencido"),
            ("devuelto", "Devuelto"),
        )

    def queryset(self, request, queryset):
        hoy = timezone.localdate()

        if self.value() == "activo":
            return queryset.filter(
                fecha_devolucion__isnull=True,
                fecha_vencimiento__gte=hoy
            )
        if self.value() == "vencido":
            return queryset.filter(
                fecha_devolucion__isnull=True,
                fecha_vencimiento__lt=hoy
            )
        if self.value() == "devuelto":
            return queryset.filter(
                fecha_devolucion__isnull=False
            )
        return queryset

@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    form = PrestamoForm
    list_display = (
        "socio",
        "ejemplar",
        "prestamo",
        "vencimiento",
        "devolucion",
        "estado"
    )

    search_fields = (
        "socio__nombre",
        "socio__apellidos",
        "ejemplar__libro__titulo",
        "ejemplar__codigo_inventario",
    )

    list_filter = (EstadoPrestamoFilter,)

    @admin.display(description="Fecha de préstamo", ordering="fecha_prestamo")
    def prestamo(self, obj):
        return obj.fecha_prestamo.strftime("%d/%m/%Y")

    @admin.display(description="Fecha de vencimiento", ordering="fecha_vencimiento")
    def vencimiento(self, obj):
        return obj.fecha_vencimiento.strftime("%d/%m/%Y")

    @admin.display(description="Fecha de devolución", ordering="fecha_devolucion")
    def devolucion(self, obj):
        if obj.fecha_devolucion:
            return obj.fecha_devolucion.strftime("%d/%m/%Y")
        return "-"

    @admin.display(description="Estado")
    def estado(self, obj):
        return obj.estado

    class Media:
        js = ("js/prestamos.js",)