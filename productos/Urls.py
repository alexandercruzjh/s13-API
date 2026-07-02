from django.urls import path,include

from rest_framework.routers import DefaultRouter

from .ViewSets import ProductoViewSet

router = DefaultRouter()
router.trailing_slash = '/?'

router.register(

    r'productos',

    ProductoViewSet,

    basename='producto'

)

urlpatterns = [

    path("",include(router.urls))

]