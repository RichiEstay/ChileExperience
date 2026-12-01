from django.contrib import admin
from .models import Categoria, Experiencia


class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['id', 'nombre']


class ExperienciaAdmin(admin.ModelAdmin):
    list_display = [
        'nombre',
        'ubicacion',
        'fecha',
        'duracion',
        'precio_persona',
        'capacidad_maxima',
        'publicada'
    ]


admin.site.register(Categoria, CategoriaAdmin)
admin.site.register(Experiencia, ExperienciaAdmin)
