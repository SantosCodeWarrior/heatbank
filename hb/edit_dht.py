from django.shortcuts import render
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
import decimal
# from datetime import datetime
import models
from django.template import RequestContext
import json
import datetime
from datetime import timedelta,datetime
from django.db import connection
import warnings
import calculators as cl
from django.db.models import Sum
from datetime import date
###################################################################################
import xlsxwriter
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.compat import range
from openpyxl.cell import get_column_letter
import os
import time
from openpyxl.styles import PatternFill, Border, Side, Alignment, Protection, Font
from openpyxl.worksheet.properties import WorksheetProperties, PageSetupProperties
from openpyxl.styles import Color, Fill
from openpyxl.cell import Cell
from openpyxl.styles.borders import Border, Side
from shutil import copyfile
import shutil
from openpyxl.styles import Style
from openpyxl.styles import Border
from django.db.models import Avg
from django.views.decorators.csrf import csrf_exempt
from hb import validate_foc as vf
from hb import daily_benchmark

from openpyxl.drawing.image import Image
from openpyxl.styles import colors
from openpyxl.styles import Font, Color
from openpyxl.styles import colors
import numpy as np
#####################################################################################

warnings.filterwarnings("ignore")

def get_dht_details(request):
	dhtID 		  = json.loads(request.GET['dht_id'])[0]
	DHT_tank_wise = models.DHT_tank_wise.objects.filter(dht_head_id = dhtID)
	tank =[]
	for x in DHT_tank_wise:
		voy_details = models.DHT_head.objects.filter(id=dhtID).first()
		ir_details  = models.InitialReport.objects.filter(voyage_id=voy_details.voyage_id).first()
		if x.avg_temp:
			avg_temp = x.avg_temp
		else:
		    avg_temp = 0.0
		tank.append({
			'tank'       : x.tank.tank_name,
			'qty'        : x.quantity,
			'grade_no'   : x.cargo.cargo_grade_no,
			'cargo_name' : x.cargo.cargo_grade.cargo_grade_name,
			'rem_top'    : x.rt_top,
			'rem_middle' : x.rt_middle,
			'rem_bottom' : x.rt_bottom,
			'man_top' 	 : x.mn_top,
			'man_middle' : x.mn_middle,
			'man_bottom' : x.mn_bottom,
			'cond_temp'  : x.condensate_temp,
			'avg_temp'   : round(avg_temp,2),
			'remote'     : x.remote,
			'manual'	 : x.manual,
			'cargo' 	 : x.cargo_id,
			})

	return HttpResponse(json.dumps(tank))

