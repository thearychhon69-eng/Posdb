from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

# ១. បន្ថែមការ import ពីរបន្ទាត់នេះ (ចាំបាច់បំផុត)
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('',          RedirectView.as_view(url='/accounts/login/'), name='home'),  # / → login page
    path('admin/',    admin.site.urls),
    path('sales/',    include('sales.urls')),
    path('accounts/', include('django.contrib.auth.urls')),  # login, logout, password change
]

# ២. បន្ថែមជួរកូដខាងក្រោមនេះ នៅខាងក្រៅ urlpatterns
# វាមានតួនាទីប្រាប់ Django ឱ្យបង្ហាញ File រូបភាពចេញពី Folder Media
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)