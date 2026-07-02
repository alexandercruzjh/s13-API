from django.contrib import admin

from .models import Producto


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
	list_display = ('nombre', 'precio', 'stock', 'status', 'created')
	list_filter = ('status', 'created')
	search_fields = ('nombre', 'descripcion')
	ordering = ('-created',)