def update_edit_dht(request):
	dht_tanker 	 = json.loads(request.GET['dht_details'])
	dhtID  		 = json.loads(request.GET['dhtID'])[0]
	head 		 = models.DHT_head.objects.filter(id = dhtID).first()
	voyage 		 = head.voyage
	count 		 = models.DHT_tank_wise.objects.filter(dht_head= head).count()
	remote 		 = models.DHT_tank_wise.objects.filter(dht_head=head,remote=1)
	manual 		 = models.DHT_tank_wise.objects.filter(dht_head=head,manual=1)
	default 	 = models.DHT_tank_wise.objects.filter(dht_head=head,remote=0, manual=0)
	len_remote 	 = len(remote)
	len_manual   = len(manual)
	len_default  = len(default)
	tank 		 = models.DHT_tank_wise.objects.filter(dht_head_id = dhtID).order_by('id')
	degree 		 = json.loads(request.GET['degree'])


	for d in dht_tanker:
		tank1 = models.Tank.objects.filter(tank_name=d['tank']).first().id
		tk    = models.DHT_tank_wise.objects.filter(dht_head_id = dhtID,tank_id=tank1).first()
		tk.quantity 		= d['qty']
		tk.cargo_id			= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=d['grade_no']).first()

		if d['rem_top']:
			if degree==1:
				tk.rt_top = ((float(d['rem_top'])-32)*5/9)
				rem_top   = ((float(d['rem_top'])-32)*5/9)
			else:
				tk.rt_top = float(d['rem_top'])
				rem_top   = float(d['rem_top'])
		else:
			tk.rt_top = 0
			rem_top   = 0

		if d['rem_middle']:
			if degree==1:
				tk.rt_middle = ((float(d['rem_middle'])-32)*5/9)
				rem_mid 	 = ((float(d['rem_middle'])-32)*5/9)
			else:
				tk.rt_middle = float(d['rem_middle'])
				rem_mid 	 = float(d['rem_middle'])
		else:
			tk.rt_middle = 0
			rem_mid      = 0

		if d['rem_bottom']:
			if degree==1:
				tk.rt_bottom	= ((float(d['rem_bottom'])-32)*5/9)
				rem_bot 		= ((float(d['rem_bottom'])-32)*5/9)
			else:
				tk.rt_bottom	= float(d['rem_bottom'])
				rem_bot 		= float(d['rem_bottom'])
		else:
			tk.rt_bottom = 0
			rem_bot  	 = 0

		if d['man_top']:
			if degree==1:
				tk.mn_top = ((float(d['man_top'])-32)*5/9)
				mn_top 	  = ((float(d['man_top'])-32)*5/9)
			else:
				tk.mn_top = float(d['man_top'])
				mn_top 	  = float(d['man_top'])
		else:
			tk.mn_top = 0
			mn_top    = 0

		if d['man_middle']:
			if degree==1:
				tk.mn_middle = ((float(d['man_middle'])-32)*5/9)
				mn_mid 		 = ((float(d['man_middle'])-32)*5/9)
			else:
				tk.mn_middle = float(d['man_middle'])
				mn_mid 		 = float(d['man_middle'])
		else:
			tk.mn_middle = 0
			mn_mid  	 = 0

		if d['man_bottom']:
			if degree==1:
				tk.mn_bottom = ((float(d['man_bottom'])-32)*5/9)
				mn_bot 		 = ((float(d['man_bottom'])-32)*5/9)
			else:
				tk.mn_bottom = float(d['man_bottom'])
				mn_bot 		 = float(d['man_bottom'])
		else:
			tk.mn_bottom = 0
			mn_bot 		 = 0

		if d['cond_temp']:
			if degree==1:
				tk.condensate_temp = ((float(d['cond_temp'])-32)*5/9)
				cond_temp  		   = ((float(d['cond_temp'])-32)*5/9)
			else:
				tk.condensate_temp = float(d['cond_temp'])
				cond_temp  		   = float(d['cond_temp'])
		else:
			tk.condensate_temp = 0
			cond_temp 		   = 0

		if len_remote==count and len_manual!=count and len_default!=count:
			tank_temp = []
			if d['rem_bottom']!=0 and d['rem_bottom']!='':
				tank_temp.append(d['rem_bottom'])
			if d['rem_middle']!=0 and d['rem_middle']!='':
				tank_temp.append(d['rem_middle'])
			if d['rem_top']!=0 and d['rem_top']!='':
				tank_temp.append(d['rem_top'])
			avg_count	 =	len(tank_temp)

			if avg_count!=0:
				avg_temp = (rem_top+rem_mid+rem_bot)/avg_count
			else:
				avg_temp = 0

		elif len_manual==count:
			tank_temp = []
			if d['man_bottom']!=0 and d['man_bottom']!='':
				tank_temp.append(d['man_bottom'])
			if d['man_middle']!=0 and d['man_middle']!='':
				tank_temp.append(d['man_middle'])
			if d['man_top']!=0 and d['man_top']!='':
				tank_temp.append(d['man_top'])

			avg_count = len(tank_temp)
			if avg_count!=0:
				avg_temp = (mn_top+mn_mid+mn_bot)/avg_count
			else:
				avg_temp = 0

		elif len_default==count:
			tank_temp = []
			if d['rem_bottom']!=0 and d['rem_bottom']!='':
				tank_temp.append(d['rem_bottom'])
			if d['rem_middle']!=0 and d['rem_middle']!='':
				tank_temp.append(d['rem_middle'])
			if d['rem_top']!=0 and d['rem_top']!='':
				tank_temp.append(d['rem_top'])
			if d['man_bottom']!=0 and d['man_bottom']!='':
				tank_temp.append(d['man_bottom'])
			if d['man_middle']!=0 and d['man_middle']!='':
				tank_temp.append(d['man_middle'])
			if d['man_top']!=0 and d['man_top']!='':
				tank_temp.append(d['man_top'])

			avg_count = len(tank_temp)
			if avg_count!=0:
				avg_temp = (rem_top+rem_mid+rem_bot+mn_top+mn_mid+mn_bot)/avg_count
			else:
				avg_temp = 0.0

		tk.avg_temp =	avg_temp
		tk.save()

	return HttpResponse(json.dumps('done'))

