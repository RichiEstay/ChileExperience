from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Experiencia
from .serializers import ExperienciaSerializer


class ExperienciaAPI(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request, pk=None):
        if pk is not None:
            experiencia = get_object_or_404(
                Experiencia,
                pk=pk,
                publicada=True,
            )
            serializer = ExperienciaSerializer(experiencia)
            return Response(serializer.data, status=200)

        experiencias = (
            Experiencia.objects.filter(publicada=True)
            .prefetch_related("categorias")
            .order_by("id")
        )

        categoria_id = request.query_params.get("categoria")
        if categoria_id:
            experiencias = experiencias.filter(
                categorias__id=categoria_id
            ).distinct()

        serializer = ExperienciaSerializer(experiencias, many=True)
        return Response(serializer.data, status=200)

    def head(self, request, *args, **kwargs):
        return Response(
            {"detail": "Method 'HEAD' not allowed."},
            status=405,
        )

    def options(self, request, *args, **kwargs):
        return Response(
            {"detail": "Method 'OPTIONS' not allowed."},
            status=405,
        )
