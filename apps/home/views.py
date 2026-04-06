from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.http import HttpResponseRedirect, HttpResponse
from django.contrib import messages
from django.views import View
from .models import Post

def blog_index(request):

    danh_sach_bai_viet = Post.objects.all()

    context = {'posts': danh_sach_bai_viet}

    return render(request, 'blog/blog_index.html', context)

class UserEditView(View):
    def get(self, request):
        return HttpResponse("Đây là trang chỉnh sửa thông tin cá nhân (UserEditView).")

def Login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "Successfully Logged In")
            return HttpResponseRedirect("/") 
        else:
            messages.error(request, "Invalid Credentials")
        return render(request, 'page/login.html') 
    return render(request, "page/login.html")

def Logout(request):
    logout(request)
    messages.success(request, "Successfully logged out")
    return redirect('/login')

def error(request, exception=None):
    return HttpResponse("<h1>Trang bạn tìm kiếm không tồn tại hoặc hệ thống đang lỗi!</h1>")