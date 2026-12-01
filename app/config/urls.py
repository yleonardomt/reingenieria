from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path,include
urlpatterns=[path('admin/',admin.site.urls),path('login/',auth.LoginView.as_view(template_name='gestion/login.html')),path('logout/',auth.LogoutView.as_view(next_page='/login/')),path('',include('gestion.urls'))]
