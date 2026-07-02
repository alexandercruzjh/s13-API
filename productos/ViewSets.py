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

    filterset_fields = [

        'status',
        'stock',

    ]

    search_fields = [

        "nombre",

        "descripcion"

    ]

    ordering_fields = [

        'precio',

        'created'

    ]

    ordering = ['-created']