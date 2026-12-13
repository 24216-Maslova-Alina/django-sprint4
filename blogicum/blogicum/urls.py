from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

from blog.views import RegistrationView
from django.conf import settings


urlpatterns = [
    path('auth/', include('django.contrib.auth.urls')),
    path(
        'auth/registration/',
        RegistrationView.as_view(),
        name='registration'
    ),
    path('admin/', admin.site.urls),
    path('pages/', include('pages.urls', namespace='pages')),
    # Можно лучше:
    # Объяснить, что чтобы случайно не затереть стандартные урлы - наши
    # нужно перенести в конец

    # Надо исправить:
    # Урлы приложения blog подключаются именно таким образом и никак иначе.
    path('', include('blog.urls', namespace='blog')),
]

handler404 = 'pages.views.error404'
handler500 = 'pages.views.error500'

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
