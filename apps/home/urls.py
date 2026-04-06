from django.urls import path
from . import views

# Bắt buộc phải có biến urlpatterns này (chú ý chữ 's' ở cuối)
urlpatterns = [
    # Đường dẫn trang chủ
    path('', views.index, name='home'),
    path('infor/', views.thong_tin, name='infor'), 
    
    # Tiện tay thêm luôn cho 2 cái bên dưới kẻo lát nữa nó lại báo lỗi tiếp
    path('blog/', views.bai_viet, name='blog'),
    path('contact/', views.lien_he, name='contact'),
]