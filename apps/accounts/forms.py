from django import forms
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import authenticate

from .models import User
from .utils import normalize_phone


class RegisterForm(forms.Form):
    first_name = forms.CharField(
        max_length=100,
        error_messages={"required": "Ismingizni kiriting"},
    )
    phone = forms.CharField(
        max_length=30,
        error_messages={"required": "Telefon raqamini kiriting"},
    )
    email = forms.EmailField(
        error_messages={
            "required": "Emailni kiriting",
            "invalid": "Email noto'g'ri yozilgan",
        },
    )
    password1 = forms.CharField(
        strip=False,
        error_messages={"required": "Parol kiriting"},
    )
    password2 = forms.CharField(
        strip=False,
        error_messages={"required": "Parolni takrorlang"},
    )
    agree = forms.BooleanField(
        error_messages={"required": "Davom etish uchun shartlarga rozilik bering"},
    )

    def clean_phone(self):
        phone = normalize_phone(self.cleaned_data["phone"])
        if phone is None:
            raise forms.ValidationError(
                "Telefon raqamini +998 90 123 45 67 ko'rinishida kiriting"
            )
        if User.objects.filter(phone=phone).exists():
            raise forms.ValidationError("Bu telefon raqami allaqachon ro'yxatdan o'tgan")
        return phone

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Bu email allaqachon ro'yxatdan o'tgan")
        return email

    def clean(self):
        cleaned = super().clean()
        password1 = cleaned.get("password1")
        password2 = cleaned.get("password2")
        if password1 and password2 and password1 != password2:
            self.add_error("password2", "Parollar bir xil emas")
        elif password1:
            user = User(
                first_name=cleaned.get("first_name", ""),
                email=cleaned.get("email", ""),
            )
            try:
                validate_password(password1, user)
            except forms.ValidationError as error:
                self.add_error("password1", error)
        return cleaned

    def save(self):
        data = self.cleaned_data
        return User.objects.create_user(
            email=data["email"],
            password=data["password1"],
            first_name=data["first_name"],
            phone=data["phone"],
        )


class LoginForm(forms.Form):
    login = forms.CharField(
        error_messages={"required": "Telefon raqami yoki emailni kiriting"},
    )
    password = forms.CharField(
        strip=False,
        error_messages={"required": "Parolni kiriting"},
    )
    remember = forms.BooleanField(required=False)

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request
        self.user = None

    def clean(self):
        cleaned = super().clean()
        login = cleaned.get("login")
        password = cleaned.get("password")
        if login and password:
            self.user = authenticate(self.request, username=login, password=password)
            if self.user is None:
                raise forms.ValidationError("Login yoki parol noto'g'ri")
        return cleaned