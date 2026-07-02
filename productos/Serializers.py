from decimal import Decimal, ROUND_HALF_UP

from rest_framework import serializers
from .models import Producto

class ProductoSerializer(serializers.HyperlinkedModelSerializer):

    created = serializers.ReadOnlyField()
    precio_con_igv = serializers.SerializerMethodField()

    class Meta:

        model = Producto

        fields = [

            "url",

            "id",

            "nombre",

            "descripcion",

            "precio",

            "status",

            "precio_con_igv",

            "stock",

            "created"

        ]

        read_only_fields = ["created", "precio_con_igv"]

    def get_precio_con_igv(self,obj):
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

    def validate_precio(self,value):

        if value <= 0:

            raise serializers.ValidationError(

                "El precio debe ser mayor que cero."

            )

        return value

    def validate_stock(self,value):

        if value < 0:

            raise serializers.ValidationError(

                "Stock inválido."

            )

        return value