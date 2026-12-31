from django.db.models import Count, Q, F
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from .serializers import LibroSerializer
from rest_framework.generics import ListAPIView, RetrieveAPIView
from .models import Libro, Prestamo, Ejemplar, Socio, Categoria

def libros_con_disponibilidad():
    prestamos_activos = Prestamo.objects.filter(
        fecha_devolucion__isnull=True
    ).values("ejemplar_id")

    return Libro.objects.annotate(
        disponibles=Count(
            "ejemplar",
            filter=(
                Q(ejemplar__estado="activo")
                & ~Q(ejemplar__id__in=prestamos_activos)
            ),
            distinct=True
        )
    )

def filtrar_libros(parametros):
    libros = libros_con_disponibilidad()

    busqueda = parametros.get("q", "").strip()
    categoria = parametros.get("categoria")
    disponible = parametros.get("disponible")

    if busqueda:
        libros = libros.filter(
            Q(titulo__icontains=busqueda)
            | Q(autores__nombre__icontains=busqueda)
            | Q(isbn__icontains=busqueda)
            | Q(editorial__icontains=busqueda)
            | Q(categorias__nombre__icontains=busqueda)
        ).distinct()

    if categoria and categoria.isdecimal():
        libros = libros.filter(categorias__id=categoria)

    if disponible == "1":
        libros = libros.filter(disponibles__gt=0)

    orden = parametros.get("orden", "")

    criterios = {
        "titulo": "titulo",
        "-titulo": "-titulo",
        "anio": "anio_publicacion",
        "-anio": "-anio_publicacion",
    }

    if orden in criterios:
        libros = libros.order_by(criterios[orden])

    return libros

def catalogo(request: object) -> HttpResponse:
    libros = filtrar_libros(request.GET)
    categorias = Categoria.objects.all().order_by("nombre")

    return render(request, "catalogo.html", {
        "libros": libros,
        "busqueda": request.GET.get("q", "").strip(),
        "categorias": categorias,
        "categoria": request.GET.get("categoria"),
        "disponible": request.GET.get("disponible") == "1"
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
        return redirect("admin:index")

    socio = get_object_or_404(Socio, usuario=request.user)

    prestamos = Prestamo.objects.filter(
        socio=socio
    ).select_related("ejemplar__libro").order_by(
        F("fecha_devolucion").desc(nulls_first=True),
        "fecha_vencimiento",
        "-fecha_prestamo"
    )
    hoy = timezone.localdate()

    activos = []
    devueltos = []
    vencidos = 0

    for prestamo in prestamos:
        if prestamo.fecha_devolucion:
            devueltos.append(prestamo)
        else:
            activos.append(prestamo)
            if prestamo.fecha_vencimiento < hoy:
                vencidos += 1

    return render(request, "mis_prestamos.html", {
        "activos": activos,
        "devueltos": devueltos,
        "vencidos": vencidos,
        "hoy": hoy
    })

class LibroListAPIView(ListAPIView):
    serializer_class = LibroSerializer

    def get_queryset(self):
        return filtrar_libros(self.request.query_params)

class LibroDetailAPIView(RetrieveAPIView):
    queryset = Libro.objects.all()
    serializer_class = LibroSerializer