"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from auto import views
from auto.views import index

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name='index'),

    path('auto/', include('auto.urls')),
    path('auto/cars/<int:car_id>/', views.car_detail, name='car_detail'),
    path('auto/brands', views.all_brands,name="allBrands"),
    path('auto/searchResults/',views.search_results,name="search"),
    path('auto/favorites/', views.favorites_page, name='favorites'),
    path('auto/sellCar/', views.sell_car,name="sellCar"),

    path('auto/login',views.login_page, name='login'),
    path('auto/register',views.register_page, name='register'),
    path('auto/profile/', views.profile, name='profile'),
    path('auto/logout', views.logout, name="logout"),

    path('auto/addCar/', views.add_car, name="addCar"),
    path("auto/editCar/<int:car_id>/", views.sell_car, name="editCar"),

    path('auto/adminPanel/', views.adminPanel, name="admin"),
    path('auto/admin/addBrand', views.admin_brand, name="admin_brand"),
    path('auto/admin/editUser/<int:user_id>/', views.profile, name='editUser'),

    path('accounts/', include('allauth.urls')),

    path("auto/checkPurchase/", views.confirmPurchase, name='purchase'),
]
