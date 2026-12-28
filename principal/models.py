from django.db import models, transaction
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.core.validators import MaxValueValidator
from django.utils import timezone

# Create your models here.
class Autor(models.Model):
    nombre = models.CharField(max_length=150)

    class Meta:
        verbose_name = "Autor"
        verbose_name_plural = "Autores"

    def __str__(self):
        return self.nombre

class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(verbose_name="Descripción",blank=True)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
    def __str__(self):
        return self.nombre

class Libro(models.Model):
    titulo = models.CharField(verbose_name="Título",max_length=200)
    isbn = models.CharField(verbose_name="ISBN",max_length=13, unique=True)
    editorial = models.CharField(max_length=150)
    anio_publicacion = models.PositiveIntegerField(verbose_name="Año de publicación")
    autores = models.ManyToManyField(Autor)
    categorias = models.ManyToManyField(Categoria,verbose_name="Categorías")
    portada = models.ImageField(
        upload_to="portadas/",
        blank=True
    )

    def __str__(self):
        return self.titulo



class Ejemplar(models.Model):
    libro = models.ForeignKey(Libro, on_delete=models.PROTECT)
    codigo_inventario = models.CharField(
        verbose_name="Código de inventario",
        max_length=50,
        unique=True,
        editable=False,
        null=True
    )
    estado = models.CharField(
        max_length=20,
        choices=[
            ('activo', 'Activo'),
            ('fuera_servicio', 'Fuera de servicio'),
        ],
        default='activo'
    )

    class Meta:
        verbose_name = "Ejemplar"
        verbose_name_plural = "Ejemplares"

    @transaction.atomic
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        if not self.codigo_inventario:
            self.codigo_inventario = f"BIB-{self.pk:04d}"
            super().save(update_fields=["codigo_inventario"])

    def __str__(self):
        return f"{self.libro.titulo} ({self.codigo_inventario})"

class Socio(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    nombre = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=150)
    telefono = models.CharField(
        verbose_name="Teléfono",
        max_length=20,
        validators=[
            RegexValidator(
                regex=r"^(?:[6789]\d{8}|\+34\s?[6789]\d{8})$",
                message="Introduce un teléfono español válido, con o sin prefijo +34."
            )
        ]
    )
    fecha_alta = models.DateField(
        verbose_name="Fecha de alta",
        validators=[
            MaxValueValidator(
                limit_value=timezone.localdate,
                message="La fecha de alta no puede ser posterior a la actual."
            )
        ]
    )

    def __str__(self):
        return f"{self.apellidos}, {self.nombre}"

class Prestamo(models.Model):
    socio = models.ForeignKey(Socio, on_delete=models.PROTECT)
    ejemplar = models.ForeignKey(Ejemplar, on_delete=models.PROTECT)
    fecha_prestamo = models.DateField(verbose_name="Fecha de préstamo")
    fecha_vencimiento = models.DateField(verbose_name="Fecha de vencimiento")
    fecha_devolucion = models.DateField(
        verbose_name="Fecha de devolución",null=True, blank=True)

    class Meta:
        verbose_name = "Préstamo"
        verbose_name_plural = "Préstamos"

        constraints = [
            models.UniqueConstraint(
                fields=["ejemplar"],
                condition=models.Q(fecha_devolucion__isnull=True),
                name="un_prestamo_activo_por_ejemplar"
            )
        ]

    def clean(self):
        super().clean()

        if (self.ejemplar_id and self.fecha_devolucion is None
            and self.ejemplar.estado == "fuera_servicio"
        ):
            raise ValidationError(
                "No se puede prestar un ejemplar fuera de servicio."
            )
        if self.socio_id and self.fecha_devolucion is None:
            prestamos_socio = Prestamo.objects.filter(
                socio=self.socio,
                fecha_devolucion__isnull=True
            ).exclude(pk=self.pk)

            if prestamos_socio.count() >= 3:
                raise ValidationError(
                    "Este socio ya tiene 3 préstamos activos."
                )
        if self.ejemplar_id and self.fecha_devolucion is None:
            prestamos_activos = Prestamo.objects.filter(
                ejemplar=self.ejemplar,
                fecha_devolucion__isnull=True
            ).exclude(pk=self.pk)

            if prestamos_activos.exists():
                raise ValidationError(
                    "Este ejemplar ya tiene un préstamo activo."
                )
        if self.fecha_prestamo and self.fecha_vencimiento:
            if self.fecha_vencimiento < self.fecha_prestamo:
                raise ValidationError(
                    "La fecha de vencimiento no puede ser anterior "
                    "a la fecha del préstamo."
                )
        if self.fecha_prestamo and self.fecha_devolucion:
            if self.fecha_devolucion < self.fecha_prestamo:
                raise ValidationError(
                    "La fecha de devolución no puede ser anterior "
                    "a la fecha del préstamo."
                )

    @property
    def estado(self):
        if self.fecha_devolucion:
            return "Devuelto"
        if self.fecha_vencimiento < timezone.localdate():
            return "Vencido"
        return "Activo"

    def __str__(self):
        return f"{self.socio} - {self.ejemplar.libro.titulo} ({self.ejemplar.codigo_inventario})"
