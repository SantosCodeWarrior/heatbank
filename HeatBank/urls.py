from django.conf.urls import patterns, include, url
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = patterns('',
    # Examples:
    # url(r'^$', 'hb.views_data_display.welcome', name='home'),
    url(r'^$', 'hb.views.login_user', name='login_user'),
    # url(r'^blog/', include('blog.urls')),
    url(r'^hb/', include('hb.urls')),
    url(r'^hb/', include('hb.urls_new')),
    url(r'^champ/', include('champ.urls')),
    url(r'^etherm/', include('etherm.urls')),
    url(r'^admin/', include(admin.site.urls)),
    url(r'^hb/', include('hb.urls_account')),
)+static(settings.STATIC_URL,document_root=settings.STATIC_ROOT)
