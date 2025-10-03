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
#from hb import average_hla_temp as avg_hla
from hb import ship_selecthandlerx as sh
from hb import check_ir_entry as ch_ir
from hb import chm_document as chm
from hb import view_document_details as docz
from hb import cost_clause_details as cost
from hb import create_form as cf
from hb import encode_data as dt

from hb import ship_entry as shi
from hb import pending_pv as ppv
from hb import automail as au
from hb import sending_mail as sm
from hb import master_filter as mf
from hb import delete_voyage_data as dvd
from hb import dummy_vessels as dv
from hb import update_chp as uc
from hb import view_chp_base as vcb
from hb import error_log as els
from hb import tracker as its
from hb import alert_msg as ams
from hb import alert_chp_msg as acm
from hb import calculators_sheet as csx
from hb import voyage_route_del as vrd
from hb import ir_status as irs
from hb import bunker_error_log as bel
from hb import heating_export as hes
from hb import vessel_dimension as vds
from hb import weather_routes as wrs
from hb import pv_remarks as pvrs
from hb import export_other_clients as eocx


urlpatterns = patterns('',
	url(r'^home/', views.home, name = 'home'),
	url(r'^dashboard/', views.dashboard, name = 'dashboard'),
	url(r'^client_master/', views.client_master, name = 'client_master'),
	url(r'^ship_ss/', views.ship_ss, name = 'ship_ss'),
	url(r'^vessel_master/', views.vessel_master, name = 'vessel_master'),
	url(r'^voyage_manager/', views.voyage_manager, name = 'voyage_manager'),
	url(r'^grade_master/', views.grade_master, name = 'grade_master'),
	url(r'^pool_selecthandler/', views.pool_selecthandler, name = 'pool_selecthandler'),
	url(r'^submit_client/', views.submit_client, name = 'submit_client'),
	url(r'^update_client/', views.update_client, name = 'update_client'),
	url(r'^submit_vessel/', views.submit_vessel, name = 'submit_vessel'),
	url(r'^update_vessel/', views.update_vessel, name = 'update_vessel'),
	url(r'^submit_grade/', views.submit_grade, name = 'submit_grade'),
	url(r'^update_grade/', views.update_grade, name = 'update_grade'),
	url(r'^submit_voyage_manager', views.submit_voyage_manager, name = 'submit_voyage_manager'),
	url(r'^master/', views.master, name = 'master'),
	url(r'^update_rate/', views.update_rate, name = 'update_rate'),
	url(r'^captain_entry/', views.captain_entry, name = 'captain_entry'),
	url(r'^update_manager', views.update_manager, name = 'update_manager'),
	url(r'^update_master', views.update_master, name = 'update_master'),
	url(r'^view_dsr/', views.view_dsr, name = 'view_dsr'),
	url(r'^view_base_dsr/', views.view_base_dsr, name = 'view_base_dsr'),
	url(r'^view_asr/', views.view_asr, name = 'view_asr'),
	url(r'^view_base_asr/', views.view_base_asr, name = 'view_base_asr'),
	url(r'^view_dht/', views_data_display.view_dht, name = 'view_dht'),
	url(r'^view_ir/', views_data_display.view_ir, name = 'view_ir'),
	url(r'^view_base_chp/', views_data_display.view_base_chp, name = 'view_base_chp'),
	url(r'^voyage_selecthandler_chp/', views_data_display.voyage_selecthandler_chp, name = 'voyage_selecthandler_chp'),
	url(r'^dht_entry/', views_data_entry.dht_entry, name = 'dht_entry'),
	url(r'^view_hla/', views_data_display.view_hla, name = 'view_hla'),
	url(r'^IR_entry/', views_data_entry.IR_entry, name = 'IR_entry'),
	url(r'^view_dr/', views_data_display.view_dr, name = 'view_dr'),
	url(r'^save_IR/', views_data_entry.save_IR, name = 'save_IR'),
	url(r'^load_specific_gravity/', views_data_entry.load_specific_gravity, name = 'load_specific_gravity'),


	url(r'^ship_selecthandler/', views_data_entry.ship_selecthandler, name = 'ship_selecthandler'),
	url(r'^ship_selecthandler_for_asr/', views_data_entry.ship_selecthandler_for_asr, name = 'ship_selecthandler_for_asr'),
	url(r'^pool_selecthandler_ir/', views_data_entry.pool_selecthandler_ir, name = 'pool_selecthandler_ir'),
	url(r'^view_pv/', views_data_display.view_pv, name = 'view_pv'),
	url(r'^EEOI/', views_data_display.EEOI, name = 'EEOI'),
	url(r'^curr_voyages/', views_data_display.curr_voyages, name = 'curr_voyages'),
	url(r'^view_edit_ir/', views_data_display.view_edit_ir, name = 'view_edit_ir'),
	url(r'^get_vmaster/', views_data_display.get_vmaster, name = 'get_vmaster'),

	url(r'^get_voyage_manager/', views_data_display.get_voyage_manager, name = 'get_voyage_manager'),
	url(r'^get_pool_details/', views_data_display.get_pool_details, name = 'get_pool_details'),
	url(r'^get_update_vm/', views_data_display.get_update_vm, name = 'get_update_vm'),
	url(r'^get_update_pool/', views_data_display.get_update_pool, name = 'get_update_pool'),

	url(r'^get_update_vmaster/', views_data_display.get_update_vmaster, name = 'get_update_vmaster'),
	url(r'^update_ir/', views_data_entry.update_ir, name = 'update_ir'),
	url(r'^chp_base', views.chp_base, name = 'chp_base'),
	url(r'^submit_chp', views.submit_chp, name = 'submit_chp'),
	url(r'^voyage_selecthandler', views.voyage_selecthandler, name = 'voyage_selecthandler'),
	url(r'^total_gradeselecthandler', views.total_gradeselecthandler, name = 'total_gradeselecthandler'),
	url(r'^dht_base', views.dht_base, name = 'dht_base'),
	url(r'^submit_dht', views.submit_dht, name = 'submit_dht'),
	url(r'^total_tankselecthandler', views.total_tankselecthandler, name = 'total_tankselecthandler'),
	url(r'^only_tank', views.only_tank, name = 'only_tank'),
	url(r'^view_chp/', views_data_display.view_chp, name = 'view_chp'),
	url(r'^update_dht/', views_data_entry.update_dht, name = 'update_dht'),
	url(r'^welcome/', views_data_display.welcome, name = 'welcome'),
	url(r'^fo_lsfo_mgo/', views_data_display.fo_lsfo_mgo, name = 'fo_lsfo_mgo'),
	url(r'^update_pv/', views_data_display.update_pv, name = 'update_pv'),
	url(r'^update_bench/', views_data_display.update_bench, name = 'update_bench'),
	url(r'^dht_select/', views_data_display.dht_select, name = 'dht_select'),
	url(r'^del_voyage/', views_data_display.del_voyage, name = 'del_voyage'),

	url(r'^call_grade_filter/', views_data_display.call_grade_filter, name = 'call_grade_filter'),


	url(r'^master_report/', views_data_display.master_report, name = 'master_report'),
	url(r'^master_data/', views_data_display.master_data, name = 'master_data'),	#
	url(r'^view_base_dim', views_data_display.view_base_dim, name = 'view_base_dim'),
	url(r'^dim_base', views.dim_base, name = 'dim_base'),
	url(r'^submit_dim', views.submit_dim, name = 'submit_dim'),
	url(r'^find_dim', views_data_display.find_dim, name = 'find_dim'),
	url(r'^del_other', views.del_other, name = 'del_other'),
	url(r'^doc_view', views.doc_view, name = 'doc_view'),
	url(r'^all_doc', views.all_doc, name = 'all_doc'),
	url(r'^list/', views.list, name = 'list'),
	url(r'^del_chp_voyage/', views_data_display.del_chp_voyage, name = 'del_chp_voyage'),
	url(r'^pool_handler/', views.pool_handler, name = 'pool_handler'),
	url(r'^ship_handler/', views.ship_handler, name = 'ship_handler'),
	url(r'^voyage_handler/', views.voyage_handler, name = 'voyage_handler'),
	url(r'^current_voyage_handler/', views.current_voyage_handler, name = 'current_voyage_handler'),
	url(r'^pool_handler/', views_data_display.pool_handler, name = 'pool_handler'),
	url(r'^ship_handler/', views_data_display.ship_handler, name = 'ship_handler'),
	url(r'^voyage_handler/', views_data_display.voyage_handler, name = 'voyage_handler'),
	url(r'^del_gradewise_ir/',views_data_display.del_gradewise_ir, name = 'del_gradewise_ir'),
	url(r'^download/', views.download, name = 'download'),
 	url(r'^master_report_download/',views_data_display.master_report_download, name = 'master_report_download'),
	url(r'^filter/',views_data_display.filter, name = 'filter'),
	url(r'^chp_start_end_date/', views_data_display.chp_start_end_date, name = 'chp_start_end_date'),
	url(r'^master_report_download_figure/',views_data_display.master_report_download_figure, name = 'master_report_download_figure'),
	url(r'^MasterReportEEOI_from_heatsolc/', views.MasterReportEEOI_from_heatsolc, name = 'MasterReportEEOI_from_heatsolc'),
	url(r'^call_EEOI/', views_data_display.call_EEOI, name = 'call_EEOI'),
	url(r'^port_name/', views_data_display.port_name, name = 'port_name'),
	url(r'^port_distinct_name/', views_data_display.port_distinct_name, name = 'port_distinct_name'),
	url(r'^search_port_name/', views_data_display.search_port_name, name = 'search_port_name'),
	url(r'^search_port_name_distinct/', views_data_display.search_distinct_port_name, name = 'search_port_name_distinct'),
	url(r'^update_port_name/', views_data_display.update_port_name, name = 'update_port_name'),
	url(r'^daily_heating/', views_data_display.daily_heating, name = 'daily_heating'),
	url(r'^update_cons/', views_data_display.update_cons, name = 'update_cons'),
	url(r'^pool_master/', views.pool_master, name = 'pool_master'),
	url(r'^update_pool/', views.update_pool, name = 'update_pool'),
	url(r'^submit_pool/', views.submit_pool, name = 'submit_pool'),
	url(r'^submit_rate/', views.submit_rate, name = 'submit_rate'),
	######
	url(r'^pool_master/', views.pool_master, name = 'pool_master'),
	url(r'^update_pool/', views.update_pool, name = 'update_pool'),
	url(r'^submit_pool/', views.submit_pool, name = 'submit_pool'),
	url(r'^port_master/', views.port_master, name = 'port_master'),
	url(r'^submit_port/', views.submit_port, name = 'submit_port'),
	url(r'^update_port/', views.update_port, name = 'update_port'),
	url(r'^other_list/', views.other_list, name = 'other_list'),

	url(r'^submit_technical_spec/', views.submit_technical_spec, name = 'submit_technical_spec'),
	url(r'^data_down/', binary_log.data_down, name = 'data_down'),
	url(r'^binary_log/', binary_log.binary_log, name = 'binary_log'),
	url(r'^get_fuel_detail/', views_data_display.get_fuel_detail, name = 'get_fuel_detail'),
	url(r'^get_rob/', views_data_entry.get_rob, name = 'get_rob'),

	url(r'^bunker_pg/', views.bunker, name = 'bunker_pg'),
	url(r'^entry_bunker/', views.entry_bunker, name = 'entry_bunker'),

	##
	url(r'^bunker_details/', views.bunker_details, name = 'bunker_details'),
	url(r'^delete_bunker/', views.delete_bunker, name = 'delete_bunker'),

	url(r'^get_raise_temp/', views_data_entry.get_raise_temp, name = 'get_raise_temp'),
	url(r'^update_raise_factor/', daily_benchmark.update_raise_factor, name = 'update_raise_factor'),
	url(r'^update_vef_factor/', daily_benchmark.update_vef_factor, name = 'update_vef_factor'),
	url(r'^view_rob_detail/', view_rob.view_rob_detail, name = 'view_rob_detail'),
	url(r'^view_base_rob/', view_rob.view_base_rob, name = 'view_base_rob'),
	url(r'^apportionment_grade_details/', appo_me.apportionment_grade_details, name = 'apportionment_grade_details'),
	url(r'^apportionment_pg/', views.apportionment_func, name = 'apportionment_pg'),
	url(r'^apportionment_details/', appo_me.apportionment_det, name = 'apportionment_details'),
	url(r'^apportionment/', appo_me.do_it, name = 'apportionment'),
	url(r'^import_into_xl/', export_into_excel_appo.import_into_xl, name = 'import_into_xl'),
	url(r'^download_report/', export_into_excel_appo.download_report, name = 'download_report'),
	url(r'^save_in_db/', export_into_excel_appo.save_in_db, name = 'save_in_db'),
	url(r'^handson_details/', appo_me.handson_details, name = 'handson_details'),
	url(r'^update_dht_tank_appo/', appo_me.update_dht_tank_appo, name = 'update_dht_tank_appo'),
	url(r'^appo_db/', views.appo_db, name='appo_db'),
	url(r'^nothing_to_appo_db/', appo_me.nothing_to_appo_db, name='nothing_to_appo_db'),
	url(r'^delete_dht_tank_appo/', appo_me.delete_dht_tank_appo, name='delete_dht_tank_appo'),
	url(r'^delete_dht_tank_appo/', appo_me.delete_dht_tank_appo, name='delete_dht_tank_appo'),
	url(r'^apportion_final/', export_into_excel_appo.apportion_final, name='apportion_final'),
	url(r'^export_apportion/', export_into_excel_appo.export_apportion, name='export_apportion'),
	url(r'^submit_remarks/', export_into_excel_appo.submit_remarks, name='submit_remarks'),

	############################################## Invoice #####################################################
	url(r'^invoice/',invoice_details.invoice, name = 'invoice'),
	url(r'^client_pricing/', invoice_details.client_pricing, name = 'client_pricing'),
	url(r'^submit_client_pricing/', invoice_details.submit_client_pricing, name = 'submit_client_pricin'),
	url(r'^update_client_pricing/', invoice_details.update_client_pricing, name = 'update_client_pricing'),
	url(r'^get_voy_for_invoice/', invoice_details.get_voy_for_invoice, name = 'get_voy_for_invoice'),
	url(r'^get_invoice_details/', invoice_details.get_invoice_details, name = 'get_invoice_details'),
	url(r'^generate_invoice/', invoice_details.generate_invoice, name = 'generate_invoice'),
	url(r'^invoice/', invoice_details.invoice, name = 'invoice'),
	url(r'^invoice_tracker/', invoice_details.invoice_tracker, name = 'invoice_tracker'),
	url(r'^get_status_paid_unpaid/', invoice_details.get_status_paid_unpaid, name = 'get_status_paid_unpaid'),
	# url(r'^sendmail/', invoice_details.sendmail, name = 'sendmail'),
	url(r'^invoice_export/', invoice_details.invoice_export, name = 'invoice_export'),
	url(r'^update_invoice_details/', invoice_details.update_invoice_details, name = 'update_invoice_details'),
	url(r'^view_invoice/', invoice_details.view_invoice, name = 'view_invoice'),
	url(r'^printing_invoice/', invoice_details.printing_invoice, name = 'printing_invoice'),
	# url(r'^notification/', invoice_details.notification, name = 'notification'),
	url(r'^get_due_date_details/', invoice_details.get_due_date_details, name = 'get_due_date_details'),
	url(r'^update_extend_date/', invoice_details.update_extend_date, name = 'update_extend_date'),
	url(r'^send_mail_for_due_date/', invoice_details.send_mail_for_due_date, name = 'send_mail_for_due_date'),
	url(r'^due_date_log/', invoice_details.due_date_log, name = 'due_date_log'),
	url(r'^convert_html_to_pdf/', invoice_details.convert_html_to_pdf, name = 'convert_html_to_pdf'),
	# url(r'^send_mail_template/', invoice_details.send_mail_template, name = 'send_mail_template'),
	url(r'^master_details_for_generating_n_unsend/', invoice_details.master_details_for_generating_n_unsend, name = 'master_details_for_generating_n_unsend'),
	url(r'^invoice_pool_selecthandler/', invoice_details.invoice_pool_selecthandler, name = 'invoice_pool_selecthandler'),
	url(r'^master_list_pool/', invoice_details.master_list_pool, name = 'master_list_pool'),
	url(r'^send_details_with_attach/', invoice_details.send_details_with_attach, name = 'send_details_with_attach'),
	url(r'^send_karna_hai/', invoice_details.send_karna_hai, name = 'send_karna_hai'),
	url(r'^send_ho_gaya/', invoice_details.send_ho_gaya, name = 'send_ho_gaya'),
	url(r'^master_log/', invoice_details.master_log, name = 'master_log'),
	url(r'^welcome_invoice/', invoice_details.welcome_invoice, name = 'welcome_invoice'),
	url(r'^invoice_pool_address/', invoice_details.invoice_pool_address, name = 'invoice_pool_address'),
	url(r'^submit_invoice_pool_address/', invoice_details.submit_invoice_pool_address, name = 'submit_invoice_pool_address'),
	url(r'^remainder_date/', invoice_details.remainder_date, name = 'remainder_date'),
	url(r'^master_log_date_wise/', invoice_details.master_log_date_wise, name = 'master_log_date_wise'),
	url(r'^delete_client_price/', invoice_details.delete_client_price, name = 'delete_client_price'),
	url(r'^selected_download_pdf/', invoice_details.selected_download_pdf, name = 'selected_download_pdf'),
	url(r'^log_for_active_download/', invoice_details.log_for_active_download, name = 'log_for_active_download'),
	url(r'^updated_selected_checkbox/', invoice_details.updated_selected_checkbox, name = 'updated_selected_checkbox'),
	url(r'^total_generated/', invoice_details.total_generated, name = 'total_generated'),
	url(r'^total_pending/', invoice_details.total_pending, name = 'total_pending'),
	url(r'^total_paid/', invoice_details.total_paid, name = 'total_paid'),
	url(r'^total_cancel/', invoice_details.total_cancel, name = 'total_cancel'),
	url(r'^total_sent/', invoice_details.total_sent, name = 'total_sent'),
	url(r'^tracker_export/', invoice_details.tracker_export, name = 'tracker_export'),
	url(r'^update_invoice_address_pool/', invoice_details.update_invoice_address_pool, name = 'update_invoice_address_pool'),
	url(r'^inbox/', invoice_details.inbox, name = 'inbox'),
	url(r'^update_invoice_date/', invoice_details.update_invoice_date, name = 'update_invoice_date'),
	url(r'^edit_invoice/', invoice_details.edit_invoice, name = 'edit_invoice'),
	url(r'^datewise_invoice/', invoice_details.datewise_invoice, name = 'datewise_invoice'),
	url(r'^invoice_tracker_details/', invoice_details.invoice_tracker_details, name = 'invoice_tracker_details'),
	url(r'^shipwise_pool_address/', invoice_details.shipwise_pool_address, name = 'shipwise_pool_address'),
 	url(r'^submit_pool_db/', invoice_details.submit_pool_db, name = 'submit_pool_db'),
 	url(r'^ship_handler_invoice/', invoice_details.ship_handler_invoice, name = 'ship_handler_invoice'),
 	url(r'^pool_handler_invoice/', invoice_details.pool_handler_invoice, name = 'pool_handler_invoice'),
 	url(r'^update_pool_DB/', invoice_details.update_pool_DB, name = 'update_pool_DB'),
	url(r'^get_invoice_pool/', invoice_details.get_invoice_pool, name = 'get_invoice_pool'),
	url(r'^get_dsr_export_in_pdf/', invoice_details.get_dsr_export_in_pdf, name = 'get_dsr_export_in_pdf'),
	url(r'^invoice_pdf_export/', invoice_details.invoice_pdf_export, name = 'invoice_pdf_export'),
	url(r'^get_tracker_export_in_pdf/', invoice_details.get_tracker_export_in_pdf, name = 'get_tracker_export_in_pdf'),
	url(r'^tracker_pdf_export/', invoice_details.tracker_pdf_export, name = 'tracker_pdf_export'),
	########################################## LOGIN ##########################################################
	url(r'^user_login', views_login.user_login, name = 'user_login'),
	url(r'^user_logout', views_login.user_logout, name = 'user_logout'),
	url(r'^user_entry', views_login.user_entry, name = 'user_entry'),
	url(r'^usertype_selecthandler', views_login.usertype_selecthandler, name = 'usertype_selecthandler'),

	###################### Edit DHT ################################################################################################################
	url(r'^get_dht_details', edit_dht.get_dht_details, name = 'get_dht_details'),
	url(r'^update_edit_dht', edit_dht.update_edit_dht, name = 'update_edit_dht'),
	url(r'^get_edit_dht_head', edit_dht.get_edit_dht_head, name = 'get_edit_dht_head'),
	url(r'^get_updating_dht_head', edit_dht.get_updating_dht_head, name = 'get_updating_dht_head'),
    url(r'^get_updating_cons_details_with_remark', edit_dht.get_updating_cons_details_with_remark, name = 'get_updating_cons_details_with_remark'),
	url(r'^update_remote_manual_tank', edit_dht.update_remote_manual_tank, name = 'update_remote_manual_tank'),
	################################################################################################################################################
	###################### Client Mail ####################################################
	url(r'^client_mail_for_asr', client_mail_for_asr.client_mail_for_asr, name = 'client_mail_for_asr'),
	url(r'^create_mail_for_asr', client_mail_for_asr.create_mail_for_asr, name = 'create_mail_for_asr'),
	url(r'^asr_sent', client_mail_for_asr.asr_sent, name = 'asr_sent'),
	url(r'^update_remark_details', client_mail_for_asr.update_remark_details, name = 'update_remark_details'),
	###################### create_cargo_heating_plan #####################################################
	# url(r'^create_chp', create_cargo_heating_plan.create_chp, name = 'create_chp'),
	# url(r'^get_cargo_chp_details', create_cargo_heating_plan.get_cargo_chp_details, name = 'get_cargo_chp_details'),
	####################### added kinematic viscosity
	#url(r'^cargo_grade_kv/', views.cargo_grade_kv, name = 'cargo_grade_kv'),
	################################### ROB UPDATE ######################################################
	url(r'^updating_rob_details/', view_rob.updating_rob_details, name = 'updating_rob_details'),
	url(r'^delete_rob_details/', view_rob.delete_rob_details, name = 'delete_rob_details'),
	url(r'^total_rob_details/', view_rob.total_rob_details, name = 'total_rob_details'),
	####################### added kinematic viscosity
	url(r'^submit_cargo_grade_kv/', kv.submit_cargo_grade_kv, name = 'submit_cargo_grade_kv'),
	url(r'^submit_kv_details/', kv.submit_kv_details, name = 'submit_kv_details'),
	url(r'^view_kv_details/', kv.view_kv_details, name = 'view_kv_details'),
	url(r'^update_kv_details/', kv.update_kv_details, name = 'update_kv_details'),
	url(r'^kv_calc/', kv.kv_calc, name = 'kv_calc'),
	url(r'^function_kv_calc/', kv.function_kv_calc, name = 'function_kv_calc'),
	url(r'^delete_kv_details/', kv.delete_kv_details, name = 'delete_kv_details'),

	#################################################################################################
	url(r'^dht_header/', check_current_dht.dht_header, name = 'dht_header'),

	####################### Create CHP Header ###################################################
	url(r'^initial_chp_header/', create_chp_header.initial_chp_header, name = 'initial_chp_header'),
	url(r'^ir_header/', create_chp_header.ir_header, name = 'ir_header'),
	url(r'^download_export/', create_chp_header.download_export, name = 'download_export'),

	#################################### POST VOYAGE REPORT ##########################################
	url(r'^post_voyage/', post_voyage_report.post_voyage, name = 'post_voyage'),
	url(r'^pv_download/', post_voyage_report.pv_download, name = 'pv_download'),
	#################################### Stowage Tank ##########################################
	url(r'^tank_details_percentage', create_cargo_heating_plan.tank_details_percentage, name = 'tank_details_percentage'),
	url(r'^stowage_tank', create_cargo_heating_plan.stowage_tank, name = 'stowage_tank'),

	######################################### Valid CHP ##################################################
	url(r'^get_invalid_dimension/', valid_voyage.get_invalid_dimension, name = 'get_invalid_dimension'),

	url(r'^intermediate/', views_intermediate.intermediate, name = 'intermediate'),
	url(r'^save_interm_port/', views_intermediate.save_interm_port, name = 'save_interm_port'),
	url(r'^get_port_details/', views_intermediate.get_port_details, name = 'get_port_details'),

	####################################### LOGIN LOG DETAILS ############################################
	url(r'^heatbank_login_log/', viewer.heatbank_login_log, name = 'heatbank_login_log'),

	###################################### DELETE Dimension ##############################################
	url(r'^delete_dimension/', views.delete_dimension, name = 'delete_dimension'),
	url(r'^delete_apportionment_details/', views_data_display.delete_apportionment_details, name = 'delete_apportionment_details'),

	###################### GET API
	url(r'^get_chm_data/', frm_chm.get_chm_data, name = 'get_chm_data'),

		####################################### Excel Automation #############################################
	url(r'^get_template_rob/', rob_scanner.get_template_rob, name = 'get_template_rob'),
	url(r'^excel_mapping_function/', rob_scanner.excel_mapping_function, name = 'excel_mapping_function'),
	url(r'^get_tank_alieses/', rob_scanner.get_tank_alieses, name = 'get_tank_alieses'),
	url(r'^rob_excel_upload/', rob_upload_excel.rob_excel_upload, name = 'rob_excel_upload'),
	url(r'^get_values_from_excel/', rob_scanner.get_values_from_excel, name = 'get_values_from_excel'),
	url(r'^get_tanks_number/', rob_scanner.get_tanks_number, name = 'get_tanks_number'),
	url(r'^save_tank_aliases/', rob_scanner.save_tank_aliases, name = 'save_tank_aliases'),
	url(r'^get_excel_mapping/', rob_scanner.get_excel_mapping, name = 'get_excel_mapping'),

	url(r'^export_hla_details/', hla_export.export_hla_details, name = 'export_hla_details'),
	url(r'^hla_download/', hla_export.hla_download, name = 'hla_download'),
	url(r'^for_raise_factor/', raise_factors.for_raise_factor, name = 'for_raise_factor'),

	url(r'^post_voyage_raise/', post_voyage_raise.post_voyage_raise, name = 'post_voyage_raise'),
	url(r'^pv_download/', post_voyage_raise.pv_download, name = 'pv_download'),

	url(r'^upload', upload_chp.get_base_upload, name = 'upload'),
	#url(r'^get_hla_averge', avg_hla.get_hla_averge, name = 'get_hla_averge'),

	url(r'^del_old_tank_details/', rob_scanner.del_old_tank_details, name = 'del_old_tank_details'),

	url(r'^update_chp_start_end_date', views_data_display.update_chp_start_end_date, name = 'update_chp_start_end_date'),


)

