from django.shortcuts import render, redirect # Đã thêm redirect
from .models import Post 
from .forms import RegistrationForm
from django.http import HttpResponse

def blog_index(request):
    danh_sach_bai_viet = Post.objects.all() 
    context = {'posts': danh_sach_bai_viet}
    return render(request, 'blog/blog_index.html', context)

def post_detail(request, pk):
    post = Post.objects.get(id=pk)
    return render(request, 'blog/post_detail.html', {'post': post})

def register(req):
    form = RegistrationForm()
    if req.method == 'POST':
        form = RegistrationForm(req.POST)
        if form.is_valid():
            form.save()
            # Đã sửa thành redirect để chuyển trang
            return redirect('/')
        
    return render(req, 'page/register.html', {'form': form})

def info(request):
    return render(request, 'page/info.html')

def contact(request):
    return render(request, 'page/contact.html')

def search(request):
    return render(request, 'page/search.html')
def add_blog(request):
    if request.method == "POST":
        title = request.POST.get('title')
        content = request.POST.get('content')

        # validate cơ bản
        if not title or not content:
            return render(request, 'page/add_blog.html', {
                'error': 'Vui lòng nhập đầy đủ tiêu đề và nội dung'
            })

        post = Post(title=title, content=content)

        # nếu có đăng nhập thì gán author
        if request.user.is_authenticated:
            post.author = request.user

        post.save()

        return redirect('blog')  # hoặc 'blog_index' tùy bạn đặt tên url

    return render(request, 'page/add_blog.html')