from django.conf.urls import patterns, url
from champ import views,views_login,views_data_entry,view_upload_chp,upload_sql_file,sql_upload_karna_hai,admin,view_overall,daily_benchmark,view_apportion,export_into_excel_appo,create_cargo_heating_plan,change_password,post_voyage_report,export_all,log,admin_header,all_report
from django.views.generic import RedirectView
from champ import views_intermediate,views_api

urlpatterns = patterns('',
	url(r'^get_voyage_data/', views_api.get_voyage_data, name = 'get_voyage_data'),
	
)
