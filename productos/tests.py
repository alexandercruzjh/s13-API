from django.contrib.auth.models import User
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Producto


class ProductoApiTests(APITestCase):
	def setUp(self):
		self.user = User.objects.create_user(
			username='tester',
			password='tester-pass-123',
		)
		self.producto_1 = Producto.objects.create(
			nombre='Laptop Pro',
			descripcion='Equipo para desarrollo',
			precio=1500.00,
			stock=10,
			status=Producto.Estado.ACTIVO,
		)
		self.producto_2 = Producto.objects.create(
			nombre='Mouse Inalámbrico',
			descripcion='Accesorio de oficina',
			precio=35.50,
			stock=25,
			status=Producto.Estado.INACTIVO,
		)
		self.list_url = reverse('producto-list')

	def test_list_products_returns_paginated_results(self):
		response = self.client.get(self.list_url)

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertIn('results', response.data)
		self.assertGreaterEqual(len(response.data['results']), 2)

	def test_filter_by_status(self):
		response = self.client.get(self.list_url, {'status': 'activo'})

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertTrue(all(item['status'] == 'activo' for item in response.data['results']))

	def test_search_by_name(self):
		response = self.client.get(self.list_url, {'search': 'Laptop'})

		self.assertEqual(response.status_code, status.HTTP_200_OK)
		self.assertTrue(any('Laptop Pro' in item['nombre'] for item in response.data['results']))

	def test_create_product_as_authenticated_user(self):
		self.client.force_authenticate(user=self.user)

		payload = {
			'nombre': 'Teclado Mecánico',
			'descripcion': 'Periférico de escritura',
			'precio': '120.00',
			'stock': 8,
			'status': 'activo',
		}

		response = self.client.post(self.list_url, payload, format='json')

		self.assertEqual(response.status_code, status.HTTP_201_CREATED)
		self.assertEqual(Producto.objects.count(), 3)

	def test_create_product_without_trailing_slash(self):
		self.client.force_authenticate(user=self.user)

		payload = {
			'nombre': 'Monitor USB-C',
			'descripcion': 'Pantalla para trabajo',
			'precio': '250.00',
			'stock': 4,
			'status': 'activo',
		}

		response = self.client.post(self.list_url.rstrip('/'), payload, format='json')

		self.assertEqual(response.status_code, status.HTTP_201_CREATED)
		self.assertEqual(Producto.objects.count(), 3)

	def test_create_product_anonymous_user(self):
		payload = {
			'nombre': 'Webcam HD',
			'descripcion': 'Accesorio para videollamadas',
			'precio': '80.00',
			'stock': 6,
			'status': 'activo',
		}

		response = self.client.post(self.list_url, payload, format='json')

		self.assertEqual(response.status_code, status.HTTP_201_CREATED)
		self.assertEqual(Producto.objects.count(), 3)

	def test_validation_rejects_equal_name_and_description(self):
		self.client.force_authenticate(user=self.user)

		payload = {
			'nombre': 'Producto Demo',
			'descripcion': 'Producto Demo',
			'precio': '50.00',
			'stock': 5,
			'status': 'activo',
		}

		response = self.client.post(self.list_url, payload, format='json')

		self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
		self.assertIn('descripcion', response.data)
