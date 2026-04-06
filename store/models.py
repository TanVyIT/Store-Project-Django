from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Tên danh mục")

    def __str__(self):
        return self.name

    
class Product(models.Model):
    name = models.CharField(max_length=255, verbose_name="Tên sản phẩm")
    description = models.TextField(blank=True, null=True, verbose_name="Mô tả chi tiết")
   
    price = models.IntegerField(verbose_name="Giá bán (VNĐ)") 
   
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name="Hình ảnh")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày thêm")

    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Danh mục")

    
    def __str__(self):
        return self.name
    
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True, null=True, verbose_name="Số điện thoại")
    address = models.TextField(blank=True, null=True, verbose_name="Địa chỉ")

    def __str__(self):
        return f'Hồ sơ của {self.user.username}'

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
       
        UserProfile.objects.create(user=instance)
    else:
       
        UserProfile.objects.get_or_create(user=instance)
        instance.userprofile.save()

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True) 
    customer_name = models.CharField(max_length=200, null=True) 
    date_ordered = models.DateTimeField(auto_now_add=True) 
    is_paid = models.BooleanField(default=False) 
    transaction_id = models.CharField(max_length=100, null=True) 
    total_price = models.FloatField(default=0) 

    def __str__(self):
        return f"Đơn hàng {self.id} - {self.customer_name}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True) 
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True) 
    quantity = models.IntegerField(default=0, null=True, blank=True) 
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"