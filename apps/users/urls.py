from .views import logoutView, UserProfileView, UserRegistrationView, CustomTokenObtainPairView, AllUerProfilesView


from django.urls import path

urlpatterns = [
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('logout/', logoutView.as_view(), name='user-logout'),
    path('users/', AllUerProfilesView.as_view(), name='all_users')

]