def get_edit_dht_head(request):
	dhtID  			 = json.loads(request.GET['dht_id'])[0]
	dht_head_details = models.DHT_head.objects.filter(id=dhtID)
	head_array 		 = []
	for dh in dht_head_details:
		head_array.append({
			'date'       	: str(dh.date),
			'air_temp'		: dh.air_temp,
			'sea_temp'		: dh.sea_temp,
			'wind_force'	: dh.wind_force,
			'deck_wetness'	: dh.deck_wetness,
			'wind_dir'		: dh.wind_direction,
			'lat'			: dh.lat,
			'lon'			: dh.lon,
			'vessel_speed'	: dh.vessel_speed,
			'bc_heat_foc'   : dh.boiler_cargo_heating_foc,
			'non_cargo_foc'	: dh.boiler_non_cargo_heating_foc,
			'foc_me_aux'	: dh.foc_me_aux,
			'fo_rob'		: dh.fo_rob,
			'st_press_dm'	: dh.steam_pressure_dm,
			'cond_temp_dm'  : dh.condensate_temp_dm,
			'steam_temp_dm'	: dh.steam_temp_dm,
			'eta_next_port'	: str(dh.eta_next_port),
			'heating_hours'	: dh.heating_hours,
			'ch_FO'			: dh.ch_FO,
			'ch_MDO'		: dh.ch_MDO,
			'ch_MGO'		: dh.ch_MGO,
			'ch_LSFO'		: dh.ch_LSFO,
			'ch_LSMGO'		: dh.ch_LSMGO,
			'ch_vlsfo'		: dh.ch_vlsfo,
			'ch_ulsfo'		: dh.ch_ulsfo,
			'power_FO'		: dh.power_FO,
			'power_MDO'		: dh.power_MDO,
			'power_MGO'		: dh.power_MGO,
			'power_LSFO'	: dh.power_LSFO,
			'power_LSMGO'	: dh.power_LSMGO,
			'power_vlsfo'	: dh.power_vlsfo,
			'power_ulsfo'	: dh.power_ulsfo,
			'power_tot_cons': dh.power_total_consumption,
			'ch_tot_cons'   : dh.ch_total_consumption,
			'port_next'		: dh.port_next,
			'remark'		: dh.remark,
			})
	return HttpResponse(json.dumps(head_array))

def get_power_dht_head(request):
	dhtID  			 = json.loads(request.GET['dht_id'])[0]
	dht_head_details = models.DHT_head.objects.filter(id=dhtID)
	power_array 	 = []
	for dh in dht_head_details:
		power_array.append({
			'date'       	: str(dh.date),
			'fo_pck'		: dh.power_FO,
			'lsmdo_pck'		: dh.power_LSMDO,
			'mgo_pck'		: dh.power_MGO,
			'lsfo_pck'		: dh.power_LSFO,
			'lsmgo_pck'		: dh.power_LSMGO,
			'vlsfo_pck'		: dh.power_vlsfo,
			'ulsfo_pck'		: dh.power_ulsfo,
			'tot_cons_pck'  : dh.power_total_consumption,
			})
	return HttpResponse(json.dumps(power_array))

