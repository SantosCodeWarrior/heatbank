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
from champ import validate_foc as vf
from champ import daily_benchmark



def apportion(request):
	if request.user.is_authenticated():
		user 	  = models.Users.objects.filter(user=request.user)[0]
		user_type = user.user_type
		user_ID   = user.user_id
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		date 	  = datetime.now().strftime('%Y-%m-%d')
		date11 	  = datetime.now() - timedelta(days=365) #120 day
		date1     = date11.strftime('%Y-%m-%d')

		print user.user_id,cl_id,user_type

		if 	user_type == 'client':
			vm 		= models.Client.objects.filter(id=cl_id)[0]
			vm 		= vm.id
			cursor  = connection.cursor()
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_uploader up on ee.voyage_id=up.voyage_id Where cl.id='"+str(vm)+"' and ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"
			print query
		if 	user_type == 'ship':
			vm = models.Ship.objects.filter(id=shp_id)[0]
			vm = vm.id
			cursor  = connection.cursor()
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_uploader up on ee.voyage_id=up.voyage_id Where sh.id='"+str(vm)+"' and ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"

		if user_type == 'voyage_manager':
			vm = models.Voyage_Manager.objects.filter(id=vm_id)[0]
			vm = vm.id
			cursor  = connection.cursor()
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_uploader up on ee.voyage_id=up.voyage_id Where vm.id='"+str(vm)+"' and ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"
		if user_type=='admin':
			cursor  = connection.cursor()
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_uploader up on ee.voyage_id=up.voyage_id Where ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"

		cursor.execute(query)
		completed_voyages	= cursor.fetchall()
		apportion =[]
		s_no = 1


		for v in completed_voyages:
			check = models.apportionment_export.objects.filter(dht_head_id__voyage_id=v[35]).count()
			if check>0:
				apportion.append({
					'ship_name' : v[0],
					'voyage_no' : v[4],
					'eta_disch' : v[9],
					'voyage_id'	: v[35],
					'ce_date'	: v[39],
					's_no'		: s_no,
					'hla'		: "/champ/view_hla/?voy_id="+ str(v[35]),
					'pv'		: "/champ/PV_View/?voy_id="+ str(v[35]),

					})
				s_no+=1
		# print eeoi_complete
		context={
		'apportion' : apportion,
		}
		return render_to_response('champ/data_display/apportion.html',context)
	else:
		return HttpResponseRedirect('/champ/current_voyage')