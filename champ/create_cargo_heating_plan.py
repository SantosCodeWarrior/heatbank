from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
import pprint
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
import json
from operator import itemgetter
from django.db.models import Sum
import operator
#####################################################################################


def get_cargo_chp_details(request):
	if request.user.is_authenticated():
		user      = models.Users.objects.filter(user=request.user).first()
		user_type = user.user_type
		voyage_id  = json.loads(request.GET['id'])
		ir_details = models.InitialReport.objects.filter(voyage_id=voyage_id)
		ir_array   = []
		for ir in ir_details:
			ir_array.append({
				'grade'  	: 'Grade '+str(ir.cargo_grade_no),
				'cargo'  	: ir.cargo_grade.cargo_grade_name,
				'qty'    	: ir.quantity,
				'pour_pt'	: ir.cargo_grade.pour_point,
				})
		context={
			'ir_array' : ir_array,
		}
		return HttpResponse(json.dumps(ir_array))
	else:
		return HttpResponseRedirect('/champ/user_login')



def tank_details_percentage(request):
	voyage_id 	  = json.loads(request.GET['voy_id'])[0]
	route_weather = models.route_weather.objects.filter(voyage_id=voyage_id).order_by('date').first()
	latest_date   = route_weather.date
	voyage 		  = models.Voyage.objects.filter(id=voyage_id).first()
	ship_name     = voyage.ship.ship_name
	voyage_no 	  = voyage.voyage_no
	client_name   = voyage.voyage_manager.client.client_name
	dht_details   = models.DHT_head.objects.filter(date=latest_date,voyage_id=voyage_id).first()
	dht_tank 	  = models.DHT_tank_wise.objects.filter(dht_head_id=dht_details.id)
	count_tank    = models.DHT_tank_wise.objects.filter(dht_head_id=dht_details.id).count()
	tank_array    = []
	chk_dim 	  = models.Tank_Dimension.objects.filter(ship_id=voyage.ship.id).exclude(volume=None).count()
	if chk_dim==0:
		return HttpResponse(json.dumps('check'))

	for dt in dht_tank:
		dim 	   = models.Tank_Dimension.objects.filter(ship_id=voyage.ship.id,tank_id=dt.tank.id).first()
		if dt.cargo.specific_gravity==None or not dt.cargo.specific_gravity or dt.cargo.specific_gravity==0:
			sg = 0.9
		else:
			sg = dt.cargo.specific_gravity

		meter_cube = (dt.quantity)/(sg)
		percent    = (meter_cube/dim.volume)*100
		if percent==None or percent==0 or percent=='':
			dis

		if (dt.tank_id%2==0):
			port =  'S'
		else:
			port = 'P'

		if percent:
			percent = percent
		else:
			percent = 0

		if dt.cargo.melting_point:
			mp  = str(round(dt.cargo.melting_point,1))+u'\N{DEGREE SIGN}'+'C'
		else:
			mp  = 'NA'

		if dt.cargo.flash_point:
			fp = str(round(dt.cargo.flash_point,1))+u'\N{DEGREE SIGN}'+'C'
		else:
			fp = 'NA'

		if dt.cargo.pour_point:
			pp = str(round(dt.cargo.pour_point,1))+u'\N{DEGREE SIGN}'+'C'
		else:
			pp = 'NA'

		if dt.cargo.cloud_point:
			cp = str(round(dt.cargo.cloud_point,1))+u'\N{DEGREE SIGN}'+'C'
		else:
			cp = 'NA'

		if dt.cargo.specific_gravity:
			sg = str(round(dt.cargo.specific_gravity,1))+u'\N{DEGREE SIGN}'+'C'
		else:
			sg = 'NA'

		if dim.volume<=1000:
			tank_name =  'COT '+'SL '+str(port)
		else:
			tank_name = 'COT '+str(dt.tank.tank_name)

		tank_array.append({
			'tank_name'  : tank_name,
			'qty'        : dt.quantity,
			'percent'    : percent,
			'ship_name'  : ship_name,
			'voyage_no'  : voyage_no,
			'grade' 	 : dt.cargo.cargo_grade.cargo_grade_name,
			'pp' 		 : pp,
			'sg' 		 : sg,
			'ff' 		 : fp,
			'cp'		 : cp,
			'mp' 		 : mp,
			})

	return HttpResponse(json.dumps(tank_array))

def stowage_tank(request):

	return render_to_response('champ/data_display/stowage_tank.html')

