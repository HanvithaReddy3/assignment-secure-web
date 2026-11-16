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


from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.hashers import check_password
from .models import UserModel


class loginView(View):
    def get(self, request, *args, **kwargs):
        return render(request, "login.html")

    def post(self, request, *args, **kwargs):
        username = request.POST.get("username")
        password = request.POST.get("password")

        try:
            user_obj = UserModel.objects.get(username=username)
            if check_password(password, user_obj.password):
                login(request, user_obj)
                if user_obj.is_staff:
                    return redirect("admin_auctions_list")
                return redirect("user_auctions_list")
            else:
                raise UserModel.DoesNotExist
        except UserModel.DoesNotExist:
            return render(request, "login.html", {"error": "Invalid Credentials"})


class logoutView(View):
    def get(self, request, *args, **kwargs):
        logout(request)
        return redirect("login_page")