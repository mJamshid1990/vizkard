from django.shortcuts import get_object_or_404, render
from django.core.paginator import Paginator

from apps.catalog.models import Card, CardStatus


def home(request):
    featured = (
        Card.objects.filter(status=CardStatus.APPROVED, is_featured=True)
        .select_related("region", "district")
        .order_by("?")[:9]
    )
    return render(request, "pages/home.html", {"cards": featured})


def catalog(request):
    cards = Card.objects.filter(status=CardStatus.APPROVED).select_related(
        "region", "district"
    )
    paginator = Paginator(cards, 6)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "pages/catalog.html",
        {"page_obj": page_obj, "total": paginator.count},
    )

def card_detail(request, slug):
    card = get_object_or_404(
        Card.objects.select_related("region", "district", "category", "contact")
        .prefetch_related("services"),
        slug=slug,
        status=CardStatus.APPROVED,
    )
    return render(request, "pages/card_detail.html", {"card": card})


def login_page(request):
    return render(request, "pages/login.html")

def register_page(request):
    return render(request, "pages/register.html")

def about_page(request):
    return render(request, "pages/about.html")

def contact_page(request):
    return render(request, "pages/contact.html")