from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TagViewSet, BookViewSet

router = DefaultRouter()
router.register(r'tags', TagViewSet)
router.register(r'books', BookViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
