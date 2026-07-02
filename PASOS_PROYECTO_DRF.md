# Proyecto Django REST Framework

Guía técnica del proyecto de productos con Django REST Framework. Incluye configuración, código clave, comandos de ejecución, pruebas y ejemplos de consumo de la API.

## Objetivo

Construir una API REST para gestionar productos con:

- Modelo de dominio `Producto`.
- Serialización con validaciones de negocio.
- Endpoints CRUD con `ModelViewSet`.
- Filtros, búsqueda, ordenamiento y paginación.
- Documentación OpenAPI con Swagger.
- Soporte para CORS en desarrollo local.

## Requisitos

Paquetes usados por el proyecto:

```bash
pip install django djangorestframework django-filter django-cors-headers drf-spectacular
```

Si el entorno virtual ya existe, actívalo antes de ejecutar cualquier comando:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
& .venv\Scripts\Activate.ps1
```

## Estructura

Archivos principales del proyecto:

- `config/settings.py`
- `config/urls.py`
- `productos/models.py`
- `productos/Serializers.py`
- `productos/ViewSets.py`
- `productos/Urls.py`
- `productos/tests.py`

## Configuración Base

### `config/settings.py`

Configuración esencial de Django REST Framework, CORS, CSRF y Spectacular:

```python
INSTALLED_APPS = [
   'django.contrib.admin',
   'django.contrib.auth',
   'django.contrib.contenttypes',
   'django.contrib.sessions',
   'django.contrib.messages',
   'django.contrib.staticfiles',
   'corsheaders',
   'drf_spectacular',
   'productos',
   'rest_framework',
   'django_filters',
]

