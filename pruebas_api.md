# Pruebas de la API de productos

## Resultados

Se ejecutaron los endpoints mediante el cliente de pruebas de Django contra las rutas reales de DRF. La base de datos de pruebas es temporal y utiliza un superusuario creado por los tests.

| Prueba | Código esperado | Código obtenido | Resultado |
|---|---:|---:|---|
| `POST /api/token/` con superusuario | 200 | 200 | Correcto |
| `GET /api/productos/` sin token | 200 | 200 | Correcto |
| `GET /api/productos/<id>/` existente | 200 | 200 | Correcto |
| `GET /api/productos/999999999/` inexistente | 404 | 404 | Correcto |
| `POST /api/productos/` válido con JWT staff | 201 | 201 | Correcto |
| `POST /api/productos/` con datos inválidos y JWT staff | 400 | 400 | Correcto |
| `PATCH /api/productos/<id>/` con JWT staff | 200 | 200 | Correcto |
| `DELETE /api/productos/<id>/` con JWT staff | 204 | 204 | Correcto |
| `POST /api/productos/` sin token válido | 401 | 401 | Correcto |

## Comprobaciones adicionales

| Prueba | Código esperado | Código obtenido | Resultado |
|---|---:|---:|---|
| `PUT /api/productos/<id>/` con JWT staff | 200 | 200 | Correcto |
| `POST /api/token/refresh/` con refresh válido | 200 | 200 | Correcto |
| Reutilizar el refresh token anterior tras rotarlo | 401 | 401 | Correcto |
| Escritura con JWT válido de usuario no staff | 403 | 403 | Correcto |

Comando ejecutado: `python manage.py test catalogo` — 16 pruebas pasaron.

## Nota sobre Postman

La cuenta `jefe` configurada en la colección no existe en la base de datos local del proyecto. Por eso las credenciales de esa cuenta no se usaron en las pruebas; el flujo de token y escritura se verificó con el superusuario aislado del entorno temporal de tests. Para ejecutar la colección contra el servidor local, configura un usuario staff/superusuario que exista en esa base de datos. No se guardaron contraseñas en este archivo.
