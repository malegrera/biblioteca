from django.db.models import Count, Q, F
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from .serializers import LibroSerializer
from rest_framework.generics import ListAPIView, RetrieveAPIView
from .models import Libro, Prestamo, Ejemplar, Socio, Categoria


def catalogo(request: object) -> HttpResponse:
    prestamos_activos = Prestamo.objects.filter(
        fecha_devolucion__isnull=True
    ).values("ejemplar_id")

    libros = Libro.objects.annotate(
        disponibles=Count(
            "ejemplar",
            filter=(
                Q(ejemplar__estado="activo")
                & ~Q(ejemplar__id__in=prestamos_activos)
            ),
            distinct=True
        )
    )
    busqueda = request.GET.get("q", "").strip()

    if busqueda:
        libros = libros.filter(
            Q(titulo__icontains=busqueda)
            | Q(autores__nombre__icontains=busqueda)
            | Q(isbn__icontains=busqueda)
            | Q(editorial__icontains=busqueda)
            | Q(categorias__nombre__icontains=busqueda)
        ).distinct()
    categorias = Categoria.objects.all().order_by("nombre")
    return render(request, "catalogo.html", {
        "libros": libros,
        "busqueda": busqueda,
        "categorias": categorias
    })
def detalle_libro(request, libro_id):
    libro = get_object_or_404(Libro, id=libro_id)

    prestamos_activos = Prestamo.objects.filter(
        fecha_devolucion__isnull=True
    ).values("ejemplar_id")

    disponibles = Ejemplar.objects.filter(
        libro=libro,
        estado="activo"
    ).exclude(
        id__in=prestamos_activos
    ).count()

    return render(request, "detalle_libro.html", {
        "libro": libro,
        "disponibles": disponibles
    })

@login_required
def mis_prestamos(request):
    if request.user.is_staff:
        raise PermissionDenied

    socio = get_object_or_404(Socio, usuario=request.user)

    prestamos = Prestamo.objects.filter(
        socio=socio
    ).select_related("ejemplar__libro").order_by(
        F("fecha_devolucion").desc(nulls_first=True),
        "fecha_vencimiento",
        "-fecha_prestamo"
    )

    return render(request, "mis_prestamos.html", {
        "prestamos": prestamos
    })

class LibroListAPIView(ListAPIView):
    serializer_class = LibroSerializer

    def get_queryset(self):
        libros = Libro.objects.all()
        busqueda = self.request.query_params.get("q", "").strip()

        if busqueda:
            libros = libros.filter(
                Q(titulo__icontains=busqueda)
                | Q(autores__nombre__icontains=busqueda)
                | Q(isbn__icontains=busqueda)
                | Q(editorial__icontains=busqueda)
                | Q(categorias__nombre__icontains=busqueda)
            ).distinct()
        categoria = self.request.query_params.get("categoria")

        if categoria:
            libros = libros.filter(categorias__id=categoria)
        return libros

class LibroDetailAPIView(RetrieveAPIView):
    queryset = Libro.objects.all()
    serializer_class = LibroSerializer