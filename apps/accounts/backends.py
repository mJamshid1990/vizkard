from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

from .utils import normalize_phone


class EmailOrPhoneBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        User = get_user_model()
        login = (username or kwargs.get(User.USERNAME_FIELD) or "").strip()
        if not login or password is None:
            return None

        if "@" in login:
            user = User.objects.filter(email__iexact=login).first()
        else:
            phone = normalize_phone(login)
            user = User.objects.filter(phone=phone).first() if phone else None

        if user is None:
            # foydalanuvchi topilmasa ham parol tekshirish vaqtini bir xil qiladi
            User().set_password(password)
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None