def get_updating_dht_head(request):
	data  		= json.loads(request.GET['data'])
	dhtID 		= json.loads(request.GET['dht_id'])[0]
	update_dht  = models.DHT_head.objects.filter(id=dhtID).first()
	for x in data:
		if x['id']=='Time of Observation':
			time_of_observation = x['name']

		if x['id']=='Bolier Cons-Cargo':
			boiler_cons_cargo 					= x['name']
			if boiler_cons_cargo:
				update_dht.boiler_cargo_heating_foc	= boiler_cons_cargo
			else:
				update_dht.boiler_cargo_heating_foc = 0.0

		if x['id']=='Bolier Cons-Non Cargo':
			boiler_non_cargo 						= x['name']
			if boiler_non_cargo:
				update_dht.boiler_non_cargo_heating_foc	= boiler_non_cargo
			else:
				update_dht.boiler_non_cargo_heating_foc = 0.0

		if x['id']=='FO Cons for ME  Aux.':
			fo_cons_me_aux 			= x['name']
			if fo_cons_me_aux:
				update_dht.foc_me_aux = fo_cons_me_aux
			else:
				update_dht.foc_me_aux = 0.0

		if x['id']=='Cargo Heating Hours':
			cargo_heating_hours 	 = x['name']
			if cargo_heating_hours:
				update_dht.heating_hours = cargo_heating_hours
			else:
				update_dht.heating_hours = 0.0

		if x['id']=='Av SW Temp':
			sw_temp 			= x['name']
			if sw_temp:
				update_dht.sea_temp	= sw_temp
			else:
				update_dht.sea_temp	= 0.0

		if x['id']=='Av Air Temp':
			air_temp 			= x['name']
			if air_temp:
				update_dht.air_temp	= air_temp
			else:
				update_dht.air_temp	= 0.0

		if x['id']=='Wind Force':
			wind_force 				= x['name']
			if wind_force:
				update_dht.wind_force	= wind_force
			else:
				update_dht.wind_force	= 0.0

		if x['id']=='Relative Wind Dir':
			wind_dir 				  = x['name']
			if wind_dir:
				update_dht.wind_direction = wind_dir
			else:
				update_dht.wind_direction = 0.0

		if x['id']=='Deck Wetness':
			deck_wetness 			= x['name']
			if deck_wetness:
				update_dht.deck_wetness	= deck_wetness
			else:
				update_dht.deck_wetness	= 0.0

		if x['id']=='FO ROB':
			rob 				= x['name']
			if rob:
				update_dht.fo_rob = rob
			else:
				update_dht.fo_rob = 0.0

		if x['id']=='Deck Main Condensate':
			main_condensate 			  = x['name']
			if main_condensate:
				update_dht.condensate_temp_dm = main_condensate
			else:
				update_dht.condensate_temp_dm = 0.0

		if x['id']=='Deck Main Steam':
			main_steam   			 = x['name']
			if main_steam:
				update_dht.steam_temp_dm = main_steam
			else:
				update_dht.steam_temp_dm = 0.0

		if x['id']=='Latitude':
			lat 			= x['name']
			if lat:
				update_dht.lat	= lat
			else:
				update_dht.lat = 0.0

		if x['id']=='Longitude':
			lon 			= x['name']
			if lon:
				update_dht.lon	= lon
			else:
				update_dht.lon	= 0.0

		if x['id']=='Vessel Speed':
			vessel_speed 			= x['name']
			if vessel_speed:
				update_dht.vessel_speed	= vessel_speed
			else:
				update_dht.vessel_speed	= 0.0

		if x['id']=='Deck Main Steam':
			main_steam_press 			 = x['name']
			if main_steam_press:
				update_dht.steam_pressure_dm = main_steam_press
			else:
				update_dht.steam_pressure_dm = 0.0

		if x['id']=='Next Port':
			next_port 			 = x['name']
			if next_port:
				update_dht.port_next = next_port
			else:
				update_dht.port_next = ''

		if x['id']=='ETA Next Disch Port':
			next_next_port 			 = x['name']
			if next_next_port:
				update_dht.eta_next_port = next_next_port
			else:
				update_dht.eta_next_port = None
		update_dht.save()
	return HttpResponse(json.dumps('done'))

def get_updating_cons_details_with_remark(request):
	cons   		= json.loads(request.GET['data'])
	dhtID  		= json.loads(request.GET['dht_id'])[0]
	update_cons = models.DHT_head.objects.filter(id=dhtID).first()
	for x in cons:
		fo 		 			 			 	 = x['fo']
		lsfo 	 			 			 	 = x['lsfo']
		mdo 	 			 			 	 = x['mdo']
		mgo 	 			 			 	 = x['mgo']
		lsmgo 	 			 			 	 = x['lsmgo']
		ulsfo 								 = x['ulsfo']
		vlsfo 								 = x['vlsfo']
		total 	 			 			 	 = (float(fo)+ float(lsfo)+float(mgo)+float(lsmgo)+float(mdo)+float(ulsfo)+float(vlsfo))
		total_fo 			 			 	 = total
		update_cons.ch_FO    			 	 = fo
		update_cons.ch_LSFO 			 	 = lsfo
		update_cons.ch_MDO   			 	 = mdo
		update_cons.ch_MGO   			 	 = mgo
		update_cons.ch_LSMGO 			 	 = lsmgo
		update_cons.ch_ulsfo				 = ulsfo
		update_cons.ch_vlsfo 				 = vlsfo
		update_cons.ch_total_consumption 	 = total
		update_cons.boiler_cargo_heating_foc = total
		update_cons.save()

	tot_cons_details = models.DHT_head.objects.filter(id=dhtID)
	sums_cons = 0
	for c in tot_cons_details:
		sums_cons+=c.ch_FO+c.ch_MGO+c.ch_LSFO+c.ch_LSMGO+c.ch_ulsfo+c.ch_vlsfo+c.ch_MDO +c.power_FO+c.power_MGO+c.power_LSFO+c.power_LSMGO+c.power_ulsfo+c.power_vlsfo+c.power_LSMDO

	tot_cons = models.DHT_head.objects.filter(id=dhtID).first()
	tot_cons.boiler_cargo_heating_foc  = sums_cons
	tot_cons.save()
	return HttpResponse(json.dumps('done'))

