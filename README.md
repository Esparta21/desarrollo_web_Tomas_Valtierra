# CC5002 - Tarea 3

## Requisitos

Mismos que la Tarea 2. Antes de correr el proyecto ejecutar el script `tabla-comentario.sql` en MySQL para agregar la tabla de comentarios.

## Cómo correr el proyecto

```
pip install -r requirements.txt
python app.py
```

Luego abrir http://127.0.0.1:5000 en el navegador.

## Nuevas funcionalidades respecto a la Tarea 2

### Estadísticas (`/estadisticas`)

Página con 3 gráficos generados con Chart.js. Los datos se obtienen con `fetch` llamando a 3 endpoints:

- `/api/miembros-por-dia` — miembros registrados por día (líneas)
- `/api/actividades-por-tipo` — actividades por tipo (torta)
- `/api/actividades-por-comuna` — actividades por comuna del miembro (barras)

### Comentarios (`/comentarios`)

Página con todas las actividades registradas donde se puede comentar en cada una. Los comentarios se cargan y envían con `fetch` sin recargar la página.

- `GET /api/comentarios/<id>` — carga los comentarios de una actividad
- `POST /api/comentarios/<id>` — agrega un comentario enviando JSON

Validaciones del comentario: nombre entre 3 y 80 caracteres, texto mínimo 5 caracteres. Se validan en el cliente y en el servidor.

## Librerías usadas

- Chart.js (CDN) — gráficos en el cliente
- Flask, Flask-SQLAlchemy, PyMySQL — mismo stack que Tarea 2
