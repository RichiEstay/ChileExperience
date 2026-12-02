import requests


def obtener_clima(latitud, longitud, fecha):

    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitud}&longitude={longitud}"
        f"&daily=temperature_2m_max,temperature_2m_min,weather_code"
        f"&timezone=America%2FSantiago&forecast_days=15"
    )

    try:

        response = requests.get(url, timeout=5)
        response.raise_for_status()

        datos = response.json()

        diario = datos['daily']

        fecha_buscada = str(fecha)

        if fecha_buscada in diario['time']:

            posicion = diario['time'].index(fecha_buscada)

            clima = {
                'maxima': diario['temperature_2m_max'][posicion],
                'minima': diario['temperature_2m_min'][posicion],
                'codigo': diario['weather_code'][posicion]
            }

            if None in clima.values():
                return None

            return clima

        return None

    except (requests.RequestException, KeyError, ValueError, IndexError, TypeError):

        return None


def condicion_clima(codigo):

    if codigo == 0:
        return 'Despejado'

    elif codigo == 1:
        return 'Mayormente despejado'

    elif codigo == 2:
        return 'Parcialmente nublado'

    elif codigo == 3:
        return 'Nublado'

    elif codigo in [45, 48]:
        return 'Niebla'

    elif codigo in [51, 53, 55, 56, 57]:
        return 'Llovizna'

    elif codigo in [61, 63, 65, 66, 67]:
        return 'Lluvia'

    elif codigo in [71, 73, 75, 77, 85, 86]:
        return 'Nieve'

    elif codigo in [80, 81, 82]:
        return 'Chubascos'

    elif codigo in [95, 96, 99]:
        return 'Tormenta'

    else:
        return 'Sin informacion'
