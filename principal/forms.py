from django import forms
from django.db.models import Q
from .models import Prestamo, Ejemplar


class PrestamoForm(forms.ModelForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Ejemplares con préstamos pendientes de devolución
        prestados = Prestamo.objects.filter(
            fecha_devolucion__isnull=True
        ).values_list("ejemplar_id", flat=True)

        # Ejemplares activos y disponibles
        disponibles = Q(estado="activo") & ~Q(pk__in=prestados)

        # Al editar, incluir también el ejemplar del préstamo actual
        if self.instance.pk:
            disponibles |= Q(pk=self.instance.ejemplar_id)

        self.fields["ejemplar"].queryset = Ejemplar.objects.filter(
            disponibles
        )
    class Meta:
        model = Prestamo
        fields = "__all__"
        widgets = {
            "fecha_prestamo": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"}
            ),
            "fecha_vencimiento": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"}
            ),
            "fecha_devolucion": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"}
            ),
        }