


## RF07. API REST de experiencias

La API utiliza Django REST Framework y permite consultas públicas exclusivamente mediante GET.

### Endpoints

- `GET /api/experiencias/`: lista todas las experiencias publicadas.
- `GET /api/experiencias/3/`: consulta la experiencia publicada con ID 3.
- `GET /api/experiencias/?categoria=2`: lista las experiencias publicadas asociadas a la categoría con ID 2.

### Respuestas HTTP

- `200 OK`: consulta exitosa.
- `404 Not Found`: el identificador no existe o la experiencia no está publicada.
- `405 Method Not Allowed`: método distinto de GET, incluidos HEAD y OPTIONS.

La respuesta se entrega en JSON. El serializador expone únicamente información descriptiva de la experiencia y sus categorías. No incluye reservas ni datos personales de usuarios.

### Verificación

Con el servidor iniciado mediante `python manage.py runserver`, prueba las rutas anteriores desde el navegador o un cliente HTTP. Para verificar los métodos no permitidos, envía solicitudes POST, PUT, PATCH, DELETE, HEAD y OPTIONS a `/api/experiencias/`; todas deben responder con estado 405.
