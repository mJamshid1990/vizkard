from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Region(models.Model):
    name = models.CharField("Nomi", max_length=100, unique=True)
    slug = models.SlugField("Slug", max_length=120, unique=True)

    class Meta:
        verbose_name = "Viloyat"
        verbose_name_plural = "Viloyatlar"
        ordering = ["name"]

    def __str__(self):
        return self.name

class District(models.Model):
    region = models.ForeignKey(
        Region,
        on_delete=models.PROTECT,
        related_name="districts",
        verbose_name="Viloyat",
    )
    name = models.CharField("Nomi", max_length=100)
    slug = models.SlugField("Slug", max_length=120)

    class Meta:
        verbose_name = "Tuman"
        verbose_name_plural = "Tumanlar"
        ordering = ["region__name", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["region", "name"],
                name="unique_district_name_per_region",
            ),
            models.UniqueConstraint(
                fields=["region", "slug"],
                name="unique_district_slug_per_region",
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.region.name})"

class Category(models.Model):
    name = models.CharField("Nomi", max_length=100, unique=True)
    slug = models.SlugField("Slug", max_length=120, unique=True)

    class Meta:
        verbose_name = "Soha"
        verbose_name_plural = "Sohalar"
        ordering = ["name"]

    def __str__(self):
        return self.name

class CardType(models.TextChoices):
    PERSON = "person", "Shaxs"
    COMPANY = "company", "Kompaniya"


class CardStatus(models.TextChoices):
    DRAFT = "draft", "Qoralama"
    MODERATION = "moderation", "Moderatsiyada"
    APPROVED = "approved", "Tasdiqlangan"
    REJECTED = "rejected", "Rad etilgan"


class CardTheme(models.TextChoices):
    BLUE = "blue", "Ko'k"
    GREEN = "green", "Yashil"
    DARK = "dark", "Qora"

class Card(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cards",
        verbose_name="Egasi",
    )
    card_type = models.CharField(
        "Turi", max_length=20, choices=CardType.choices, default=CardType.PERSON
    )
    name = models.CharField("Nomi", max_length=150)
    profession = models.CharField("Kasbi yoki yo'nalishi", max_length=150)
    short_description = models.CharField("Qisqa tavsif", max_length=160, blank=True)
    about = models.TextField("Haqida", blank=True)

    region = models.ForeignKey(
        Region, on_delete=models.PROTECT, related_name="cards", verbose_name="Viloyat"
    )
    district = models.ForeignKey(
        District, on_delete=models.PROTECT, related_name="cards", verbose_name="Tuman"
    )
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="cards", verbose_name="Soha"
    )

    slug = models.SlugField("Slug", max_length=160, unique=True)
    theme = models.CharField(
        "Dizayn", max_length=20, choices=CardTheme.choices, default=CardTheme.BLUE
    )
    status = models.CharField(
        "Holati", max_length=20, choices=CardStatus.choices, default=CardStatus.DRAFT
    )
    rejection_reason = models.TextField("Rad etish sababi", blank=True)
    is_featured = models.BooleanField("Tavsiya etilgan", default=False)
    views_count = models.PositiveIntegerField("Ko'rishlar soni", default=0)
    published_at = models.DateTimeField("Tasdiqlangan sana", null=True, blank=True)
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)
    updated_at = models.DateTimeField("Yangilangan", auto_now=True)

    class Meta:
        verbose_name = "Vizitka"
        verbose_name_plural = "Vizitkalar"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def clean(self):
        if self.region_id and self.district_id and self.district.region_id != self.region_id:
            raise ValidationError({"district": "Tanlangan tuman bu viloyatga tegishli emas."})

class CardContact(models.Model):
    card = models.OneToOneField(
        Card,
        on_delete=models.CASCADE,
        related_name="contact",
        verbose_name="Vizitka",
    )
    phone = models.CharField("Telefon", max_length=20, blank=True)
    email = models.EmailField("Email", blank=True)
    telegram = models.CharField("Telegram", max_length=64, blank=True)
    instagram = models.CharField("Instagram", max_length=64, blank=True)
    youtube = models.CharField("YouTube", max_length=100, blank=True)
    website = models.URLField("Veb-sayt", blank=True)
    address = models.CharField("Manzil", max_length=255, blank=True)

    class Meta:
        verbose_name = "Aloqa ma'lumoti"
        verbose_name_plural = "Aloqa ma'lumotlari"

    def __str__(self):
        return f"Aloqa: {self.card.name}"


class CardService(models.Model):
    card = models.ForeignKey(
        Card,
        on_delete=models.CASCADE,
        related_name="services",
        verbose_name="Vizitka",
    )
    title = models.CharField("Xizmat nomi", max_length=150)
    order = models.PositiveSmallIntegerField("Tartib raqami", default=0)

    class Meta:
        verbose_name = "Xizmat"
        verbose_name_plural = "Xizmatlar"
        ordering = ["order", "id"]

    def __str__(self):
        return self.title