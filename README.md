# CC5002 - Tarea 2

## Requisitos

- Python 3
- MySQL corriendo en localhost (puerto 3306)
- Las dependencias del proyecto:

```
pip install -r requirements.txt
```

## Configuración de la base de datos

1. Ejecutar `tarea2.sql` en MySQL para crear las tablas
2. Ejecutar `region-comuna.sql` para cargar regiones y comunas
3. Crear el usuario con acceso a la base de datos:

```sql
CREATE USER 'cc5002'@'localhost' IDENTIFIED BY 'programacionweb';
GRANT ALL PRIVILEGES ON tarea2.* TO 'cc5002'@'localhost';
FLUSH PRIVILEGES;
```

## Cómo correr el proyecto

```
python app.py
```

Luego abrir http://127.0.0.1:5000 en el navegador.

## Estructura del proyecto

```
tarea2/
├── app.py               # Modelos, rutas y lógica del servidor
├── requirements.txt
├── static/
│   └── uploads/         # Archivos subidos por los usuarios
└── templates/
    ├── base.html        # Layout común con navbar
    ├── ruta.html        # Portada con últimos 5 miembros
    ├── registro.html    # Formulario de registro
    ├── listado.html     # Listado paginado de miembros
    └── miembro.html     # Detalle de un miembro y sus actividades
```

## Decisiones de diseño

### Registro

El formulario permite registrar un miembro con nombre, email, teléfono y comuna (seleccionada a través de un selector región → comuna). Se pueden agregar hasta 5 actividades por miembro, cada una con nombre, tipo, día, hora de inicio, duración, descripción opcional y archivos adjuntos.

Los archivos se agregan de a uno por actividad y se guardan en `static/uploads/` con un nombre único basado en timestamp para evitar colisiones. El límite total del formulario es 50 MB.

Las validaciones se hacen dos veces: en el cliente con JavaScript (para feedback inmediato) y en el servidor con Python (para seguridad, en caso de que alguien bypasee el JS).

### Listado

Muestra los miembros paginados de a 10 ordenados por nombre. Al hacer clic en una fila se navega al detalle del miembro con sus actividades y archivos.

### Archivos

Se guardan en disco en `static/uploads/`. La ruta en la base de datos es la ruta absoluta del archivo en el servidor.

## Librerías usadas

- Flask — framework web
- Flask-SQLAlchemy — ORM para interactuar con MySQL
- PyMySQL — conector MySQL para Python
