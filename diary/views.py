import logging


from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import connection
from django.shortcuts import get_object_or_404, redirect, render

from .models import Entry


# Create your views here.
logger = logging.getLogger("security")


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        if User.objects.filter(username=username).exists():
            messages.error(request, "username taken")
            return redirect("register")

        # FLAW 4: no password check at all, "1" works as a password
        # fix: run django's password validators first
        # try:
        #     validate_password(password, User(username=username))
        # except ValidationError as e:
        #     for msg in e.messages:
        #         messages.error(request, msg)
        #     return redirect("register")

        User.objects.create_user(username=username, password=password)
        messages.success(request, "account created, you can log in now")
        return redirect("login")

    return render(request, "diary/register.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("home")

        # FLAW 5: failed logins aren't logged anywhere
        # fix: log them so brute forcing can actually be noticed
        # logger.warning("failed login for %s from %s", username, request.META.get("REMOTE_ADDR"))

        messages.error(request, "wrong username or password")
        return redirect("login")

    return render(request, "diary/login.html")


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def home(request):
    if request.method == "POST":
        Entry.objects.create(owner=request.user, title=request.POST["title"], content=request.POST["content"])
        return redirect("home")

    entries = Entry.objects.filter(owner=request.user).order_by("-created")
    return render(request, "diary/home.html", {"entries": entries})


@login_required
def entry(request, entry_id):
    # FLAW 1: doesn't check who owns the entry, change the id in the url and you can read anyone's diary
    item = get_object_or_404(Entry, id=entry_id)
    # fix: only look in the logged in user's own entries
    # item = get_object_or_404(Entry, id=entry_id, owner=request.user)
    return render(request, "diary/entry.html", {"entry": item})


@login_required
def search(request):
    query = request.GET.get("q", "")

    # FLAW 3: search text goes straight into the sql -> sql injection
    cursor = connection.cursor()
    cursor.execute(f"SELECT id, title, content FROM diary_entry WHERE owner_id = {request.user.id} AND title LIKE '%{query}%'")
    results = cursor.fetchall()
    # fix: use the ORM instead, it handles the escaping
    # results = Entry.objects.filter(owner=request.user, title__icontains=query).values_list("id", "title", "content")

    return render(request, "diary/search.html", {"query": query, "results": results})
