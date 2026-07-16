from django.contrib import admin
from django.urls import path
from .import views

urlpatterns=[
    path('',views.landing_page,name='landing_page'),
    path('admin_login/',views.admin_login,name='admin_login'),
    path('admin_dashboard/',views.admin_dashboard,name='admin_dashboard'),
    path('brand_login',views.brand_login,name='brand_login'),
    path('user_login/',views.user_login,name='user_login'),
    path('user_dashboard/',views.user_dashboard,name='user_dashboard'),
    path('user_register',views.user_register,name='user_register'),
    path('add_brand/',views.add_brand,name='add_brand'),
    path('brand_dashboard/',views.brand_dashboard,name='brand_dashboard'),
    path('delete_brand/<int:brand_id>/', views.delete_brand, name='delete_brand'),
    path('view_brand/', views.view_brand, name='view_brand'),
    path('edit_brand/<int:brand_id>/', views.edit_brand, name='edit_brand'),
    path('add_products/', views.add_products, name='add_products'),
    path('view_products/', views.view_products, name='view_products'),
    path('upload_barcode/', views.upload_barcode, name='upload_barcode'),
    path('add_to_cart/', views.add_to_cart, name='add_to_cart'),
    path('update-cart/<int:product_id>/', views.update_cart, name='update_cart'),  # Accept product_id
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('view_cart/', views.view_cart, name='view_cart'),
    path('order_details/', views.order_details, name='order_details'),
    path('order_confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('order/payment/<int:order_id>/', views.payment, name='payment'),
    path('view_payments/', views.view_payments, name='view_payments'),
    path('update_payment_status/<int:realId>/', views.update_payment_status, name='update_payment_status'),
    path('view_orders/', views.view_orders, name='view_orders'),
    path('view_order/', views.view_order, name='view_order'),
    path('logout/', views.logout, name='logout'),

]