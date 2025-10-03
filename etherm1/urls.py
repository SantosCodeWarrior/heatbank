from django.conf.urls import patterns, url
from etherm.views import views, views_get_data, views_handlers, views_manual_etherm, views_test_etherm
from etherm.views import views_heat_schedule
from django.views.generic import RedirectView
from etherm import views_logins
from etherm.ethermAI_v2.commons import simulate_hlfw as hw

urlpatterns = patterns('',

	url(r'^welcome/', views.welcome, name = 'welcome'),
	url(r'^select_voyage/', views.select_voyage, name = 'select_voyage'),
	url(r'^voyage_handler/', views_handlers.voyage_handler, name = 'voyage_handler'),
	url(r'^comparator/', views.comparator, name = 'comparator'),
	url(r'^thermorator/(?P<num>[0-9]+)/$', views.thermorator, name = 'thermorator'),
	url(r'^detail_plan/(?P<num>[0-9]+)/(?P<plan_type>[\w\-]+)/$', views.detail_plan, name = 'detail_plan'),

	url(r'^manual_etherm/', views_manual_etherm.manual_etherm, name = 'manual_etherm'),
	url(r'^get_ir/', views_get_data.get_ir, name = 'get_ir'),
	url(r'^get_dht/', views_get_data.get_dht, name = 'get_dht'),
	url(r'^route_entry/', views.route_entry, name = 'route_entry'),
	url(r'^view_route/', views.view_route, name = 'view_route'),
	url(r'^submit_json_route/', views_handlers.submit_json_route, name = 'submit_json_route'),
	url(r'^submit_route_through_api/', views_handlers.submit_route_through_api, name = 'submit_route_through_api'),
	url(r'^submit_weather_through_api/', views_handlers.submit_weather_through_api, name = 'submit_weather_through_api'),
	url(r'^get_weather/', views_handlers.get_weather, name = 'get_weather'),
	url(r'^get_weather_details/', views_get_data.get_weather_details, name = 'get_weather_details'),
	url(r'^get_simulation_format/', views_manual_etherm.get_simulation_format, name = 'get_simulation_format'),
	url(r'^get_route/', views.get_auto_route, name = 'get_route'),
	url(r'^simulate_plan/', views_manual_etherm.simulate_plan, name = 'simulate_plan'),
	url(r'^get_foc/', views_manual_etherm.get_foc, name = 'get_foc'),
	url(r'^view_comparator/', views.view_comparator, name = 'view_comparator'),

	url(r'^get_plan/', views_heat_schedule.make_heat_schedules, name = 'get_plan'),
	url(r'^get_detailed_plan/', views_heat_schedule.get_detailed_plan, name = 'get_detailed_plan'),
	url(r'^save_detailed_chp/', views_heat_schedule.save_detailed_chp, name = 'save_detailed_chp'),
	url(r'^validate_voyage/', views.validate_voyage, name = 'validate_voyage'),
	url(r'^get_stowage_data/', views.get_stowage_data, name = 'get_stowage_data'),
	# url(r'^find_constant/', views_get_data.find_constant, name = 'find_constant'),
	url(r'^tester/', views_test_etherm.get_dht_data_from_hla, name = 'tester'),
	# url(r'^find_constant/', views_get_data.find_constant, name = 'find_constant'),
	url(r'^tester/', views_test_etherm.get_dht_data_from_hla, name = 'tester'),
	url(r'^save_chp_details/', views_manual_etherm.save_chp_details, name = 'save_chp_details'),
	url(r'^export_chp_details/', views_manual_etherm.export_chp_details, name = 'export_chp_details'),
	url(r'^download_export/', views_manual_etherm.download_export, name = 'download_export'),
	url(r'^upload', views_handlers.weather_doc, name = 'upload'),
	url(r'^data_train', views_handlers.press_train_data, name = 'data_train'),
	url(r'^heat_foc_train', views_handlers.heat_foc_train, name = 'heat_foc_train'),
	url(r'^get_user_defined_chp/', views.get_user_defined_chp, name = 'get_user_defined_chp'),

	url(r'^user_login', views_logins.user_login, name = 'user_login'),
	url(r'^user_logout', views_logins.user_logout, name = 'user_logout'),
	url(r'^user_entry', views_logins.user_entry, name = 'user_entry'),
	# url(r'^usertype_selecthandler', views_data_entry.usertype_selecthandler, name = 'usertype_selecthandler'),
	url(r'^delete_ullage_log', views_handlers.delete_ullage_log, name = 'delete_ullage_log'),
    url(r'^get_notify', hw.get_notify, name = 'get_notify'),

)
