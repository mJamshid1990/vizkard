from django.contrib.auth import login, logout
from django.shortcuts import get_object_or_404, redirect, render
from django.core.paginator import Paginator
from apps.accounts.forms import LoginForm, RegisterForm
from django.views.decorators.http import require_POST

from apps.accounts.forms import RegisterForm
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
    if request.user.is_authenticated:
        return redirect("pages:home")

    if request.method == "POST":
        form = LoginForm(request.POST, request=request)
        if form.is_valid():
            login(request, form.user)
            if not form.cleaned_data["remember"]:
                request.session.set_expiry(0)
            return redirect("pages:home")
    else:
        form = LoginForm()

    return render(request, "pages/login.html", {"form": form})

def register_page(request):
    if request.user.is_authenticated:
        return redirect("pages:home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("pages:home")
    else:
        form = RegisterForm()

    return render(request, "pages/register.html", {"form": form})

def about_page(request):
    return render(request, "pages/about.html")

def contact_page(request):
    return render(request, "pages/contact.html")

@require_POST
def logout_page(request):
    logout(request)
    return redirect("pages:home")