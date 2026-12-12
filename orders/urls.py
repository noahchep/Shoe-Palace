from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.cart_detail, name='detail'),
    path('add/', views.add_to_cart, name='add'),
    path('remove/<int:size_id>/', views.remove_from_cart, name='remove'),
    path('checkout/', views.checkout, name='checkout'),
    path('pay/<int:order_id>/', views.pay, name='pay'),
    path('pay/<int:order_id>/status/', views.payment_status, name='status'),
    path('payment/callback/', views.payment_callback, name='callback'),
   path('receipt/<int:order_id>/', views.receipt, name='receipt'),

]