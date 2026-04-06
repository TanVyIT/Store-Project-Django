from django.db import models
from django.conf import settings
from django.urls import reverse 
from django.contrib.auth.models import User

class Post(models.Model):
    title = models.CharField(max_length=100)
    body = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
    audio = models.FileField(upload_to='media/music', null = True)
    video = models.FileField(upload_to='media/video', null=True, blank=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    description = models.TextField()
    content = models.TextField()
    image = models.ImageField(null=True) # Đã xóa bớt 1 dòng bị lặp
    
    def get_absolute_url(self):
        return reverse('blog')
    
class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    # Tôi thêm body để bảng Comment có nơi lưu chữ, nếu không comment sẽ trống rỗng
    body = models.TextField(default="Bình luận")