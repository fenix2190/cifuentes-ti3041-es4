# Uso de IA
Parte 1
"como puedo implementar unos endpoints de lectura??"

respuesta resumida

Define rutas claras: Usa sustantivos en plural para colecciones (GET /api/v1/items) y parámetros de ruta para elementos únicos (GET /api/v1/items/{id}).

Controla el volumen de datos: En listados, aplica paginación (page, limit), filtros y ordenamiento validados contra una lista blanca de campos.

Responde con códigos HTTP estándar:

200 OK: lectura exitosa (devuelve [] si una lista está vacía).

400 Bad Request: parámetros o ID con formato inválido.

404 Not Found: el recurso individual no existe.

Parte 2

"como puedo implementar unos endpoints de escritura?"

respuesta resumida

Para implementar endpoints de escritura seguros y robustos (`POST`, `PUT`, `PATCH`, `DELETE`):

1. **Usa el verbo HTTP correcto:** `POST` para crear (`201`), `PUT` para reemplazar (`200`/`204`), `PATCH` para actualizar parcialmente (`200`) y `DELETE` para borrar (`204`).
2. **Valida y filtra la entrada:** Comprueba tipos y reglas de negocio antes de tocar la base de datos (`400`/`422`), evitando pasar el *body* directo para prevenir asignación masiva.
3. **Asegura permisos:** Verifica identidad y autorización sobre el recurso (`401`/`403`).
4. **Garantiza integridad:** Usa transacciones para escrituras múltiples, claves de idempotencia (`Idempotency-Key`) para evitar duplicados en reintentos y control de versiones (`409 Conflict`) si hay ediciones concurrentes.
5. **Protege el servicio:** Aplica *rate limiting* (`429`) y devuelve errores consistentes con trazabilidad en los *logs*.

"has que las validaciones del serializer deban rechazar datos invalidos con codigo 400"

respuesta resumida

las validaciones de los campos del modelo; DRF responde 400 cuando una creación o actualización no las supera. Añadí una prueba que verifica el rechazo de un nombre vacío y un precio negativo, y confirma que la actualización inválida no modifica el producto en tests.py.

parte 3

"Solicite a la IA recomendaciones de seguridad para expiración y refresco de tokens, permisos por método y manejo de errores; valide con documentación oficial."

respuesta resumida

Recomendaciones contrastadas con la documentación oficial:

- Usar access tokens de corta duración y refresh tokens con vigencia limitada. SimpleJWT documenta por defecto 5 minutos para access y 1 día para refresh.
- Rotar el refresh token al usarlo e invalidar el anterior con la aplicación blacklist. La aplicación requiere estar en `INSTALLED_APPS` y ejecutar `python manage.py migrate`; limpiar tokens expirados periódicamente con `flushexpiredtokens`.
- Mantener lecturas públicas y exigir JWT más permiso staff para escrituras. DRF distingue `401` para solicitudes no autenticadas y `403` cuando un usuario autenticado no tiene permiso.
- Conservar el manejo estándar de excepciones DRF: `400` para validación, `401` para autenticación, `403` para permisos y `404` para recursos inexistentes, sin exponer detalles internos.

parte 4