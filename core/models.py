from django.db import models

class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre

class Experiencia(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField()
    ubicacion = models.CharField(max_length=150)
    latitud = models.FloatField()
    longitud = models.FloatField()
    imagen = models.URLField()
    fecha = models.DateField()
    duracion = models.PositiveIntegerField()
    precio_persona = models.PositiveIntegerField()
    capacidad_maxima = models.PositiveIntegerField()
    publicada = models.BooleanField(default=False)
    categorias = models.ManyToManyField(Categoria)

    def __str__(self):
        return self.nombre
