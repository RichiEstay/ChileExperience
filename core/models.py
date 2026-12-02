from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre


class Experiencia(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField()
    ubicacion = models.CharField(max_length=200)
    latitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitud = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    imagen_url = models.URLField(max_length=500, blank=True, null=True)
    fecha = models.DateField()
    duracion_horas = models.DecimalField(max_digits=4, decimal_places=1)
    precio_por_persona = models.DecimalField(max_digits=10, decimal_places=2)
    capacidad_maxima = models.PositiveIntegerField()
    publicada = models.BooleanField(default=False)
    categorias = models.ManyToManyField(Categoria, blank=True, related_name="experiencias")

    def __str__(self):
        return f"{self.nombre} ({self.fecha})"

    @property
    def cupos_reservados(self):
        total = (
            self.reservas.filter(estado=Reserva.ESTADO_ACTIVA).aggregate(
                total=models.Sum("cantidad_participantes")
            )["total"]
            or 0
        )
        return total

    @property
    def cupos_disponibles(self):
        return max(self.capacidad_maxima - self.cupos_reservados, 0)

    @property
    def esta_disponible_para_reservar(self):
        return self.publicada and self.fecha >= timezone.localdate() and self.cupos_disponibles > 0


class Reserva(models.Model):
    ESTADO_ACTIVA = "ACTIVA"
    ESTADO_CANCELADA = "CANCELADA"
    ESTADOS = [
        (ESTADO_ACTIVA, "Activa"),
        (ESTADO_CANCELADA, "Cancelada"),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reservas",
    )
    experiencia = models.ForeignKey(
        Experiencia,
        on_delete=models.CASCADE,
        related_name="reservas",
    )
    cantidad_participantes = models.PositiveIntegerField()
    costo_total = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    estado = models.CharField(max_length=12, choices=ESTADOS, default=ESTADO_ACTIVA)
    creada_en = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.cantidad_participantes is None or self.cantidad_participantes <= 0:
            raise ValidationError("La cantidad de participantes debe ser mayor que cero.")

        if self._state.adding and self.experiencia_id:
            if not self.experiencia.publicada:
                raise ValidationError("No se pueden reservar experiencias que no estén publicadas.")
            if self.experiencia.fecha < timezone.localdate():
                raise ValidationError("No se pueden reservar experiencias cuya fecha ya transcurrió.")
            if self.cantidad_participantes > self.experiencia.cupos_disponibles:
                raise ValidationError("La cantidad de participantes supera los cupos disponibles.")

    def save(self, *args, **kwargs):
        if self.experiencia_id and self.cantidad_participantes is not None:
            self.costo_total = Decimal(self.cantidad_participantes) * self.experiencia.precio_por_persona
        self.full_clean()
        super().save(*args, **kwargs)

    def cancelar(self):
        if self.estado != self.ESTADO_CANCELADA:
            self.estado = self.ESTADO_CANCELADA
            super().save(update_fields=["estado"])

    def __str__(self):
        return f"Reserva #{self.pk} - {self.usuario} - {self.experiencia}"