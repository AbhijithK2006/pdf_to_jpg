from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('pdf-to-jpg/', views.pdf_to_jpg_view, name='pdf_to_jpg'),
    path('merge/', views.merge_pdf_view, name='merge_pdf'),
    path('split/', views.split_pdf_view, name='split_pdf'),
    path('rotate/', views.rotate_pdf_view, name='rotate_pdf'),
    path('img-to-pdf/', views.img_to_pdf_view, name='img_to_pdf'),
]