MIDDLEWARE = [
   'django.middleware.security.SecurityMiddleware',
   'corsheaders.middleware.CorsMiddleware',
   'django.contrib.sessions.middleware.SessionMiddleware',
   'django.middleware.common.CommonMiddleware',
   'django.middleware.csrf.CsrfViewMiddleware',
   'django.contrib.auth.middleware.AuthenticationMiddleware',
   'django.contrib.messages.middleware.MessageMiddleware',
   'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

REST_FRAMEWORK = {
   'DEFAULT_AUTHENTICATION_CLASSES': [
      'rest_framework.authentication.SessionAuthentication',
      'rest_framework.authentication.BasicAuthentication',
   ],
   'DEFAULT_PERMISSION_CLASSES': [
      'rest_framework.permissions.IsAuthenticatedOrReadOnly',
   ],
   'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
   'PAGE_SIZE': 5,
   'DEFAULT_FILTER_BACKENDS': [
      'django_filters.rest_framework.DjangoFilterBackend',
      'rest_framework.filters.SearchFilter',
      'rest_framework.filters.OrderingFilter',
   ],
   'DEFAULT_THROTTLE_CLASSES': [
      'rest_framework.throttling.AnonRateThrottle',
      'rest_framework.throttling.UserRateThrottle',
   ],
   'DEFAULT_THROTTLE_RATES': {
      'anon': '20/min',
      'user': '100/min',
   },
   'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

CORS_ALLOWED_ORIGINS = [
   'http://localhost:3000',
   'http://127.0.0.1:3000',
   'http://localhost:5173',
   'http://127.0.0.1:5173',
]

CSRF_TRUSTED_ORIGINS = [
   'http://localhost:3000',
   'http://127.0.0.1:3000',
   'http://localhost:5173',
   'http://127.0.0.1:5173',
]

SPECTACULAR_SETTINGS = {
   'TITLE': 'API de Productos',
   'DESCRIPTION': 'API REST para gestionar productos con filtros, paginación y documentación OpenAPI.',
   'VERSION': '1.0.0',
   'SERVE_INCLUDE_SCHEMA': False,
}
```

## Modelo

### `productos/models.py`

```python
from django.db import models


class Producto(models.Model):

   class Estado(models.TextChoices):
      ACTIVO = 'activo', 'Activo'
      INACTIVO = 'inactivo', 'Inactivo'

   nombre = models.CharField(max_length=100)
   descripcion = models.TextField()
   precio = models.DecimalField(max_digits=10, decimal_places=2)
   stock = models.IntegerField()
   status = models.CharField(
      max_length=20,
      choices=Estado.choices,
      default=Estado.ACTIVO,
   )
   created = models.DateTimeField(auto_now_add=True)

   def __str__(self):
      return self.nombre
```

## Serializador

### `productos/Serializers.py`

```python
from decimal import Decimal, ROUND_HALF_UP

from rest_framework import serializers

from .models import Producto


class ProductoSerializer(serializers.HyperlinkedModelSerializer):
   created = serializers.ReadOnlyField()
   precio_con_igv = serializers.SerializerMethodField()

   class Meta:
      model = Producto
      fields = [
         'url',
         'id',
         'nombre',
         'descripcion',
         'precio',
         'status',
         'precio_con_igv',
         'stock',
         'created',
      ]
      read_only_fields = ['created', 'precio_con_igv']

   def get_precio_con_igv(self, obj):
      return (obj.precio * Decimal('1.18')).quantize(
         Decimal('0.01'),
         rounding=ROUND_HALF_UP,
      )

   def validate(self, attrs):
      nombre = attrs.get('nombre', getattr(self.instance, 'nombre', ''))
      descripcion = attrs.get('descripcion', getattr(self.instance, 'descripcion', ''))
      precio = attrs.get('precio', getattr(self.instance, 'precio', None))
      stock = attrs.get('stock', getattr(self.instance, 'stock', None))

      if nombre and descripcion and nombre.strip().lower() == descripcion.strip().lower():
         raise serializers.ValidationError({
            'descripcion': 'La descripción debe aportar información distinta al nombre.'
         })

      if precio is not None and stock is not None and precio > 0 and stock < 0:
         raise serializers.ValidationError({
            'stock': 'El stock no puede ser negativo.'
         })

      return attrs

   def validate_precio(self, value):
      if value <= 0:
         raise serializers.ValidationError('El precio debe ser mayor que cero.')
      return value

   def validate_stock(self, value):
      if value < 0:
         raise serializers.ValidationError('Stock inválido.')
      return value
```

## ViewSet

### `productos/ViewSets.py`

```python
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, viewsets
from rest_framework.pagination import PageNumberPagination

from .models import Producto
from .Serializers import ProductoSerializer


class ProductoPagination(PageNumberPagination):
   page_size = 5
   page_size_query_param = 'page_size'
   max_page_size = 50


class ProductoViewSet(viewsets.ModelViewSet):
   queryset = Producto.objects.all()
   serializer_class = ProductoSerializer
   permission_classes = [permissions.AllowAny]
   pagination_class = ProductoPagination
   filter_backends = [
      DjangoFilterBackend,
      filters.SearchFilter,
      filters.OrderingFilter,
   ]
   filterset_fields = ['status', 'stock']
   search_fields = ['nombre', 'descripcion']
   ordering_fields = ['precio', 'created']
   ordering = ['-created']
```

Nota: el proyecto quedó configurado con `AllowAny` para que el POST no devuelva 403 por credenciales faltantes. Si quieres proteger escritura, vuelve a `IsAuthenticatedOrReadOnly` y autentica la request.

## Rutas

### `productos/Urls.py`

```python
from django.urls import include, path

from rest_framework.routers import DefaultRouter

from .ViewSets import ProductoViewSet


router = DefaultRouter()
router.trailing_slash = '/?'
router.register(r'productos', ProductoViewSet, basename='producto')

urlpatterns = [
   path('', include(router.urls)),
]
```

### `config/urls.py`

```python
from django.contrib import admin
from django.urls import include, path

from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
   path('admin/', admin.site.urls),
   path('api/', include('productos.Urls')),
   path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
   path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger'),
]
```

## Endpoints

Base URL local:

```text
http://127.0.0.1:8000
```

Endpoints principales:

- `GET /api/productos/`
- `POST /api/productos/`
- `GET /api/productos/{id}/`
- `PUT /api/productos/{id}/`
- `PATCH /api/productos/{id}/`
- `DELETE /api/productos/{id}/`
- `GET /api/schema/`
- `GET /api/docs/`

## Comandos Útiles

### Crear migraciones

```bash
python manage.py makemigrations
python manage.py migrate
```

### Verificar configuración

```bash
python manage.py check
```

### Ejecutar servidor

```bash
python manage.py runserver
```

### Ejecutar pruebas

```bash
python manage.py test productos
```

### Cargar productos de ejemplo

```bash
python manage.py shell
```

```python
from productos.models import Producto

Producto.objects.get_or_create(
   nombre='Teclado Mecánico',
   defaults={
      'descripcion': 'Teclado mecánico retroiluminado para trabajo y gaming',
      'precio': '120.00',
      'stock': 8,
      'status': Producto.Estado.ACTIVO,
   }
)
```

## Ejemplos de Consumo

### cURL - listar productos

```bash
curl http://127.0.0.1:8000/api/productos/
```

### cURL - filtrar y ordenar

```bash
curl "http://127.0.0.1:8000/api/productos/?status=activo&ordering=-created"
```

### cURL - crear producto

```bash
curl -X POST http://127.0.0.1:8000/api/productos/ \
  -H "Content-Type: application/json" \
  -d '{
   "nombre": "Teclado",
   "descripcion": "Mecánico",
   "precio": "120.00",
   "stock": 8,
   "status": "activo"
  }'
```

### Postman

1. Crear una request `GET` a `http://127.0.0.1:8000/api/productos/`.
2. Agregar query params como `status`, `stock`, `search`, `ordering` o `page`.
3. Para crear un producto, usar `POST` con body `raw` y formato `JSON`.
4. Si vuelves a exigir autenticación, agrega `Authorization` o sesión según el esquema elegido.

## Pruebas

### Archivo de pruebas

`productos/tests.py` cubre:

- listado paginado,
- filtrado por estado,
- búsqueda por nombre,
- creación autenticada,
- creación anónima,
- validación de nombre y descripción iguales.

### Ejecución puntual

```bash
python manage.py test productos.tests.ProductoApiTests.test_create_product_anonymous_user
```

### Ejecución completa

```bash
python manage.py test productos
```

## Validación del proyecto

Estado actual verificado:

- `python manage.py check`
- `python manage.py test productos`

## Resultado

El proyecto ya tiene una API REST funcional para productos con modelo, serialización, viewsets, rutas, filtros, paginación, documentación OpenAPI, ejemplos de consumo y pruebas. El documento deja los comandos y fragmentos clave para reproducir y entender la implementación.