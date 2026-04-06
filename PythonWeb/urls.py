from django.urls import path, include
from django.contrib import admin
from django.conf.urls.static import static
from django.conf import settings
# from blog import views as blog_views
# from django.conf.urls import handler404, handler500
from store import views

urlpatterns = [
    path('admin/', admin.site.urls),
    # path('', include('blog.urls')),
    # path('blog/', include('blog.urls')),
    path('accounts/', include('allauth.urls')),
    path('', views.home, name='home'),
    path('profile/', views.profile, name='profile'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('decrease-cart/<int:product_id>/', views.decrease_cart, name='decrease_cart'),
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('payment-return/', views.payment_return, name='payment_return'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# handler404 = 'home.views.error'
# handler500 = 'home.views.error'   