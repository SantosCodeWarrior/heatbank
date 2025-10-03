from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
import os
import time
from collections import Counter
import numpy as np
from django.shortcuts import render_to_response
from django.contrib.auth import authenticate, login
from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import HttpResponseRedirect
from django.core.urlresolvers import reverse
from champ.forms import DocumentForm
from django.contrib.auth.models import User
import math
import urllib2
import urlparse
from django.views.decorators.csrf import csrf_exempt
from decimal import *


def import_export(request):

	#return HttpResponse(json.dumps("done"))
	return render_to_response('data_display/import_export.html',{})

@csrf_exempt
def import_data(request):
	data_array      = json.loads(request.POST['data'])
	selected_client = request.POST['selected']
	
	if selected_client=="voyage_id":
		for x in data_array['table_list']:	
			vm = models.Voyage_Manager.objects.filter(vm_name=x['vm_name']).first()	
			voyage_no      		= x['voyage_no']
			total_grades   		= x['total_grades']
			heating_system 		= x['heating_system']
			foc_total_actual 	= x['foc_total_actual']
			foc_total_proj 		= x['foc_total_proj']			
			total_bench 		= x['total_bench']
			avg_maintain		= x['avg_maintain']
			avg_day 			= x['avg_day']
			pv_complete_date    = x['pv_complete_date']
			remark 				= x['remark']
			#ship_id 			= x['ship_id']
			voyage_manager_id   = x['voyage_manager_id']			
			chp_update_date 	= x['chp_update_date']	
			dht_update_date 	= x['dht_update_date']			
			cancel_voyage   	= x['cancel_voyage']
			chk_ship_name_ki_id = models.Ship.objects.filter(ship_name=x['ship_name']).first()
			phele_check_hoga    = models.Voyage.objects.filter(ship_id=chk_ship_name_ki_id.id,voyage_no=voyage_no)			
			if phele_check_hoga.count()>0:					
				purana_voyage = phele_check_hoga.first()
				purana_voyage.voyage_no 		= x['voyage_no']
				purana_voyage.total_grades 		= x['total_grades']
				purana_voyage.heating_system 	= x['heating_system']
				purana_voyage.foc_total_actual  = x['foc_total_actual']
				purana_voyage.foc_total_proj    = x['foc_total_proj']
				purana_voyage.total_bench     	= x['total_bench']
				purana_voyage.avg_maintain     	= x['avg_maintain']
				purana_voyage.avg_day     		= x['avg_day']
				purana_voyage.remark     		= x['remark']
				purana_voyage.ship_id 			= chk_ship_name_ki_id.id
				purana_voyage.voyage_manager_id = vm.id				
				purana_voyage.cancel_voyage     = x['cancel_voyage']				
				purana_voyage.chp_update_date   = x['chp_update_date'][0:10]
				purana_voyage.dht_update_date   = x['dht_update_date'][0:10]				
				############################################################						
				if x['pv_complete_date']!= "None":			
					purana_voyage.pv_complete_date  = x['pv_complete_date']
				else:
					purana_voyage.pv_complete_date=None
						
				if x['chp_update_date']!="None":
					purana_voyage.chp_update_date  = x['chp_update_date']
				else:
					purana_voyage.chp_update_date  = None

				if x['dht_update_date']!="None":
					purana_voyage.dht_update_date  = x['dht_update_date']
				else:
					purana_voyage.dht_update_date  = None
				purana_voyage.save()
				print 'Purana Voyage updated...',purana_voyage
			else:
				naya_voyage = models.Voyage()
				naya_voyage.voyage_no 			= x['voyage_no']
				naya_voyage.total_grades 		= x['total_grades']
				naya_voyage.heating_system 		= x['heating_system']
				naya_voyage.foc_total_actual    = x['foc_total_actual']
				naya_voyage.foc_total_proj      = x['foc_total_proj']				
				naya_voyage.total_bench     	= x['total_bench']
				naya_voyage.avg_maintain     	= x['avg_maintain']
				naya_voyage.avg_day     		= x['avg_day']

				if x['pv_complete_date']!="None": 
					naya_voyage.pv_complete_date  = x['pv_complete_date']
				else:
					naya_voyage.pv_complete_date  = None

				naya_voyage.remark     			  = x['remark']
				naya_voyage.ship_id 			  = chk_ship_name_ki_id.id
				naya_voyage.voyage_manager_id	  = vm.id				
				if x['chp_update_date']!="None":
					naya_voyage.chp_update_date  = x['chp_update_date']
				else:
					naya_voyage.chp_update_date  = None
				
				if x['dht_update_date']!="None":
					naya_voyage.dht_update_date  = x['dht_update_date']
				else:
					naya_voyage.dht_update_date  = None
				naya_voyage.cancel_voyage     	 = x['cancel_voyage']
				naya_voyage.save()
				print 'New Voyage inserted..',naya_voyage

	if selected_client=="IR":
		for r in data_array['table_list']:
			chk_ship = models.Ship.objects.filter(ship_name=r['ship_name']).first()			
			vd 	     = models.Voyage.objects.filter(ship_id=chk_ship.id,voyage_no=r['voyage_no']).first()
			if vd:
				voyage_id   	= vd.id				
				check_grade_id  = models.Cargo_Grade.objects.filter(cargo_grade_name=r['cargo_grade_name']).first()
				ir_deta     	= models.InitialReport.objects.filter(voyage_id=vd.id,cargo_grade_no=r['cargo_grade_no'])
				if ir_deta.count()>0:
					purana_ir_hai = ir_deta.first()
					if r['etb_load_port']!="None":						
						purana_ir_hai.etb_load_port		= r['etb_load_port']
					else:
						purana_ir_hai.etb_load_port		= None

					if r['etd_discharge_port']!="None":									
						purana_ir_hai.etd_discharge_port = r['etd_discharge_port']
					else:
						purana_ir_hai.etd_discharge_port = None

					if r['eta_discharge_port']!="None":
						purana_ir_hai.eta_discharge_port = r['eta_discharge_port']
					else:
						purana_ir_hai.eta_discharge_port = None

					if r['chp_end_date']!="None": 
						purana_ir_hai.chp_end_date		= r['chp_end_date']
					else:
						purana_ir_hai.chp_end_date		= None

			 		if r['etd_load_port']!="None":
			 			purana_ir_hai.etd_load_port		= r['etd_load_port']
			 		else:
			 			purana_ir_hai.etd_load_port		= None
			 				


			 		purana_ir_hai.loading_port		 	= r['loading_port'] 
			 		purana_ir_hai.maintain_temp		 	= r['maintain_temp'] 
			 		purana_ir_hai.transit_temp_txt	 	= r['transit_temp_txt']	 
			 		purana_ir_hai.current_temp_actual	= r['current_temp_actual']
			 		purana_ir_hai.discharging_port	 	= r['discharging_port']
			 		purana_ir_hai.discharge_temp	 	= r['discharge_temp'] 
			 		purana_ir_hai.max_raise			 	= r['max_raise']
			 		purana_ir_hai.transit_temp_ub	 	= r['transit_temp_ub']
			 		purana_ir_hai.cargo_grade_no	 	= r['cargo_grade_no']            	
			 		purana_ir_hai.additional_FO		 	= r['additional_FO'] 
			 		purana_ir_hai.min_raise			 	= r['min_raise']
			 		purana_ir_hai.current_temp_proj	 	= r['current_temp_proj']		
			 		purana_ir_hai.discharge_temp_txt 	= r['discharge_temp_txt']			 
			 		purana_ir_hai.vessel_name		 	= r['vessel_name']
			 		purana_ir_hai.quantity_txt		 	= r['quantity_txt']					
			 		purana_ir_hai.transit_temp_lb	 	= r['transit_temp_lb']
			 		if r['load_temp_txt']:
			 			purana_ir_hai.load_temp_txt		= r['load_temp_txt']
			 		purana_ir_hai.discharge_temp_pv		= r['discharge_temp_pv']
			 		purana_ir_hai.discharge_port_id		= r['discharge_port_id']					
			 		purana_ir_hai.trans_temp			= r['trans_temp']		
			 		purana_ir_hai.laden_leg_distance	= r['laden_leg_distance']		 
			 		purana_ir_hai.load_temp				= r['load_temp']
			 		purana_ir_hai.load_port_id			= r['load_port_id'] 
			 		purana_ir_hai.raise_temp			= r['raise_temp'] 
			 		purana_ir_hai.actual_benchmark		= r['actual_benchmark']	 
			 		purana_ir_hai.quantity 				= r['quantity']
			 		purana_ir_hai.voyage_id 			= voyage_id
			 		purana_ir_hai.save()
			 		print 'Purana IR updated...',purana_ir_hai
			 	else:					
			 		naya_ir_hai = models.InitialReport()
			 		if r['chp_end_date']!="None":
			 			naya_ir_hai.chp_end_date  	= r['chp_end_date']
			 		else:
			 			naya_ir_hai.chp_end_date  	= None

					if r['etd_discharge_port']!="None":
						naya_ir_hai.etd_discharge_port 	= r['etd_discharge_port']
					else:
						naya_ir_hai.etd_discharge_port 	= None

					if r['etb_load_port']!="None":
						naya_ir_hai.etb_load_port	= r['etb_load_port']
					else:
						naya_ir_hai.etb_load_port	= None

					if r['etd_load_port']!="None":
						naya_ir_hai.etd_load_port	= r['etd_load_port']
					else:
						naya_ir_hai.etd_load_port	= None

					if r['eta_discharge_port']!="None":
						naya_ir_hai.eta_discharge_port 	= r['eta_discharge_port']
					else:
						naya_ir_hai.eta_discharge_port 	= None
				
					naya_ir_hai.loading_port		= r['loading_port']					
					naya_ir_hai.maintain_temp		= r['maintain_temp'] 
					naya_ir_hai.transit_temp_txt	= r['transit_temp_txt']	 
					naya_ir_hai.current_temp_actual	= r['current_temp_actual']
					naya_ir_hai.discharging_port	= r['discharging_port']
					naya_ir_hai.discharge_temp		= r['discharge_temp'] 
					naya_ir_hai.max_raise			= r['max_raise']
					naya_ir_hai.transit_temp_ub		= r['transit_temp_ub']
					naya_ir_hai.cargo_grade_no		= r['cargo_grade_no']            	
					naya_ir_hai.additional_FO		= r['additional_FO'] 
					naya_ir_hai.min_raise			= r['min_raise']
					naya_ir_hai.current_temp_proj	= r['current_temp_proj']		
					naya_ir_hai.discharge_temp_txt	= r['discharge_temp_txt']			 
					naya_ir_hai.vessel_name			= r['vessel_name']
					naya_ir_hai.quantity_txt		= r['quantity_txt'] 
					naya_ir_hai.cargo_grade_id		= check_grade_id.id
					naya_ir_hai.transit_temp_lb		= r['transit_temp_lb']
					naya_ir_hai.load_temp_txt		= r['load_temp_txt']
					naya_ir_hai.discharge_temp_pv	= r['discharge_temp_pv']
					naya_ir_hai.discharge_port_id	= r['discharge_port_id']					
					naya_ir_hai.trans_temp			= r['trans_temp']		
					naya_ir_hai.laden_leg_distance	= r['laden_leg_distance']		 
					naya_ir_hai.load_temp			= r['load_temp']
					naya_ir_hai.load_port_id		= r['load_port_id'] 
					naya_ir_hai.raise_temp			= r['raise_temp'] 
					naya_ir_hai.actual_benchmark	= r['actual_benchmark']	 
					naya_ir_hai.quantity 			= r['quantity']					
			 		naya_ir_hai.voyage_id 			= vd.id
			 		naya_ir_hai.save()
			 		print 'New IR inserted....',naya_ir_hai
			# else:
			# 	print 'ok'

	if selected_client=="DHT":
		for dt in data_array['table_list']:			
			chk_ship = models.Ship.objects.filter(ship_name=dt['ship_name']).first()						
			dht = models.Voyage.objects.filter(ship_id=chk_ship.id,voyage_no=dt['voyage_no']).first()			
			if dht:
				voyage_id 	= dht.id
				dht_details = models.DHT_head.objects.filter(voyage_id=dht,idl=dt['idl'],date=dt['date'])				
				try:
					dels    = models.DHT_head.objects.filter(voyage_id=dht,date=dt['date']).first()
					dels.delete()
				except:
					pass

				if dht_details.count()>0:
					purana_dht_hai 	= dht_details.first()
					purana_dht_hai.date 							= dt['date']
					purana_dht_hai.air_temp 						= dt['air_temp']

					# if dt['power_LSFO']:
					# 	purana_dht_hai.power_LSFO 	= dt['power_LSFO']
					# else:
					# 	purana_dht_hai.power_LSFO 	= None

					# if dt['power_FO']:
					# 	purana_dht_hai.power_FO 	= dt['power_FO']
					# else:
					# 	purana_dht_hai.power_FO 	= None

					# if dt['power_MGO']:
					# 	purana_dht_hai.power_MGO 	= dt['power_MGO']
					# else:
					# 	purana_dht_hai.power_MGO 	= None

					# if dt['power_LSMGO']:
					# 	purana_dht_hai.power_LSMGO 	= dt['power_LSMGO']
					# else:
					# 	purana_dht_hai.power_LSMGO 	= None

					# if dt['power_total_consumption']:
					# 	purana_dht_hai.power_total_consumption 	= dt['power_total_consumption']
					# else:
					# 	purana_dht_hai.power_total_consumption 	= None

					purana_dht_hai.blank_dht 						= dt['blank_dht']					
					purana_dht_hai.sea_temp 						= dt['sea_temp']
					purana_dht_hai.deck_wetness 					= dt['deck_wetness']
					purana_dht_hai.lat 								= dt['lat']
					purana_dht_hai.eta_next_port_txt 				= dt['eta_next_port_txt']
					purana_dht_hai.condensate_temp_dm 				= dt['condensate_temp_dm']
					purana_dht_hai.fo_rob 							= dt['fo_rob']					
					purana_dht_hai.idl 								= dt['idl']							
					purana_dht_hai.wind_force 						= dt['wind_force']					
					purana_dht_hai.remark 							= dt['remark']
					purana_dht_hai.next_port_txt 					= dt['next_port_txt']
					purana_dht_hai.foc_me_aux 						= dt['foc_me_aux']
					if dt['eta_next_port']!="None":
						purana_dht_hai.eta_next_port 				= dt['eta_next_port']
					else:
						purana_dht_hai.eta_next_port 				= None
					purana_dht_hai.boiler_non_cargo_heating_foc 	= dt['boiler_non_cargo_heating_foc']					
					purana_dht_hai.lon 								= dt['lon']					
					purana_dht_hai.port_next 						= dt['port_next']
					purana_dht_hai.next_port_id 					= dt['next_port_id']
					purana_dht_hai.vessel_speed 					= dt['vessel_speed']
					purana_dht_hai.heating_hours 					= dt['heating_hours']
					purana_dht_hai.steam_temp_dm 					= dt['steam_temp_dm']
					purana_dht_hai.steam_pressure_dm 				= dt['steam_pressure_dm']
					purana_dht_hai.boiler_cargo_heating_foc 		= dt['boiler_cargo_heating_foc']					
					purana_dht_hai.wind_direction 					= dt['wind_direction']

					# if dt['ch_LSFO']!="": 
					# 	purana_dht_hai.ch_LSFO	= dt['ch_LSFO']
					# else:
					# 	purana_dht_hai.ch_LSFO	= 0	

					# if dt['ch_MGO']!="":			
					# 	purana_dht_hai.ch_MGO 	= dt['ch_MGO']
					# else:
					# 	purana_dht_hai.ch_MGO 	= 0

					# if dt['ch_FO']!="":
					# 	purana_dht_hai.ch_FO 		= dt['ch_FO']
					# else:
					# 	purana_dht_hai.ch_FO 		= 0

					# if dt['ch_LSMGO']!="":
					# 	purana_dht_hai.ch_LSMGO 	= dt['ch_LSMGO']
					# else:
					# 	purana_dht_hai.ch_LSMGO 	= 0

					# if dt['ch_total_consumption']!="":
					# 	purana_dht_hai.ch_total_consumption 	= dt['ch_total_consumption']
					# else:
					# 	purana_dht_hai.ch_total_consumption 	= 0
					# purana_dht_hai.ch_LSFO							= dt['ch_LSFO']
					# purana_dht_hai.ch_LSMGO 						= dt['ch_LSMGO']
					# purana_dht_hai.ch_FO 							= dt['ch_FO']
					# purana_dht_hai.ch_MGO 							= dt['ch_MGO']
					# purana_dht_hai.ch_total_consumption 			= dt['ch_total_consumption']

					purana_dht_hai.voyage_id 						= dht
					purana_dht_hai.save()
					print 'DHT Head updated...',purana_dht_hai
				else:
					naya_dht_hai = models.DHT_head()			
					naya_dht_hai.date 			= dt['date']					
					# if dt['ch_LSFO']!='': 
					# 	naya_dht_hai.ch_LSFO	= dt['ch_LSFO']
					# else:
					# 	naya_dht_hai.ch_LSFO	= 0	

					# if dt['ch_MGO']!="":			
					# 	naya_dht_hai.ch_MGO 	= dt['ch_MGO']
					# else:
					# 	naya_dht_hai.ch_MGO 	= 0

					# if dt['ch_FO']!="":
					# 	naya_dht_hai.ch_FO 		= dt['ch_FO']
					# else:
					# 	naya_dht_hai.ch_FO 		= 0

					# if dt['ch_LSMGO']!="":
					# 	naya_dht_hai.ch_LSMGO 	= dt['ch_LSMGO']
					# else:
					# 	naya_dht_hai.ch_LSMGO 	= 0

					# if dt['ch_total_consumption']!="":
					# 	naya_dht_hai.ch_total_consumption 	= dt['ch_total_consumption']
					# else:
					# 	naya_dht_hai.ch_total_consumption 	= 0

					# if dt['power_LSFO']:
					# 	naya_dht_hai.power_LSFO 	= dt['power_LSFO']
					# else:
					# 	naya_dht_hai.power_LSFO 	= None

					# if dt['power_FO']:
					# 	naya_dht_hai.power_FO 		= dt['power_FO']
					# else:
					# 	naya_dht_hai.power_FO 	 	= None

					# if  dt['power_LSMGO']:	
					# 	naya_dht_hai.power_LSMGO 	= dt['power_LSMGO']
					# else:
					# 	naya_dht_hai.power_LSMGO 	= None

					# if dt['power_MGO']:
					# 	naya_dht_hai.power_MGO 		= dt['power_MGO']
					# else:
					# 	naya_dht_hai.power_MGO 		= None

					# if dt['power_total_consumption']:
					# 	naya_dht_hai.power_total_consumption = dt['power_total_consumption']
					# else:
					# 	naya_dht_hai.power_total_consumption = None

					naya_dht_hai.blank_dht 						= dt['blank_dht']
					naya_dht_hai.air_temp 				    	= dt['air_temp']				
					naya_dht_hai.sea_temp 						= dt['sea_temp']
					naya_dht_hai.deck_wetness 					= dt['deck_wetness']
					naya_dht_hai.lat 							= dt['lat']
					naya_dht_hai.lon 							= dt['lon']						
					naya_dht_hai.eta_next_port_txt 				= dt['eta_next_port_txt']
					naya_dht_hai.condensate_temp_dm 			= dt['condensate_temp_dm']
					naya_dht_hai.fo_rob 						= dt['fo_rob']					
					naya_dht_hai.idl 							= dt['idl']
					naya_dht_hai.wind_force 					= dt['wind_force']					
					naya_dht_hai.remark 						= dt['remark']							
					naya_dht_hai.next_port_txt 					= dt['next_port_txt']
					naya_dht_hai.foc_me_aux 					= dt['foc_me_aux']					
					if dt['eta_next_port']!="None":
						naya_dht_hai.eta_next_port 				= dt['eta_next_port']
					else:
						naya_dht_hai.eta_next_port 				= None									
					naya_dht_hai.boiler_non_cargo_heating_foc 	= dt['boiler_non_cargo_heating_foc']					
					naya_dht_hai.port_next 						= dt['port_next']					
					naya_dht_hai.next_port_id 					= dt['next_port_id']
					naya_dht_hai.vessel_speed 					= dt['vessel_speed']
					naya_dht_hai.heating_hours 					= dt['heating_hours']
					naya_dht_hai.steam_temp_dm 					= dt['steam_temp_dm']
					naya_dht_hai.steam_pressure_dm 				= dt['steam_pressure_dm']
					naya_dht_hai.boiler_cargo_heating_foc 		= dt['boiler_cargo_heating_foc']
					naya_dht_hai.wind_direction 				= dt['wind_direction']
					naya_dht_hai.voyage_id 						= voyage_id
					naya_dht_hai.save()
					print 'DHT Head inserted...',naya_dht_hai

	if selected_client=="DHT Tank":		
		for c in data_array['table_list']:
			chk_ship = models.Ship.objects.filter(ship_name=c['ship_name']).first()					
			voyage_id_pata_karna_hai = models.Voyage.objects.filter(ship_id=chk_ship.id,voyage_no=c['voyage_no']).first()
			if voyage_id_pata_karna_hai:
				voyage_id 		  	 = voyage_id_pata_karna_hai.id									
				cargo 	 		  	 = models.InitialReport.objects.filter(voyage_id=voyage_id_pata_karna_hai.id,cargo_grade_no=c['cargo_grade_no']).first()						
				dht_head_details  	 = models.DHT_head.objects.filter(voyage_id=voyage_id_pata_karna_hai.id,date=c['dht_date'])				
				for xc in dht_head_details:					
					tank_wise 		 = models.DHT_tank_wise.objects.filter(dht_head_id=xc.id,tank_id=c['tank_id'],cargo_id=cargo)
					if tank_wise.count()>0:
					 	purana_tank_hai = tank_wise.first()										
					 	purana_tank_hai.quantity 		= c['quantity']					 	
						purana_tank_hai.rt_top 			= c['rt_top']
						purana_tank_hai.rt_bottom		= c['rt_bottom'] 
						purana_tank_hai.rt_middle		= c['rt_middle']
						purana_tank_hai.mn_top			= c['mn_top']
						purana_tank_hai.mn_bottom		= c['mn_bottom']
						purana_tank_hai.mn_middle		= c['mn_middle']
						purana_tank_hai.avg_temp		= c['avg_temp']
						purana_tank_hai.remote			= c['remote']
						purana_tank_hai.manual			= c['manual']
						purana_tank_hai.condensate_temp = c['condensate_temp']
						purana_tank_hai.tank_id			= c['tank_id']
						purana_tank_hai.cargo_id 		= cargo.id
						purana_tank_hai.dht_head_id 	= xc.id
						purana_tank_hai.save()
					 	print 'DHT Tank updated...',purana_tank_hai						
					else:
						naya_tank_hai = models.DHT_tank_wise()
						naya_tank_hai.quantity 			= c['quantity']		
						naya_tank_hai.rt_top 			= c['rt_top']
						naya_tank_hai.rt_bottom			= c['rt_bottom']
						naya_tank_hai.rt_middle			= c['rt_middle']
						naya_tank_hai.mn_top			= c['mn_top']
						naya_tank_hai.mn_bottom			= c['mn_bottom']
						naya_tank_hai.mn_middle			= c['mn_middle']
						naya_tank_hai.avg_temp			= c['avg_temp']
						naya_tank_hai.remote			= c['remote']
						naya_tank_hai.manual			= c['manual']
						naya_tank_hai.condensate_temp 	= c['condensate_temp']
						naya_tank_hai.tank_id			= c['tank_id']
						naya_tank_hai.cargo_id 			= cargo.id
						naya_tank_hai.dht_head_id 		= xc.id
						naya_tank_hai.save()
						print 'DHT Tank inserted...',naya_tank_hai				
				

	if selected_client=="CHP":
		for ch in data_array['table_list']:
			chk_ship = models.Ship.objects.filter(ship_name=ch['ship_name']).first()	
			chp 			   	= models.Voyage.objects.filter(ship_id=chk_ship.id,voyage_no=ch['voyage_no']).first()
			if chp:
				voyage_id 	   	= chp.id								
				cargo 	 	 	= models.InitialReport.objects.filter(voyage_id=chp.id,cargo_grade_no=ch['cargo_grade_no']).first()	
				chp_wise 		= models.CargoHeatingPlan.objects.filter(voyage_id=chp.id,cargo_id=cargo,date=ch['date'])
				if chp_wise.count()>0:
					purana_chp_hai = chp_wise.first()					
					purana_chp_hai.date 			= ch['date']
					purana_chp_hai.temperature 		= ch['temperature']
					purana_chp_hai.foc 				= ch['foc']
					purana_chp_hai.condensate_temp	= ch['condensate_temp']
					purana_chp_hai.cargo_qty		= ch['cargo_qty']
					purana_chp_hai.heating_hours	= ch['heating_hours']
					purana_chp_hai.update_date		= ch['update_date']
					purana_chp_hai.heat_from		= ch['heat_from']
					purana_chp_hai.heat_to			= ch['heat_to']
					purana_chp_hai.boiler_load		= ch['boiler_load']
					purana_chp_hai.boiler_eff		= ch['boiler_eff']					
					purana_chp_hai.voyage_id		= chp.id
					purana_chp_hai.total_foc		= ch['total_foc']
					purana_chp_hai.power_pack		= ch['power_pack']
					purana_chp_hai.save()
					print 'Purana CHP updated..',purana_chp_hai
				else:
				 	naya_chp_hai = models.CargoHeatingPlan()
				 	naya_chp_hai.date 			 = ch['date']
					naya_chp_hai.temperature 	 = ch['temperature']
					naya_chp_hai.foc 			 = ch['foc']
					naya_chp_hai.condensate_temp = ch['condensate_temp']
					naya_chp_hai.cargo_qty		 = ch['cargo_qty']
					naya_chp_hai.heating_hours	 = ch['heating_hours']
					naya_chp_hai.update_date	 = ch['update_date']
					naya_chp_hai.heat_from		 = ch['heat_from']
					naya_chp_hai.heat_to		 = ch['heat_to']
					naya_chp_hai.boiler_load	 = ch['boiler_load']
					naya_chp_hai.boiler_eff		 = ch['boiler_eff']
					naya_chp_hai.cargo_id		 = cargo.id
					naya_chp_hai.voyage_id		 = chp.id
					naya_chp_hai.total_foc		 = ch['total_foc']
					naya_chp_hai.power_pack		 = ch['power_pack']
					naya_chp_hai.save()
					print 'Naya CHP inserted...',naya_chp_hai

	if selected_client=="EEOI":
		for ee in data_array['table_list']:
			voy = models.Voyage.objects.filter(ship_id=ee['ship_id'],voyage_no=ee['voyage_no']).first()
			if voy:
				voyage_id = voy.id
				cargo 	  = models.InitialReport.objects.filter(voyage_id=voy.id,cargo_grade_no=ee['cargo_grade_no']).first()
				eeoi_det  = models.eeoi.objects.filter(voyage_id=voy.id,cargo_id=cargo)
				if eeoi_det.count()>0:
					purana_eeoi_hai = eeoi_det.first()
					purana_eeoi_hai.no_of_day 			= ee['no_of_day']
					purana_eeoi_hai.actual_to_maintain 	= ee['actual_to_maintain']
					purana_eeoi_hai.actual_total 		= ee['actual_total']
					purana_eeoi_hai.proj_projected   	= ee['proj_projected']
					purana_eeoi_hai.proj_total 			= ee['proj_total']
					purana_eeoi_hai.bench_to_maintain   = ee['bench_to_maintain']
					purana_eeoi_hai.bench_to_raise		= ee['bench_to_raise']
					purana_eeoi_hai.bench_total   		= ee['bench_total']
					purana_eeoi_hai.mtday_actual 		= ee['mtday_actual']
					purana_eeoi_hai.mtday_proj   		= ee['mtday_proj']
					purana_eeoi_hai.mtday_bench 		= ee['mtday_bench']
					purana_eeoi_hai.amb_temp   			= ee['amb_temp']
					purana_eeoi_hai.wind_temp 			= ee['wind_temp']
					purana_eeoi_hai.deck_wetness   		= ee['deck_wetness']
					purana_eeoi_hai.net_fuel 			= ee['net_fuel']
					purana_eeoi_hai.prorated_actual   	= ee['prorated_actual']
					purana_eeoi_hai.prorated_proj 		= ee['prorated_proj']
					purana_eeoi_hai.gms_day   			= ee['gms_day']
					purana_eeoi_hai.eeoi 				= ee['eeoi']
					purana_eeoi_hai.total_pi  		 	= ee['total_pi']
					purana_eeoi_hai.total_act_total 	= ee['total_act_total']
					purana_eeoi_hai.total_bench_total 	= ee['total_bench_total']
					purana_eeoi_hai.voyage_id 			= voy.id
					purana_eeoi_hai.save()
					print 'Purana EEOI updated..',purana_eeoi_hai
				else:
					naya_eeoi_hai = models.eeoi()
					naya_eeoi_hai.no_of_day 			= ee['no_of_day']
					naya_eeoi_hai.actual_to_maintain 	= ee['actual_to_maintain']
					naya_eeoi_hai.actual_total 			= ee['actual_total']
					naya_eeoi_hai.proj_projected   		= ee['proj_projected']
					naya_eeoi_hai.proj_total 			= ee['proj_total']
					naya_eeoi_hai.bench_to_maintain   	= ee['bench_to_maintain']
					naya_eeoi_hai.bench_to_raise		= ee['bench_to_raise']
					naya_eeoi_hai.bench_total   		= ee['bench_total']
					naya_eeoi_hai.mtday_actual 			= ee['mtday_actual']
					naya_eeoi_hai.mtday_proj   			= ee['mtday_proj']
					naya_eeoi_hai.mtday_bench 			= ee['mtday_bench']
					naya_eeoi_hai.amb_temp   			= ee['amb_temp']
					naya_eeoi_hai.wind_temp 			= ee['wind_temp']
					naya_eeoi_hai.deck_wetness   		= ee['deck_wetness']
					naya_eeoi_hai.net_fuel 				= ee['net_fuel']
					naya_eeoi_hai.prorated_actual   	= ee['prorated_actual']
					naya_eeoi_hai.prorated_proj 		= ee['prorated_proj']
					naya_eeoi_hai.gms_day   			= ee['gms_day']
					naya_eeoi_hai.eeoi 					= ee['eeoi']
					naya_eeoi_hai.total_pi  		 	= ee['total_pi']
					naya_eeoi_hai.total_act_total 		= ee['total_act_total']
					naya_eeoi_hai.total_bench_total 	= ee['total_bench_total']		
					naya_eeoi_hai.cargo_id  			= cargo.id
					naya_eeoi_hai.voyage_id 			= voy.id			
					naya_eeoi_hai.save()
					print 'New EEOI inserted..',naya_eeoi_hai

	if selected_client=="Client":
		for ct in data_array['table_list']:
			client_details = models.Client.objects.filter(client_name=ct['client_name'])
			if client_details.count()>0:
				purana_client_hai = client_details.first()				
				purana_client_hai.client_name 	= ct['client_name']
				purana_client_hai.entry_date 	= ct['entry_date']
				purana_client_hai.save()
				print 'Purana Client updated..',purana_client_hai
			else:
				naya_client_hai = models.Client()
				naya_client_hai.client_name = ct['client_name']
				naya_client_hai.entry_date  = ct['entry_date']
				naya_client_hai.save()
				print 'Naya Client inserted..',naya_client_hai

	if selected_client=="pool":	
		for pl in data_array['table_list']:
			cl  = models.Client.objects.filter(client_name=pl['client_name']).first()
			pool_details = models.Pool.objects.filter(pool_name=pl['pool_name'],client_id=cl.id)			
			if pool_details.count()>0:
				purana_pool_hai = pool_details.first()				
				purana_pool_hai.pool_name = pl['pool_name']
				if pl['e_date']!="None":
					print 'ok'
				else:
					purana_pool_hai.e_date 	  = datetime.now()
				purana_pool_hai.save()
				print 'Purana Pool hai',purana_pool_hai
			else:
				naya_pool_hai = models.Pool()
				naya_pool_hai.pool_name	  = pl['pool_name']				
				naya_pool_hai.e_date 	  = datetime.now()
				naya_pool_hai.client_id   = cl.id
				naya_pool_hai.save()
				print 'Naya Pool hai',naya_pool_hai

	if selected_client=="Vessel":
		for vt in data_array['table_list']:
			pool_name_pata_karna_hai = models.Pool.objects.filter(pool_name=vt['pool_name']).first()
			vessel_details = models.Ship.objects.filter(ship_name=vt['ship_name'],pool_id=pool_name_pata_karna_hai.id)
			pl = models.Pool.objects.filter(pool_name=vt['pool_name']).first()
			if vessel_details.count()>0:
				purana_ship_hai = vessel_details.first()
				purana_ship_hai.medium_of_heating  	= vt['medium_of_heating']
				purana_ship_hai.deck_mounted_flag  	= vt['deck_mounted_flag']
				purana_ship_hai.heating_coil_flag  	= vt['heating_coil_flag']
				purana_ship_hai.ship_name		   	= vt['ship_name']
				purana_ship_hai.num_of_tanks 	   	= vt['num_of_tanks']
				purana_ship_hai.loa 			   	= vt['loa']				
				purana_ship_hai.width			   	= vt['width']
				purana_ship_hai.pool_id 			= pl.id
				purana_ship_hai.depth 			   	= vt['depth']
				purana_ship_hai.dead_weight	 	   	= vt['dead_weight']
				purana_ship_hai.save()
				print 'Purana Ship updated...',purana_ship_hai
			else:
				naya_ship_hai = models.Ship()
				naya_ship_hai.medium_of_heating  	= vt['medium_of_heating']
				naya_ship_hai.deck_mounted_flag 	= vt['deck_mounted_flag']
				naya_ship_hai.heating_coil_flag 	= vt['heating_coil_flag']
				naya_ship_hai.ship_name				= vt['ship_name']
				naya_ship_hai.num_of_tanks 			= vt['num_of_tanks']
				naya_ship_hai.loa 					= vt['loa']
				naya_ship_hai.pool_id 				= pl.id
				naya_ship_hai.width					= vt['width']
				naya_ship_hai.depth 				= vt['depth']
				naya_ship_hai.dead_weight	 		= vt['dead_weight']
				naya_ship_hai.save()
				print 'Naya Ship inserted...',naya_ship_hai

	if selected_client=="grade":
		for gd in data_array['table_list']:
			grade_details = models.Cargo_Grade.objects.filter(cargo_grade_name=gd['cargo_grade_name'])
			if grade_details.count()>0:
				purana_grade_hai = grade_details.first()
				purana_grade_hai.cargo_grade_name 	  = gd['cargo_grade_name'] 
				purana_grade_hai.specific_gravity 	  = gd['specific_gravity']
				purana_grade_hai.specific_heat		  = gd['specific_heat']
				purana_grade_hai.pour_point			  = gd['pour_point']
				purana_grade_hai.cloud_point 		  = gd['cloud_point']
				purana_grade_hai.specific_gravity_txt = gd['specific_gravity_txt']
				purana_grade_hai.specific_heat_txt	  = gd['specific_heat_txt']
				purana_grade_hai.pour_point_txt 	  = gd['pour_point_txt']
				purana_grade_hai.cloud_point_txt	  = gd['cloud_point_txt']
				purana_grade_hai.save()
				print 'Purana Grade updated...',purana_grade_hai
			else:
				naya_grade_hai = models.Cargo_Grade()
				naya_grade_hai.cargo_grade_name 	  = gd['cargo_grade_name'] 
				naya_grade_hai.specific_gravity 	  = gd['specific_gravity']
				naya_grade_hai.specific_heat		  = gd['specific_heat']
				naya_grade_hai.pour_point			  = gd['pour_point']
				naya_grade_hai.cloud_point 		  	  = gd['cloud_point']
				naya_grade_hai.specific_gravity_txt   = gd['specific_gravity_txt']
				naya_grade_hai.specific_heat_txt	  = gd['specific_heat_txt']
				naya_grade_hai.pour_point_txt 	  	  = gd['pour_point_txt']
				naya_grade_hai.cloud_point_txt	  	  = gd['cloud_point_txt']
				naya_grade_hai.save()
				print 'Naya Grade inserted...',naya_grade_hai

	if selected_client=="VM":
		for vm in data_array['table_list']:
			cl_id = models.Client.objects.filter(client_name=vm['client_name']).first()		
			vm_details = models.Voyage_Manager.objects.filter(vm_name=vm['vm_name'],client_id=cl_id.id)			
			if vm_details.count()>0:
			 	purana_vm_hai = vm_details.first()
			 	purana_vm_hai.vm_name = vm['vm_name']
			 	purana_vm_hai.save()		 	
				print 'Purana VM hai',purana_vm_hai
			else:
				naya_vm_hai = models.Voyage_Manager()
				naya_vm_hai.vm_name   = vm['vm_name']
				naya_vm_hai.client_id = cl_id.id
				naya_vm_hai.save()
			 	print 'Naya VM hai',naya_vm_hai

	if selected_client=="port":		
		for pt in data_array['table_list']:
			pt_details = models.Port.objects.filter(port_name=pt['port_name'])			
			if pt_details.count>0:
				purana_port_hai = pt_details.first()
			 	purana_port_hai.port_name = pt['port_name']
			 	purana_port_hai.lat 	  = None
			 	purana_port_hai.lon 	  = None
			 	purana_port_hai.source 	  = pt['source']
			 	purana_port_hai.save()
			 	print 'Purana Port hai',purana_port_hai
			else:
				naya_port_hai = models.Port()				
				naya_port_hai.port_name = pt['port_name']				
				naya_port_hai.lat 		= None
				naya_port_hai.lon 		= None
				naya_port_hai.source 	= pt['source']
				naya_port_hai.save()
				print 'Naya Port hai',naya_port_hai

	return HttpResponse(json.dumps("done"))