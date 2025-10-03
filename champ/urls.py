from django.conf.urls import patterns, url
from champ import views
from champ import views_login,views_data_entry,view_upload_chp,upload_sql_file,sql_upload_karna_hai,admin,view_overall,daily_benchmark,view_apportion,export_into_excel_appo,create_cargo_heating_plan,change_password,post_voyage_report,export_all,log,admin_header,all_report
from django.views.generic import RedirectView
from champ import views_intermediate
from champ import master_figure
from champ import etherms

urlpatterns = patterns('',
	url(r'^current_voyage/', views.current_voyage, name = 'current_voyage'),
	url(r'^view_hla/', views.view_hla, name = 'view_hla'),
	url(r'^view_asr/', views.view_asr, name = 'view_asr'),
	url(r'^view_base_asr/', views.view_base_asr, name = 'view_base_asr'),
	url(r'^master_report/', views.master_report, name = 'master_report'),
	url(r'^master_data/', views.master_data, name = 'master_data'),
	url(r'^completed_voyages/', views.completed_voyages, name = 'completed_voyages'),
	url(r'^bct/', views.bct, name = 'bct'),
	url(r'^calc_bct/', views.calc_bct, name = 'calc_bct'),
	url(r'^filter/', views.filter, name = 'filter'),
	url(r'^list', views.list, name = 'list'),
	url(r'^$', RedirectView.as_view(url='list')),
	url(r'^View_Report', views.View_Report, name = 'View_Report'),
	url(r'^login', views.login_user, name = 'login_user'),
	url(r'^pool_selecthandler_ir/', views.pool_selecthandler_ir, name = 'pool_selecthandler_ir'),
	url(r'^user_login', views_login.user_login, name = 'user_login'),
	url(r'^user_logout', views_login.user_logout, name = 'user_logout'),
	url(r'^user_entry', views_login.user_entry, name = 'user_entry'),
	url(r'^usertype_selecthandler', views_data_entry.usertype_selecthandler, name = 'usertype_selecthandler'),
	url(r'^save_user', views_data_entry.save_user, name = 'save_user'),
	url(r'^PV_View/', views.PV_View, name = 'PV_View'),
	url(r'^CHPlist', view_upload_chp.CHPlist, name = 'CHPlist'),
	url(r'^$', RedirectView.as_view(url='CHPlist')),
	url(r'^voyage_selecthandler/', view_upload_chp.voyage_selecthandler, name = 'voyage_selecthandler'),
	url(r'^submit_feedback', views_login.submit_feedback, name = 'submit_feedback'),
	url(r'^imp_backup',views.dwnld),
	url(r'^imp_data',views.backup,name="imp_data"),
	url(r'^upload_sql_file',upload_sql_file.upload_sql_file,name="upload_sql_file"),

	url(r'^sql_upload_karna_hai',sql_upload_karna_hai.sql_upload_karna_hai,name="sql_upload_karna_hai"),
	#url(r'^submit_sql_file',sql_upload_karna_hai.submit_sql_file,name="submit_sql_file"),
	url(r'^upload_log_file',sql_upload_karna_hai.upload_log_file,name="upload_log_file"),

	url(r'^view_admin',views.view_admin,name="view_admin"),
	url(r'^view_feedback',views.view_feedback,name="view_feedback"),
	url(r'^pi_doc',views.pi_doc,name="pi_doc"),

	url(r'^old_chp_delete',view_upload_chp.old_chp_delete,name="old_chp_delete"),
	url(r'^view_chp_upload_log',view_upload_chp.view_chp_upload_log,name="view_chp_upload_log"),

	############################################-ADMIN-###########################################################
	url(r'^view_current_vessel',admin.view_current_vessel,name="view_current_vessel"),
	url(r'^admin_view_asr',admin.admin_view_asr,name="admin_view_asr"),
	url(r'^admin_view_base_asr',admin.admin_view_base_asr,name="admin_view_base_asr"),
	url(r'^admin_completed_voyages',admin.admin_completed_voyages,name="admin_completed_voyages"),
	url(r'^admin_master_report',admin.admin_master_report,name="admin_master_report"),
	url(r'^admin_master_data/', admin.admin_master_data, name = 'admin_master_data'),
	url(r'^admin_filter/', admin.admin_filter, name = 'admin_filter'),
	url(r'^admin_View_Report/', admin.admin_View_Report, name = 'admin_View_Report'),
	url(r'^admin_view_feedback',admin.admin_view_feedback,name="admin_view_feedback"),
	# url(r'^view_hla',admin.view_hla,name="view_hla"),
	url(r'^delete_purana_uploaded_chp',admin.delete_purana_uploaded_chp,name="delete_purana_uploaded_chp"),
    url(r'^view_password/', admin.view_password, name = 'view_password'),
    url(r'^view_annual_upload_log/', admin.view_annual_upload_log, name = 'view_annual_upload_log'),
	########################################Grade###############################
	url(r'^gradewise_graph',view_overall.gradewise_graph,name="gradewise_graph"),
	url(r'^get_cargo_details',view_overall.get_cargo_details,name="get_cargo_details"),
	url(r'^port_details',view_overall.port_details,name="port_details"),
	url(r'^get_port_details',view_overall.get_port_details,name="get_port_details"),
	url(r'^write_json_data',view_overall.write_json_data,name="write_json_data"),
	url(r'^read_json_data',view_overall.read_json_data,name="read_json_data"),
	url(r'^admin_login_log', admin.admin_login_log, name = 'admin_login_log'),
	url(r'^get_user_ip', views_login.get_user_ip, name = 'get_user_ip'),

	url(r'^get_vm_details',view_overall.get_vm_details,name="get_vm_details"),
	url(r'^get_ship_details',view_overall.get_ship_details,name="get_ship_details"),
	url(r'^vessel_performance',view_overall.vessel_performance,name="vessel_performance"),
	url(r'^voyage_manager_details',view_overall.voyage_manager_details,name="voyage_manager_details"),
	url(r'^get_fuel_detail/', views.get_fuel_detail, name = 'get_fuel_detail'),
	url(r'^fleet_performance',view_overall.fleet_performance,name="fleet_performance"),
	url(r'^get_cox_nox_sox_details/', view_overall.get_cox_nox_sox_details, name = 'get_cox_nox_sox_details'),
	url(r'^apportion/', view_apportion.apportion, name = 'apportion'),
	url(r'^apportion_final/', export_into_excel_appo.apportion_final, name='apportion_final'),
	url(r'^export_apportion/', export_into_excel_appo.export_apportion, name='export_apportion'),
	url(r'^download_report/', export_into_excel_appo.download_report, name = 'download_report'),

	url(r'^get_variance_report',view_overall.get_variance_report,name="get_variance_report"),
	url(r'^get_voyage_no_details',view_overall.get_voyage_no_details,name="get_voyage_no_details"),
	url(r'^get_date_selection',view_overall.get_date_selection,name="get_date_selection"),
	url(r'^voyage_details/',view_overall.voyage_details,name="voyage_details"),
	url(r'^load_voyage_details',view_overall.load_voyage_details,name="load_voyage_details"),


	###################### create_cargo_heating_plan #####################################################
	url(r'^create_chp', create_cargo_heating_plan.create_chp, name = 'create_chp'),
	url(r'^get_cargo_chp_details', create_cargo_heating_plan.get_cargo_chp_details, name = 'get_cargo_chp_details'),

	url(r'^tank_details_percentage', create_cargo_heating_plan.tank_details_percentage, name = 'tank_details_percentage'),
	url(r'^stowage_tank', create_cargo_heating_plan.stowage_tank, name = 'stowage_tank'),
	url(r'^ir_details', create_cargo_heating_plan.ir_details, name = 'ir_details'),
    url(r'^insert_route_weather', views.insert_route_weather, name = 'insert_route_weather'),
	###################### change password #####################################################
	url(r'^update_password', change_password.update_password, name = 'update_password'),
	url(r'^change_update_details', change_password.change_update_details, name = 'change_update_details'),

	############################ Report ###################
	url(r'^master_report_download',views.master_report_download,name="master_report_download"),
	url(r'^post_voyage/', post_voyage_report.post_voyage, name = 'post_voyage'),
	url(r'^pv_download/', post_voyage_report.pv_download, name = 'pv_download'),

	###################### Download Report All #####################################################
	url(r'^export_fleet_performance/', export_all.export_fleet_performance, name = 'export_fleet_performance'),
	url(r'^export_vessel_performance/', export_all.export_vessel_performance, name = 'export_vessel_performance'),
	url(r'^export_voyage_manager_performance/', export_all.export_voyage_manager_performance, name = 'export_voyage_manager_performance'),
	url(r'^export_variance_report/', export_all.export_variance_report, name = 'export_variance_report'),
	url(r'^export_filter_report/', export_all.export_filter_report, name = 'export_filter_report'),
	url(r'^export_vm_performance/', export_all.export_vm_performance, name = 'export_vm_performance'),
	url(r'^export_actual_details/', export_all.export_actual_details, name = 'export_actual_details'),
	url(r'^export_proj_details/', export_all.export_proj_details, name = 'export_proj_details'),
	url(r'^export_variance_details/', export_all.export_variance_details, name = 'export_variance_details'),
	url(r'^export_completed_voyages_details/', export_all.export_completed_voyages_details, name = 'export_completed_voyages_details'),
	url(r'^export_voyage_details/', export_all.export_voyage_details, name = 'export_voyage_details'),
	#url(r'^export_log_details/', export_all.export_log_details, name = 'export_log_details'),
	url(r'^voyage_details_download/', export_all.voyage_details_download, name = 'voyage_details_download'),


	url(r'^perf_download/', export_all.perf_download, name = 'perf_download'),
	url(r'^fleet_download/', export_all.fleet_download, name = 'fleet_download'),
	url(r'^perf_download/', export_all.perf_download, name = 'perf_download'),
	url(r'^voyage_manager_download/', export_all.voyage_manager_download, name = 'voyage_manager_download'),
	url(r'^variance_report_download/', export_all.variance_report_download, name = 'variance_report_download'),
	url(r'^filter_download/', export_all.filter_download, name = 'filter_download'),
	url(r'^vm_download/', export_all.vm_download, name = 'vm_download'),
	url(r'^actual_details_download/', export_all.actual_details_download, name = 'actual_details_download'),
	url(r'^proj_details_download/', export_all.proj_details_download, name = 'proj_details_download'),
	url(r'^proj_variance_download/', export_all.proj_variance_download, name = 'proj_variance_download'),
	url(r'^completed_voyages_download/', export_all.completed_voyages_download, name = 'completed_voyages_download'),


	###################### Apportionment Log #############################################################
	url(r'^log_details/', log.log_details, name = 'log_details'),
	url(r'^get_log_details/', log.get_log_details, name = 'get_log_details'),
	url(r'^tank_details/', log.tank_details, name = 'tank_details'),

	#url(r'^voyage_details_download/', log.voyage_details_download, name = 'voyage_details_download'),
	url(r'^log_download/', log.log_download, name = 'log_download'),
	url(r'^get_interm_details/', views_intermediate.get_interm_details, name = 'get_interm_details'),


	#url(r'^handson_details/', log.handson_details, name = 'handson_details'),

	###################### Admin Header ##################################################################
	url(r'^admin_heading/', admin_header.admin_heading, name = 'admin_heading'),
	url(r'^submit_admin_header/', admin_header.submit_admin_header, name = 'submit_admin_header'),
	url(r'^view_header_details/', admin_header.view_header_details, name = 'view_header_details'),

	url(r'^tanker_price/', admin_header.tanker_price, name = 'tanker_price'),
	url(r'^edit_month/', admin_header.edit_month, name = 'edit_month'),
	url(r'^pool_selecthandler_ir/', admin_header.pool_selecthandler_ir, name = 'pool_selecthandler_ir'),
	#url(r'^master_report_details/', all_report.master_report_details, name = 'master_report_details'),
	###################### Annual Report #################################################################
	url(r'^report/', all_report.report, name = 'report'),
	url(r'^summary_details/', all_report.summary_details, name = 'summary_details'),
	url(r'^quarterwise_report_details/', all_report.quarterwise_report_details, name = 'quarterwise_report_details'),

	#url(r'^checimal_details/', all_report.checimal_details, name = 'checimal_details'),
	#url(r'^summary_details_for_pool/', all_report.summary_details_for_pool, name = 'summary_details_for_pool'),

	########################### Master Figure ##########################################################
	url(r'^master_figure_details/', master_figure.master_figure_details, name = 'master_figure_details'),
	url(r'^get_eeoi_details/', master_figure.get_eeoi_details, name = 'get_eeoi_details'),
	url(r'^get_vessel_details/', master_figure.get_vessel_details, name = 'get_vessel_details'),
	url(r'^export_single_vessel_details/', master_figure.export_single_vessel_details, name = 'export_single_vessel_details'),
	url(r'^single_vessel_report_download/', master_figure.single_vessel_report_download, name = 'single_vessel_report_download'),
	url(r'^export_master_details/', master_figure.export_master_details, name = 'export_master_details'),
	url(r'^master_table_download/', master_figure.master_table_download, name = 'master_table_download'),

	########################### Etherms ##########################################
	url(r'^select_ship/', etherms.select_ship, name = 'select_ship'),
	url(r'^voyage_handler/', etherms.voyage_handler, name = 'voyage_handler'),

	


)
