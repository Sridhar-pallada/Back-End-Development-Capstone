from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse

from concert.forms import LoginForm, SignUpForm
from concert.models import Concert, ConcertAttending

import requests as req


SONGS_API = (
    "https://raw.githubusercontent.com/captainfedoraskillup/"
    "private-get-songs/main/backend/data/songs.json"
)

PHOTOS_API = (
    "https://raw.githubusercontent.com/captainfedoraskillup/"
    "private-get-pictures/main/backend/data/pictures.json"
)


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse("login"))
    else:
        form = SignUpForm()

    return render(request, "signup.html", {"form": form})


def index(request):
    return render(request, "index.html")


def songs(request):
    response = req.get(SONGS_API, timeout=15)
    response.raise_for_status()
    songs_data = response.json()

    return render(request, "songs.html", {"songs": songs_data})


def photos(request):
    response = req.get(PHOTOS_API, timeout=15)
    response.raise_for_status()
    photos_data = response.json()

    return render(request, "photos.html", {"photos": photos_data})


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return HttpResponseRedirect(reverse("index"))
    else:
        form = LoginForm(request)

    return render(request, "login.html", {"form": form})


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def concerts(request):
    concert_list = Concert.objects.all()
    concert_data = []

    for concert in concert_list:
        status = "-"
        if request.user.is_authenticated:
            attendee = concert.attendee.filter(user=request.user).first()
            if attendee:
                status = attendee.attending

        concert_data.append({
            "concert": concert,
            "status": status
        })

    return render(request, "concerts.html", {"concerts": concert_data})


def concert_detail(request, id):
    if request.user.is_authenticated:
        obj = get_object_or_404(Concert, pk=id)
        attendee = obj.attendee.filter(user=request.user).first()
        status = attendee.attending if attendee else "-"

        return render(
            request,
            "concert_detail.html",
            {
                "concert_details": obj,
                "status": status,
                "attending_choices": ConcertAttending.AttendingChoices.choices,
            },
        )

    return HttpResponseRedirect(reverse("login"))


def concert_attendee(request):
    if request.user.is_authenticated:
        if request.method == "POST":
            concert_id = request.POST.get("concert_id")
            attendee_status = request.POST.get("attendee_choice")

            valid_choices = [
                choice[0]
                for choice in ConcertAttending.AttendingChoices.choices
            ]

            if attendee_status in valid_choices:
                concert = get_object_or_404(Concert, pk=concert_id)

                attendee, created = ConcertAttending.objects.get_or_create(
                    concert=concert,
                    user=request.user,
                    defaults={"attending": attendee_status},
                )

                if not created:
                    attendee.attending = attendee_status
                    attendee.save()

        return HttpResponseRedirect(reverse("concerts"))

    return HttpResponseRedirect(reverse("index"))
