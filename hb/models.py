from django.db import models
import os
from django.core.files import File
from django.utils.timezone import datetime
from django.contrib.auth.models import User
import uuid
from django.conf import settings


class Test(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	name 						= models.CharField(max_length=200,null=True)

class Client(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	client_name 				= models.CharField(max_length = 200, null = True)
	entry_date  				= models.DateTimeField(auto_now_add = True)
	address 					= models.CharField(max_length=500,null=True)
	abbre						= models.CharField(max_length=20,null=True)
	email 						= models.CharField(max_length=200,null=True)
	phone 						= models.IntegerField(null = True)
	active 						= models.IntegerField(null = True)


class account_tab_entry(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	account_tab 				= models.CharField(max_length = 200, null = True)
	client      				= models.ForeignKey(Client, null=True ,on_delete=models.PROTECT)
	address 					= models.CharField(max_length=600,null=True)
	bank_name 					= models.CharField(max_length=600,null=True)


class Pool(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	pool_name 					= models.CharField(max_length=200,null=True)
	source    					= models.CharField(max_length=200,null=True)
	client    					= models.ForeignKey(Client, null=True ,on_delete=models.PROTECT)
	e_date    					= models.DateTimeField(auto_now_add=True)

class Ship(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	ship_name         			= models.CharField(max_length  = 200, null = True)
	pool              			= models.ForeignKey(Pool, null=True ,on_delete=models.PROTECT)
	loa               			= models.FloatField(null=True)
	width             			= models.FloatField(null=True)
	depth             			= models.FloatField(null = True)
	dead_weight       			= models.FloatField(null=True)
	num_of_tanks      			= models.IntegerField(null = True)
	heating_coil_flag 			= models.NullBooleanField(null = True)
	deck_mounted_flag 			= models.NullBooleanField(null = True)
	medium_of_heating 			= models.CharField(max_length = 200, null = True)
	imo_number 		  			= models.IntegerField(null = True,default=0)
	mmsi 		      			= models.IntegerField(null = True,default=0)
	ship_type 		  			= models.CharField(max_length  = 90, null = True)
	call_sign 		  			= models.CharField(max_length  = 90, null = True)
	ship_flag 		  			= models.CharField(max_length  = 90, null = True)
	account     	  			= models.ForeignKey(account_tab_entry, null=True ,on_delete=models.PROTECT)
	hot_water 		  			= models.NullBooleanField(null = True)
	
	no_auxillary_boiler			= models.CharField(max_length  = 20, null = True)
	steam_generation_capacity	= models.CharField(max_length  = 20, null = True)
	optimum_boiler_load			= models.CharField(max_length  = 20, null = True)
	designed_heating_capacity	= models.CharField(max_length  = 20, null = True)
	aux_engine_consumption		= models.CharField(max_length  = 20, null = True)
	boiler_maintenance_date		= models.DateField(null=True)
	full_capacity_deck_heater	= models.CharField(max_length  = 20, null = True)
	pump_capacity_deck_heater	= models.CharField(max_length  = 20, null = True)
	in_port 					= models.CharField(max_length  = 20, null = True)
	at_sea 						= models.CharField(max_length  = 20, null = True)
	designed_capacity_txt 		= models.CharField(max_length  = 20, null = True)
	capacity_auxillary_engine   = models.CharField(max_length  = 20, null = True)
	no_auxillary_engines   		= models.CharField(max_length  = 20, null = True)
	vessel_pool 				= models.CharField(max_length  = 200, null = True)

	no_electrical_parts 		= models.IntegerField(null = True,default=0)
	no_power_packs 		      	= models.IntegerField(null = True,default=0)
	other_remarks 				= models.CharField(max_length = 1200, null = True)
	ship_class 					= models.CharField(max_length=1200,null=True)
	
class selected(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	name 						= models.ForeignKey(Ship, null = True, on_delete=models.PROTECT)

class Voyage_Manager(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	vm_name 					= models.CharField(max_length = 500, null = True)
	email 						= models.CharField(max_length=500,null=True)
	phone   					= models.IntegerField(null = True)
	client  					= models.ForeignKey(Client, null=True ,on_delete=models.PROTECT)

class Master(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	master_name 				= models.CharField(max_length=500,null=True)
	rating  					= models.FloatField(null=True,default=0)
	client 						= models.ForeignKey(Client,null=True,on_delete=models.PROTECT)

class Voyage(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	ship 						= models.ForeignKey(Ship, null = True, on_delete=models.PROTECT)
	voyage_manager 				= models.ForeignKey(Voyage_Manager, null=True, on_delete = models.PROTECT)
	master 						= models.ForeignKey(Master, null=True, on_delete = models.PROTECT)
	voyage_no 					= models.CharField(max_length = 200, null = True)
	total_grades 				= models.IntegerField(null = True)
	heating_system 				= models.CharField(max_length = 200, null = True)
	foc_total_actual 			= models.FloatField(null = True)
	foc_total_proj 				= models.FloatField(null = True)
	chp_end_date 				= models.DateTimeField( null = True)
	total_bench 				= models.FloatField(null = True)
	avg_maintain 				= models.CharField(max_length = 50, null = True)
	avg_day 					= models.FloatField(null = True)
	pv_complete_date 			= models.DateField( null = True)
	remark 						= models.CharField(max_length = 2000, null = True)
	chp_update_date 			= models.DateTimeField( null = True)
	dht_update_date 			= models.DateTimeField( null = True)
	con_cal 					= models.FloatField(null = True)
	cancel_voyage 				= models.IntegerField(null = True)
	rating 						= models.FloatField(null=True)
	remark_for_pv 				= models.CharField(max_length = 2000, null = True)
	raise_factor 				= models.FloatField(null=True,default=1)
	vef_factor 					= models.FloatField(null=True,default=1)
	remark_for_asr	 			= models.CharField(max_length = 2000, null = True)
	max_temp	 	 			= models.FloatField(null = True)
	no_of_day	 				= models.IntegerField(null = True)
	max_etd_discharge 			= models.DateField(null=True)
	heating_instruction 		= models.CharField(max_length = 200, null = True)
	column_for_pv	 			= models.CharField(max_length = 2000, null = True)
	parent_voyage       		= models.FloatField(null=True,default=0)
	detail_plan         		= models.IntegerField(default=0)
	cost_clause 	 			= models.CharField(max_length = 2000, null = True)
	bp_formula          		= models.IntegerField(default=0)
	late_nomination  			= models.IntegerField(null = True)
	bunker_observed  			= models.IntegerField(null = True)
	crude_oil_wash  			= models.IntegerField(null = True)
	bunker_remarks  			= models.CharField(max_length = 2000, null = True)
	referencess  				= models.CharField(max_length = 200, null = True)
	nomination_date 			= models.DateField(null=True)
	crude_fuel_list     		= models.CharField(max_length = 200, null = True)
	pv_status     				= models.CharField(max_length = 200, null = True)
	edit_reason 				= models.CharField(max_length = 2000, null = True)
	invoice_status  			= models.IntegerField(null = True)
	edit_tasks 					= models.CharField(max_length = 2000, null = True)
	operation_remarks   		= models.CharField(max_length = 2000, null = True)

class Discharge_date(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 						= models.ForeignKey(Voyage,null= True,on_delete=models.PROTECT)
	max_etd_discharge 			= models.DateTimeField(null=True)

class client_pricing(models.Model):
	def __unicode__(self):
		return '%s' (self.id)
	client 						= models.ForeignKey(Client,null=True,on_delete=models.PROTECT)
	price 						= models.FloatField(null=True)
	price_type 					= models.CharField(max_length=100,null=True)
	rate 		    			= models.FloatField(null=True)

class invoice_pool(models.Model):
	def __unicode__(self):
		return '%s' (self.id)
	client 		 				= models.ForeignKey(Client,null=True,on_delete=models.PROTECT)
	address 	 				= models.CharField(max_length=200,null=True)
	invoice_pool 				= models.CharField(max_length=200,null=True)
	email 		 				= models.CharField(max_length=200,null=True)
	email_cc	 				= models.CharField(max_length=200,null=True)
	address1 	 				= models.CharField(max_length=200,null=True)
	address2 	 				= models.CharField(max_length=200,null=True)
	address3 	 				= models.CharField(max_length=200,null=True)

class pool_address_ship(models.Model):
	def __unicode__(self):
		return '%s' (self.id)
	ship 	 					= models.ForeignKey(Ship, null= True, on_delete = models.CASCADE)
	pool 	 					= models.ForeignKey(invoice_pool,null=True,on_delete=models.CASCADE)
	client 	 					= models.ForeignKey(Client,null=True,on_delete=models.CASCADE)
	address  					= models.CharField(max_length=200,null=True)
	email 	 					= models.CharField(max_length=200,null=True)
	email_cc 					= models.CharField(max_length=200,null=True)
	address1 					= models.CharField(max_length=200,null=True)
	address2 					= models.CharField(max_length=200,null=True)
	address3 					= models.CharField(max_length=200,null=True)


class Invoice(models.Model):
	def __unicode__(self):
		return '%s' (self.id)
	voyage 				   		= models.ForeignKey(Voyage,null=True,on_delete=models.PROTECT)
	status  			   		= models.CharField(max_length=100,null=True)
	invoice_no  		   		= models.CharField(max_length=100,null=True)
	invoice_date  		   		= models.DateTimeField(default=datetime.now,blank=True)
	proj_name  			   		= models.CharField(max_length=100,null=True)
	mail 				   		= models.CharField(max_length=100,null=True)
	proj_id  			   		= models.CharField(max_length=100,null=True)
	proj_type  			   		= models.CharField(max_length=100,null=True)
	client_address		   		= models.CharField(max_length=200,null=True)
	payment_status 		   		= models.CharField(max_length=100,null=True)	##paid or unpaid
	invoice_amount  	   		= models.FloatField(null=True)
	received_date  		   		= models.DateField( null = True)
	dollar_received 	   		= models.FloatField(null=True)
	remark 			 	   		= models.CharField(max_length=100,null=True)
	cancel_invoice 		   		= models.IntegerField(null = True,default=0)
	rupees_received 	   		= models.FloatField(null=True)
	dollars 		 	   		= models.FloatField(null=True)
	pdf_path 			   		= models.CharField(max_length=100,null=True)
	pool 				   		= models.ForeignKey(invoice_pool,null=True,on_delete=models.PROTECT)
	sent_mail_date 		   		= models.DateField( null = True)
	client 				   		= models.ForeignKey(Client,null=True,on_delete=models.PROTECT)
	mail 				   		= models.CharField(max_length=200,null=True)
	mail_to 			   		= models.CharField(max_length=200,null=True)
	mail_cc 			   		= models.CharField(max_length=200,null=True)
	mail_from 			   		= models.CharField(max_length=200,null=True)
	active 		   		   		= models.IntegerField(null = True,default=0)
	old_invoice_remark     		= models.CharField(max_length=200,null=True)
	address1 	 		   		= models.CharField(max_length=200,null=True)
	address2 	 		   		= models.CharField(max_length=200,null=True)
	address3 	 		   		= models.CharField(max_length=200,null=True)
	voyage_no 			   		= models.CharField(max_length = 200, null = True)

class invoice_details(models.Model):
	def __unicode__(self):
		return '%s' (self.id)
	invoice 					= models.ForeignKey(Invoice,null=True,on_delete=models.CASCADE)
	description					= models.CharField(max_length=100,null=True)
	unit_cost 					= models.FloatField(null=True)
	quantity 					= models.IntegerField(null = True)
	price 						= models.FloatField(null=True)
	term 						= models.CharField(max_length=200,null=True)
	cancel_invoice  			= models.IntegerField(null = True,default=0)

class due_date_details(models.Model):
	def __unicode__(self):
		return '%s' (self.id)
	invoice 					= models.ForeignKey(Invoice,null=True,on_delete=models.CASCADE)
	due_date  					= models.DateField( null = True)
	send_date    				= models.DateField( null = True)
	cancel_invoice  			= models.IntegerField(null = True)

class daily_log(models.Model):
	def __unicode__(self):
		return '%s' (self.id)
	invoice_date				= models.DateField(null = True)
	vessel_name     			= models.CharField(max_length=100,null=True)
	voy_no 						= models.CharField(max_length=100,null=True)
	client 						= models.CharField(max_length=100,null=True)
	invoice_amount  			= models.FloatField(null=True)
	invoice_no  				= models.CharField(max_length=100,null=True)
	selected_id     			= models.IntegerField(null = True)
	pdf_path 					= models.CharField(max_length=150,null=True)
	voyage 						= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	today 						= models.DateTimeField( null = True)
	mail 						= models.CharField(max_length=200,null=True)
	mail_cc 					= models.CharField(max_length=200,null=True)
	mail_from 					= models.CharField(max_length=200,null=True)

class inbox_invoice_details(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	invoice_date				= models.DateField(null = True)
	vessel_name     			= models.CharField(max_length=100,null=True)
	voy_no 						= models.CharField(max_length=100,null=True)
	client 						= models.CharField(max_length=100,null=True)
	invoice_amount  			= models.FloatField(null=True)
	invoice_no  				= models.CharField(max_length=100,null=True)
	pdf_path 					= models.CharField(max_length=150,null=True)
	voyage 						= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	mail 						= models.CharField(max_length=200,null=True)
	mail_cc 					= models.CharField(max_length=200,null=True)
	mail_from 					= models.CharField(max_length=200,null=True)
	sent_mail_date  			= models.DateField( null = True)

class Cargo_Grade(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	cargo_grade_name 	 		= models.CharField(max_length = 200, null = True)
	specific_gravity 	 		= models.FloatField(null = True)
	specific_heat 		 		= models.FloatField(null = True)
	pour_point 			 		= models.FloatField(null = True)
	cloud_point 	 	 		= models.FloatField(null = True)
	api 		 	 	 		= models.FloatField(null = True)
	flash_point 		 		= models.FloatField(null = True)
	density		 	 	 		= models.FloatField(null = True)
	melting_point 		 		= models.FloatField(null = True)
	specific_gravity_txt 		= models.CharField( max_length = 200, null = True)
	specific_heat_txt 	 		= models.CharField( max_length = 200, null = True)
	pour_point_txt  	 		= models.CharField( max_length = 200, null = True)
	cloud_point_txt      		= models.CharField( max_length = 200, null = True)
	tick 				 		= models.IntegerField(null = True)

class Country(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	country_name 	 			= models.CharField(max_length = 200, null = True)

class Port(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	country 					= models.ForeignKey(Country, null = True, on_delete=models.PROTECT)
	port_name 					= models.CharField(max_length = 300, null = True)
	lat 						= models.FloatField(null = True)
	lon 						= models.FloatField(null = True)
	source 						= models.CharField(max_length=300,null=True)

class Cargo_Grade_KV(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	cargo_grade 				= models.ForeignKey(Cargo_Grade, null = True, on_delete=models.PROTECT)
	Port 						= models.ForeignKey(Port, null = True, on_delete=models.PROTECT)
	CargoTemp 					= models.FloatField(null = True)
	KV 							= models.FloatField(null = True)

class InitialReport(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 						= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	cargo_grade 				= models.ForeignKey(Cargo_Grade, null = True, on_delete = models.PROTECT)
	etb_load_port 				= models.DateTimeField(null = True)
	etd_load_port 				= models.DateTimeField(null = True)
	eta_discharge_port 			= models.DateTimeField(null = True)
	etd_discharge_port 			= models.DateTimeField(null = True)
	load_port 					= models.ForeignKey(Port, null = True, on_delete = models.PROTECT, related_name='lp')
	discharge_port 				= models.ForeignKey(Port, null = True, on_delete = models.PROTECT, related_name='dp')
	quantity 					= models.FloatField(null = True)
	load_temp 					= models.FloatField(null = True)
	discharge_temp 				= models.FloatField(null = True)
	transit_temp_lb 			= models.FloatField(null = True)
	transit_temp_ub 			= models.FloatField(null = True)
	cargo_grade_no 				= models.IntegerField(null = True)
	load_temp_txt 				= models.CharField(max_length = 200, null = True)
	discharge_temp_txt 			= models.CharField(max_length = 200, null = True)
	transit_temp_txt 			= models.CharField(max_length = 200, null = True)
	quantity_txt 				= models.CharField(max_length = 200, null = True)
	blue_date 					= models.DateTimeField(null = True)
	laden_leg_distance 			= models.FloatField(null = True)
	current_temp_actual 		= models.FloatField(null = True)
	current_temp_proj 			= models.FloatField(null = True)
	chp_start_date 				= models.DateTimeField(null = True)
	chp_end_date 				= models.DateTimeField(null = True)
	additional_FO 				= models.FloatField(null = True)
	actual_benchmark 			= models.FloatField(null=True)
	loading_port 				= models.CharField(max_length = 200, null = True)
	discharging_port 			= models.CharField(max_length = 200, null = True)
	trans_temp 					= models.FloatField(null = True)
	raise_temp 					= models.FloatField(null=True)
	max_raise 					= models.FloatField(null=True)
	maintain_temp 				= models.FloatField(null=True)
	discharge_temp_pv 			= models.FloatField(null = True)
	percent_factor 				= models.FloatField(null=True,default=0)
	appo_last_day 				= models.CharField(max_length=50,null=True)
	load_temp_for_maintain  	= models.FloatField(null = True)
	trans_temp_for_maintain 	= models.FloatField(null = True)
	disch_temp_for_maintain 	= models.FloatField(null = True)
	default_etd_load_port 		= models.DateTimeField(null = True)
	ir_transit_temp_lb 			= models.FloatField(null = True)
	ir_transit_temp_ub 			= models.FloatField(null = True)
	specific_gravity 	 		= models.FloatField(null = True)
	specific_heat 		 		= models.FloatField(null = True)
	pour_point 			 		= models.FloatField(null = True)
	cloud_point 	 	 		= models.FloatField(null = True)
	api 		 	 	 		= models.FloatField(null = True)
	flash_point 		 		= models.FloatField(null = True)
	melting_point 		 		= models.FloatField(null = True)
	#load_port  				= models.CharField(max_length = 200, null = True)
	#disch_port  				= models.CharField(max_length = 200, null = True)

	

class Tank(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	tank_name 					= models.CharField(max_length = 200, null = True)
	row 						= models.IntegerField(null = True)
	column 						= models.IntegerField(null = True)

class Tank_Dimension(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	ship 						= models.ForeignKey(Ship, null = True, on_delete = models.PROTECT)
	tank 						= models.ForeignKey(Tank, null = True, on_delete = models.PROTECT)
	length 						= models.FloatField(null = True)
	breadth 					= models.FloatField(null = True)
	height 						= models.FloatField(null = True)
	volume  					= models.FloatField(null = True)

class DHT_head(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 							= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	date 							= models.DateTimeField(null = True)
	air_temp 						= models.FloatField(default=0.0, null = True)
	sea_temp 						= models.FloatField(default=0.0, null = True)
	wind_force 						= models.FloatField(default=0.0, null = True)
	deck_wetness 					= models.FloatField(default=0.0, null = True)
	wind_direction 					= models.FloatField(default=0.0, null = True)
	lat 							= models.CharField(max_length = 200, null = True)
	lon 							= models.CharField(max_length = 200, null = True)
	vessel_speed 					= models.FloatField(default=0.0, null = True)
	boiler_cargo_heating_foc 		= models.FloatField(default=0.0, null = True)
	boiler_non_cargo_heating_foc 	= models.FloatField(default=0.0, null = True)
	foc_me_aux 						= models.FloatField(default=0.0,null=True)
	fo_rob 							= models.FloatField(default=0.0, null = True)
	steam_pressure_dm 				= models.FloatField(default=0.0, null = True)
	condensate_temp_dm 				= models.FloatField(default=0.0, null = True)
	steam_temp_dm 					= models.FloatField(default=0.0, null = True)
	next_port 						= models.ForeignKey(Port, null = True, on_delete = models.PROTECT)
	eta_next_port 					= models.DateTimeField(null = True) #models.CharField(max_length = 200, null = True) #
	heating_hours 					= models.FloatField(default=0.0, null = True)
	ch_FO  							= models.FloatField(default=0.0, null = True)
	ch_MDO 							= models.FloatField(default=0.0, null = True)
	ch_MGO 							= models.FloatField(default=0.0, null = True)
	ch_LSFO  						= models.FloatField(default=0.0, null = True)
	ch_LSMGO  						= models.FloatField(default=0.0, null = True)
	ch_total_consumption  			= models.FloatField(default=0.0, null = True)
	power_FO  						= models.FloatField(default=0.0, null = True)
	power_MGO  						= models.FloatField(default=0.0, null = True)
	power_LSFO  					= models.FloatField(default=0.0, null = True)
	power_LSMGO  					= models.FloatField(default=0.0, null = True)
	power_total_consumption  		= models.FloatField(default=0.0, null = True)
	next_port_txt 					= models.CharField(max_length = 200, null = True)
	eta_next_port_txt 				= models.CharField(max_length = 200, null = True)
	port_next 						= models.CharField(max_length = 200, null = True)
	remark 							= models.TextField(max_length=1200, null=True) #models.CharField(max_length=200, null=True)
	idl 							= models.CharField(max_length = 50, null = True)
	blank_dht						= models.IntegerField(null = True)
	ch_ulsfo  						= models.FloatField(default=0.0, null = True)
	ch_vlsfo						= models.FloatField(default=0.0, null = True)
	power_ulsfo  					= models.FloatField(default=0.0, null = True)
	power_vlsfo						= models.FloatField(default=0.0, null = True)
	power_LSMDO 					= models.FloatField(default=0.0, null = True)
	power_MDO                       = models.FloatField(default=0.0, null = True)
	follow_remark 					= models.TextField(max_length=1200, null=True) 


class prorated_cons(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 							= models.ForeignKey(Voyage,null=True,on_delete=models.CASCADE)
	date 							= models.DateTimeField(null = True)
	cargo							= models.ForeignKey(InitialReport,null=True,on_delete=models.CASCADE)
	fo_cons 						= models.FloatField(null=True)

class apportionment_export(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	cargo_id  						= models.ForeignKey(InitialReport,null=True,on_delete=models.CASCADE)
	cargo_grade_no 					= models.IntegerField(null=True)
	prop_owner_cons 				= models.FloatField(null=True,default=0)
	prop_charter_cons 				= models.FloatField(null=True,default=0)
	ofriend_owner_cons 				= models.FloatField(null=True,default=0)
	ofriend_charter_cons 			= models.FloatField(null=True,default=0)
	cfriend_owner_cons 				= models.FloatField(null=True,default=0)
	cfriend_charter_cons 			= models.FloatField(null=True,default=0)
	date 							= models.DateTimeField(null=True)
	dht_head 						= models.ForeignKey(DHT_head,null=True,on_delete=models.CASCADE)
	remark 							= models.CharField(max_length=400,null=True)

class apportionment_export_grade_wise(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	apportioment 				 = models.ForeignKey(apportionment_export,null=True,on_delete=models.CASCADE)
	prop_charter_high_sulphur    = models.FloatField(null=True,default=0)
	prop_owner_high_sulphur      = models.FloatField(null=True,default=0)
	prop_charter_low_sulphur     = models.FloatField(null=True,default=0)
	prop_owner_low_sulphur       = models.FloatField(null=True,default=0)
	prop_charter_gas             = models.FloatField(null=True,default=0)
	prop_owner_gas               = models.FloatField(null=True,default=0)
	ofriend_owner_high_sulphur   = models.FloatField(null=True,default=0)
	ofriend_charter_high_sulphur = models.FloatField(null=True,default=0)
	ofriend_charter_low_sulphur  = models.FloatField(null=True,default=0)
	ofriend_owner_low_sulphur    = models.FloatField(null=True,default=0)
	ofriend_charter_gas          = models.FloatField(null=True,default=0)
	ofriend_owner_gas            = models.FloatField(null=True,default=0)
	cfriend_owner_high_sulphur   = models.FloatField(null=True,default=0)
	cfriend_charter_high_sulphur = models.FloatField(null=True,default=0)
	cfriend_charter_low_sulphur  = models.FloatField(null=True,default=0)
	cfriend_owner_low_sulphur    = models.FloatField(null=True,default=0)
	cfriend_charter_gas          = models.FloatField(null=True,default=0)
	cfriend_owner_gas            = models.FloatField(null=True,default=0)


class DHT_tank_wise(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	dht_head 					= models.ForeignKey(DHT_head, null = True, on_delete = models.PROTECT)
	tank 						= models.ForeignKey(Tank, null = True, on_delete = models.PROTECT)
	cargo 						= models.ForeignKey(InitialReport, null = True, on_delete = models.PROTECT)
	quantity 					= models.FloatField(null = True)
	rt_top 						= models.FloatField(null = True)
	rt_middle 					= models.FloatField(null = True)
	rt_bottom 					= models.FloatField(null = True)
	mn_top 						= models.FloatField(null = True)
	mn_middle 					= models.FloatField(null = True)
	mn_bottom 					= models.FloatField(null = True)
	condensate_temp 			= models.FloatField(null = True)
	avg_temp 					= models.FloatField(null = True)
	remote 						= models.IntegerField(null = True)
	manual 						= models.IntegerField(null = True)
	raise_temp 					= models.FloatField(null = True)
	apportionment 				= models.IntegerField(null = True, default = 1) #me. for apportionment. must be 0 or 1
	#remote_manual = models.CharField(max_length = 200, null = True)

class DHT_tank_wise_appo(models.Model): #tank wise model for apportionment
	def __unicode__(self):
		return '%s' % (self.id)
	dht_head 					= models.ForeignKey(DHT_head, null = True, on_delete = models.PROTECT)
	tank 						= models.ForeignKey(Tank, null = True, on_delete = models.PROTECT)
	cargo 						= models.ForeignKey(InitialReport, null = True, on_delete = models.PROTECT)
	quantity 					= models.FloatField(null = True)
	rt_top 						= models.FloatField(null = True)
	rt_middle 					= models.FloatField(null = True)
	rt_bottom 					= models.FloatField(null = True)
	mn_top 						= models.FloatField(null = True)
	mn_middle 					= models.FloatField(null = True)
	mn_bottom 					= models.FloatField(null = True)
	condensate_temp 			= models.FloatField(null = True)
	avg_temp 					= models.FloatField(null = True)
	remote 						= models.IntegerField(null = True)
	manual 						= models.IntegerField(null = True)
	apportionment 				= models.IntegerField(null = True, default = 1) #me. for apportionment. must be 0 or 1


class DHT_grade_wise(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	dht_head 					= models.ForeignKey(DHT_head, null = True, on_delete = models.PROTECT)
	cargo 						= models.ForeignKey(InitialReport, null = True, on_delete = models.PROTECT)
	quantity 					= models.FloatField(null = True)
	temperature 				= models.FloatField(null = True)
	heating_flag 				= models.NullBooleanField(null = True)
	heating_type 				= models.IntegerField(null = True)
	foc_total 					= models.FloatField(null = True)
	foc_MLT 					= models.FloatField(null = True)
	foc_MALT 					= models.FloatField(null = True)
	foc_HU 						= models.FloatField(null = True)
	date 						= models.DateTimeField(null = True)
	time 						= models.DateTimeField(null = True)
	# heating type = 0 for MLT, 1 for heat up, 2 for MALT

class DHT_ROBS(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	dht 	  		   = models.ForeignKey(DHT_head, null = True, on_delete = models.CASCADE)
	rob_hsfo  		   = models.FloatField(null=True, default = 0)
	rob_lsfo  		   = models.FloatField(null=True, default = 0)
	rob_lsmgo 		   = models.FloatField(null=True, default = 0)
	rob_mgo   		   = models.FloatField(null=True, default = 0)
	rob_mdo   		   = models.FloatField(null=True, default = 0)
	rob_ulsfo  		   = models.FloatField(null=True, default = 0)
	rob_vlsfo  		   = models.FloatField(null=True, default = 0)

	ae_hsfo   		   = models.FloatField(null=True, default = 0)
	ae_lsfo   		   = models.FloatField(null=True, default = 0)
	ae_lsmgo  		   = models.FloatField(null=True, default = 0)
	ae_mgo    		   = models.FloatField(null=True, default = 0)
	ae_mdo    		   = models.FloatField(null=True, default = 0)
	ae_ulsfo   		   = models.FloatField(null=True, default = 0)
	ae_vlsfo  		   = models.FloatField(null=True, default = 0)

	me_hsfo   		   = models.FloatField(null=True, default = 0)
	me_lsfo   		   = models.FloatField(null=True, default = 0)
	me_lsmgo  		   = models.FloatField(null=True, default = 0)
	me_mgo    		   = models.FloatField(null=True, default = 0)
	me_mdo    		   = models.FloatField(null=True, default = 0)
	me_ulsfo   		   = models.FloatField(null=True, default = 0)
	me_vlsfo  		   = models.FloatField(null=True, default = 0)

	cargo_hsfo		   = models.FloatField(null=True, default = 0)
	cargo_lsfo		   = models.FloatField(null=True, default = 0)
	cargo_lsmgo		   = models.FloatField(null=True, default = 0)
	cargo_mgo  		   = models.FloatField(null=True, default = 0)
	cargo_mdo   	   = models.FloatField(null=True, default = 0)
	cargo_ulsfo   	   = models.FloatField(null=True, default = 0)
	cargo_vlsfo  	   = models.FloatField(null=True, default = 0)

	power_hsfo         = models.FloatField(null=True, default = 0)
	power_lsfo         = models.FloatField(null=True, default = 0)
	power_lsmgo        = models.FloatField(null=True, default = 0)
	power_mgo          = models.FloatField(null=True, default = 0)
	power_mdo          = models.FloatField(null=True, default = 0)
	power_ulsfo        = models.FloatField(null=True, default = 0)
	power_vlsfo        = models.FloatField(null=True, default = 0)

	boiler_other_hsfo  = models.FloatField(null=True, default = 0)
	boiler_other_lsfo  = models.FloatField(null=True, default = 0)
	boiler_other_lsmgo = models.FloatField(null=True, default = 0)
	boiler_other_mgo   = models.FloatField(null=True, default = 0)
	boiler_other_mdo   = models.FloatField(null=True, default = 0)
	boiler_other_ulsfo = models.FloatField(null=True, default = 0)
	boiler_other_vlsfo = models.FloatField(null=True, default = 0)
	 
	other_hsfo         = models.FloatField(null=True, default = 0)
	other_lsfo         = models.FloatField(null=True, default = 0)
	other_lsmgo        = models.FloatField(null=True, default = 0)
	other_mgo          = models.FloatField(null=True, default = 0)
	other_mdo          = models.FloatField(null=True, default = 0)
	other_ulsfo        = models.FloatField(null=True, default = 0)
	other_vlsfo        = models.FloatField(null=True, default = 0)

	tank_hsfo 		   = models.FloatField(null=True, default = 0)
	tank_lsfo 		   = models.FloatField(null=True, default = 0)
	tank_lsmgo		   = models.FloatField(null=True, default = 0)
	tank_mgo  		   = models.FloatField(null=True, default = 0)
	tank_mdo  		   = models.FloatField(null=True, default = 0)
	tank_ulsfo 		   = models.FloatField(null=True, default = 0)
	tank_vlsfo 		   = models.FloatField(null=True, default = 0)

	blst_hsfo 		   = models.FloatField(null=True, default = 0)
	blst_lsfo 		   = models.FloatField(null=True, default = 0)
	blst_lsmgo		   = models.FloatField(null=True, default = 0)
	blst_mgo  		   = models.FloatField(null=True, default = 0)
	blst_mdo  		   = models.FloatField(null=True, default = 0)
	blst_ulsfo   	   = models.FloatField(null=True, default = 0)
	blst_vlsfo  	   = models.FloatField(null=True, default = 0)

class CargoHeatingPlan(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 				= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	date 				= models.DateTimeField(null = True)
	cargo 				= models.ForeignKey(InitialReport, null = True, on_delete = models.PROTECT)
	temperature 		= models.FloatField(null = True)
	foc 				= models.FloatField(null = True)
	condensate_temp 	= models.FloatField(null = True)
	cargo_qty 			= models.FloatField(null = True)
	heating_hours 		= models.FloatField(null = True)
	update_date 		= models.DateTimeField(null = True)
	heat_from 			= models.CharField(max_length = 200, null = True)
	heat_to 			= models.CharField(max_length = 200, null = True)
	boiler_load 		= models.FloatField(null = True)
	boiler_eff 			= models.FloatField(null = True )
	total_foc 			= models.FloatField(null = True)
	power_pack 			= models.FloatField(null = True)
	rec_heating_hours 	= models.FloatField(null = True)
	sea_temp 		    = models.FloatField(null = True)
	air_temp 		    = models.FloatField(null = True)
	wind_force 		    = models.FloatField(null = True)
	wind_dir 		    = models.FloatField(null = True)
	idl 		        = models.CharField(max_length = 50, null = True)
	chk_veg		        = models.CharField(max_length = 50, null = True)
	view_part	        = models.IntegerField(null = True)


class eeoi(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 				= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	cargo 				= models.ForeignKey(InitialReport, null = True, on_delete = models.PROTECT)
	no_of_day			= models.FloatField(null = True)
	actual_to_maintain	= models.FloatField(null = True)
	actual_total		= models.FloatField(null = True)
	proj_projected		= models.FloatField(null = True)
	proj_total			= models.FloatField(null = True)
	bench_to_maintain	= models.FloatField(null = True)
	bench_to_raise		= models.FloatField(null = True)
	bench_total			= models.FloatField(null = True)
	mtday_actual		= models.FloatField(null = True)
	mtday_proj			= models.FloatField(null = True)
	mtday_bench			= models.FloatField(null = True)
	amb_temp			= models.FloatField(null = True)
	wind_temp			= models.FloatField(null = True)
	deck_wetness		= models.FloatField(null = True)
	net_fuel			= models.FloatField(null = True)
	prorated_actual		= models.FloatField(null = True)
	prorated_proj		= models.FloatField(null = True)
	gms_day				= models.FloatField(null = True)
	eeoi				= models.FloatField(null = True)
	total_pi 			= models.FloatField(null = True)
	total_act_total     = models.FloatField(null = True)
	total_bench_total   = models.FloatField(null = True)


def get_file_path(instance, filename):
	ext     			= filename.split('.')[-1]
	ship_id 			= instance.ship
	type_name 			= instance.types
	filename 			= "%s.%s" % (""+str(ship_id)+str(type_name), ext)
	if type_name!="Other":
		try:
			os.remove('chm/hb/static/documents/'+filename)
		except:
			pass
	return os.path.join('chm/hb/static/documents/', filename)


class uploader(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	ship 			= models.IntegerField(null = True)
	voyage_no 		= models.CharField(max_length = 200, null = True)
	docQ88 			= models.FileField(upload_to=get_file_path,null=True)
	types 			= models.CharField( max_length = 200, null = True)
	voyage 			= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	upload_date 	= models.DateField( null = True)


class upload_chp_log(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	ship 			= models.IntegerField(null = True)
	voyage_no 		= models.CharField(max_length = 200, null = True)
	docQ88 			= models.FileField(upload_to=get_file_path,null=True)
	types 			= models.CharField( max_length = 200, null = True)
	voyage 			= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	upload_date 	= models.DateField( null = True)


def get_chp_path(instance, filename):
	ext       		= filename.split('.')[-1]
	ship_id   		= instance.ship
	type_name 		= instance.types
	my_ids 	  		= uuid.uuid1()
	encrys    		= my_ids
	filename  		= "%s.%s" % (""+str(ship_id)+str(type_name)+str(encrys), ext)
	return os.path.join('chm/hb/static/champ_static/documents', filename)


class chp_uploader(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	ship 			= models.IntegerField(null = True)
	voyage_no 		= models.CharField(max_length = 200, null = True)
	docQ88 			= models.FileField(upload_to=get_chp_path,null=True)
	types 			= models.CharField( max_length = 200, null = True)
	voyage 			= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	upload_date 	= models.DateField( null = True)

class Users(models.Model):
	user 			= models.OneToOneField(User, null = True)
	user_type 		= models.CharField(max_length = 150, null = True)
	ship 			= models.ForeignKey(Ship, null= True, on_delete = models.PROTECT)
	voyage_manager 	= models.ForeignKey(Voyage_Manager, null = True, on_delete = models.PROTECT)
	pool 			= models.ForeignKey(Pool, null = True, on_delete = models.PROTECT)
	client 			= models.ForeignKey(Client, null = True, on_delete = models.PROTECT)
	email			= models.CharField(max_length = 500, null = True)



class Feedback(models.Model):
	def __unicode__(self):
		return self.id
	name 			= models.CharField(max_length=200,null=True)
	email 			= models.CharField(max_length=200,null=True)
	detail 			= models.CharField(max_length=500,null=True)
	e_date 			= models.DateTimeField(auto_now_add=True)

class Bin_File(models.Model):
	def __unicode__(self):
		return self.id
	log_file 		= models.FileField(upload_to='chm/hb/static/champ_static/log_files',null=True)


class login_log(models.Model):
	def __unicode__(self):
		return self.id
	user_id 			= models.ForeignKey(User,null=True)
	ip_adress			= models.CharField(max_length = 200, null = True)
	country				= models.CharField(max_length=200, null=True)
	state				= models.CharField(max_length=200,null=True)
	city				= models.CharField(max_length=200,null=True)
	e_date				= models.DateTimeField(auto_now_add=True)

class bunker_details(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 				= models.ForeignKey(Voyage, null = True, on_delete = models.CASCADE)
	date 				= models.DateTimeField(null = True)
	hsfo  				= models.FloatField(null=True, default = 0)
	lsfo  				= models.FloatField(null=True, default = 0)
	lsmgo 				= models.FloatField(null=True, default = 0)
	vlsfo   			= models.FloatField(null=True, default = 0)
	ulsfo   			= models.FloatField(null=True, default = 0)
	mgo   				= models.FloatField(null=True, default = 0)
	mdo   				= models.FloatField(null=True, default = 0)

class route_weather(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 		  		= models.ForeignKey(Voyage,null=True,on_delete=models.CASCADE)
	sea_temp 	  		= models.FloatField(null=True)
	air_temp 	  		= models.FloatField(null=True)
	wind_force 	  		= models.FloatField(null=True)
	wind_dir 	  		= models.FloatField(null=True)
	lat 		  		= models.FloatField(null=True)
	lon 		  		= models.FloatField(null=True)
	speed 		  		= models.FloatField(null=True)
	date 		  		= models.DateTimeField(null=True)
	seca_eca      		= models.IntegerField(null=True)
	precipitation 		= models.FloatField(null=True)

class new_users(models.Model):
	user 			 = models.ForeignKey(User,null=True)
	change_password  = models.CharField(max_length = 150, null = True)
	voyage_manager 	 = models.ForeignKey(Voyage_Manager, null = True, on_delete = models.PROTECT)
	pool 			 = models.ForeignKey(Pool, null = True, on_delete = models.PROTECT)
	client 			 = models.ForeignKey(Client, null = True, on_delete = models.PROTECT)
	changed_pwd_date = models.DateTimeField(auto_now_add=True)

def get_annual_file_path(instance, filename):
	ext       		= filename.split('.')[-1]
	my_id 	  		= uuid.uuid1()
	encry     		= my_id
	filename  		= "%s.%s" % (""+str(encry), ext)
	return os.path.join('chm/hb/static/champ_static/documents', filename)

class annual_uploader(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	client 			= models.ForeignKey(Client, null = True, on_delete = models.CASCADE)
	docQ88 			= models.FileField(upload_to=get_annual_file_path,null=True)
	types 			= models.CharField( max_length = 200, null = True)
	upload_date 	= models.DateField( null = True)

class intermediate_port(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 			= models.ForeignKey(Voyage,null=True,on_delete=models.CASCADE)
	port 			= models.ForeignKey(Port,null=True,on_delete=models.CASCADE)
	eta 			= models.DateTimeField(null=True)
	etd 			= models.DateTimeField(null=True)
	port_type 		= models.CharField(max_length=150,null=True)

class report_heading(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	client   = models.ForeignKey(Client, null=True ,on_delete=models.PROTECT)
	pool 	 = models.ForeignKey(Pool, null=True ,on_delete=models.PROTECT)
	head1 	 = models.TextField(max_length=1200, null=True)
	head2 	 = models.TextField(max_length=1200, null=True)
	head3 	 = models.TextField(max_length=1200, null=True)
	head4 	 = models.TextField(max_length=1200, null=True)
	head5 	 = models.TextField(max_length=1200, null=True)
	timex    = models.CharField(max_length = 50, null = True)


class bunker_price(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	price 	 = models.FloatField(null=True)
	month 	 = models.CharField(max_length = 50, null = True)
	year 	 = models.CharField(max_length = 10, null = True)

class api_key(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	key=models.CharField(max_length=50,null=True)
	user_id=models.ForeignKey(Client,null=True,on_delete=models.PROTECT)
	user_type=models.CharField(max_length=20,null=True)

class request_count(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	key=models.ForeignKey(api_key,on_delete=models.PROTECT)
	frequency=models.IntegerField(null=True,default=0)
	req_date=models.DateField(null=True)


class error(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	error = models.CharField(max_length = 200, null = True)

class update_asr(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	dht_date = models.DateTimeField(null = True)
	voyage 			= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	avg_temp 		= models.FloatField( null = True)
	proj_temp		 = models.FloatField( null = True )
	cargo_grade_no = models.IntegerField(null = True)

class route(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 		= models.ForeignKey(Voyage,null=True,on_delete=models.PROTECT)
	lat 		= models.FloatField(null=True)
	lon 		= models.FloatField(null=True)
	distance 	= models.FloatField(null=True)
	dht 		= models.ForeignKey(DHT_head,null=True,on_delete=models.PROTECT)


class etherm_DHT_head(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 							= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	date 							= models.DateTimeField(null = True)


class etherm_DHT_tank_wise(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	dht_head 		= models.ForeignKey(etherm_DHT_head, null = True, on_delete = models.PROTECT)
	tank 			= models.ForeignKey(Tank, null = True, on_delete = models.PROTECT)
	cargo 			= models.ForeignKey(InitialReport, null = True, on_delete = models.PROTECT)
	quantity 		= models.FloatField(null = True)
	rt_top 			= models.FloatField(null = True)
	rt_middle 		= models.FloatField(null = True)
	rt_bottom 		= models.FloatField(null = True)
	mn_top 			= models.FloatField(null = True)
	mn_middle 		= models.FloatField(null = True)
	mn_bottom 		= models.FloatField(null = True)
	condensate_temp = models.FloatField(null = True)
	avg_temp 		= models.FloatField(null = True)
	remote 			= models.IntegerField(null = True)
	manual 			= models.IntegerField(null = True)


class etherm_initial_CHP_Head(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 			= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	date 			= models.DateTimeField(null = True)
	cargo_qty 		= models.FloatField(null = True)
	heating_hours 	= models.FloatField(null = True)
	plan_type 		= models.CharField(max_length = 200, null = True)
	heat_from 		= models.CharField(max_length = 200, null = True)
	heat_to 		= models.CharField(max_length = 200, null = True)
	boiler_load 	= models.FloatField(null = True)
	boiler_eff 		= models.FloatField(null = True )
	total_foc 		= models.FloatField(null = True)
	power_pack 		= models.FloatField(null = True)
	air_temp 		= models.FloatField(null = True)
	sea_temp 		= models.FloatField(null = True)


class etherm_initial_CHP_Gradewise(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	chp_head 		= models.ForeignKey(etherm_initial_CHP_Head, null = True, on_delete = models.CASCADE)
	cargo 			= models.ForeignKey(InitialReport, null = True, on_delete = models.PROTECT)
	temperature 	= models.FloatField(null = True)
	foc 			= models.FloatField(null = True)
	condensate_temp = models.FloatField(null = True)
	update_date 	= models.DateTimeField(null = True)





class etherm_chp_export_head(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	date 			= models.DateTimeField(null = True)
	air_temp 		= models.FloatField(null = True)
	sea_temp 		= models.FloatField(null = True)
	wind_dir 		= models.FloatField(null = True)
	wind_force 		= models.FloatField(null = True)
	seca 			= models.FloatField(null = True)
	foc 			= models.FloatField(null = True)
	focs 			= models.FloatField(null = True)
	heating_hours 	= models.FloatField(null = True)
	voyage 			= models.ForeignKey(Voyage, null = True, on_delete = models.CASCADE)


class etherm_chp_export_gradewise(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	chp_head 		= models.ForeignKey(etherm_chp_export_head, null = True, on_delete = models.CASCADE)
	cargo_grade 	= models.ForeignKey(InitialReport, null = True, on_delete = models.PROTECT)
	temperature 	= models.FloatField(null = True)
	foc          	= models.FloatField(null = True)
	voyage 			= models.ForeignKey(Voyage, null = True, on_delete = models.CASCADE)

class Weather_doc(models.Model):
	dt = models.DateTimeField(auto_now_add=True, null=True)
	file = models.FileField(upload_to=settings.WEATHER_PATH)

class rob_mapping_temp(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	ship = models.ForeignKey(Ship, null = True, on_delete=models.PROTECT)
	details = models.TextField(null=True)
	footer_row=models.FloatField(null=True)
	start_row=models.FloatField(null=True)
	end_row=models.FloatField(null=True)

class dht_tank_mapping(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	ship = models.ForeignKey(Ship,null = True, on_delete=models.PROTECT)
	tank = models.ForeignKey(Tank, null = True, on_delete = models.PROTECT)
	tank_aliesis = models.TextField(null=True)

class api_chp(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 			= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	date 			= models.DateTimeField(null = True)
	cargo 			= models.ForeignKey(InitialReport, null = True, on_delete = models.PROTECT)
	temperature 	= models.FloatField(null = True)
	foc 			= models.FloatField(null = True)
	condensate_temp = models.FloatField(null = True)
	cargo_qty 		= models.FloatField(null = True)
	heating_hours 	= models.FloatField(null = True)
	update_date 	= models.DateTimeField(null = True)
	heat_from 		= models.CharField(max_length = 200, null = True)
	heat_to 		= models.CharField(max_length = 200, null = True)
	boiler_load 	= models.FloatField(null = True)
	boiler_eff 		= models.FloatField(null = True )
	total_foc 		= models.FloatField(null = True)
	power_pack 		= models.FloatField(null = True)
	rec_heating_hours 	= models.FloatField(null = True)
	sea_temp 		    = models.FloatField(null = True)
	air_temp 		    = models.FloatField(null = True)
	wind_force 		    = models.FloatField(null = True)
	wind_dir 		    = models.FloatField(null = True)
	idl 		        = models.CharField(max_length = 50, null = True)
	chk_veg		        = models.CharField(max_length = 50, null = True)
	view_part	        = models.IntegerField(null = True)

class chp_upload_list(models.Model):
	chp_dt   = models.DateTimeField(auto_now_add=True, null=True)
	file 	 = models.FileField(upload_to=settings.CHP_PATH)

class set_auto_manual(models.Model):
	voyage 		= 	models.ForeignKey(Voyage,null=True,on_delete=models.PROTECT)
	plan_type   =   models.CharField(max_length=10,default="auto")

class CloneTempOptimum(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 			= models.ForeignKey(Voyage, null = True, on_delete = models.PROTECT)
	date 			= models.DateTimeField(null = True)
	cargo 			= models.ForeignKey(InitialReport, null = True, on_delete = models.PROTECT)
	temperature 	= models.FloatField(null = True)
	foc 			= models.FloatField(null = True)
	condensate_temp = models.FloatField(null = True)
	cargo_qty 		= models.FloatField(null = True)
	heating_hours 	= models.FloatField(null = True)
	update_date 	= models.DateTimeField(null = True)
	heat_from 		= models.CharField(max_length = 200, null = True)
	heat_to 		= models.CharField(max_length = 200, null = True)
	boiler_load 	= models.FloatField(null = True)
	boiler_eff 		= models.FloatField(null = True )
	total_foc 		= models.FloatField(null = True)
	power_pack 		= models.FloatField(null = True)
	rec_heating_hours 	= models.FloatField(null = True)
	sea_temp 		    = models.FloatField(null = True)
	air_temp 		    = models.FloatField(null = True)
	wind_force 		    = models.FloatField(null = True)
	wind_dir 		    = models.FloatField(null = True)
	idl 		        = models.CharField(max_length = 50, null = True)
	chk_veg		        = models.CharField(max_length = 50, null = True)
	view_part	        = models.IntegerField(null = True)
	plan_type           = models.CharField(max_length = 20, null = True)


class ullage_log(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	voyage 	= models.ForeignKey(Voyage,null=True,on_delete=models.PROTECT)
	power_pack = models.FloatField(null = True)
	tank 	   = models.TextField(null=True)


def get_chp_documents(instance,filename):
	client_name = instance.client.client_name
	try:
		os.remove('chm/hb/static/chm_documents/'+str(client_name)+'/'+str(filename))
	except:
		pass
	return os.path.join('chm/hb/static/chm_documents/',str(client_name)+'/'+str(filename))


def get_chp_documents(instance,filename):
	try:
		client_name = instance.client.client_name
		doc_type    = ''
	except:
		client_name = 'CHP Template'
		doc_type    = instance.docs_types
	try:
		if client_name!='CHP Template':
			os.remove('hb/static/chm_documents/'+str(client_name)+'/'+str(filename))
		else:
			os.remove('hb/static/chm_documents/CHP Template/'+str(doc_type)+'/'+str(filename))
	except:
		pass

	if client_name!='CHP Template':
		return os.path.join('hb/static/chm_documents/',str(client_name)+'/'+str(filename))
	else:
		return os.path.join('hb/static/chm_documents/CHP Template/',str(doc_type)+'/'+str(filename))



class chm_document_uploader(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)
	docs_name 		= models.CharField(max_length = 200, null = True)
	link_docs 		= models.FileField(upload_to=get_chp_documents,null=True)
	docs_types 		= models.CharField( max_length = 200, null = True)
	upload_date 	= models.DateField( null = True)
	flag     		= models.CharField(max_length = 200, null = True)
	client 		 	= models.ForeignKey(Client,null=True,on_delete=models.CASCADE)

class email_mirror_status(models.Model):
	email_date 			= models.DateTimeField(db_index=True,auto_now_add=True)
	email_rec_date 		= models.DateTimeField(db_index=True,null=True)
	report_date 		= models.DateTimeField(db_index=True,null=True)
	email_subject 		= models.TextField(null=True)
	email_sender		= models.CharField(max_length=200,null=True)
	u_id 				= models.IntegerField(db_index=True,null=True)
	status 				= models.BooleanField()
	encoded_data_status = models.BooleanField()
	vessel 				= models.ForeignKey(Ship,on_delete=models.CASCADE,null=True)
	error_msg			= models.CharField(max_length=200,null=True)
	source 				= models.CharField(max_length=50,null=True)


class mirror_database(models.Model):
	mirror_date 		=	models.DateTimeField(db_index=True,auto_now_add=True)
	vessel 				=	models.ForeignKey(Ship,on_delete=models.CASCADE,null=True)
	get_uid 			=	models.CharField(max_length = 200, null = True)
	voyage_no 			= 	models.CharField(max_length = 200, null = True)
	mirror_data			= 	models.CharField(max_length = 20000, null = True)
	voyage_id			= 	models.CharField(max_length = 200, null = True)


# class upgrade_dummy_vessel(models.Model):
# 	def __unicode__(self):
# 		return '%s' % (self.id)
# 	entry_date  	= models.DateTimeField(auto_now_add = True)
# 	old_ship_id     = models.CharField(max_length = 200, null = True)
# 	voyage_no 		= models.CharField(max_length = 200, null = True)
# 	client_name		= models.CharField(max_length = 200, null = True)	
# 	voyage_id		= models.CharField(max_length = 200, null = True)
# 	new_ship_id     = models.CharField(max_length = 200, null = True)
# 	btn_label       = models.CharField(max_length = 200, null = True)
# 	ship_name		= models.CharField(max_length = 200, null = True)
# 	pool_name		= models.CharField(max_length = 200, null = True)
# 	username		= models.CharField(max_length = 200, null = True)


class rob_header(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)		
	labels		= models.CharField(max_length = 200, null = True)	
	

class otp_verification(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)	
	otps 				= models.TextField(max_length=100, null=True)
	current_date		= models.CharField(max_length=200, null=True)
	user_name			= models.CharField(max_length=200,null=True)


class view_master_filter(models.Model):
	def __unicode__(self):
		return '%s' % (self.id)	
	voyage_id			= models.TextField(max_length=100, null=True)
	entry_date			= models.CharField(max_length=200, null=True)
	user_name			= models.CharField(max_length=200,null=True)