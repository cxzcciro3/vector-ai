from django.urls import path
from .views import IndexView, SearchView, DocumentView

urlpatterns = [
    path('index', IndexView.as_view(), name='vector-index'),
    path('search', SearchView.as_view(), name='vector-search'),
    path('document/<str:document_id>', DocumentView.as_view(), name='vector-document'),
]
