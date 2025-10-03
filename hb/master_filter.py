from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
from collections import Counter
import numpy as np
import decimal
#for uploading
from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import HttpResponseRedirect
from django.core.urlresolvers import reverse
##############################################
import xlsxwriter
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.compat import range

try:
    from openpyxl.cell import get_column_letter
except ImportError:
    from openpyxl.utils import get_column_letter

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
from django.views.decorators.csrf import csrf_exempt
################################################
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from hb.forms import DocumentForm
################################################
from hb import check_user_type


def master_filter(request):
	if check_user_type.check_valid(request.user):
		client_list = models.Client.objects.all().order_by('client_name')
		context={
		'client_list'	: client_list,
		}
		return render_to_response('data_display/master_filter.html',context)
	else:
		return HttpResponseRedirect('/hb/user_login')


def get_client_name(request):
	if check_user_type.check_valid(request.user):
		try:
			client_id 			= request.GET['cID']
			start_date  		= request.GET['start']
			end_date    		= request.GET['end']
		except:
			client_id = 0
			start_date = ''
			end_date = ''

		daily_grade_data 	= []

		if start_date!='' and end_date!='' and client_id=='Select Client Name':
			ir_data = models.InitialReport.objects.filter(voyage__max_etd_discharge__gte=start_date,voyage__max_etd_discharge__lte=end_date).order_by('-etd_discharge_port')
			#print '------------1'
		elif start_date!='' and end_date!='' and client_id!='Select Client Name':
			ir_data = models.InitialReport.objects.filter(voyage__ship__pool__client_id = client_id,voyage__max_etd_discharge__gte=start_date,voyage__max_etd_discharge__lte=end_date).order_by('-etd_discharge_port')
			#print '----------2'
		elif start_date=='' and end_date=='' and client_id!='Select Client Name':
			ir_data = models.InitialReport.objects.filter(voyage__ship__pool__client_id = client_id).order_by('-etd_discharge_port')
			#print '------------3'
		else:
			pass
			#print '------------4'

		ir_array 	= []
		for c in ir_data:
			try:
				disch_date = (c.etd_discharge_port).strftime('%d/%b/%Y')
			except:
				disch_date = ''
			ir_array.append({
				'id'		  : '<a href="/hb/cons_details/?voyID='+str(c.voyage_id)+'" target="_blank">View HLA</a>',
				'vess_name'   : c.voyage.ship.ship_name,
				'voy_no'	  : c.voyage.voyage_no,
				'trans_temp'  : c.trans_temp,
				'disch_temp'  : c.discharge_temp,
				'load_temp'   : c.load_temp,
				'vm_name'     : c.voyage.voyage_manager.vm_name,
				'disch_date'  : str(disch_date),
				'client_name' : c.voyage.ship.pool.client.client_name,
				'grade_name'  : c.cargo_grade.cargo_grade_name,
				'load_port'   : c.loading_port,
				'disch_port'  : c.discharging_port,
				'voyage_id'	  : c.voyage_id,
				'clickID'	  : False,
				})



		return HttpResponse(json.dumps(ir_array))
	else:
		return HttpResponseRedirect('/hb/user_login')