def get_updating_power_cons(request):
	power_cons  = json.loads(request.GET['data'])
	dhtID  		= json.loads(request.GET['dht_id'])[0]
	pck_up_cons = models.DHT_head.objects.filter(id=dhtID).first()

	for t in power_cons:
		fo_pck 		 			 			 = t['fo_pck']
		lsfo_pck 	 			 			 = t['lsfo_pck']
		mgo_pck	 			 			 	 = t['mgo_pck']
		lsmdo_pck 	 			 			 = t['lsmdo_pck']
		lsmgo_pck 	 			 			 = t['lsmgo_pck']
		ulsfo_pck 							 = t['ulsfo_pck']
		vlsfo_pck 							 = t['vlsfo_pck']
		total_pck 	 		 			 	 = (float(fo_pck)+ float(lsfo_pck)+float(mgo_pck)+float(lsmgo_pck)+float(lsmdo_pck)+float(ulsfo_pck)+float(vlsfo_pck))
		total_fo_pck 		 			 	 = total_pck
		pck_up_cons.power_FO    			 = fo_pck
		pck_up_cons.power_LSFO 			 	 = lsfo_pck
		pck_up_cons.power_LSMDO   			 = lsmdo_pck
		pck_up_cons.power_MGO   			 = mgo_pck
		pck_up_cons.power_LSMGO 			 = lsmgo_pck
		pck_up_cons.power_ulsfo				 = ulsfo_pck
		pck_up_cons.power_vlsfo 			 = vlsfo_pck
		pck_up_cons.power_total_consumption  = total_fo_pck
		pck_up_cons.boiler_cargo_heating_foc = total_fo_pck
		pck_up_cons.save()

		rob_details = models.DHT_ROBS.objects.filter(dht_id=dhtID).first()
		rob_details.power_hsfo      = t['fo_pck']
		rob_details.power_lsfo      = t['lsfo_pck']
		rob_details.power_vlsfo		= t['vlsfo_pck']
		rob_details.power_ulsfo		= t['ulsfo_pck']
		rob_details.power_mgo       = t['mgo_pck']
		rob_details.power_lsmgo     = t['lsmgo_pck']
		rob_details.power_mdo       = t['lsmdo_pck']
		rob_details.save()

	tot_cons_details = models.DHT_head.objects.filter(id=dhtID)
	sums_cons = 0
	for c in tot_cons_details:
		sums_cons+=c.ch_FO+c.ch_MGO+c.ch_LSFO+c.ch_LSMGO+c.ch_ulsfo+c.ch_vlsfo+c.ch_MDO +c.power_FO+c.power_MGO+c.power_LSFO+c.power_LSMGO+c.power_ulsfo+c.power_vlsfo+c.power_LSMDO

	tot_cons = models.DHT_head.objects.filter(id=dhtID).first()
	tot_cons.boiler_cargo_heating_foc  = sums_cons
	tot_cons.save()

	return HttpResponse(json.dumps('done'))

def update_remote_manual_tank(request):
	remote = json.loads(request.GET['remote'])
	manual = json.loads(request.GET['manual'])


	dhtID  = json.loads(request.GET['DHT_ID'])[0]
	update_remote = models.DHT_tank_wise.objects.filter(dht_head_id=dhtID)
	for x in update_remote:
		if remote==0 and manual==0 or remote==1 and manual==1:
			x.remote = 0
			x.manual = 0
		elif remote!=0 and manual==0:
			x.remote = remote
			x.manual = 0
		elif remote==0 and manual!=0:
			x.remote = 0
			x.manual = manual
		x.save()


	return HttpResponse(json.dumps('done'))
