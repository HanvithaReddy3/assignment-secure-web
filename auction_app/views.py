from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth.hashers import make_password
from auction_app.forms import signup
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.hashers import check_password
from .models import UserModel, ItemModel, BidModel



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

    
class adminView(View):
    @method_decorator(login_required)
    def get(self, request, *args, **kwargs):
        return render(request, template_name="admin_home.html")


class userView(View):
    @method_decorator(login_required)
    def get(self, request, *args, **kwargs):
        return render(request, template_name="user_home.html")


from django.db.models import Max


class adminAuctionsListView(View):
    @method_decorator(login_required)
    def get(self, request, *args, **kwargs):
        query = request.GET.get("query")
        if query:
            item_queryset = ItemModel.objects.filter(item_name__icontains=query).order_by('-id')
        else:
            item_queryset = ItemModel.objects.all().order_by('-id')

        item_list = []
        for obj in item_queryset:
            highest_bid = (BidModel.objects.filter(item_id=obj.id)
                           .aggregate(Max("bid_amount"))["bid_amount__max"])
            item_list.append({
                "id": obj.id,
                "item_name": obj.item_name,
                "item_image": obj.item_image,
                "item_start_price": obj.item_start_price,
                "auction_end_date": obj.auction_end_date,
                "highest_bid": highest_bid if highest_bid is not None else 0.00,
                "soldout_price": obj.soldout_price,
                "auction_start_date": obj.auction_start_date,
            })
        return render(request, "admin_auctions_list.html", {"item_list": item_list})