def cons_details(request):
	if check_user_type.check_valid(request.user):
		if 'voyID' in request.GET:
			grades_IR 			= []
			dht_array 			= []
			daily_grade_data 	= []
			voyID 				= json.loads(request.GET['voyID'])
			dht_details			= models.DHT_head.objects.filter(voyage=voyID).order_by('date')
			try:
				start_date 		= dht_details[0].date.date()
				days 			= start_date.day
			except:
				pass

			voyage 				= models.Voyage.objects.filter(id = voyID,cancel_voyage=None).first()
			IR 					= models.InitialReport.objects.filter(voyage = voyID).order_by('cargo_grade_no')
			for i in xrange(0, voyage.total_grades):
				daily_grade_data.append([])


			for ir in IR:
				grades_IR.append({
					'cargo_grade_no' 		: ir.cargo_grade_no,
					'cargo_grade_name' 		: ir.cargo_grade.cargo_grade_name,
					'specific_gravity' 		: ir.specific_gravity,
					'etb_load_port' 		: ir.etb_load_port,
					'etd_load_port' 		: ir.etd_load_port,
					'eta_discharge_port' 	: ir.eta_discharge_port,
					'etd_discharge_port' 	: ir.etd_discharge_port,
					'quantity' 				: ir.quantity,
					'transit_temp_lb' 		: ir.transit_temp_lb,
					'transit_temp_ub' 		: ir.transit_temp_ub,
					'cargo_grade_no' 		: ir.cargo_grade_no,
					'load_temp' 			: ir.load_temp,
					'disch_temp' 			: ir.discharge_temp,
					'transit_temp_txt'		: str(ir.transit_temp_txt),
					'quantity_txt' 			: ir.quantity_txt,
					'blue_date' 			: ir.blue_date,
					'laden_leg_distance' 	: ir.laden_leg_distance,
					'loading_port'			: ir.loading_port,
					'discharging_port'		: ir.discharging_port,
					'p_pt' 					: ir.pour_point,
					'melting_point'			: ir.melting_point,
					'trans_temp'			: ir.trans_temp,
					'pour_point' 			: find_cargo_props(ir.cargo_grade)['pour_point'],
					'cloud_point' 			: find_cargo_props(ir.cargo_grade)['cloud_point'],
					'specific_gravity' 		: find_cargo_props(ir.cargo_grade)['specific_gravity'],
					'voyage_id'				: ir.voyage_id
					})

			for t in dht_details:
				dht_tank 	= models.DHT_tank_wise.objects.filter(dht_head = t)
				remote   	= models.DHT_tank_wise.objects.filter(remote=1,dht_head = t)
				manual 		= models.DHT_tank_wise.objects.filter(manual=1,dht_head = t)
				default 	= models.DHT_tank_wise.objects.filter(remote=0, manual=0,dht_head = t.voyage_id)
				len_remote 	= len(remote)
				len_manual  = len(manual)
				len_default = len(default)

				if len_remote!=0:
					grades = find_remote_temp(dht_tank, voyage.total_grades)
				elif len_default!=0:
					grades = find_grade_temp(dht_tank, voyage.total_grades)
				elif len_manual!=0:
					grades = find_manual_temp(dht_tank, voyage.total_grades)
				else:
					grades = find_manual_temp(dht_tank,voyage.total_grades)

				if t.heating_hours!=0:
					heating_hrs = t.heating_hours
				else:
					heating_hrs = ''

				if t.boiler_cargo_heating_foc!=0:
					heating_foc = t.boiler_cargo_heating_foc
				else:
					heating_foc = ''

				if t.sea_temp!=0:
					sea_temp = t.sea_temp
				else:
					sea_temp = ''

				if t.wind_force!=0:
					wind_force = t.wind_force
				else:
					wind_force = ''

				if t.air_temp!=0:
					air_temp = t.air_temp
				else:
					air_temp = ''

				if t.steam_pressure_dm!=0:
					steam_pressure_dm = t.steam_pressure_dm
				else:
					steam_pressure_dm = ''

				if t.condensate_temp_dm!=0:
					condensate_temp_dm = t.condensate_temp_dm
				else:
					condensate_temp_dm = ''

				if t.steam_temp_dm!=0:
					steam_temp_dm = t.steam_temp_dm
				else:
					steam_temp_dm = ''

				if t.vessel_speed!=0:
					vessel_speed = t.vessel_speed
				else:
					vessel_speed = ''

				if t.port_next!="0":
					port_next = t.port_next
				else:
					port_next = ''

				if t.fo_rob!=0:
					fo_rob = t.fo_rob
				else:
					fo_rob = ''

				if t.wind_force>=3 and t.wind_force<=5:
					color_code = '#a5f794'
				elif t.wind_force>=6 and t.wind_force<=7:
					color_code = '#f7e97c'
				elif t.wind_force>=7 and t.wind_force<=9:
					color_code = '#f53b3b'
				elif t.wind_force=="":
					color_code = '#6dbbf7'
				else:
					color_code = '#6dbbf7'

				dht_array.append({
					'sea_temp' 			: sea_temp,
					'air_temp' 			: air_temp,
					'wind_force' 		: wind_force,
					'deck_wetness'  	: t.deck_wetness,
					'heating_hrs'   	: heating_hrs,
					'heatitng_cons' 	: heating_foc,
					'non_heating_cons' 	: t.boiler_non_cargo_heating_foc,
					'dht_date' 			: t.date,
					'fo_rob' 			: t.fo_rob,
					'vessel_speed' 		: vessel_speed,
					'foc_me_aux' 		: t.foc_me_aux,
					'fo_rob' 			: fo_rob,
					'steam_pressure_dm' : steam_pressure_dm,
					'condensate_temp_dm': condensate_temp_dm,
					'steam_temp_dm' 	: steam_temp_dm,
					'next_port' 		: port_next,
					'eta_next_port' 	: t.eta_next_port,
					'remark' 			: t.remark,
					'ship_name'			: t.voyage.ship.ship_name,
					'voyage_no'			: t.voyage.voyage_no,
					'voyage_id'			: t.voyage_id,
					'dht_id'			: t.id,
					'color_code'		: color_code,
					})
				for i in xrange(0, voyage.total_grades):
			 		daily_grade_data[i].append(grades[i])

			context={
				'dht_array' 		: dht_array,
				'grades_IR' 		: grades_IR,
				'daily_grade_data' 	: daily_grade_data
			}
			return render_to_response('data_display/cons_details.html',context)
		context={
			'grades_IR' : 0,
		}
		return render_to_response('data_display/cons_details.html',context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def find_cargo_props(cargo_grade):
	cargo_prop = {}
	if cargo_grade.pour_point:
		cargo_prop['pour_point'] = cargo_grade.pour_point
	else:
		cargo_prop['pour_point'] = cargo_grade.pour_point_txt

	if cargo_grade.cloud_point:
		cargo_prop['cloud_point'] = cargo_grade.cloud_point
	else:
		cargo_prop['cloud_point'] = cargo_grade.cloud_point_txt

	if cargo_grade.specific_gravity:
		cargo_prop['specific_gravity'] = cargo_grade.specific_gravity
	else:
		cargo_prop['specific_gravity'] = cargo_grade.specific_gravity_txt

	return cargo_prop


def find_grade_temp(dht_tw, total_grades ):
	grade_temp = []
	for i in xrange(0, total_grades): # for($i = 0; $i < total_grades; $i++)
		temp = 0.0
		qty = 0.0
		name =''
		drop = 0
		min_temp = 500
		for rec in dht_tw:
			try:
				if rec.cargo.cargo_grade_no == i+1:
					if (rec.avg_temp > 0):
						convert = ((rec.avg_temp))
						temp += convert * rec.quantity
					else:
						temp += rec.avg_temp * rec.quantity

					qty += rec.quantity
					name = rec.cargo.cargo_grade.cargo_grade_name

					if rec.rt_top:
						if min_temp< rec.rt_top:
							min_temp = min_temp
						else:
							min_temp = rec.rt_top

					if rec.rt_middle:
						if min_temp< rec.rt_middle:
							min_temp = min_temp
						else:
							min_temp = rec.rt_middle

					if rec.rt_bottom:
						if min_temp< rec.rt_bottom:
							min_temp = min_temp
						else:
							min_temp = rec.rt_bottom

					if rec.mn_top:
						if min_temp< rec.mn_top:
							min_temp = min_temp
						else:
							min_temp = rec.mn_top

					if rec.mn_middle:
						if min_temp< rec.mn_middle:
							min_temp = min_temp
						else:
							min_temp = rec.mn_middle

					if rec.mn_bottom:
						if min_temp< rec.mn_bottom:
							min_temp = min_temp
						else:
							min_temp = rec.mn_bottom
			except:
				pass

		if min_temp == 500:
			min_temp = ''
		if qty == 0:
			temp = ''
		else:
			temp /= qty

		grade_temp.append({
			'avg_temp' : temp,
			# 'quantity' : qty,
			# 'name' : name,
			# 'min_temp' : min_temp,
			# 'cargo_grade_no' : i+1
			})
	return grade_temp
#==========================================
#for remote only
def find_remote_temp(dht_tw, total_grades ):
	#print 'rttertertert'
	remote_temp = []
	for i in xrange(0, total_grades):
		temp = 0.0
		qty = 0.0
		name =''
		min_temp = 500
		for rec in dht_tw:
			try:
				if rec.cargo.cargo_grade_no == i+1:
					if (rec.avg_temp > 0):
						convert = ((rec.avg_temp))
						temp += convert * rec.quantity
					else:
						temp += rec.avg_temp * rec.quantity
					qty += rec.quantity
					name = rec.cargo.cargo_grade.cargo_grade_name

					if rec.rt_top:
						if min_temp< rec.rt_top:
							min_temp = min_temp
						else:
							min_temp = rec.rt_top

					if rec.rt_middle:
						if min_temp< rec.rt_middle:
							min_temp = min_temp
						else:
							min_temp = rec.rt_middle

					if rec.rt_bottom:
						if min_temp< rec.rt_bottom:
							min_temp = min_temp
						else:
							min_temp = rec.rt_bottom
			except:
				pass

		if min_temp == 500:
			min_temp = ''
		if qty == 0:
			temp = 0
		else:
			temp /= qty
		remote_temp.append({
			'avg_temp' : temp,
			'quantity' : qty,
			'name' : name,
			'min_temp' : min_temp
			})

	return remote_temp

#==========================================
#for manual only
def find_manual_temp(dht_tw, total_grades ):
	manual_temp = []
	for i in xrange(0, total_grades):
		temp = 0.0
		qty = 0.0
		name =''
		min_temp = 500
		for rec in dht_tw:
			try:
				if rec.cargo.cargo_grade_no == i+1:
					if (rec.avg_temp > 0):
						convert = ((rec.avg_temp))
						temp += convert * rec.quantity
					else:
						temp += rec.avg_temp * rec.quantity
					qty += rec.quantity
					name = rec.cargo.cargo_grade.cargo_grade_name					
					if rec.mn_top:
						if min_temp< rec.mn_top:
							min_temp = min_temp
						else:
							min_temp = rec.mn_top

					if rec.mn_middle:
						if min_temp< rec.mn_middle:
							min_temp = min_temp
						else:
							min_temp = rec.mn_middle

					if rec.mn_bottom:
						if min_temp< rec.mn_bottom:
							min_temp = min_temp
						else:
							min_temp = rec.mn_bottom

			except:
				pass

		if min_temp == 500:
			min_temp = ''
		if qty == 0:
			temp = 0
		else:
			temp /= qty
		manual_temp.append({
			'avg_temp' : temp,
			'quantity' : qty,
			'name' : name,
			'min_temp' : min_temp,
			'cargo_grade_no' : i+1
			})

	return manual_temp


def get_selected_data(request):
	table_data = json.loads(request.GET['table_data'])
	try:
		models.view_master_filter.objects.all().delete()
	except:
		pass

	for v in table_data:
		if v[0]==True:
			CHK = models.view_master_filter.objects.filter(voyage_id=v[13]).count()
			if CHK!=0:
				db = models.view_master_filter.objects.filter(voyage_id=v[13]).first()
			else:
				db = models.view_master_filter()
			db.voyage_id 	= v[13]
			db.entry_date 	= datetime.now().date()
			db.save()




	return HttpResponse(json.dumps('done'))

