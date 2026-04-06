from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.blog_index, name='blog'), 
    path('<int:pk>/', views.post_detail, name='post_detail'),
    path('info/', views.info, name='info'),
    path('contact/', views.contact, name = 'contact'),
    path('register/', views.register, name = 'register'),
    path('search/', views.search, name = 'search'),
    path('login/', auth_views.LoginView.as_view(template_name="page/login.html"), name='login'),
    # Đã sửa LoginView thành LogoutView
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('add_blog/', views.add_blog, name='add_blog'),
]