from django.shortcuts import render
from .models import Categoria, Experiencia


def home(request):
    return render(request, 'core/home.html')


def catalogo(request):
    experiencias = Experiencia.objects.filter(publicada=True)
    categorias = Categoria.objects.all()

    data = {
        'experiencias': experiencias,
        'categorias': categorias
    }

    return render(request, 'core/catalogo.html', data)
