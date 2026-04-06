from django.contrib import admin
from .models import Comment, Post

class CommentInline(admin.TabularInline):
    model = Comment
    
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'date', 'author', 'description', 'content', 'image', 'audio', 'video']
    list_filter = ['date']
    search_fields = ['title']
    inlines = [CommentInline]

admin.site.register(Post, PostAdmin)
