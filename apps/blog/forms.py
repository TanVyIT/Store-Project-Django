from django import forms 
import re 
from django.contrib.auth.models import User

class RegistrationForm(forms.Form):
    username = forms.CharField(label='Tài khoản')
    email = forms.EmailField(label='Email')
    password1 = forms.CharField(label='Mật khẩu', widget = forms.PasswordInput())
    password2 = forms.CharField(label='Mật khẩu', widget = forms.PasswordInput())

    # Phải đổi tên thành clean_password2 thì Django mới nhận diện được
    def clean_password2(self):
        if 'password1' in self.cleaned_data:
            password1 = self.cleaned_data['password1']
            password2 = self.cleaned_data['password2']
            if password1 == password2 and password1: 
                return password2
        raise forms.ValidationError("Mật khẩu không khớp hoặc không hợp lệ")
    
    def clean_username(self):
        username = self.cleaned_data['username']
        if not re.search(r'^\w+$', username):
            raise forms.ValidationError("Tên tài khoản có kí tự đặt biệt")
        try:
            User.objects.get(username=username)
        except User.DoesNotExist:
            return username
        raise forms.ValidationError("Tài khoản đã tồn tại")
    
    def save(self):
        # Đã sửa lỗi chính tả clean_data thành cleaned_data
        User.objects.create_user(
            username=self.cleaned_data['username'], 
            email=self.cleaned_data['email'], 
            password=self.cleaned_data['password1']
        )