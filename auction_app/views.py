from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth.hashers import make_password
from auction_app.forms import signup


class signupView(View):
    def get(self, request, *args, **kwargs):
        form = signup()
        return render(request, "signup.html", {"form": form})

    def post(self, request, *args, **kwargs):
        form = signup(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.password = make_password(form.cleaned_data["password"])
            user.save()
            return redirect("login_page")
        return render(request, "signup.html", {"form": form})