def ir_details(request):
	voyage_id 	  = json.loads(request.GET['voy_id'])[0]
	ir_array 	  = []
	ir_details    = models.InitialReport.objects.filter(voyage_id=voyage_id)
	voyage 		  = models.Voyage.objects.filter(id=voyage_id).first()
	total_grade   = voyage.total_grades
	for ir in ir_details:
		if ir.specific_gravity:
			sg = round(ir.specific_gravity,2)
		else:
			sg = ''

		if ir.pour_point:
			pp = round(ir.pour_point,1)
		else:
			pp = ''

		if ir.cloud_point:
			cp = round(ir.cloud_point,1)
		else:
			cp = ''

		if ir.api:
			api = round(ir.api,1)
		else:
			api = ''

		if ir.flash_point:
			fp = round(ir.flash_point,1)
		else:
			fp = ''

		if ir.melting_point:
			mp = round(ir.melting_point,1)
		else:
			mp = ''
		ir_array.append({
			'sg'    : sg,
			'pp'    : pp,
			'cp'    : cp,
			'api'   : api,
			'fp'    : fp,
			'grade' : ir.cargo_grade.cargo_grade_name,
			'total_grade' : total_grade,
			'mp'    : mp,
			})

	return HttpResponse(json.dumps(ir_array))

