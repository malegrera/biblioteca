from rest_framework import serializers
from .models import Libro, Ejemplar, Prestamo


class LibroSerializer(serializers.ModelSerializer):
    autores = serializers.SlugRelatedField(
        many=True, read_only=True, slug_field="nombre"
    )
    categorias = serializers.SlugRelatedField(
        many=True, read_only=True, slug_field="nombre"
    )
    disponibles = serializers.SerializerMethodField()

    class Meta:
        model = Libro
        fields = [
            "id",
            "titulo",
            "isbn",
            "editorial",
            "anio_publicacion",
            "autores",
            "categorias",
            "portada",
            "disponibles",
        ]

    def get_disponibles(self, obj):
        prestamos_activos = Prestamo.objects.filter(
            fecha_devolucion__isnull=True
        ).values("ejemplar_id")

        return Ejemplar.objects.filter(
            libro=obj,
            estado="activo"
        ).exclude(
            id__in=prestamos_activos
        ).count()