from rest_framework import serializers
from .models import Categoria, Experiencia


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nombre"]


class ExperienciaSerializer(serializers.ModelSerializer):
    categorias = CategoriaSerializer(many=True, read_only=True)

    class Meta:
        model = Experiencia
        fields = [
            "id",
            "nombre",
            "descripcion",
            "ubicacion",
            "latitud",
            "longitud",
            "imagen_url",
            "fecha",
            "duracion_horas",
            "precio_por_persona",
            "capacidad_maxima",
            "categorias",
        ]
