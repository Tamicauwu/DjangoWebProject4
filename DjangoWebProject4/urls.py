"""
Definition of urls for Летний сад.
"""

from datetime import datetime
from django.urls import path, include
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from app import forms, views
from django.conf import settings
from django.conf.urls.static import static





urlpatterns = [
    # Главная страница
    path('', views.home, name='home'),

    # Страницы сайта
    path('catalog/', views.catalog, name='catalog'),
    path('catalog/<slug:category_slug>/', views.catalog, name='catalog_category'),
    path('contact/', views.contact, name='contact'),
    path('about/', views.about, name='about'),
    path('pool/', views.pool, name='pool'),
    path('registration/', views.registration, name='registration'),
    path('blog/', views.blog, name='blog'),
    path('blogpost/<int:parametr>/', views.blogpost, name='blogpost'),
    path('links/', views.links, name='links'),
    path('newpost/', views.newpost, name='newpost'),
    path('news/', views.news_list, name='news_list'),
    path('videopost/', views.videopost, name='videopost'),
   # Корзина и заказы
    path('cart/', views.cart_view, name='cart'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/decrease/<int:product_id>/', views.decrease_quantity, name='decrease_quantity'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),  # уже есть
    path('checkout/', views.checkout, name='checkout'),
    path('my_orders/', views.my_orders, name='my_orders'),
    path('manage_orders/', views.manage_orders, name='manage_orders'),
    path('manage_orders/update/<int:order_id>/', views.update_order_status, name='update_order_status'),
    path("orders/<int:order_id>/", views.order_details_manager, name="order_details_manager"),



    # Страница авторизации
    path(
        'login/',
        LoginView.as_view(
            template_name='app/login.html',
            authentication_form=forms.BootstrapAuthenticationForm,
            extra_context={
                'title': 'Вход в систему',
                'year': datetime.now().year,
            }
        ),
        name='login'
    ),

    # Выход
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),

    # Админка
    path('admin/', admin.site.urls),
    
]
# Статические и медиа-файлы
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
