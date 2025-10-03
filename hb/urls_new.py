from django.conf.urls import patterns, url
from hb import views, views_data_display, views_data_entry,binary_log,daily_benchmark,view_rob,appo_me,export_into_excel_appo,invoice_details,views_login,edit_dht,client_mail_for_asr,create_cargo_heating_plan,kv,check_current_dht,create_chp_header,post_voyage_report,valid_voyage
from django.views.generic import RedirectView
from hb import views_intermediate
from hb import viewer
from hb import frm_chm
from hb.views_excel import rob_scanner,rob_upload_excel
from hb import hla_export
from hb import raise_factors
from hb import post_voyage_raise
from hb import upload_chp

urlpatterns = patterns('',
	url(r'^update_voyage/', views_data_display.update_voyage, name = 'update_voyage'),
	url(r'^set_optimum_plan/', views_data_display.set_optimum_plan, name = 'set_optimum_plan'),
	url(r'^show_hide_detail_plan/', views_data_display.show_hide_detail_plan, name = 'show_hide_detail_plan'),
)
