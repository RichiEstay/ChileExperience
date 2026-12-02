from django.shortcuts import render
from .models import Categoria, Experiencia
from datetime import date, timedelta
from .clima import obtener_clima, condicion_clima


def home(request):
    return render(request, 'core/home.html')


def catalogo(request):

    experiencias = Experiencia.objects.filter(publicada=True)
    categorias = Categoria.objects.all()

    busqueda = request.GET.get('busqueda', '')
    categoria = request.GET.get('categoria', '')
    ubicacion = request.GET.get('ubicacion', '')
    fecha = request.GET.get('fecha', '')
    proximas = request.GET.get('proximas', '')

    hoy = date.today()
    limite = hoy + timedelta(days=14)

    if busqueda:
        experiencias = experiencias.filter(nombre__icontains=busqueda)

    if categoria:
        experiencias = experiencias.filter(categorias__id=categoria)

    if ubicacion:
        experiencias = experiencias.filter(ubicacion__icontains=ubicacion)

    if fecha:
        experiencias = experiencias.filter(fecha=fecha)

    if proximas == '1':
        experiencias = experiencias.filter(
            fecha__gte=hoy,
            fecha__lte=limite
        )

    experiencias = experiencias.order_by('fecha')

    # RF06 - Pronostico meteorologico

    for experiencia in experiencias:

        experiencia.clima = None

        if hoy <= experiencia.fecha <= limite:

            clima = obtener_clima(
                experiencia.latitud,
                experiencia.longitud,
                experiencia.fecha
            )

            if clima is not None:

                clima['condicion'] = condicion_clima(clima['codigo'])

                experiencia.clima = clima

    data = {
        'experiencias': experiencias,
        'categorias': categorias,
        'busqueda': busqueda,
        'categoria_seleccionada': categoria,
        'ubicacion': ubicacion,
        'fecha': fecha,
        'proximas': proximas,
        'hoy': hoy,
        'limite': limite
    }

    return render(request, 'core/catalogo.html', data)
