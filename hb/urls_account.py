from django.conf.urls import patterns, url
from django.views.generic import RedirectView
from hb import account_entry as tab

from hb import dht_route as dhr

urlpatterns = patterns('',
	url(r'^account_tab_entry', tab.account_tab_entry, name = 'account_tab_entry'),
	url(r'^get_tab_name', tab.get_tab_name, name = 'get_tab_name'),
	url(r'^accounting_tab', tab.accounting_tab, name = 'accounting_tab'),
	url(r'^get_client_name', tab.get_client_name, name = 'get_client_name'),

)
