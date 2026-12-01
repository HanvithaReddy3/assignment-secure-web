# myapp/urls.py

from django.urls import path
from . import views
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [

    path('signup/',views.signupView.as_view(), name="signup_page"),
    path('login/',views.loginView.as_view(), name="login_page"),
    path('logout/',views.logoutView.as_view(), name="logout_page"),
    path('admin_home/',views.adminView.as_view(), name="admin_home"),
    path('user_home/',views.userView.as_view(), name="user_home"),
    path('',views.loginView.as_view(), name="login_page"),

    path('auctions_list/',views.adminAuctionsListView.as_view(), name="admin_auctions_list"),
    path('add_item/',views.adminAddItemView.as_view(), name="admin_add_item"),
    path('add_item/<int:item_id>/', views.adminAddItemView.as_view(), name='admin_add_item_with_id'),


    path('all_auctions/',views.userAuctionsListView.as_view(), name="user_auctions_list"),
    path('all_auctions_bid/<int:item_id>/',views.userAuctionsListView.as_view(), name="user_auctions_bid"),
    path('bid/<int:item_id>/',views.userBidView.as_view(), name="user_bid"),
    path('add_credits/',views.userAddCreditsView.as_view(), name="user_add_credits"),
    path('user_all_bids/',views.userOwnBidsView.as_view(), name="user_all_bids"),



]+ static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