urlpatterns+=(
	url(r'^get_power_dht_head', edit_dht.get_power_dht_head, name = 'get_power_dht_head'),
	url(r'^get_updating_power_cons', edit_dht.get_updating_power_cons, name = 'get_updating_power_cons'),
	url(r'^ship_selecthandlerx', sh.ship_selecthandlerx, name = 'ship_selecthandlerx'),
	url(r'^check_ir_entry', ch_ir.check_ir_entry, name = 'check_ir_entry'),
	url(r'^download_dsr/', views.download_dsr, name = 'download_dsr'),

	url(r'^chm_document/', chm.chm_document, name = 'chm_document'),
	url(r'^submit_chm_documents/', chm.submit_chm_documents, name = 'submit_chm_documents'),
	url(r'^delete_chm_documents/', chm.delete_chm_documents, name = 'delete_chm_documents'),
	url(r'^client_details/', chm.client_details, name = 'client_details'),

# 	url(r'^view_chm_documents/', docz.view_chm_documents, name = 'view_chm_documents'),
# 	url(r'^view_document_details/', docz.view_document_details, name = 'view_document_details'),
# 	url(r'^view_get_id_documents/', docz.view_get_id_documents, name = 'view_get_id_documents'),
    url(r'^view_chm_documents/', docz.view_chm_documents, name = 'view_chm_documents'),
	url(r'^view_document_details/', docz.view_document_details, name = 'view_document_details'),
	url(r'^view_get_id_documents/', docz.view_get_id_documents, name = 'view_get_id_documents'),
	url(r'^chp_template/', docz.chp_template, name = 'chp_template'),
	url(r'^view_chm_template/', docz.view_chm_template, name = 'view_chm_template'),
	url(r'^get_chm_template/', docz.get_chm_template, name = 'get_chm_template'),

	url(r'^get_delete_documents/', docz.get_delete_documents, name = 'get_delete_documents'),

	url(r'^view_chm_template_details/', docz.view_chm_template_details, name = 'view_chm_template_details'),
	url(r'^cost_details/', cost.cost_details, name = 'cost_details'),

    url(r'^do_it/', sm.do_it, name = 'do_it'),
	url(r'^create_form/', cf.create_form, name = 'create_form'),
	url(r'^save_pre_define_template/', cf.save_pre_define_template, name = 'save_pre_define_template'),
	url(r'^offline_form/', cf.offline_form, name = 'offline_form'),

	url(r'^encode_data/', dt.encode_data, name = 'encode_data'),
	url(r'^get_mail_uid/', dt.get_mail_uid, name = 'get_mail_uid'),
	url(r'^mirror_submit_ir/', dt.mirror_submit_ir, name = 'mirror_submit_ir'),
	url(r'^mirror_submit_dht/', dt.mirror_submit_dht, name = 'mirror_submit_dht'),

	url(r'^data_entry_ship/', shi.data_entry_ship, name = 'data_entry_ship'),
	url(r'^ship_details/', shi.ship_details, name = 'ship_details'),
 	url(r'^update_ship_details/', shi.update_ship_details, name = 'update_ship_details'),
 	url(r'^submit_ship_details/', shi.submit_ship_details, name = 'submit_ship_details'),
 	url(r'^ship_details_download/', shi.ship_details_download, name = 'ship_details_download'),
 	url(r'^export_ship_details/', shi.export_ship_details, name = 'export_ship_details'),
 	#url(r'^vessel_pool_selecthandler/', views_data_entry.vessel_pool_selecthandler, name = 'vessel_pool_selecthandler'),
 	url(r'^ship_selecthandler_vessel_pool/', views_data_entry.ship_selecthandler_vessel_pool, name = 'ship_selecthandler_vessel_pool'),

 	url(r'^get_pending_pv/', ppv.get_pending_pv, name = 'get_pending_pv'),
 	url(r'^vm_export/', au.vm_export, name = 'vm_export'),
 	url(r'^auto_export/', au.auto_export, name = 'auto_export'),

 	url(r'^additional_report_download/', views_data_display.additional_report_download, name = 'additional_report_download'),
 	url(r'^call_client_list/', views.call_client_list, name = 'call_client_list'),

 	url(r'^master_filter/', mf.master_filter, name = 'master_filter'),
	url(r'^get_client_name/', mf.get_client_name, name = 'get_client_name'),
	url(r'^cons_details/', mf.cons_details, name = 'cons_details'),
	url(r'^get_heating_log/', views.get_heating_log, name = 'get_heating_log'),
	url(r'^etherm_voyage_handler/', views.etherm_voyage_handler, name = 'etherm_voyage_handler'),

	url(r'^delete_voyage_data/', dvd.delete_voyage_data, name = 'delete_voyage_data'),
	url(r'^get_voyage_data/', dvd.get_voyage_data, name = 'get_voyage_data'),
	url(r'^gdelete_voyage_data/', dvd.gdelete_voyage_data, name = 'gdelete_voyage_data'),

	url(r'^dummy_vessels/', dv.dummy_vessels, name = 'dummy_vessels'),
	url(r'^pool_master_dummy_vessel/', dv.pool_master_dummy_vessel, name = 'pool_master_dummy_vessel'),
	url(r'^get_ship_name_pool_handler/', dv.get_ship_name_pool_handler, name = 'get_ship_name_pool_handler'),
	url(r'^get_get_ship_list_handler/', dv.get_get_ship_list_handler, name = 'get_get_ship_list_handler'),
	url(r'^update_merged_voyage_data/', dv.update_merged_voyage_data, name = 'update_merged_voyage_data'),
	url(r'^remove_ship_handler/', dv.remove_ship_handler, name = 'remove_ship_handler'),

	url(r'^update_chp/', uc.update_chp, name = 'update_chp'),
	url(r'^load_ir_data/', uc.load_ir_data, name = 'load_ir_data'),
	url(r'^load_dht_data/', uc.load_dht_data, name = 'load_dht_data'),

	
	url(r'^alert_duplicate_list/', views_data_display.alert_duplicate_list, name = 'alert_duplicate_list'),
	#url(r'^edit_chp_plans/', views_data_display.edit_chp_plans, name = 'edit_chp_plans'),

	url(r'^view_chp_base/', vcb.view_chp_base, name = 'view_chp_base'),
	url(r'^get_chp_details/', vcb.get_chp_details, name = 'get_chp_details'),


	url(r'^error_logs/', els.error_logs, name = 'error_logs'),
	url(r'^vessel_error_log/', els.vessel_error_log, name = 'vessel_error_log'),

	url(r'^master_tracker/', its.master_tracker, name = 'master_tracker'),
	url(r'^load_tracker/', its.load_tracker, name = 'load_tracker'),
	url(r'^export_master_tracker/', its.export_master_tracker, name = 'export_master_tracker'),
	url(r'^export_tracker_download/', its.export_tracker_download, name = 'export_tracker_download'),

	url(r'^alert_msg/', ams.alert_msg, name = 'alert_msg'),
	url(r'^sent_mail_list/', ams.sent_mail_list, name = 'sent_mail_list'),
	url(r'^alert_chp_msgs/', acm.alert_chp_msgs, name = 'alert_chp_msgs'),

	url(r'^calculators_sheet/', csx.calculators_sheet, name = 'calculators_sheet'),
	url(r'^voyage_route_delete/', vrd.voyage_route_delete, name = 'voyage_route_delete'),
	url(r'^select_voyage_handler/', vrd.select_voyage_handler, name = 'select_voyage_handler'),
	url(r'^get_route_table/', vrd.get_route_table, name = 'get_route_table'),
	url(r'^del_route_table/', vrd.del_route_table, name = 'del_route_table'),

	url(r'^ir_status/', irs.ir_status, name = 'ir_status'),
	url(r'^ir_issue_lists/', irs.ir_issue_lists, name = 'ir_issue_lists'),
	url(r'^ir_issue_lists/', irs.ir_issue_lists, name = 'ir_issue_lists'),
	url(r'^bunker_error_log/', bel.bunker_error_log, name = 'bunker_error_log'),
	
	url(r'^get_follow_remarks/', views_data_display.get_follow_remarks, name = 'get_follow_remarks'),

	url(r'^heating_export/', hes.heating_export, name = 'heating_export'),
	url(r'^export_heating_download/', hes.export_heating_download, name = 'export_heating_download'),
	url(r'^update_other_remarks/', check_current_dht.update_other_remarks, name = 'update_other_remarks'), 

	url(r'^export_error_log/', els.export_error_log, name = 'export_error_log'),
	url(r'^export_error_log_download/', els.export_error_log_download, name = 'export_error_log_download'),

	url(r'^vessel_dimensions/', vds.vessel_dimensions, name = 'vessel_dimensions'),
	url(r'^update_text_remarks/', vds.update_text_remarks, name = 'update_text_remarks'),
	url(r'^export_data_dimension/', vds.export_data_dimension, name = 'export_data_dimension'),
	url(r'^export_vessel_dimension_download/', vds.export_vessel_dimension_download, name = 'export_vessel_dimension_download'),

	url(r'^using_weather_route/', wrs.using_weather_route, name = 'using_weather_route'),
	url(r'^dht_route/', wrs.dht_route, name = 'dht_route'),
	url(r'^dht_lat_lons/', wrs.dht_lat_lons, name = 'dht_lat_lons'),
	url(r'^dht_lat_lon_entry/', wrs.dht_lat_lon_entry, name = 'dht_lat_lon_entry'),
	url(r'^chp_lat_lons/', wrs.chp_lat_lons, name = 'chp_lat_lons'),
	url(r'^chp_lat_lon_entry/', wrs.chp_lat_lon_entry, name = 'chp_lat_lon_entry'),


	url(r'^pv_remarks/', pvrs.pv_remarks, name = 'pv_remarks'),
	url(r'^submit_pv_remarks/', pvrs.submit_pv_remarks, name = 'submit_pv_remarks'),
	url(r'^calling_pv_report/', pvrs.calling_pv_report, name = 'calling_pv_report'),
	url(r'^update_pv_remarks/', pvrs.update_pv_remarks, name = 'update_pv_remarks'),

	url(r'^get_otp_plan', views_login.get_otp_plan, name = 'get_otp_plan'),
	url(r'^otp_verification', views_login.otp_verification, name = 'otp_verification'),
	url(r'^valid_email', views_login.valid_email, name = 'valid_email'),
	url(r'^extra_report_download', views_data_display.extra_report_download, name = 'extra_report_download'),
	url(r'^extra_philips_report_download', views_data_display.extra_philips_report_download, name = 'extra_philips_report_download'),
	
	url(r'^get_selected_data/', mf.get_selected_data, name = 'get_selected_data'),
	#url(r'^export_other_clients', eocx.export_other_clients, name = 'export_other_clients'),

	url(r'^save_chp/', views.save_chp, name = 'save_chpw'),


)



