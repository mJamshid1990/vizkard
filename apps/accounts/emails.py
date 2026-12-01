from django.core import signing
from django.core.mail import send_mail
from django.urls import reverse

SALT = "email-verify"
MAX_AGE = 60 * 60 * 24 * 3  # 3 kun


def make_verification_token(user):
    return signing.dumps({"uid": user.pk, "email": user.email}, salt=SALT)


def read_verification_token(token):
    try:
        return signing.loads(token, salt=SALT, max_age=MAX_AGE)
    except signing.BadSignature:
        return None


def send_verification_email(request, user):
    token = make_verification_token(user)
    link = request.build_absolute_uri(reverse("pages:verify_email", args=[token]))
    send_mail(
        subject="Vizkard.uz: emailingizni tasdiqlang",
        message=(
            f"Salom, {user.first_name}!\n\n"
            "Emailingizni tasdiqlash uchun quyidagi havolani oching:\n"
            f"{link}\n\n"
            "Havola 3 kun amal qiladi. Agar siz ro'yxatdan o'tmagan bo'lsangiz, "
            "bu xatni e'tiborsiz qoldiring.\n\n"
            "Vizkard.uz"
        ),
        from_email=None,
        recipient_list=[user.email],
    )