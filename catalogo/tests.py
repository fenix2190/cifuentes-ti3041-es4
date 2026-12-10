from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import (
    Categoria,
    Compra,
    ConsultaCliente,
    DetalleCompra,
    OrdenCompra,
    Producto,
    StockProducto,
)
from .serializers import ProductoSerializer


class ComercioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.producto = Producto.objects.get(pk=1)
        cls.usuario = User.objects.create_user(
            username='comprador',
            password='ClaveSegura123!',
        )

    def test_carrito_y_compra_descuentan_stock_y_guardan_detalle(self):
        self.client.post(
            reverse('agregar_al_carrito', args=[self.producto.pk]),
            {'cantidad': 2},
        )
        self.client.force_login(self.usuario)

        respuesta = self.client.post(reverse('compra'))

        self.assertRedirects(respuesta, reverse('lista_productos'))
        orden = OrdenCompra.objects.get(usuario=self.usuario)
        detalle = DetalleCompra.objects.get(orden=orden)
        stock = StockProducto.objects.get(producto_id=self.producto.pk)
        self.assertEqual(detalle.cantidad, 2)
        self.assertEqual(stock.stock, 10)
        self.assertEqual(Compra.objects.filter(usuario=self.usuario).count(), 1)
        self.assertEqual(self.client.session['carrito'], {})

    def test_catalogo_detalle_y_carrito_se_renderizan(self):
        for ruta in (
            reverse('lista_productos'),
            reverse('detalle_producto', args=[self.producto.pk]),
            reverse('carrito'),
        ):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.client.get(ruta).status_code, 200)

    def test_producto_serializer_incluye_los_campos_del_modelo(self):
        datos = ProductoSerializer(self.producto).data

        self.assertEqual(
            set(datos),
            {'id', 'nombre', 'descripcion', 'categoria', 'precio_clp', 'imagen_url'},
        )
        self.assertEqual(datos['categoria'], self.producto.categoria_id)

    def test_api_lista_todos_los_productos_como_json(self):
        respuesta = self.client.get(reverse('api_productos'))

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta['Content-Type'], 'application/json')
        self.assertEqual(
            [producto['id'] for producto in respuesta.json()],
            list(Producto.objects.values_list('id', flat=True)),
        )

    def test_api_devuelve_detalle_o_404_si_no_existe(self):
        respuesta = self.client.get(
            reverse('api_producto_detalle', args=[self.producto.pk])
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()['id'], self.producto.pk)

        respuesta = self.client.get(
            reverse('api_producto_detalle', args=[999999])
        )

        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(respuesta['Content-Type'], 'application/json')

    def test_api_permite_crear_actualizar_y_eliminar_producto_a_staff(self):
        administrador = User.objects.create_superuser(
            username='admin_api',
            email='admin_api@example.com',
            password='ClaveSegura123!',
        )
        respuesta = self.client.post(
            reverse('api_token_obtener'),
            {
                'username': administrador.username,
                'password': 'ClaveSegura123!',
            },
            content_type='application/json',
        )
        self.assertEqual(respuesta.status_code, 200)
        access_token = respuesta.json()['access']
        datos = {
            'nombre': 'Producto API',
            'descripcion': 'Descripción de prueba para el producto API.',
            'categoria': self.producto.categoria_id,
            'precio_clp': 3200,
            'imagen_url': '',
        }

        respuesta = self.client.post(
            reverse('api_productos'),
            datos,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {access_token}',
        )
        self.assertEqual(respuesta.status_code, 201)
        producto_id = respuesta.json()['id']

        datos_actualizados = {
            **datos,
            'nombre': 'Producto API actualizado',
            'precio_clp': 4500,
        }
        respuesta = self.client.put(
            reverse('api_producto_detalle', args=[producto_id]),
            datos_actualizados,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {access_token}',
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()['nombre'], datos_actualizados['nombre'])

        respuesta = self.client.patch(
            reverse('api_producto_detalle', args=[producto_id]),
            {'precio_clp': 4700},
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {access_token}',
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()['precio_clp'], 4700)

        respuesta = self.client.delete(
            reverse('api_producto_detalle', args=[producto_id]),
            HTTP_AUTHORIZATION=f'Bearer {access_token}',
        )
        self.assertEqual(respuesta.status_code, 204)
        self.assertFalse(Producto.objects.filter(pk=producto_id).exists())

    def test_api_no_permite_mutaciones_a_usuarios_no_staff(self):
        self.client.force_login(self.usuario)

        respuesta = self.client.post(
            reverse('api_productos'),
            {
                'nombre': 'Producto no autorizado',
                'descripcion': 'Intento de creación sin permisos administrativos.',
                'categoria': self.producto.categoria_id,
                'precio_clp': 1000,
            },
            content_type='application/json',
        )

        self.assertEqual(respuesta.status_code, 401)
        self.assertFalse(Producto.objects.filter(nombre='Producto no autorizado').exists())

        respuesta = self.client.post(
            reverse('api_productos'),
            {
                'nombre': 'Producto con token inválido',
                'descripcion': 'Intento de creación con un token inválido.',
                'categoria': self.producto.categoria_id,
                'precio_clp': 1000,
            },
            content_type='application/json',
            HTTP_AUTHORIZATION='Bearer token-invalido',
        )

        self.assertEqual(respuesta.status_code, 401)

        respuesta = self.client.post(
            reverse('api_token_obtener'),
            {
                'username': self.usuario.username,
                'password': 'ClaveSegura123!',
            },
            content_type='application/json',
        )
        self.assertEqual(respuesta.status_code, 200)
        access_token = respuesta.json()['access']
        respuesta = self.client.post(
            reverse('api_productos'),
            {
                'nombre': 'Producto de usuario sin permisos',
                'descripcion': 'Intento de creación como usuario sin permisos.',
                'categoria': self.producto.categoria_id,
                'precio_clp': 1000,
            },
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {access_token}',
        )
        self.assertEqual(respuesta.status_code, 403)

    def test_api_emite_refresca_y_acepta_tokens_jwt(self):
        administrador = User.objects.create_superuser(
            username='admin_jwt',
            email='admin_jwt@example.com',
            password='ClaveSegura123!',
        )
        respuesta = self.client.post(
            reverse('api_token_obtener'),
            {
                'username': administrador.username,
                'password': 'ClaveSegura123!',
            },
            content_type='application/json',
        )

        self.assertEqual(respuesta.status_code, 200)
        tokens = respuesta.json()
        self.assertIn('access', tokens)
        self.assertIn('refresh', tokens)

        respuesta = self.client.post(
            reverse('api_token_refrescar'),
            {'refresh': tokens['refresh']},
            content_type='application/json',
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('access', respuesta.json())
        self.assertIn('refresh', respuesta.json())
        access_token = respuesta.json()['access']
        respuesta = self.client.post(
            reverse('api_token_refrescar'),
            {'refresh': tokens['refresh']},
            content_type='application/json',
        )
        self.assertEqual(respuesta.status_code, 401)

        datos_producto = {
            'nombre': 'Producto con JWT',
            'descripcion': 'Creado usando autenticación JWT.',
            'categoria': self.producto.categoria_id,
            'precio_clp': 2800,
            'imagen_url': '',
        }

        respuesta = self.client.post(
            reverse('api_productos'),
            datos_producto,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {access_token}',
        )

        self.assertEqual(respuesta.status_code, 201)
        self.assertTrue(
            Producto.objects.filter(nombre='Producto con JWT').exists()
        )

    def test_api_rechaza_datos_invalidos_con_respuesta_400(self):
        administrador = User.objects.create_superuser(
            username='admin_validacion',
            email='admin_validacion@example.com',
            password='ClaveSegura123!',
        )
        respuesta = self.client.post(
            reverse('api_token_obtener'),
            {
                'username': administrador.username,
                'password': 'ClaveSegura123!',
            },
            content_type='application/json',
        )
        self.assertEqual(respuesta.status_code, 200)
        access_token = respuesta.json()['access']
        datos_invalidos = {
            'nombre': '',
            'descripcion': 'Descripción de prueba para validar el serializer.',
            'categoria': self.producto.categoria_id,
            'precio_clp': -1,
            'imagen_url': '',
        }

        respuesta = self.client.post(
            reverse('api_productos'),
            datos_invalidos,
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {access_token}',
        )

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('nombre', respuesta.json())
        self.assertIn('precio_clp', respuesta.json())
        self.assertFalse(Producto.objects.filter(nombre='').exists())

        respuesta = self.client.patch(
            reverse('api_producto_detalle', args=[self.producto.pk]),
            {'nombre': ''},
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {access_token}',
        )

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('nombre', respuesta.json())
        self.producto.refresh_from_db()
        self.assertNotEqual(self.producto.nombre, '')

    def test_inicio_presenta_herranova_y_enlaza_al_catalogo(self):
        respuesta = self.client.get(reverse('inicio'))

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Bienvenido a Herranova')
        self.assertContains(respuesta, reverse('lista_productos'))
        self.assertContains(respuesta, 'Nuestra propuesta')

    def test_carrito_no_permite_comprar_mas_que_el_stock(self):
        self.client.post(
            reverse('agregar_al_carrito', args=[self.producto.pk]),
            {'cantidad': 999},
        )

        self.assertNotIn(str(self.producto.pk), self.client.session.get('carrito', {}))

    def test_usuario_no_autenticado_no_puede_confirmar_compra(self):
        respuesta = self.client.post(reverse('compra'))

        self.assertRedirects(
            respuesta,
            f"{reverse('iniciar_sesion')}?next={reverse('compra')}",
        )

    def test_consulta_de_contacto_se_guarda_con_validacion(self):
        respuesta = self.client.post(
            reverse('contacto'),
            {
                'nombre': 'Ana Pérez',
                'correo': 'ana@example.com',
                'telefono': '',
                'asunto': 'Consulta sobre despacho',
                'producto_interes': '',
                'mensaje': 'Necesito información sobre el despacho de este pedido.',
            },
        )

        self.assertRedirects(respuesta, reverse('lista_productos'))
        self.assertEqual(ConsultaCliente.objects.count(), 1)

    def test_consulta_con_mensaje_corto_no_se_guarda(self):
        respuesta = self.client.post(
            reverse('contacto'),
            {
                'nombre': 'Ana Pérez',
                'correo': 'ana@example.com',
                'telefono': '',
                'asunto': 'Consulta',
                'producto_interes': '',
                'mensaje': 'Muy corto.',
            },
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(ConsultaCliente.objects.count(), 0)

    def test_crud_de_productos_requiere_personal_y_crea_producto(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(reverse('producto_crear'))
        self.assertEqual(respuesta.status_code, 302)

        administrador = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='ClaveSegura123!',
        )
        self.client.force_login(administrador)
        categoria = Categoria.objects.first()
        respuesta = self.client.post(
            reverse('producto_crear'),
            {
                'nombre': 'Producto de prueba',
                'descripcion': 'Descripción suficiente para probar el alta.',
                'categoria': categoria.pk,
                'precio_clp': 2500,
                'imagen_url': '',
                'stock': 5,
            },
        )

        self.assertRedirects(respuesta, reverse('lista_productos'))
        producto = Producto.objects.get(nombre='Producto de prueba')
        self.assertEqual(
            StockProducto.objects.get(producto_id=producto.pk).stock,
            5,
        )

    def test_reportes_solo_se_muestran_a_personal(self):
        self.client.force_login(self.usuario)
        self.assertEqual(
            self.client.get(reverse('reporte_agrupado')).status_code,
            302,
        )

        administrador = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='ClaveSegura123!',
        )
        self.client.force_login(administrador)
        self.assertEqual(
            self.client.get(reverse('reporte_agrupado')).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse('reporte_stock')).status_code,
            200,
        )
