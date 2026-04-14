# CC5002 - Tarea 1

## Archivos

- `registro.html` - Registro de miembros
- `actividades.html` - Informar actividades
- `listado.html` - Ver listado de miembros
- `metricas.html` - Gráficos e indicadores

Para usar el proyecto abrir cualquier archivo directamente en el navegador, no necesita servidor.

## Decisiones de diseño

### Registro

Hay 4 tipos de miembro: pregrado, postgrado, funcionario y académico. Todos tienen campos en común (nombre, apellido, RUT, email) y según el tipo aparecen campos adicionales. El teléfono es opcional para todos.

El RUT se valida con el algoritmo de módulo 11. El resto de las validaciones son con regex o comprobaciones simples.

### Actividades

Se pueden registrar hasta 5 actividades por miembro. Cada actividad requiere al menos un horario (con hora inicio menor que hora fin) y al menos un archivo adjunto. Los datos se guardan en memoria y se pierden al recargar la página, lo cual es suficiente para el prototipo.

### Listado

Muestra 15 miembros de ejemplo hardcodeados. Se puede filtrar por nombre, tipo y contacto, ordenar por columna haciendo clic en el encabezado, y paginar de a 5, 10 o 20 filas.

### Métricas

Los gráficos se hacen con Chart.js usando datos de ejemplo. Se muestran 4 gráficos: miembros por tipo, actividades por categoría, actividades por tipo de miembro y registros por mes.

## Librerías usadas

- Chart.js (cargada desde CDN) para los gráficos de métricas