def create_chp(request):
	voyage      	 = models.Voyage.objects.filter(id = request.GET['voy_id'])[0]
	grades_IR   	 = []
	counter 		 = 0
	total_foc 		 = 0
	load_boiler 	 = 0
	sm_fc 			 = 0
	chp_date         = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
	chp_end_date     = str(chp_date.chp_end_date)[0:20]
	latest_date      = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
	latest_date      = latest_date.update_date
	route_weather    = models.route_weather.objects.filter(voyage=voyage)
	chp_all 	     = models.CargoHeatingPlan.objects.filter(voyage=voyage,update_date=latest_date).order_by('date')
	daily_data       = {}
	#ir_sum_qty       = models.InitialReport.objects.filter(voyage = voyage).aggregate(Sum('quantity'))
	#sum_of_qty       = ir_sum_qty['quantity__sum']
	check_date       = []
	daily_data       = []
	daily_grade_data = []
	total_foc_till_date_proj = 0
	total_foc_till_date_ppack = 0

	counter = 0
	for i in range(0,voyage.total_grades):
		daily_grade_data.append([])

	if chp_all:
		for c in chp_all:
			sum_of_foc = 0
			if c.date not in check_date:
				check_date.append(c.date)
				total_foc_till_date_ppack+=c.total_foc
				route_weather = models.route_weather.objects.filter(voyage=voyage,date=c.date).first()
				if not route_weather:
					lat=''
					lon=''
				else:
					lat=route_weather.lat
					lon=route_weather.lon
				if c.heating_hours:
					boiler_mt_hour = round((c.total_foc/c.heating_hours),1)
				else:
					boiler_mt_hour = ''

				for i in range(0,voyage.total_grades):
					chp_data = models.CargoHeatingPlan.objects.filter(voyage=voyage,update_date=latest_date,date=c.date,cargo__cargo_grade_no=i+1).first()
					daily_grade_data[i].append({
						'proj_temp'	: chp_data.temperature,
						'foc'		: chp_data.foc,
						'cond_temp'	: chp_data.condensate_temp,
						})
					sum_of_foc+=chp_data.foc
					total_foc_till_date_proj+=chp_data.foc
					if total_foc_till_date_proj:
					    total_foc_till_date_proj = round(total_foc_till_date_proj,1)
					else:
					    total_foc_till_date_proj = 0
				daily_data.append({
					'date'						: c.date,
					'lat'						: lat,
					'lon'						: lon,
					'sea_temp'					: c.sea_temp,
					'air_temp'					: c.air_temp,
					'wind_force'				: c.wind_force,
					'wind_dir'					: c.wind_dir,
					'heat_from'					: c.heat_from,
					'heat_to'					: c.heat_to,
					'sum_of_qty'				: c.cargo_qty,
					'proj_heating_hours'		: c.heating_hours,
					'rec_heating_hours'			: c.rec_heating_hours,
					'sum_of_total_foc_pp'		: c.total_foc,
					'power_packs'               : c.power_pack,
					'boiler'					: boiler_mt_hour,
					'total_foc'					: sum_of_foc,
					'total_foc_till_date_proj'  : total_foc_till_date_proj,
					'total_foc_till_date_ppack' : total_foc_till_date_ppack,
					})

	IR = models.InitialReport.objects.filter(voyage = voyage).order_by('cargo_grade_no')
	for ir in IR:
		if ir.ir_transit_temp_lb:
			trans_lb = ir.ir_transit_temp_lb
		else:
			trans_lb = ''
		if ir.ir_transit_temp_ub:
			trans_ub = ir.ir_transit_temp_ub
		else:
			trans_ub = ''
		if ir.ir_transit_temp_lb and ir.ir_transit_temp_ub:
			select_range = str(trans_lb)+' ~ '+str(trans_ub)
		else:
			select_range = ''
		grades_IR.append({
			'cargo_grade_no' 	  : ir.cargo_grade_no,
			'cargo_grade_name' 	  : ir.cargo_grade.cargo_grade_name,
			'etb_load_port' 	  : ir.etb_load_port,
			'etd_load_port' 	  : ir.etd_load_port,
			'eta_discharge_port'  : ir.eta_discharge_port,
			'etd_discharge_port'  : ir.etd_discharge_port,
			'quantity' 			  : ir.quantity,
			'cargo_grade_no' 	  : ir.cargo_grade_no,
			'laden_leg_distance'  : ir.laden_leg_distance,
			'loading_port'		  : ir.loading_port,
			'discharging_port'	  : ir.discharging_port,
			'pour_pt'	  		  : ir.cargo_grade.pour_point,
			'api'		  		  : ir.cargo_grade.specific_gravity,
			'load_temp'   		  : ir.load_temp,
			'disch_temp'  		  : ir.discharge_temp,
			'load_port'   		  : ir.loading_port,
			'eta_load'    		  : ir.etb_load_port,
			'etd_load'    		  : ir.etd_load_port,
			'disch_port'  		  : ir.discharging_port,
			'eta_disch'   		  : ir.eta_discharge_port,
			'etd_disch'   		  : ir.etd_discharge_port,
			'distance'    		  : ir.laden_leg_distance,
			'ir_trans_lb' 		  : ir.ir_transit_temp_lb,
			'ir_trans_ub' 		  : ir.ir_transit_temp_ub,
			'etherm_range'		  : select_range,
			'api' 				  : ir.api,
			'specific_gravity'    : ir.specific_gravity,
			'cloud_point' 		  : ir.cloud_point,
			'pour_point' 		  : ir.pour_point,
			'flash_point' 		  : ir.flash_point,
			})

	try:
		chps = models.CargoHeatingPlan.objects.filter(voyage = voyage,update_date__gte=latest_date).exclude(total_foc=None).order_by('date', 'cargo_id')
		for chp in chps:
			if chp.heating_hours:
				load_boiler = (chp.total_foc/chp.heating_hours)
			if chp.rec_heating_hours:
				rec_hours = chp.rec_heating_hours
			else:
				rec_hours = 0
			sm_fc+=chp.foc
	except:
		sm_fc = ''

	try:
		chpa = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__gt=chp_date.chp_end_date).order_by('date', 'cargo_id')
		add_foc = 0
		for ch in chpa:
			if ch.foc is None:
				ch.foc=0
			add_foc+=ch.foc
		chpt = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date,update_date=latest_date).order_by('date', 'cargo_id')
		for cht in chpt:
			if cht.foc is None:
				cht.foc=0
			total_foc+= cht.foc

			counter+=1
		sum_total_foc_add_foc = (total_foc+add_foc)
	except:
		sum_total_foc_add_foc = ''

	try:
		check_veg 	 		 = models.CargoHeatingPlan.objects.filter(voyage=voyage).exclude(condensate_temp=0).count()
		check_veg_rec_hrs 	 = models.CargoHeatingPlan.objects.filter(voyage=voyage).exclude(rec_heating_hours=0).exclude(rec_heating_hours=None).count()
		check_power_pack 	 = models.CargoHeatingPlan.objects.filter(voyage=voyage).exclude(power_pack=0).count()

		if check_veg>0:
			display = ''
		else:
			display = 'none'

		if 	check_veg_rec_hrs>0:
			dis = ''
		else:
			dis = 'none'

		if check_power_pack>0:
			dis_pp = ''
		else:
			dis_pp = 'none'
	except:
		pass

	context={
		'total_foc'  			: total_foc_till_date_ppack,#sm_fc,
		'grades_IR'  			: grades_IR,
		'ship_name'  			: voyage.ship.ship_name,
		'voyage_no'  			: voyage.voyage_no,
		'sum_total_foc_add_foc' : sum_total_foc_add_foc,
		'daily_grade_data' 		: daily_grade_data,
		'daily_data' 			: daily_data,
		'display'  				: display,
		'dis'					: dis,
		'dis_pp'				: dis_pp,

	}

	return render_to_response('champ/data_display/create_cargo_heating_plan.html',context)