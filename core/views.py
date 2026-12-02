
from datetime import timedelta
from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Categoria, Experiencia, Reserva
from .clima import obtener_clima, condicion_clima


class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ["cantidad_participantes"]
        widgets = {
            "cantidad_participantes": forms.NumberInput(
                attrs={"min": 1, "class": "form-control"}
            )
        }


def detalle_experiencia(request, pk):

    experiencia = get_object_or_404(
        Experiencia, pk=pk, publicada=True
    )

    form = ReservaForm()

    return render(
        request,
        "core/detalle_experiencia.html",
        {
            "experiencia": experiencia,
            "form": form,
        },
    )


@login_required
@transaction.atomic
def crear_reserva(request, pk):

    if request.method != "POST":
        return redirect("detalle_experiencia", pk=pk)

    experiencia = get_object_or_404(
        Experiencia.objects.select_for_update(), pk=pk
    )

    form = ReservaForm(request.POST)

    if not experiencia.publicada:
        form.add_error(None, "La experiencia no está publicada.")

    elif experiencia.fecha < timezone.localdate():
        form.add_error(None, "La fecha de la experiencia ya transcurrió.")

    if form.is_valid():

        cantidad = form.cleaned_data["cantidad_participantes"]

        if cantidad <= 0:
            form.add_error(
                "cantidad_participantes",
                "La cantidad debe ser mayor que cero."
            )

        elif cantidad > experiencia.cupos_disponibles:
            form.add_error(
                "cantidad_participantes",
                "La cantidad supera los cupos disponibles."
            )

        else:

            reserva = Reserva(
                usuario=request.user,
                experiencia=experiencia,
                cantidad_participantes=cantidad,
            )

            try:
                reserva.save()
                return redirect("mis_reservas")

            except ValidationError as exc:
                form.add_error(None, exc.messages)

    return render(
        request,
        "core/detalle_experiencia.html",
        {
            "experiencia": experiencia,
            "form": form,
        },
    )


@login_required
def mis_reservas(request):

    reservas = (
        Reserva.objects.filter(usuario=request.user)
        .select_related("experiencia")
        .order_by("-creada_en")
    )

    return render(
        request,
        "core/mis_reservas.html",
        {"reservas": reservas}
    )


@login_required
@require_POST
def cancelar_reserva(request, pk):

    reserva = get_object_or_404(
        Reserva, pk=pk, usuario=request.user
    )

    reserva.cancelar()

    return redirect("mis_reservas")


def home(request):

    experiencias = Experiencia.objects.filter(
        publicada=True
    ).order_by("fecha")

    return render(
        request,
        "core/home.html",
        {"experiencias": experiencias}
    )


def catalogo(request):

    hoy = timezone.localdate()
    limite = hoy + timedelta(days=14)

    busqueda = request.GET.get("busqueda", "").strip()
    categoria_seleccionada = request.GET.get("categoria", "").strip()
    ubicacion = request.GET.get("ubicacion", "").strip()
    fecha = request.GET.get("fecha", "").strip()
    proximas = request.GET.get("proximas", "").strip()

    experiencias = (
        Experiencia.objects.filter(publicada=True)
        .prefetch_related("categorias")
        .order_by("fecha")
    )

    if busqueda:
        experiencias = experiencias.filter(
            Q(nombre__icontains=busqueda) |
            Q(descripcion__icontains=busqueda)
        )

    if categoria_seleccionada:
        experiencias = experiencias.filter(
            categorias__id=categoria_seleccionada
        )

    if ubicacion:
        experiencias = experiencias.filter(
            ubicacion__icontains=ubicacion
        )

    if fecha:
        experiencias = experiencias.filter(fecha=fecha)

    if proximas == "1":
        experiencias = experiencias.filter(
            fecha__gte=hoy,
            fecha__lte=limite
        )

    categorias = Categoria.objects.order_by("nombre")

    experiencias = experiencias.distinct()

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

                clima["condicion"] = condicion_clima(clima["codigo"])

                experiencia.clima = clima

    data = {
        "experiencias": experiencias,
        "categorias": categorias,
        "busqueda": busqueda,
        "categoria_seleccionada": categoria_seleccionada,
        "ubicacion": ubicacion,
        "fecha": fecha,
        "proximas": proximas,
        "hoy": hoy,
        "limite": limite,
    }

    return render(request, "core/catalogo.html", data)
