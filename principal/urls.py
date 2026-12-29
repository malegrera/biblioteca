from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.views.generic import TemplateView

urlpatterns = [
    path("catalogo/", views.catalogo, name="catalogo"),
    path("libros/<int:libro_id>/", views.detalle_libro, name="detalle_libro"),
    path(
    "login/",
    auth_views.LoginView.as_view(template_name="login.html"),
    name="login"
    ),
    path(
    "logout/",
    auth_views.LogoutView.as_view(next_page="inicio"),
    name="logout"
    ),
    path(
        "cambiar-password/",
        auth_views.PasswordChangeView.as_view(
            template_name="password_change_form.html"
        ),
        name="password_change"
    ),
    path(
        "cambiar-password/confirmacion/",
        auth_views.PasswordChangeDoneView.as_view(
            template_name="password_change_done.html"
        ),
        name="password_change_done"
    ),
    path("mis-prestamos/", views.mis_prestamos, name="mis_prestamos"),
    path(
        "aviso-legal/",
        TemplateView.as_view(template_name="aviso_legal.html"),
        name="aviso_legal"
    ),
    path(
        "privacidad/",
        TemplateView.as_view(template_name="privacidad.html"),
        name="privacidad"
    ),
    path(
        "accesibilidad/",
        TemplateView.as_view(template_name="accesibilidad.html"),
        name="accesibilidad"
    ),
    path(
        "cookies/",
        TemplateView.as_view(template_name="cookies.html"),
        name="cookies"
    ),
    path(
    "api/libros/",
    views.LibroListAPIView.as_view(),
    name="api_libros"
    ),
    path("api/libros/<int:pk>/", views.LibroDetailAPIView.as_view(), name="api_detalle_libro"),
]