# Uso de IA
Parte 2
"como puedo implementar unos endpoints de lectura??"

respuesta resumida

Define rutas claras: Usa sustantivos en plural para colecciones (GET /api/v1/items) y parámetros de ruta para elementos únicos (GET /api/v1/items/{id}).

Controla el volumen de datos: En listados, aplica paginación (page, limit), filtros y ordenamiento validados contra una lista blanca de campos.

Responde con códigos HTTP estándar:

200 OK: lectura exitosa (devuelve [] si una lista está vacía).

400 Bad Request: parámetros o ID con formato inválido.

404 Not Found: el recurso individual no existe.

Parte 3

"como puedo implementar unos endpoints de escritura?"

respuesta resumida

Para implementar endpoints de escritura seguros y robustos (`POST`, `PUT`, `PATCH`, `DELETE`):

1. **Usa el verbo HTTP correcto:** `POST` para crear (`201`), `PUT` para reemplazar (`200`/`204`), `PATCH` para actualizar parcialmente (`200`) y `DELETE` para borrar (`204`).
2. **Valida y filtra la entrada:** Comprueba tipos y reglas de negocio antes de tocar la base de datos (`400`/`422`), evitando pasar el *body* directo para prevenir asignación masiva.
3. **Asegura permisos:** Verifica identidad y autorización sobre el recurso (`401`/`403`).
4. **Garantiza integridad:** Usa transacciones para escrituras múltiples, claves de idempotencia (`Idempotency-Key`) para evitar duplicados en reintentos y control de versiones (`409 Conflict`) si hay ediciones concurrentes.
5. **Protege el servicio:** Aplica *rate limiting* (`429`) y devuelve errores consistentes con trazabilidad en los *logs*.