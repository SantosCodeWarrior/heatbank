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
#####################################################################################

warnings.filterwarnings("ignore")

# Create your views here.
def view_hla(request):
	if 'voy_id' in request.GET:		
		voyage 		= models.Voyage.objects.filter(id = request.GET['voy_id'])[0]
		dht_head 	= models.DHT_head.objects.filter(voyage = voyage).order_by('date')		
		
		voyage_header_data = {
			'ship_name' 		: voyage.ship.ship_name,
			'pool'  			: voyage.ship.pool,
			'client'  			: voyage.ship.pool.client.client_name,
			'voyage_no' 		: voyage.voyage_no,
			'heating_system'	: voyage.heating_system,
			'total_grades' 		: voyage.total_grades,
			# 'con_foc' 			: con_foc,			
		}
		
		ship_list = models.Ship.objects.all()
		ship_li   = []
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})

		pool = models.Pool.objects.all()	
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})		
		grades_IR 				= []
		daily_data 				= []
		daily_grade_data 		= []
		daily_grade_data_proj 	= []

		for i in xrange(0, voyage.total_grades):
			daily_grade_data.append([])
			daily_grade_data_proj.append([])

		chpdata = None
		try:
			chpdata = getChpDataForHla(voyage)
		except:
			pass

		IR = models.InitialReport.objects.filter(voyage = voyage).order_by('cargo_grade_no')
		for ir in IR:
			grades_IR.append({
				'cargo_grade_no' 		: ir.cargo_grade_no,
				'cargo_grade_name' 		: ir.cargo_grade.cargo_grade_name,
				'pour_point' 			: find_cargo_props(ir.cargo_grade)['pour_point'],
				'cloud_point' 			: find_cargo_props(ir.cargo_grade)['cloud_point'],
				'specific_gravity' 		: find_cargo_props(ir.cargo_grade)['specific_gravity'],
				'etb_load_port' 		: ir.etb_load_port,
				'etd_load_port' 		: ir.etd_load_port,
				'eta_discharge_port' 	: ir.eta_discharge_port,
				'etd_discharge_port' 	: ir.etd_discharge_port,
				'load_port' 			: find_port(ir.load_port, ''),
				'discharge_port' 		: find_port(ir.discharge_port, ''),
				'quantity' 				: ir.quantity,
				'load_temp' 			: find_load_discharge_temp(ir)['load_temp'],
				'discharge_temp' 		: find_load_discharge_temp(ir)['discharge_temp'],
				'transit_temp_lb' 		: ir.transit_temp_lb,
				'transit_temp_ub' 		: ir.transit_temp_ub,
				'cargo_grade_no' 		: ir.cargo_grade_no,
				'load_temp_txt' 		: ir.load_temp_txt,
				'discharge_temp_txt' 	: ir.discharge_temp_txt,				
				'transit_temp_txt'		: str(ir.transit_temp_txt),
				'quantity_txt' 			: ir.quantity_txt,
				'blue_date' 			: ir.blue_date,
				'laden_leg_distance' 	: ir.laden_leg_distance,
				'loading_port'			: ir.loading_port,
				'discharging_port'		: ir.discharging_port,				
				})
		
				
		total_actual_foc 			= 0
		counter 					= 0
		total_foc_till_date 		= 0
		total_foc_till_date_proj 	= 0
		sum_fo 						= 0
		sum_lsfo 					= 0
		sum_mgo 					= 0
		sum_lsmgo					= 0
		for record in dht_head:
			dht_tank 	= models.DHT_tank_wise.objects.filter(dht_head = record)	
			proj_data 	= models.CargoHeatingPlan.objects.filter(voyage = voyage, date = record.date).order_by('-update_date', 'cargo')
			remote   	= models.DHT_tank_wise.objects.filter(remote=1,dht_head = record)				
			manual 		= models.DHT_tank_wise.objects.filter(manual=1,dht_head = record)
			default 	= models.DHT_tank_wise.objects.filter(remote=0, manual=0,dht_head = record)		
			len_remote 	= len(remote)
			len_manual  = len(manual)
			len_default = len(default)			
			date_dht 	= record.date		

			#Projected Temp across old and new Chps
			for i in xrange(0, voyage.total_grades):
				flag_is_done = False
				try:
					for pj in proj_data:
						if pj.cargo.cargo_grade_no == i + 1:
							if flag_is_done:
								break
							flag_is_done = True
							try:
								daily_grade_data_proj[i].append({ 'temp' : pj.temperature})
							except:
								daily_grade_data_proj[i].append({ 'temp' : None})
				except:
					pass

				if flag_is_done == False:
					daily_grade_data_proj[ i ].append({ 'temp' : None})


			proj_data = models.CargoHeatingPlan.objects.filter( voyage = voyage, date = record.date)		
			#nextChp   = models.CargoHeatingPlan.objects.filter( voyage = voyage, date = record.date,total_foc__gte=0).count()
			# nc = []
			# for e in nextChp:
			# 	nc.append({
			# 		'total_foc' : e.total_foc
			# 		})				
			# PROJECTED FOC
			
			#########################################################################################################################
			QryCT 	 = "SELECT count(id) FROM hb_dht_head WHERE voyage_id='"+str(voyage)+"' and lat is not null"
			cursor 	 = connection.cursor()	
			cursor.execute(QryCT)
			counters = cursor.fetchall()
			ct 		 = counters[0][0]
			#print '==================================',ct
			for z in range(0,ct):
				QryDHT 	= "SELECT date FROM hb_dht_head WHERE voyage_id='"+str(voyage)+"' and lat is not null"
				cursor 	= connection.cursor()	
				cursor.execute(QryDHT)
				rows 	= cursor.fetchall()
				try:	
					dhtdate = rows[z][0]
					#print '=============================',dhtdate
				except:
					pass
				
				Qry_DEL = "SELECT date FROM hb_dht_head WHERE voyage_id='"+str(voyage)+"' and date='"+str(dhtdate)+"' and lat is null"
				cursor 	= connection.cursor()	
				cursor.execute(Qry_DEL)
				row 	= cursor.fetchall()
				try:	
					DELDate = row[z][0]
					#print '********************************',DELDate
				except:
					pass	
				
				QryD = "DELETE FROM hb_dht_head WHERE voyage_id='"+str(voyage)+"' and date='"+str(dhtdate)+"' and lat is null"
				cursor 	= connection.cursor()	
				cursor.execute(QryD)
			########################################################################################################################

			proj_foc= 0
			proj_heating_hours = 0
			heating_hours = 0
			flag_date = False
			if chpdata!=None:		
				for chp in chpdata['chp_table']:
					if chp['date']==record.date:
						flag_date = True
						try:
							for hh in chp['heating_hours']:
								proj_heating_hours = hh
							for fc in chp['grade_foc']:
								proj_foc = fc
								#print 'Temp:',proj_foc
						except:
							pass
			else:
				proj_heating_hours=None
				proj_foc=''

			try:
				total_foc_till_date_proj += proj_foc
				total_foc_till_date +=record.boiler_cargo_heating_foc				
			except:
				pass

			
			if flag_date == False:
				proj_foc = None

			

			daily_data.append({
				'url' 							: "/hb/view_dht/?dht_id="+str(record.id),
				'date' 							: (record.date),
				'sea_temp' 						: record.sea_temp,
				'air_temp' 						: record.air_temp,
				'wind_force' 					: record.wind_force,
				'deck_wetness' 					: record.deck_wetness,
				'wind_direction' 				: record.wind_direction,
				'lat' 							: record.lat,
				'lon'							: record.lon,
				'vessel_speed' 					: record.vessel_speed,
				'boiler_cargo_heating_foc' 		: record.boiler_cargo_heating_foc,
				'boiler_non_cargo_heating_foc' 	: record.boiler_non_cargo_heating_foc,
				'foc_me_aux' 					: record.foc_me_aux,
				'fo_rob' 						: record.fo_rob,
				'steam_pressure_dm' 			: record.steam_pressure_dm,
				'condensate_temp_dm'			: record.condensate_temp_dm,
				'steam_temp_dm' 				: record.steam_temp_dm,
				'next_port' 					: record.next_port_txt,
				'eta_next_port' 				: record.eta_next_port,
				'heating_hours' 				: record.heating_hours,
				'ch_FO' 						: record.ch_FO,
				'ch_MGO'						: record.ch_MGO,
				'ch_LSFO'						: record.ch_LSFO,
				'ch_LSMGO' 						: record.ch_LSMGO,
				'ch_total_consumption' 			: record.ch_total_consumption,
				'power_FO' 						: record.power_FO,
				'power_MGO' 					: record.power_MGO,
				'power_LSFO' 					: record.power_LSFO,
				'power_LSMGO' 					: record.power_LSMGO,
				'power_total_consumption' 		: record.power_total_consumption,
				'next_port_txt' 				: record.next_port_txt,
				'port_next'						: record.port_next,
				'proj_foc' 						: proj_foc,
				'proj_heating_hours'			: proj_heating_hours,
				'total_foc_till_date'			: total_foc_till_date,
				'total_foc_till_date_proj' 		: total_foc_till_date_proj,
				'remark' 						: record.remark,								
			})
			#print '=====',proj_foc
			
			if record.ch_FO:
				sum_fo 		+= record.ch_FO 
			else:
				sum_fo+=0
			if record.ch_LSFO:
				sum_lsfo 	+= record.ch_LSFO
			else:
				sum_lsfo+=0
			if record.ch_MGO:
				sum_mgo 	+= record.ch_MGO
			else:
				sum_mgo+=0
			if record.ch_LSMGO:
				sum_lsmgo	+= record.ch_LSMGO
			else:
				sum_lsmgo+=0
			#print len_remote,"RRRRRRR",len_default,"DDDDDDD",len_manual
			if len_remote!=0:
				grades = find_remote_temp(dht_tank, voyage.total_grades)
			elif len_default!=0:		
				grades = find_grade_temp(dht_tank, voyage.total_grades)				
			elif len_manual!=0:
				grades = find_manual_temp(dht_tank, voyage.total_grades)	
			else:		
				grades = find_grade_temp(dht_tank,voyage.total_grades)			
			
			for i in xrange(0, voyage.total_grades):				
				grades[i]['proj_temp'] = daily_grade_data_proj[i][counter]['temp']
				daily_grade_data[i].append( grades[i])

			if record.boiler_cargo_heating_foc:
				total_actual_foc += record.boiler_cargo_heating_foc			
			counter += 1

		
		#print 'okkkk',proj_from_dht
		#total_foc_till = total_foc_till_date_proj
		#print 'totototot',total_foc_till

		pool = models.Pool.objects.all()
		#print '====',pool
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})	

		context= {
			'voyage_header_data' 	: voyage_header_data,
			'grades_IR' 			: grades_IR,
			'daily_data' 			: daily_data,
			'chpdata' 				: chpdata,
			'total_actual_foc' 		: total_actual_foc,
			'daily_grade_data' 		: daily_grade_data,
			'json_temp' 			: json.dumps(daily_grade_data),
			'daily_grade_data_proj' : daily_grade_data_proj,			
			'ship_list'				: ship_li,
			'blank'					: 1,
			'sum_fo'				: sum_fo,
			'sum_lsfo'				: sum_lsfo,			
			'sum_mgo'				: sum_mgo,
			'sum_lsmgo'				: sum_lsmgo,
			# 'foc_total_HLA' 		: foc_total_HLA,
			'url_fo'				: "/hb/fo_lsfo_mgo/?voy_id="+str(voyage),
			'pv' 					: "/hb/view_pv/?voyage="+ str(voyage),
			'hla' 					: "/hb/view_hla/?voy_id="+ str(voyage),
			'ir'					: "/hb/view_edit_ir/?voy_id="+ str(voyage),				
			'view_chp'				: "/hb/view_base_chp/?voy_id="+ str(voyage),
			'pool_list' 			: pool_list,
			'total_foc_till_date_proj' : total_foc_till_date_proj,

		}

		#print 'ddddddaaaa',"/hb/view_base_chp/?voy_id="+ str(voyage)
		return render_to_response('data_display/view_hla.html', context)
	else:
		ship_list = models.Ship.objects.all()
		ship_li=[]
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id,

			})
		pool = models.Pool.objects.all()	
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})
		context = {
			'voyage_header_data' : 0,			
			'blank'				 : 0,
			'ship_list'	         : ship_li,
			'pool_list'			 : pool_list,
		}
		return render_to_response('data_display/view_hla.html', context)

		# return HttpResponse(daily_grade_data_proj)
def getChpDataForHla(voyage):
	# print voyage
	# latest_date = models.CargoHeatingPlan.objects.filter(voyage = voyage).order_by('-update_date')[0]
	# print latest_date.update_date
	# latest_date = latest_date.update_date
	# chp_date=models.InitialReport.objects.filter(voyage=voyage).order_by('-chp_end_date')[0]
	# print chp_date.chp_end_date,"khatraaaaaaaaaa"
	# chps = models.CargoHeatingPlan.objects.filter(voyage = voyage, update_date = latest_date).order_by('date', 'cargo_id')
	# chpt = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('date', 'cargo_id')
	# print latest_date,"laaaaaaaaaaaaaaaaaaaaa"
	# chpa = models.CargoHeatingPlan.objects.filter(voyage = voyage, update_date = latest_date,date__gt=chp_date.chp_end_date).order_by('date', 'cargo_id')
	# #############333
	# oldchp = models.CargoHeatingPlan.objects.filter(voyage_id=voyage,total_foc__gte=0).count()	
	# if oldchp>0:
	# 	add_foc=0
	# 	for ch in chpa:
	# 		if ch.total_foc is None:
	# 			ch.total_foc=0
	# 		add_foc +=ch.total_foc
	# 	print "add",add_foc
	# 	prev_date = chps[0].date
	# 	today = date.today()
	# 	chp_data = []
	# 	counter = -1
	# 	totalfoc = 0
	# 	for chp in chps:
	# 		chp_data.append({
	# 			'date': chp.date,
	# 			'grade_temp' : [chp.temperature],
	# 			'grade_foc' : [chp.total_foc],
	# 			'grade_condensate_temp' : [chp.condensate_temp],
	# 			'heating_hours' : [chp.heating_hours],				
	# 		})
		
	# 	for cht in chpt:
	# 		if cht.total_foc is None:
	# 			cht.total_foc=0
	# 		total_foc += cht.total_foc				
	# 		counter += 1
	# 	print "conssssssss",total_foc
	# else:
	# 	add_foc=0
	# 	if ch.foc is None:
	# 		ch.foc=0
	# 	add_foc +=ch.foc
	# 	print "add",add_foc		
	# 	prev_date = chps[0].date
	# 	today = date.today()
	# 	chp_data = []
	# 	counter = -1
	# 	total_foc = 0
	# 	for chp in chps:
	# 		chp_data.append({
	# 			'date': chp.date,
	# 			'grade_temp' : [chp.temperature],
	# 			'grade_foc' : [chp.foc],
	# 			'grade_condensate_temp' : [chp.condensate_temp],
	# 			'heating_hours' : [chp.heating_hours],				
	# 		})
	# 	for cht in chpt:
	# 		if cht.foc is None:
	# 			cht.foc=0
	# 		total_foc += cht.foc				
	# 		counter += 1
	# 	print "conssssssss",total_foc
		
		
	# return {
	# 	'total_foc' : total_foc,
	# 	'chp_table' : chp_data,
	# 	'add_foc'	: add_foc
	# }
	#print voyage

	latest_date = models.CargoHeatingPlan.objects.filter(voyage = voyage).order_by('-update_date')[0]	
	latest_date = latest_date.update_date
	chp_date=models.InitialReport.objects.filter(voyage=voyage).order_by('-chp_end_date')[0]	
	chps = models.CargoHeatingPlan.objects.filter(voyage = voyage,update_date = latest_date).order_by('date', 'cargo_id')
	chpt = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date,update_date = latest_date).order_by('date', 'cargo_id')
	#print "------------------------",latest_date
	#print "gggggggggggggggggggggggggggg",chp_date.chp_end_date
	chpa = models.CargoHeatingPlan.objects.filter(voyage = voyage, update_date = latest_date,date__gt=chp_date.chp_end_date).order_by('date', 'cargo_id')
	oldchp = models.CargoHeatingPlan.objects.filter(voyage_id=voyage,total_foc__gte=0).count()	
	chp_foc = models.CargoHeatingPlan.objects.filter(voyage = voyage, update_date = latest_date).order_by('date', 'cargo_id')
	
	# if oldchp>0:
	# print 'aaya'
	# add_foc=0
	# for ch in chpa:
	# 	print "totalfoc",ch.total_foc
	# 	print "ID",ch.id
	# 	# if ch.total_foc is None:
	# 	# 	ch.total_foc=0
	# 	add_foc +=ch.total_foc
	# print "add",add_foc
	# prev_date = chps[0].date
	# today = date.today()
	# chp_data = []
	# counter = -1
	# total_foc = 0
	# for chp in chps:
	# 	chp_data.append({
	# 		'date' 					: chp.date,
	# 		'grade_temp' 			: [chp.temperature],
	# 		'grade_foc' 			: [chp.total_foc],
	# 		'grade_condensate_temp' : [chp.condensate_temp],
	# 		'heating_hours' 		: [chp.heating_hours],				
	# 	})
	
	# for cht in chpt:
	# 	if cht.total_foc is None:
	# 		cht.total_foc=0
	# 	total_foc += cht.total_foc				
	# 	counter += 1
	# else:
	add_foc=0
	for ch in chpa:
		if ch.foc is None:
			ch.foc=0
		add_foc +=ch.foc
	#print "add",add_foc
	prev_date 	= chps[0].date
	today 		= date.today()
	chp_data 	= []
	counter 	= -1
	total_foc 	= 0
	for chp in chps:
		chp_data.append({
			'date' 					: chp.date,
			'grade_temp' 			: [chp.temperature],
			'grade_foc' 			: [chp.total_foc],
			'grade_condensate_temp' : [chp.condensate_temp],
			'heating_hours' 		: [chp.heating_hours],				
		})
	
	for cht in chpt:
		if cht.foc is None:
			cht.foc=0
		total_foc += cht.foc				
		counter += 1
	#print "conssssssss",total_foc		
	return {
		'total_foc' : total_foc,
		'chp_table' : chp_data,
		'add_foc'	: add_foc
	}

def pool_handler(request):		
	pool = models.Pool.objects.all()
	#print '====',pool
	pool_list = []
	for p in pool:
		pool_list.append({
			'id':p.id,
			'pool_name':p.pool_name
			})	
	context = {
		'pool_list' : pool_list,
		
	}
	return HttpResponse(json.dumps(context))

def ship_handler(request):
	id_pool		=	request.GET['id']	
	pool 		=	models.Pool.objects.filter(id=id_pool)	 
	ship 		=	models.Ship.objects.filter(pool=pool)	
	voyno 		= 	models.Voyage.objects.filter(ship=ship)
	#print '====',voyno 
	ship_list 	=	[]
	for s in ship:
		ship_list.append({
			'ship_id':s.id,
			'ship_name':s.ship_name,			
			})		

	return HttpResponse(json.dumps(ship_list))

def voyage_handler(request):	
	ship_id = 	request.GET['id']
	ship = models.Ship.objects.filter(id=ship_id)
	voyage_list = models.Voyage.objects.filter(ship=ship)
	voyage = []
	#print voyage_list	
	for v in voyage_list:
		voyage.append({
			'id':v.id,			
			'voyage_no':v.voyage_no,			
			})

	return HttpResponse(json.dumps(voyage))

def dht_select(request):
	dht_head=models.DHT_head.objects.filter(voyage_id=request.GET['voy_id']).order_by('-date')
	if dht_head:
		dht_head=dht_head[0]
		DHT_tank_wise = models.DHT_tank_wise.objects.filter(dht_head = dht_head)
		dht_qty=[]
		for dt in DHT_tank_wise:
			dht_qty.append({
				'tank'		: dt.tank.tank_name,
				'qty'		: dt.quantity,
				'cargo_id'	: dt.cargo.cargo_grade_no
				})
		return HttpResponse(json.dumps(dht_qty))
	else:
		return HttpResponse(json.dumps("No DHT FOUND"))
		
def find_port(port, port_txt):
	if port:
		return port.port_name
	else:
		return port_txt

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

def find_load_discharge_temp(ir):
	temp = {}
	if ir.load_temp:
		temp['load_temp'] = ir.load_temp
	else:
		temp['load_temp'] = ir.load_temp_txt
	
	if ir.discharge_temp:
		temp['discharge_temp'] = ir.discharge_temp
	else:
		temp['discharge_temp'] = ir.discharge_temp_txt

	return temp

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

					# if(min_temp > rec.rt_top and rec.rt_top > 0):
					# 	if rec.rt_top > 0:
					# 		convert = ((rec.avg_temp))
					#   		min_temp =  convert
					#   	else:
					#   		min_temp = rec.rt_top

					# if(min_temp > rec.rt_middle and rec.rt_middle > 0):
					#   	if rec.rt_middle > 0:
					# 		convert = ((rec.avg_temp))
					#   		min_temp =  convert
					#   	else:
					#   		min_temp = rec.rt_middle
					
					# if(min_temp > rec.rt_bottom and rec.rt_bottom > 0):
					#   	if rec.rt_bottom > 0:
					# 		convert = ((rec.avg_temp))
					#   		min_temp =  convert
					#   	else:
					#   		min_temp = rec.rt_bottom

					# if(min_temp > rec.mn_top and rec.mn_top > 0):
					#   	if rec.mn_top > 0:
					# 		convert = ((rec.avg_temp))
					#   		min_temp =  convert
					#   	else:
					#   		min_temp = rec.mn_top
					
					# if(min_temp > rec.mn_middle and rec.mn_middle > 0):
					#   	if rec.mn_middle > 0:
					# 		convert = ((rec.avg_temp))
					#   		min_temp =  convert
					#   	else:
					#   		min_temp = rec.mn_middle

					# if(min_temp > rec.mn_bottom and rec.mn_bottom > 0):
					#   	if rec.mn_bottom > 0:
					# 		convert = ((rec.avg_temp))
					#   		min_temp =  convert
					#   	else:
					#   		min_temp = rec.mn_bottom
			except:
				pass

		if min_temp == 500:
			min_temp = ''
		if qty == 0:
			temp = 0
		else:
			temp /= qty
						
		grade_temp.append({
			'avg_temp' : temp,			
			'quantity' : qty,
			'name' : name,
			'min_temp' : min_temp,
			'cargo_grade_no' : i+1			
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
	#print 'mmmmm'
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
					# grade_no1 = rec.cargo.cargo_grade_no
					# print '==',grade_no1				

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
					
					# if(min_temp > rec.mn_top and rec.mn_top > 0):
					# 	if rec.mn_top > 0:
					# 		convert = ((rec.avg_temp))
					#   		min_temp =  convert
					#   	else:
					#   		min_temp = rec.mn_top

					# if(min_temp > rec.mn_middle and rec.mn_middle > 0):
					#   	if rec.mn_middle > 0:
					# 		convert = ((rec.avg_temp))
					#   		min_temp =  convert
					#   	else:
					#   		min_temp = rec.mn_middle
					
					# if(min_temp > rec.mn_bottom and rec.mn_bottom > 0):
					#   	if rec.mn_bottom > 0:
					# 		convert = ((rec.avg_temp))
					#   		min_temp =  convert
					#   	else:
					#   		min_temp = rec.mn_bottom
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



# def update_asr():
# 	query = "SELECT id from hb_voyage"
# 	cursor  = connection.cursor()
# 	cursor.execute(query)
# 	chpids = cursor.fetchall()
# 	for chpid in chpids[1:]:
# 		try:
# 			print "XXXXXXXXXXXXXX",chpid[0]
# 			loop(chpid[0])
# 		except:
# 			pass

# def loop(voyage_id):


def view_dht(request):
	dht_head        = models.DHT_head.objects.filter(id = request.GET['dht_id'])[0]
	DHT_tank_wise   = models.DHT_tank_wise.objects.filter(dht_head = dht_head)
	count 			= models.DHT_tank_wise.objects.filter(dht_head= dht_head).count()
	remote 			= models.DHT_tank_wise.objects.filter(dht_head=dht_head,remote=1)	
	manual 			= models.DHT_tank_wise.objects.filter(dht_head=dht_head,manual=1)
	default 		= models.DHT_tank_wise.objects.filter(dht_head=dht_head,remote=0, manual=0)		
	len_remote 		= len(remote)
	len_manual      = len(manual)
	len_default     = len(default)
	ship_name 		= dht_head.voyage.ship.ship_name
	tank 			= dht_head.voyage.ship.num_of_tanks
	voy_no 			= dht_head.voyage.voyage_no
		
	#==========================for inserting ASR=============================================================================
	#for Actual Act Temp
	voyage_id = dht_head.voyage.id

	# dht_id 		= request.GET['dht_id']

	# rt  		= "SELECT ID,date,voyage_id FROM hb_dht_head WHERE id='"+str(dht_id)+"'"
	# cursor 		= connection.cursor()
	# cursor.execute(rt)
	# trw 		= cursor.fetchall()
	# ID  = trw[0][0]

	# voyage 		= models.Voyage.objects.filter(id=voyage_id)[0]	
	# grd 		= voyage.total_grades
	# for s in range(0,grd):
	# 	# query 		= "SELECT MAX(dh.date),MAX(dh.id),voyage_id from hb_dht_head dh, hb_dht_tank_wise tw where dh.voyage_id='"+str(voyage_id)+"' and (dh.id=tw.dht_head_id) and tw.quantity<>0 group by tw.cargo_id"
	# 	# cursor 		= connection.cursor()
	# 	# cursor.execute(query)
	# 	# rows 		= cursor.fetchall()
	# 	# ID 			= rows[s][1]
	# 	# dht_date 	= rows[s][0]
	# 	# voy_id 		= rows[s][2]		
		
	# 	qry 		= "SELECT * FROM hb_dht_tank_wise WHERE dht_head_id='"+str(ID)+"'"
	# 	cursor 		= connection.cursor()
	# 	cursor.execute(qry)
	# 	fetch 		= cursor.fetchall()
	# 	dht_tank 	= fetch
		
		
	# 	dhttank 	= models.DHT_tank_wise.objects.filter(dht_head_id =ID)		
	# 	voyage 		= models.Voyage.objects.filter(id=voyage_id)[0]
	# 	grade 		= find_grade_temp(dhttank,voyage.total_grades)
	# 	grd 		= voyage.total_grades
	# 	u=1
	# for g in grade:				
	# 	ls = models.update_asr()		
	# 	ls.avg_temp  			= g['avg_temp']
	# 	ls.dht_date 			= (trw[0][1])
	# 	ls.voyage_id 			= (trw[0][2])
	# 	ls.cargo_grade_no  		= u			
		
	# 	u+=1
	# 	ls.save()
	# voyage 	= models.Voyage.objects.filter(id=voyage_id)[0]
	# grd = voyage.total_grades
	# grade_arr=[]
	# i=0
	# for g in range(0,grd):
	# 	query 	= "SELECT MAX(dh.date),MAX(dh.id) from hb_dht_head dh, hb_dht_tank_wise tw where dh.voyage_id='"+str(voyage_id)+"' and (dh.id=tw.dht_head_id) and tw.quantity<>0 group by tw.cargo_id"
	# 	cursor 	= connection.cursor()
	# 	cursor.execute(query)
	# 	rows 	= cursor.fetchall()
	# 	ID 		= rows[g][1]		
	# 	dhttank = models.DHT_tank_wise.objects.filter(dht_head_id =rows[g][1])	
	# 	voyage 	= models.Voyage.objects.filter(id=voyage_id)[0]
	# 	grade 	= find_grade_temp(dhttank,voyage.total_grades)
	
	# for h in grade:
	# 	if h['quantity']!=0:
	# 		avg   = h['avg_temp']
	# 		ger   = h['cargo_grade_no']
	# 		print 'Grade', avg

	# 	#
	# 	ASR 	= "SELECT MAX(dh.date),MAX(dh.id) from hb_dht_head dh, hb_dht_tank_wise tw where dh.voyage_id='"+str(voyage_id)+"' and (dh.id=tw.dht_head_id)"
	# 	cursor 	= connection.cursor()
	# 	cursor.execute(ASR)
	# 	Dnt 	= cursor.fetchall()
	# 	ID = Dnt[0][1]				
	# 	dht_counter_tank 	= models.DHT_tank_wise.objects.filter(dht_head_id = ID).count()
	# 	for a in range(0,dht_counter_tank):
	
		# for g in grade:
		# 	if g['avg_temp']!=0:
		# 		if i==0:
		# 			grade_arr.append({
		# 				'cargo_grade_no':g['cargo_grade_no'],
		# 				'avg_temp':g['avg_temp']
		# 				})
		# 		else:
		# 			print "g",grade_arr[0]
		# 			for gr in grade_arr:
		# 				print "GGGGGGGGGGGGGGGGGGGg",grade_arr['cargo_grade_no']
		# 				if g['cargo_grade_no'] not in grade_arr['cargo_grade_no']:
		# 					grade_arr.append({
		# 					'cargo_grade_no':g['cargo_grade_no'],
		# 					'avg_temp':g['avg_temp']
		# 					})

		# 			i=i+1
		# 		print "GGGGGGGGGGGGGGGGGGGg",grade_arr
		# 	# print "GGGGGGGGGGGGGGGG",grade_arr[0]
		# 	# if g['cargo_grade_no'] not in grade_arr[0]:
		# 	# 	grade_arr.append({
					
		# 	# 		})
		# print grade_arr

		# for h in grade:			
		# 	ir 	= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=h['cargo_grade_no'])[0]		
		# 	ir.current_temp_actual = round(h['avg_temp'],2)		
		#  	print round(h['avg_temp'],2)



	# qyr = "SELECT ID FROM hb_dht_head WHERE date = '"+str(dhtdate)+"' and voyage_id='"+str(voyage_id)+"'"
	
	# cursor 	= connection.cursor()
	# cursor.execute(qyr)
	# ros 	= cursor.fetchall()	
	# voyage 	= models.Voyage.objects.filter(id=voyage_id)[0]
	# grd = voyage.total_grades
	# for g in range(0,grd):
	# 	dht_id  = ros[g][0]	
	# 	print dht_id	
	# voyage 	= models.Voyage.objects.filter(id=voyage_id)[0]
	# grd = voyage.total_grades
	# for g in range(0,grd):
		# dhttank 	= models.DHT_tank_wise.objects.filter(dht_head_id = rows[g][0])
		# print '===',dhttank
		# voyage 		= models.Voyage.objects.filter(id=voyage_id)[0]		
		# grade 		= find_grade_temp(dhttank,voyage.total_grades)
		# print 'AVG',grade

	# for g in grade:
	# 	ir 			= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=g['cargo_grade_no'])
	# 	ir.current_temp_actual = round(g['avg_temp'],2)
	# 	print round(g['avg_temp'],2)
	# 	#ir.save()

	#for checking MAX update Date from hb_cargoheatingplan
	# qy_Dnt  = "SELECT max(date) as date from hb_cargoheatingplan where voyage_id= '"+str(voyage_id)+"' and temperature<>'0' and update_date=(SELECT MAX(update_date) FROM hb_cargoheatingplan where voyage_id= '"+str(voyage_id)+"' AND temperature<>'0')"
	# cursor  = connection.cursor()
	# cursor.execute(qy_Dnt)
	# proj_date = cursor.fetchone()
	# projdate  = proj_date[0]


	# query 	= "SELECT ID,date from hb_dht_head where voyage_id='"+str(voyage_id)+"' and DATE=(SELECT MAX(DATE) from hb_dht_head where voyage_id='"+str(voyage_id)+"' and id not in (select dht_head_id from hb_dht_tank_wise where quantity is null))"
	# cursor 	= connection.cursor()
	# cursor.execute(query)
	# rows 	= cursor.fetchone()[1]		
	# dhtdate = rows	
	# if dhtdate==projdate:
	# 	dhtdate=dhtdate
	# else:
	# 	dhtdate = projdate

	# compldate   = "SELECT pv_complete_date FROM hb_voyage WHERE id='"+str(voyage_id)+"'"
	# cursor 	= connection.cursor()
	# cursor.execute(compldate)
	# complete_date 	= cursor.fetchone()[0]
	
	# if projdate!='' and rows==None and complete_date==None:
	# 	remark = 'Req. DHT'
	# elif projdate==None and rows!="" and complete_date==None:
	# 	remark = 'Req. CHP'
	# elif projdate!='' and rows!="" and complete_date==None:
	# 	remark = 'CHP Updated'
	# elif projdate!='' and rows!="" and complete_date!="":
	# 	remark = 'PV Completed'

	# remqry   = "SELECT id,remark FROM hb_voyage WHERE id='"+str(voyage_id)+"'"
	# cursor 	= connection.cursor()
	# cursor.execute(remqry)
	# rem 	= cursor.fetchone()[0]	
	# remdb 		 = models.Voyage.objects.filter(id=rem)[0]
	# remdb.remark = remark	
	# remdb.save()	
	
	# #for Actual Proj Temp		
	# query 	= "SELECT temperature,voyage_id,cargo_id,date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date='"+str(dhtdate)+"' group by cargo_id"
	# cursor 	= connection.cursor()
	# cursor.execute(query)
	# rws 	 = cursor.fetchall()	
	# if rws:
	# 	chp_temp = models.CargoHeatingPlan.objects.filter(date=rws[0][3])[0]		
	# 	voyage 	 = models.Voyage.objects.filter(id=voyage_id)[0]
	# 	grd = voyage.total_grades
	# 	for g in range(0,grd):
	# 		irp 				  = models.InitialReport.objects.filter(voyage=rws[g][1],id=rws[g][2])[0]
	# 		irp.current_temp_proj = round(rws[g][0],2)	
	# 		irp.save()	

	# 	query   = "SELECT SUM(boiler_cargo_heating_foc),voyage_id FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"'"
	# 	cursor 	= connection.cursor()
	# 	cursor.execute(query)
	# 	rw 	       = cursor.fetchall()	
	# 	voyage_id  = rw[0][1]	
	# 	foc_db	   = models.Voyage.objects.filter(id=voyage_id)[0]
	# 	if rw[0]:
	# 		foc_db.foc_total_actual = round(rw[0][0],2)
	# 	else:
	# 		foc_db.foc_total_actual = 0
	# 	foc_db.save()

	# 	query   = "SELECT SUM(foc),voyage_id FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"'"
	# 	cursor 	= connection.cursor()
	# 	cursor.execute(query)
	# 	rs 	       = cursor.fetchall()		
	# 	voyage_id  = rs[0][1]	
	# 	v 		   = models.Voyage.objects.filter(id=voyage_id)[0]
	# 	v.foc_total_proj = round(rs[0][0],2)
	# 	v.save()
	
		
	#======================================================================================================================
	if(dht_head.condensate_temp_dm==None):
		dht_head.condensate_temp_dm = " "
	if(dht_head.ch_FO==None):
		dht_head.ch_FO=" "
	if(dht_head.ch_MGO==None):
		dht_head.ch_MGO=" "
	if(dht_head.ch_LSFO==None):
		dht_head.ch_LSFO=" "
	if(dht_head.ch_LSMGO==None):
		dht_head.ch_LSMGO=" "
	if(dht_head.ch_total_consumption==None):
		dht_head.ch_total_consumption=" "

	if(dht_head.power_FO==None):
		dht_head.power_FO=" "
	if(dht_head.power_MGO==None):
		dht_head.power_MGO=" "
	if(dht_head.power_LSFO==None):
		dht_head.power_LSFO=" "
	if(dht_head.power_LSMGO==None):
		dht_head.power_LSMGO=" "
	if(dht_head.power_total_consumption==None):
		dht_head.power_total_consumption=" "

	if(dht_head.steam_pressure_dm==None):
		dht_head.steam_pressure_dm=" "
	if(dht_head.lat==None):
		dht_head.lat=" "
	if(dht_head.lon==None):
		dht_head.lon=" "
	if(dht_head.eta_next_port==None):
		dht_head.eta_next_port=" "
	if(dht_head.steam_temp_dm==None):
		dht_head.steam_temp_dm=" "
	if(dht_head.port_next==None):
		dht_head.port_next=" "

	dht_trans_data=[]
	dht_head_data= {
		'date'							:	(dht_head.date),
		'air_temp'						:	dht_head.air_temp,
		'sea_temp'						:	dht_head.sea_temp,
		'wind_force'					:	validate_wind_force(dht_head.wind_force),
		'deck_wetness'					:	dht_head.deck_wetness,
		'wind_direction'				:	dht_head.wind_direction,
		'lat'							:	dht_head.lat,
		'lon'							:	dht_head.lon,
		'vessel_speed'					:	dht_head.vessel_speed,
		'boiler_cargo_heating_foc'		:	dht_head.boiler_cargo_heating_foc,
		'boiler_non_cargo_heating_foc'	:	dht_head.boiler_non_cargo_heating_foc,
		'foc_me_aux'					:	dht_head.foc_me_aux,
		'fo_rob'						:	dht_head.fo_rob,
		'steam_pressure_dm'				:	dht_head.steam_pressure_dm,
		'condensate_temp_dm'			:	dht_head.condensate_temp_dm,
		'steam_temp_dm'					:	dht_head.steam_temp_dm,
		'next_port'						:	find_port(dht_head.next_port,dht_head.next_port_txt),
		'eta_next_port'					:	dht_head.eta_next_port,
		'heating_hours'					:	dht_head.heating_hours,
		'ch_FO'							:	dht_head.ch_FO,
		'ch_MGO'						:	dht_head.ch_MGO,
		'ch_LSFO'						:	dht_head.ch_LSFO,
		'ch_LSMGO'						:	dht_head.ch_LSMGO,
		'ch_total_consumption'			:	dht_head.ch_total_consumption,
		'power_FO'						:	dht_head.power_FO,
		'power_MGO'						:	dht_head.power_MGO,
		'power_LSFO'					:	dht_head.power_LSFO,
		'power_LSMGO'					:	dht_head.power_LSMGO,
		'power_total_consumption'		:	dht_head.power_total_consumption,
		'next_port_txt'					:	dht_head.next_port_txt,
		'port_next'						:	dht_head.port_next,
		'remark'						:	dht_head.remark,
		'fo_total'						:	dht_head.boiler_cargo_heating_foc,
		'only_total'					: 	dht_head.boiler_cargo_heating_foc

	}

	#dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)
	if len_remote==count:
		dht_grade_wise_data = find_remote_temp(DHT_tank_wise, dht_head.voyage.total_grades)
			
	elif len_default==count:		
		dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)	
		
	elif len_manual==count:
		dht_grade_wise_data = find_manual_temp(DHT_tank_wise, dht_head.voyage.total_grades)
	
	#prev_temp = cursor.fetchall()
	# #######################################-=CONS Calculator=-######################################################################################################################################################################################
	# #Qry_MAX   		= "SELECT MAX(date) FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' and lat is not null"
	# Qry_MAX			= "SELECT MAX(dh.date) FROM hb_dht_head dh,hb_dht_tank_wise dt WHERE dh.voyage_id='"+str(voyage_id)+"' and (dh.id=dt.dht_head_id) and (dt.rt_top<>'' or dt.rt_middle<>'' or dt.rt_bottom<>'' or dt.mn_top<>'' or dt.mn_middle<>'' or dt.mn_bottom<>'')"
	# cursor 	  		= connection.cursor()
	# cursor.execute(Qry_MAX)
	# MAX 	  		= cursor.fetchall()
	# max_date  		= MAX[0][0]
	# diff_prev_date  = max_date - timedelta(days = 1)
	# #print '================',max_date
	# #print '================',diff_prev_date
	# try:	
	# 	DHT_prev_ID     = models.DHT_head.objects.filter(voyage_id=voyage_id,date=diff_prev_date)[0]	
	# 	tank_wise  		= models.DHT_tank_wise.objects.filter(dht_head_id=DHT_prev_ID)	
	# 	tank_wise_temp  = find_manual_temp(tank_wise, dht_head.voyage.total_grades)
	# except:
	# 	pass
	# voyage 	 		= models.Voyage.objects.filter(id=voyage_id)[0]	
	# gd      		= voyage.total_grades
	
	# for c in range(0,gd):		
	# 	try:
	# 		act_temps =  tank_wise_temp[c]['avg_temp']
	# 	except:
	# 		pass
	# 	#print '==============',act_temps	

	# Qry_Dht   = "SELECT boiler_cargo_heating_foc,voyage_id FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' and date='"+str(max_date)+"'"
	# cursor 	  = connection.cursor()
	# cursor.execute(Qry_Dht)
	# bc 	      = cursor.fetchall()
	# bc_heat   = bc[0][0]
	# #print '=============',bc_heat
	# #################################################################################################################################################	
	# #for Current Date
	# QryCurr   = "SELECT temperature FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date='"+str(max_date)+"'"
	# cursor 	  = connection.cursor()
	# cursor.execute(QryCurr)
	# curr_temp = cursor.fetchall()
	# voyage 	  = models.Voyage.objects.filter(id=voyage_id)[0]	
	# dt        = voyage.total_grades	

	# #for Proj FOC
	# Qry_FoC   = "SELECT total_foc FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date='"+str(max_date)+"' and update_date=(SELECT MAX(update_date) FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"') order by cargo_id"
	# cursor 	  = connection.cursor()
	# cursor.execute(Qry_FoC)	
	# DS 	      = cursor.fetchall()
	# try:
	# 	proj_foc  = DS[0][0]
	# 	#print '===========',proj_foc
	# except:
	# 	proj_foc  = 0
	
	# #for Previous Date
	# QryPrv    = "SELECT temperature FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date='"+str(diff_prev_date)+"'"
	# cursor 	  = connection.cursor()
	# cursor.execute(QryPrv)
	# voyage 	  = models.Voyage.objects.filter(id=voyage_id)[0]	
	# gt        = voyage.total_grades	
	# sum_raise = 0
	# for t in range(0,gt):
	# 	try:
	# 		prevTemp   = prev_temp[t][0]
	# 		raise_chp_temp 	= (curr_temp[t][0]-prevTemp)
	# 	except:
	# 		preTemp    = 0		
	# 		raise_chp_temp = 0
	# 	#print '=================',raise_chp_temp			
	# 	if raise_chp_temp>0:
	# 		raise_chp_temp = raise_chp_temp						
	# 	else:
	# 		raise_chp_temp = 0
	# 		alag_foc 	   = proj_foc
	# 		#print '====================',alag_foc			
	# 	sum_raise += raise_chp_temp	
	# 	#print "======",raise_chp_temp
	# try:
	# 	tot_raise   = sum_raise
	# 	#print 'total===========',tot_raise		
	# except ZeroDivisionError:
	# 	tot_raise   = 0
	# #################################################################################################################################################
	# query     = "SELECT temperature,total_foc FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date>='"+str(max_date)+"' order by date"
	# cursor 	  = connection.cursor()
	# cursor.execute(query)
	# rs 	      = cursor.fetchall()
	# try:
	# 	proj_foc  = rs[0][1]
	# except:
	# 	proj_foc  = 0
	# ################################################
	# try:
	# 	factorCHP = (proj_foc/tot_raise)
	# 	#print 'CHP Raise/Degree....',proj_foc 
	# 	#1 deg ka raise ka consmuption
	# except:
	# 	factorCHP = 0	
	# ################################################
	# Qry       = "SELECT count(voyage_id) FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date>='"+str(max_date)+"' order by cargo_id"
	# cursor 	  = connection.cursor()
	# cursor.execute(Qry)
	# totchp    = cursor.fetchall()
	# loop      = totchp[0][0]
	# #print '===============',loop

	# voyage 	 = models.Voyage.objects.filter(id=voyage_id)[0]	
	# grd      = voyage.total_grades	
	# sum_temp = 0
	# sum_tot  = 0	
	# for g in range(0,grd):
	# 	act_temp      = dht_grade_wise_data[g]['avg_temp']
	# 	try:
	# 		prev_act_temp = tank_wise_temp[g]['avg_temp']
	# 	except:
	# 		pass
	# 	try:
	# 		raise_temp    = (act_temp - prev_act_temp)
	# 	except:
	# 		pass
	# 	#print 'Diff===========',raise_temp

	# 	if raise_temp>0:
	# 		raise_temp = raise_temp			
	# 	else:
	# 		raise_temp = 0		
	# 	sum_tot += raise_temp
	# tot = sum_tot
	# #print '========', tot
	# try:
	# 	actual_raise = (bc_heat/tot)
	# 	#print 'DHT Raise/Deg.....',actual_raise
	# except:
	# 	actual_raise = 0
	# factor = (tot_raise * actual_raise)
	# #print '==============',factor
	# if factor>0:
	# 	factor = factor		
	# else:
	# 	factor = 0	
	# ##################################################################################################################################
	# QryCur    = "SELECT temperature,total_foc FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date>'"+str(max_date)+"' group by date"
	# cursor 	  = connection.cursor()
	# cursor.execute(QryCur)
	# curTemp   = cursor.fetchall()	
	# #################################
	# Qryfoc    = "SELECT total_foc FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date>'"+str(max_date)+"' group by date"
	# cursor 	  = connection.cursor()
	# cursor.execute(Qryfoc)
	# ttfoc     = cursor.fetchall()

	# QryPrev   = "SELECT temperature,total_foc FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date>'"+str(diff_prev_date)+"' group by date"
	# cursor 	  = connection.cursor()
	# cursor.execute(QryPrev)
	# preTemp   = cursor.fetchall()
	# voyage 	  = models.Voyage.objects.filter(id=voyage_id)[0]	
	# gradet    = voyage.total_grades	
	# sum_raise = 0
	# alagSUM   = 0
	# for j in range(0,loop):
	# 	try:
	# 		prvTemp  = preTemp[j][0]
	# 		#print '=======',prvTemp,curTemp[j][0]
	# 	except:
	# 		prvTemp  = 0
		
	# 	try:			
	# 		raise_per_chp_temp 	= (curTemp[j][0]-prvTemp)
	# 		#print '=======',raise_per_chp_temp
	# 		if raise_per_chp_temp==0:
	# 			maintain_raise = ttfoc[j][0]

	# 	except:
	# 		raise_per_chp_temp  = 0
				
	# 	if raise_per_chp_temp>0:
	# 		raise_per_chp_temp 	= raise_per_chp_temp			
	# 		chp_temp1 			= raise_per_chp_temp*actual_raise
	# 		#print '================',raise_per_chp_temp			
	# 		sum_raise +=chp_temp1

	# 	else:
	# 		raise_per_chp_temp = 0
	# 		try:
	# 			alagFOC = ttfoc[j][0]
	# 			#print '===========',alagFOC
	# 		except:
	# 			alagFOC = 0				
	# 		alagSUM += alagFOC
	# 		#print '====',alagSUM
	# try:		
	# 	cons_cal  = (sum_raise + alagSUM + maintain_raise)
	# except:
	# 	cons_cal  = 0
	# vct   		  = models.Voyage.objects.filter(id=voyage_id)[0]			
	# vct.con_cal   = cons_cal
	# print 'consumption CON Cal:', vct.con_cal
	# vct.save()
	

	################################################################################################################################################################################################################################################
	for dht_id in DHT_tank_wise:
		dht_trans_data.append({
			'tank'				:	dht_id.tank.tank_name,
			'cargo'				:	find_cargo_grade(dht_id.cargo)[0],
			'grade_no'			: 	find_cargo_grade(dht_id.cargo)[1],
			'quantity'			:	dht_id.quantity,
			'rt_top'			:	dht_id.rt_top,
			'rt_middle'			:	dht_id.rt_middle,
			'rt_bottom'			:	dht_id.rt_bottom,
			'mn_top'			:	dht_id.mn_top,
			'mn_middle'			:	dht_id.mn_middle,
			'mn_bottom'			:	dht_id.mn_bottom,
			'condensate_temp'	:	dht_id.condensate_temp,
			'avg_temp'			:	dht_id.avg_temp,
			'remote'			:	dht_id.remote,
			'manual'			:	dht_id.manual,
		})
	contest = {
		'dht_head' 				: dht_head_data,
		'dht_trans_data'		: dht_trans_data,
		'ship_name'				: ship_name,
		'voy_no'				: voy_no,
		'tank'					: tank,
		'dht_grade_wise_data' 	: dht_grade_wise_data		
	}
	return render_to_response('data_display/View_DHT.html', contest)
	return HttpResponse(json.dumps(contest))

def find_cargo_grade(cargo):
	try:
		return cargo.cargo_grade.cargo_grade_name, cargo.cargo_grade_no
	except:
		return None

def validate_wind_force(wind_force):	
	if wind_force<=12:
		return wind_force
	else:
		return None

def view_ir(request):
	ir_details	= models.InitialReport.objects.filter(id = request.GET['voyage'])
	ir_trans_data = []


	for view in ir_details:
		ir_trans_data.append({
			'cargo_grade' 			:	view.cargo_grade.cargo_grade_name,
			'etb_load_port' 		:	view.etb_load_port,
			'etd_load_port'			:	view.etd_load_port,
			'eta_discharge_port'	:	view.eta_discharge_port,
			'etd_discharge_port'	:	view.etd_discharge_port,
			'load_port'				:	view.load_port.port_name,
			'discharge_port'		:	view.discharge_port.port_name,
			'quantity'				:	view.quantity,
			'load_temp'				:	view.load_temp,
			'discharge_temp'		:	view.discharge_temp,
			'transit_temp_lb'		:	view.transit_temp_lb,
			'transit_temp_ub'		:	view.transit_temp_ub,
			'cargo_grade_no'		:	view.cargo_grade_no,
			'load_temp_txt'			:	view.load_temp_txt,
			'discharge_temp_txt'	:	view.discharge_temp_txt,
			'transit_temp_txt'		:	view.transit_temp_txt,
			'quantity_txt'			:	view.quantity_txt,
			'blue_date'				:	view.blue_date,
			'laden_leg_distance'	:	view.laden_leg_distance,
			'loading_port'			:	view.loading_port,
			'discharging_port'		:	view.discharging_port,
			'remark'				:	view.remark,
		})
	return HttpResponse((ir_trans_data))

# def getChpDataForHla(voyage):
# 	#print voyage
# 	latest_date = models.CargoHeatingPlan.objects.filter(voyage = voyage).order_by('-update_date')[0]	
# 	print latest_date.update_date
# 	# latest_date = latest_date.update_date
# 	print 'Latest Date:',latest_date.update_date
# 	chps = models.CargoHeatingPlan.objects.filter(voyage = voyage, update_date = latest_date).order_by('date', 'cargo_id')
# 	prev_date = chps[0].date
# 	today = date.today()
	
# 	chp_data = []
# 	counter = -1
# 	total_foc = 0
	
# 	for chp in chps:
# 		if chp.date != prev_date or counter == -1:
# 			chp_data.append({
# 				'date': chp.date,
# 				'grade_temp' : [chp.temperature],
# 				'grade_foc' : [chp.foc],
# 				'grade_condensate_temp' : [chp.condensate_temp],
# 				'heating_hours' : [chp.heating_hours],				
# 				})
# 			#print 'heating hours:', [chp.heating_hours]
# 			total_foc += chp.foc			
# 			counter += 1

# 		else:
# 			#print counter
# 			chp_data[counter]['grade_temp'].append( chp.temperature )
# 			chp_data[counter]['grade_foc'].append( chp.foc )
# 			chp_data[counter]['grade_condensate_temp'].append( chp.condensate_temp )
# 	print "total foc",total_foc
# 	print "chp",chp_data
# 	return {
# 		'total_foc' : total_foc,
# 		'chp_table' : chp_data
# 	}

def view_base_chp(request):
	vessel_list = models.Ship.objects.all()
	pool = models.Pool.objects.all()	
	pool_list = []
	for p in pool:
		pool_list.append({
			'id':p.id,
			'pool_name':p.pool_name
			})
	return render_to_response("data_display/view_chp.html", { 'vessel_list' : vessel_list ,'pool_list' :pool_list})


def voyage_selecthandler_chp(request):
	id_ship =  request.GET['ship_id']	
	voyages = models.Voyage.objects.filter(ship_id=id_ship) 
	voyage_list = []
	for vg in voyages:
		voyage_list.append({
			'voy_id': vg.id,
			'voy_no': vg.voyage_no,
			})

	return HttpResponse(json.dumps(voyage_list))

def tc( voy_id ):
	voyage = models.Voyage.objects.filter( id = voy_id )
	lud = models.CargoHeatingPlan.objects.filter( voyage = voyage ).order_by('-update_date')[0].update_date
	chp = models.CargoHeatingPlan.objects.filter( voyage = voyage, update_date  = lud).order_by('date').select_related('cargo')
	counter = -1
	chp_data = []
	prev_date = chp[0].date
	start_time = time.time()
	for ch in chp:
		if ch.date == prev_date or counter == -1:
			chp_data.append({
				'date'  : ch.date,
				'qty'   : ch.cargo_qty,
				'temp'  : {ch.cargo.cargo_grade_no : ch.temperature},
				'foc'   : {ch.cargo.cargo_grade_no : ch.foc}
				})
			counter += 1
		else:
			chp_data[counter]['temp'][ch.cargo.cargo_grade_no] = ch.temperature
			chp_data[counter]['foc'][ch.cargo.cargo_grade_no] = ch.foc
			prev_date = ch.date
	# print("--- %s seconds ---" % (time.time() - start_time))
	# print chp_data

def view_chp(request):	
	if 'id' in request.GET:
		voy_id = request.GET['id']		
		voyage = models.Voyage.objects.filter( id = voy_id )
		latest_update_date 	= models.CargoHeatingPlan.objects.filter( voyage = voyage ).order_by('-update_date')[0].update_date		
		last_chp_date      	= models.InitialReport.objects.filter( voyage = voyage ).order_by('-chp_end_date')[0].chp_end_date		
		#chp 				= models.CargoHeatingPlan.objects.filter( voyage = voyage, update_date = latest_update_date,date__lt=last_chp_date).order_by('date').select_related('cargo')		
		chp 				= models.CargoHeatingPlan.objects.filter( voyage = voyage).order_by('date').select_related('cargo')
		print "-------------------------------",latest_update_date
		print "chp",last_chp_date
		forAdditionalFOC	= models.CargoHeatingPlan.objects.filter( voyage = voyage, update_date = latest_update_date,date__gt=last_chp_date).order_by('date').select_related('cargo')
		IR 					= models.InitialReport.objects.filter(voyage = voyage)[0]
		counter 		= -1
		chp_data 		= []
		grade_data 		= []
		prev_date 		= chp[0].date
		prev_cargo_no 	= []
		x = 0		
		extrafoc  = []
		for adfoc in forAdditionalFOC:
			print "addddddddd",adfoc.foc
			print "addddddddd",adfoc.id
			extrafoc.append({
				'fo' : adfoc.foc
				})

			x = x + adfoc.foc
		forAddFOC  = x
		#print "------------------------------foc",forAddFOC
		#============================FOC to Total FOC======================================================================
		# chp_id    = request.GET['id']
		# Qry       = "SELECT count(voyage_id) FROM hb_cargoheatingplan WHERE voyage_id='"+str(chp_id)+"' order by cargo_id"
		# cursor 	  = connection.cursor()
		# cursor.execute(Qry)
		# totchp    = cursor.fetchall()
		# loop      = totchp[0][0]
		# #print '====',loop
		# QryCur    = "SELECT sum(foc),power_pack,date FROM hb_cargoheatingplan WHERE voyage_id='"+str(chp_id)+"' group by date"
		# cursor 	  = connection.cursor()
		# cursor.execute(QryCur)
		# curTemp   = cursor.fetchall()		
		# for j in range(0,loop):						
		# 	try:
		# 		ppk  			= (curTemp[j][1])					
		# 		fo_oil 			= (curTemp[j][0])
		# 		#print '=======',fo_oil				
		# 		cpt 			= models.CargoHeatingPlan.objects.filter(voyage_id=chp_id,date=curTemp[j][2])[0]
		# 		cpt.total_foc   = fo_oil
		# 		cpt.save()
		# 	except:
		# 		fo_oil = 0
		# 		ppk    = 0			
		#################################################################################################################
		#start_time = time.time()
		for ch in chp:
			if ch.cargo.cargo_grade_no not in prev_cargo_no:
				prev_cargo_no.append(ch.cargo.cargo_grade_no)
				grade_data.append({
					'cargo_grade_name' 		: ch.cargo.cargo_grade.cargo_grade_name,				
					'load_port' 			: IR.loading_port,
					'etb_load_port' 		: str(ch.cargo.etb_load_port)[0:10],
					'etd_load_port' 		: str(ch.cargo.etd_load_port)[0:10],				
					'discharge_port' 		: IR.discharging_port,
					'eta_discharge_port' 	: str(ch.cargo.eta_discharge_port)[0:10],
					'etd_discharge_port' 	: str(ch.cargo.etd_discharge_port)[0:10],
					'distance' 				: ch.cargo.laden_leg_distance,
					'quantity' 				: ch.cargo.quantity,
					'specific_gravity' 		: ch.cargo.cargo_grade.specific_gravity,
					'pour_point' 			: ch.cargo.cargo_grade.pour_point,
					'cloud_point' 			: ch.cargo.cargo_grade.cloud_point,
					'load_temp' 			: ch.cargo.load_temp,
					'transit_temp_lb' 		: ch.cargo.transit_temp_lb,
					'transit_temp_ub' 		: ch.cargo.transit_temp_ub,
					'trans_temp'			: IR.trans_temp,
					'discharge_temp' 		: ch.cargo.discharge_temp,
					'cgn' 					: ch.cargo.cargo_grade_no,					
					})

			if ch.date != prev_date or counter == -1:
				# old_chp = models.CargoHeatingPlan.objects.filter(voyage_id=voyage,total_foc__gte=0).count()				
				# if old_chp>0:
				# 	total_foc = ch.total_foc					
				# else:
				# 	total_foc = ch.total_foc
				#print '=====',ch.total_foc					
				chp_data.append({
					'date' 				: str(ch.date)[0:10],
					'qty' 				: ch.cargo_qty,
					'condensate_temp' 	: ch.condensate_temp,
					'heat_from' 		: ch.heat_from,
					'heat_to' 			: ch.heat_to,
					'boiler_load' 		: ch.boiler_load,
					'boiler_eff' 		: ch.boiler_eff,
					'heating_hours' 	: ch.heating_hours,
					'temp' 				: {ch.cargo.cargo_grade_no : ch.temperature},
					'foc' 				: {ch.cargo.cargo_grade_no : ch.foc},
					'total_foc' 		: ch.total_foc,
					'power_pack' 		: ch.power_pack,
					
					})
				counter += 1
			else:
				chp_data[counter]['temp'][ch.cargo.cargo_grade_no] = ch.temperature
				chp_data[counter]['foc'][ch.cargo.cargo_grade_no] = ch.foc				

			prev_date = ch.date		
			
		context = {
			'grade_data' : grade_data,
			'chp_data'   : chp_data,
			
		}			
		return HttpResponse(json.dumps(context))
	else:
		ship_list = models.Ship.objects.all()
		ship_li = []
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id,
			})		
		context = {
			'grade_data' : 0,
			'chp_data'   : 0,			
		}

	return render_to_response("data_display/view_pv.html",context)


#First we have to select all gathered information from IR,CHP and Total DHT
def view_pv(request):
	ship_list 		=   models.Ship.objects.all()
	ship_li = []
	for sh in ship_list:
		ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})

	pool = models.Pool.objects.all()	
	pool_list = []
	for p in pool:
		pool_list.append({
			'id':p.id,
			'pool_name':p.pool_name
			})	
	if 'voyage' in request.GET:
		cursor          =	connection.cursor()
		voyage_id		=	request.GET['voyage']
		voyage 			=	models.Voyage.objects.filter( id = voyage_id)[0]
		IR_status		=	models.InitialReport.objects.filter(voyage = voyage)
		pv_complete 	=	models.Voyage.objects.filter(id=voyage_id)[0]		
		total_grades	=	voyage.total_grades
		ship_list 		=	models.Ship.objects.all()	
		voyage_header_data = {
			'ship_name'			:	voyage.ship.ship_name,
			'pool'				:	voyage.ship.pool,
			'client'			:	voyage.ship.pool.client.client_name,
			'voyage_no'			:	voyage.voyage_no,
			'heating_system'	:	voyage.heating_system,
			'total_grades'		:	voyage.total_grades
		}		
		#to get END DATE from Initital Report
		Query_CHP		=	"SELECT max(chp_end_date) as end_date from hb_initialreport where voyage_id='"+voyage_id+"'"
		cursor.execute(Query_CHP)
		end_date 		=	cursor.fetchone()[0]
		end_date        =	end_date
		Query 			=	"SELECT max(update_date) as update_date from hb_cargoheatingplan where voyage_id='"+voyage_id+"'"
		cursor.execute(Query)
		latest_date 	=	cursor.fetchone()[0]	
		#pass the latest date of CHP_Plan
		Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date<='"+str(end_date)+"' group by cargo_id"
		cursor.execute(Qry_Dnt)
		focs 			= 	cursor.fetchall()
		print Qry_Dnt
		#sum of quantity
		Qry_Cnt			=	"SELECT sum(quantity) as quantity from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
		cursor.execute(Qry_Cnt)
		qty 			=	cursor.fetchone()[0]
						
		#sum of total grade wise FOC from hb_cargoheatingplan
		Qry_Pnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"'  and date<='"+str(end_date)+"'"
		cursor.execute(Qry_Pnt)
		total_foc 		=	cursor.fetchone()[0]
		#print Qry_Pnt		
		#sum of Additional FOC from CHP
		Qry_Adt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' and date>'"+str(end_date)+"'"
		cursor.execute(Qry_Adt)
		Adt_foc 		=	cursor.fetchone()[0]
		if Adt_foc:
			Adt_foc = Adt_foc
		else:
			Adt_foc = 0
		#print 'Additional:',Qry_Adt		
		#subtract of grade wise eta_load_date and etd_discharge_date from hb_initialreport
		Qry_Dct			=	"SELECT DATEDIFF(etd_discharge_port,etd_load_port)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
		cursor.execute(Qry_Dct)		
		date_wise 		=	cursor.fetchall()

		#sum of Boiler_cargo_heating_foc from DHT Head
		Qry_Cat			  =	"SELECT sum(Boiler_cargo_heating_foc) as Boiler_cargo_heating_foc from hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' limit 1"
		cursor.execute(Qry_Cat) 
		sum_cargo_heating =	cursor.fetchone()[0]
		#difference between Start Date and End Date of CHP
		Qry_Dt			=	"SELECT DATEDIFF(chp_end_date,chp_start_date)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
		cursor.execute(Qry_Dt) 
		chp_date_wise 	=	cursor.fetchall()
		#Average of sea_temp and air_temp from DHT_Head
		Qry_Tny		 =	"SELECT AVG(sea_temp) as avg_sea_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and (sea_temp<>'' or sea_temp<>0)"
		cursor.execute(Qry_Tny)
		avg_sea_temp = cursor.fetchone()[0]
		#for additional FO
		Qry_Apt			=	"SELECT additional_FO from hb_initialreport where voyage_id='"+str(voyage_id)+"' limit 1"
		cursor.execute(Qry_Apt)
		add_sum 		=	cursor.fetchone()[0]	
		#print 'Additional FO:',add_sum
		#print amb_temp
		Qry_Wny			=	"SELECT AVG(air_temp) as avg_air_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and (air_temp<>0 or air_temp<>'')"
		cursor.execute(Qry_Wny)
		avg_air_temp 	=	cursor.fetchone()[0]
		try:
			amb_temp 		=	(avg_sea_temp + avg_air_temp)/2
		except:
			amb_temp   = avg_sea_temp
		
		sum_cargo 		= 	sum_cargo_heating
		
		
		

		#Calculation for PV and DHT
		Qry_Lst			=	"SELECT SUM(ch_FO) as sum_ch_FO, SUM(ch_MGO) as sum_ch_MGO, SUM(ch_LSFO) as sum_ch_LSFO, SUM(ch_LSMGO) as sum_ch_LSMGO from hb_dht_head where voyage_id='"+str(voyage_id)+"'"
		cursor.execute(Qry_Lst)
		sum_ch_FO 		=	cursor.fetchall()		
		fo    			=   sum_ch_FO[0][0]
		mgo   			=   sum_ch_FO[0][1]
		lsfo  			=   sum_ch_FO[0][2]
		lsmgo 			=   sum_ch_FO[0][3]
		if fo:
			fo=fo
		else:
			fo=0
		if mgo:
			mgo=mgo
		else:
			mgo=0
		if lsfo:
			lsfo=lsfo
		else:
			lsfo=0
		if lsmgo:
			lsmgo=lsmgo
		else:
			lsmgo=0
		act_fo=fo+mgo+lsfo+lsmgo
		
		if act_fo!=0:
			try:
				chp_fo=total_foc*(fo/act_fo)
			except:
				chp_fo = 0
			try:
				chp_mgo=total_foc*(mgo/act_fo)
			except:
				chp_mgo = 0
			try:
				chp_lsfo=total_foc*(lsfo/act_fo)
			except:
				chp_lsfo = 0
			try:
				chp_lsmgo=total_foc*(lsmgo/act_fo)
			except:
				chp_lsmgo = 0
		else:
			chp_fo=0
			chp_mgo=0
			chp_lsfo=0
			chp_lsmgo=0
		# print "====================================1",chp_fo
		# print "====================================2",chp_mgo
		# print "====================================3",chp_lsfo
		# print "====================================4",chp_lsmgo




		
		#for checking client name 
		#print voyage.ship.pool.client.client_name	
		if(voyage.ship.pool.client.client_name=="Navig8 Chemical" or voyage.ship.pool.client.client_name=="Stena Weco"):
			pv_cal = cl.Benchmark_VEG	
		elif(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):		
			pv_cal=cl.Benchmark
			
		else:
			pv_cal=cl.Benchmark

		#	
		ir_details 			= []
		counter 			= 0
		ctm_days_sum 		= 0
		sum_cargo_heating 	= 0
		totalbench 			= 0
		ct 					= 0
		for ir in IR_status:
			fact = 1
			if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
				fact = 0.75
				#print 'calculation:',fact
			else:
				fact = 1
			if ir.trans_temp is None:
				pv = 0
			else:
				if ir.actual_benchmark is None:							
					# pv = pv_cal(ir.trans_temp,amb_temp,ir.quantity)
					# pv=pv*fact;	
					#print '--==',pv
					pv=ir.actual_benchmark				
				else:					
					pv=ir.actual_benchmark
			try:	
				if focs:
					ch_foc=focs[counter][0]
				else:
					ch_foc=0
			except:
				ch_foc = 0

			############for IDL
			# try:
			# 	Qry_IDL			=	"SELECT idl from hb_dht_head where voyage_id='"+str(voyage_id)+"' and idl='1'"
			# 	cursor.execute(Qry_IDL)
			# 	info_idl 		=	cursor.fetchall()
			# 	try:	
			# 		idl  =   info_idl[0][0]
			# 	except:
			# 		idl  = 	0
			# 	vg 				=	models.Voyage.objects.filter( id = voyage_id)[0]		
			# 	tot_grade		=	vg.total_grades
			# 	for w in range(0,tot_grade):				
			# 		IDL_DATE = date_wise[ct][0]+1
			# 		ILD_CHP  = chp_date_wise[ct][0]+1
			# except:
			# 	pass
			############for IDL			
			Qry_IDL			=	"SELECT idl from hb_dht_head where voyage_id='"+str(voyage_id)+"' and idl='1'"
			cursor.execute(Qry_IDL)
			info_idl 		=	cursor.fetchall()
			try:
				idl 			= 	info_idl[0][0]
			except:
				idl = 0		
			if idl!='1':
				try:
					IDL_DATE = date_wise[counter][0]
				except:
					pass
				try:
					ILD_CHP = chp_date_wise[counter][0]
				except:
					pass			
			else:
				vg 				=	models.Voyage.objects.filter( id = voyage_id)[0]		
				tot_grade		=	vg.total_grades
				for w in range(0,tot_grade):
					try:				
						IDL_DATE = date_wise[counter][0]+1
						ILD_CHP  = chp_date_wise[counter][0]+1
					except:
						IDL_DATE = 0
						ILD_CHP  = 0
				

		
			#print pv
			pv_pass_data = {
				'cargo_grade'			:	ir.cargo_grade.cargo_grade_name,
				'quantity'				:	ir.quantity,
				'load_temp'				:	ir.load_temp,
				'discharge_temp'		:	ir.discharge_temp,
				'trans_temp'			:	ir.trans_temp,	
				'etd_load_port'			:	ir.etd_load_port,	
				'etd_discharge_port'	:	ir.etd_discharge_port,
				'chp_start_from'		:  	ir.chp_start_date,
				'chp_end_to'			: 	ir.chp_end_date,
				'foc'					:	ch_foc,
				#'date_wise'				:	date_wise[counter][0],
				'date_wise'				:	IDL_DATE,
				#'chp_date_wise'			:	chp_date_wise[counter][0]	
				'chp_date_wise'			:	ILD_CHP					
			}
			#print "khatarnaaaaaaaaaaaaaaaaaaaaaaaaaaak",pv_pass_data
			ctm_days_data = cl.GenPV1(pv_pass_data)
			#print "sdddddddddddd",ctm_days_data
			ctm_days_sum += ctm_days_data['ctm_act_days']

			sum_data_cargo		=	cl.GenPV1(pv_pass_data)
			sum_cargo_heating   =   sum_cargo_heating+sum_data_cargo['actual_raised']		
			#
			ir_details.append({				
				'cargo_grade'		:	ir.cargo_grade.cargo_grade_name,
				'quantity'			:	ir.quantity,
				'load_temp'			:	ir.load_temp,
				'discharge_temp'	:	ir.discharge_temp,
				'trans_temp'		:	ir.trans_temp,	
				'etd_load_port'		:	ir.etd_load_port,	
				'etd_discharge_port':	ir.etd_discharge_port,
				'chp_start_from'	:	ir.chp_start_date,
				'chp_end_to'		: 	ir.chp_end_date,
				'foc'				:	ch_foc,
				#'date_wise'		:	date_wise[counter][0],
				'date_wise'			:	IDL_DATE,
				#'chp_date_wise'	:	chp_date_wise[counter][0]	
				'chp_date_wise'		:	ILD_CHP,					
				'pv'				:	pv,#1.0*pv,
				'pv_calc_fields'	: 	cl.GenPV1(pv_pass_data),
				'grade_no'			:	ir.cargo_grade_no,
				'pv_cal'			:	pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact,
				'raise'				:	ctm_days_data['actual_raised']
				})
			if ir.actual_benchmark is None:				
				bench	 = (1.0*pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact)
				totalbench += bench
			else:
				bench=ir.actual_benchmark
				totalbench += bench

			counter+=1
			ct+=1

		raise1 = (sum_cargo-sum_cargo_heating)	
		if raise1<0:
			diff_raise = 0
		else:
			diff_raise = (sum_cargo-sum_cargo_heating)	

		for ir in ir_details:
			if not total_foc:
				total_foc=0
			if add_sum ==  None:
				add_sum = 0
			try:
				ir['factor'] 		 = ir['pv_calc_fields']['ctm_act_days']/ctm_days_sum
			except:
				ir['factor']		=	0

			raise_maintain = ir['factor']*diff_raise
			if raise_maintain<0:
				ir['raise_maintain'] = 0
			else:
				ir['raise_maintain'] = raise_maintain

			ir['total_actual']	 = ir['raise_maintain'] + ir['pv_calc_fields']['actual_raised']
			try:
				ir['actual_per_day'] = ir['raise_maintain']/ir['date_wise']
			except:
				ir['actual_per_day'] = 0
			
			ir['new_maintain']	 = ir['factor'] * ((total_foc + add_sum) - sum_cargo_heating) #for calling from PV to EEOI			
			ir['total_new_proj'] = ir['pv_calc_fields']['actual_raised'] + ir['new_maintain'] #for calling from PV to EEOI
			print '_______',ir['factor']
			ir_db=models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=ir['grade_no'])[0]
			ir_db.raise_temp=ir['raise']
			ir_db.maintain_temp=ir['raise_maintain']
			ir_db.save()
			# ir.raise_temp=ir['raise_maintain']
			# ir.maintain_temp=ir['raise']
			# ir.save()
			#print ir['pv']
			#print ir['raise_maintain']
			#ir_actual_bench	=	models.InitialReport.objects.filter(voyage = voyage)[0]			
			#check_total     =   totalbench
			#if ir_actual_bench.actual_benchmark:
			#	voyage.total_bench = request.GET['total_bench']
			#else:
			# voyage.total_bench = totalbench
			# voyage.save()
			if voyage.total_bench is None or voyage.total_bench==0:
				totalbench=totalbench
			else:
				totalbench=voyage.total_bench
		context = {
			'ir_details'			:	ir_details,
			'total_grades'			:	total_grades,
			'qty'					:	qty,
			'total_foc'				:	total_foc,
			'voyage_header_data'	:	voyage_header_data,
			'sum_cargo'				:	sum_cargo,
			'sum_cargo_heating'		:	sum_cargo_heating,
			'diff_raise'			:	diff_raise,
			'ctm_days_sum'			:	ctm_days_sum,
			'total_bench'			:	totalbench,
			'additional_FO'			:	total_foc+Adt_foc,
			'total_maintain'		:	((total_foc + Adt_foc) - sum_cargo_heating),
			'eeoi' 					:	"/hb/EEOI/?voyage="+ str(voyage_id),
			'hla' 					:	"/hb/view_hla/?voy_id="+ str(voyage_id),
			'ir'					:	"/hb/view_edit_ir/?voy_id="+ str(voyage_id),
			'view_chp'				:	"/hb/view_chp/?voyage="+ str(voyage_id),
			'ship_list'				:   ship_li,
			'blank'					:   1,
			'pv_date'				:	pv_complete.pv_complete_date,	
			'remark'				:	pv_complete.remark,
			'chp_fo' 				:	chp_fo,
			'chp_mgo' 				:	chp_mgo,
			'chp_lsfo' 				:	chp_lsfo,
			'chp_lsmgo' 			:	chp_lsmgo,
			'view_chp'				: 	"/hb/view_base_chp/?voy_id="+ str(voyage_id),
			'pool_list' 			: 	pool_list,
		}
		
		return render_to_response("data_display/view_pv.html",context)
	else:
		ship_list = models.Ship.objects.all()
		ship_li = []
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})
		pool = models.Pool.objects.all()	
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})	
		context = {
			'ir_details'         : 0,
			'voyage_header_data' : 0,
			'blank'				 : 0,
			'ship_list'	         : ship_li,
			'pool_list' 		 : pool_list,
		}

	return render_to_response("data_display/view_pv.html",context)
	#return HttpResponse(json.dumps(pv_details))


def EEOI(request):	
	ship_list 		=	models.Ship.objects.all()
	ship_li 		=	[]
	for sh in ship_list:
		ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})
	if 'voyage' in request.GET:	
		ship_list = models.Ship.objects.all()
		ship_li = []
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})		
		cursor 			= connection.cursor()
		voyage_id		= request.GET['voyage']
		voyage 			= models.Voyage.objects.filter( id = voyage_id )[0]	
		ir_eeoi 		= []	
		ir_details_eeoi = models.InitialReport.objects.filter(voyage = voyage).select_related('cargo_grade')
		ir_sum_qty		= models.InitialReport.objects.filter(voyage = voyage).aggregate(Sum('quantity'))
		#
		cursor 			=	connection.cursor()
		#voyage_id		=	request.GET['voyage']
		voyage 			=	models.Voyage.objects.filter( id = voyage_id)[0]
		IR_status		=	models.InitialReport.objects.filter(voyage = voyage)
		total_grades	=	voyage.total_grades
		#getting client name from Voyage
		voyage_header_data = {
			'ship_name'			:	voyage.ship.ship_name,
			'pool'				:	voyage.ship.pool,
			'client'			:	voyage.ship.pool.client.client_name,
			'voyage_no'			:	voyage.voyage_no,
			'heating_system'	:	voyage.heating_system,
			'total_grades'		:	voyage.total_grades,
		}

		Query 			=	"SELECT max(update_date) as update_date from hb_cargoheatingplan where voyage_id='"+voyage_id+"'"
		cursor.execute(Query)
		latest_date 	=	cursor.fetchone()[0]	

		Query_CHP		=	"SELECT max(chp_end_date) as end_date from hb_initialreport where voyage_id='"+voyage_id+"'"
		cursor.execute(Query_CHP)
		end_date 		=	cursor.fetchone()[0]
		end_date        =	end_date	
		#pass the latest date of CHP_Plan
		Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date<='"+str(end_date)+"'  group by cargo_id"
		cursor.execute(Qry_Dnt)
		focs = cursor.fetchall()
		#print 'FOC :',focs
		#sum of quantity
		Qry_Cnt			=	"SELECT sum(quantity) as quantity from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
		cursor.execute(Qry_Cnt)
		qty = cursor.fetchone()[0]
		#sum of total grade wise FOC from hb_cargoheatingplan
		Qry_Pnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date<='"+str(end_date)+"'"
		cursor.execute(Qry_Pnt)
		total_foc 		=	cursor.fetchone()[0]			
		#sum of Additional FOC from CHP
		Qry_Adt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' and date>'"+str(end_date)+"'"
		cursor.execute(Qry_Adt)
		Adt_foc 		=	cursor.fetchone()[0]
		if Adt_foc:
			Adt_foc = Adt_foc
		else:
			Adt_foc = 0
		#subtract of grade wise eta_load_date and etd_discharge_date from hb_initialreport
		Qry_Dct			=	"SELECT DATEDIFF(etd_discharge_port,etd_load_port)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
		cursor.execute(Qry_Dct) 
		date_wise 		=	cursor.fetchall()
		#sum of Boiler_cargo_heating_foc from DHT Head
		Qry_Cat			=	"SELECT sum(Boiler_cargo_heating_foc) as Boiler_cargo_heating_foc from hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' limit 1"
		cursor.execute(Qry_Cat) 
		sum_cargo_heating =	cursor.fetchone()[0]
		#difference between Start Date and End Date of CHP
		Qry_Dt			=	"SELECT DATEDIFF(chp_end_date,chp_start_date)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
		cursor.execute(Qry_Dt) 
		chp_date_wise 		=	cursor.fetchall()
		#Average of sea_temp and air_temp from DHT_Head
		Qry_Tny		 =	"SELECT AVG(sea_temp) as avg_sea_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and sea_temp<>''"
		cursor.execute(Qry_Tny)
		avg_sea_temp = cursor.fetchone()[0]
		#for additional FO
		Qry_Apt			=	"SELECT additional_FO from hb_initialreport where voyage_id='"+str(voyage_id)+"' limit 1"
		cursor.execute(Qry_Apt)
		add_sum 		=	cursor.fetchone()[0]	
		#print amb_temp
		Qry_Wny			=	"SELECT AVG(air_temp) as avg_air_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and air_temp<>''"
		cursor.execute(Qry_Wny)
		avg_air_temp 	=	cursor.fetchone()[0]
		try:	
			amb_temp  =	(avg_sea_temp + avg_air_temp)/2
		except:
			amb_temp   = avg_sea_temp
		#print 'Ambient Temp:',amb_temp
		#Average for Wind Force
		Qry_WnF			=	"SELECT AVG(wind_force) as avg_wind_force from hb_dht_head where voyage_id='"+str(voyage_id)+"' and wind_force<>''"
		cursor.execute(Qry_WnF)
		avg_wind_force 	=	cursor.fetchone()[0]	
		#print avg_wind_force
		#Average for Deck Wetness
		Qry_DwS			=	"SELECT AVG(deck_wetness) as avg_deck_wetness from hb_dht_head where voyage_id='"+str(voyage_id)+"' and deck_wetness<>''"
		cursor.execute(Qry_DwS)
		avg_deck_wetness 	=	cursor.fetchone()[0]	
		######
		Qry_AVG = "SELECT AVG(DATEDIFF(etd_discharge_port,etd_load_port)+1) as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' and etd_discharge_port<>'0000-00-00' and etd_load_port<>'0000-00-00'"
		cursor.execute(Qry_AVG)
		no_of_day 	=	cursor.fetchone()[0]
		#############################################################################
		#for Stena Weco and Navig8 Chemical
		Qry_Mry = "SELECT avg_maintain FROM hb_voyage where id='"+str(voyage_id)+"'"
		cursor.execute(Qry_Mry)
		avg_mul 	=	cursor.fetchone()[0]		
		#############################################################################

		sum_cargo = sum_cargo_heating
		#linking for HLA,CHP,EEOI
		
		#for checking client name 	
		if(voyage.ship.pool.client.client_name=="Navig8 Chemical" or voyage.ship.pool.client.client_name=="Stena Weco"):
			pv_cal = cl.Benchmark_VEG				
		elif(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):		
			pv_cal=cl.Benchmark		
			
		else:
			pv_cal=cl.Benchmark	

		ir_details 				=	[]
		counter 				=	0
		ctm_days_sum 			=	0
		sum_cargo_heating 		=	0
		totalbench 				=	0
		sum_of_act				=	0
		count 					=	0
		sum_maintain 			=	0
		sum_raise				=	0
		sum_actual_total		=	0
		sum_act_day_bench		=	0
		sum_proj_mday			=	0
		sum_actual_mday			=	0
		sum_pv					=	0
		benchmark_to_maintain 	=	0
		total_actual_total_eeoi =	0 
		total_bench_total 		=   0
		
		e =	models.eeoi.objects.filter(voyage=voyage).delete()	
		for ir in IR_status:
			fact = 1
			if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
				fact = 0.75
			else:
				fact = 1

			try:
				if focs:
					ch_foc=focs[counter][0]
				else:
					ch_foc=0
			except:
				ch_foc  = 0

			# ############for IDL 
			# Qry_IDL			=	"SELECT idl from hb_dht_head where voyage_id='"+str(voyage_id)+"' and idl='1'"
			# cursor.execute(Qry_IDL)
			# info_idl 		=	cursor.fetchall()
			# try:
			# 	idl 			=   info_idl[0][0]
			# except:
			# 	idl  = 0
			# if idl==1:
			# 	IDL_DATE = date_wise[counter][0]+1
			# 	ILD_CHP  = chp_date_wise[counter][0]+1
				
			# else:
			# 	try:
			# 		IDL_DATE = date_wise[counter][0]
			# 		ILD_CHP  = chp_date_wise[counter][0]
			# 	except:
			# 		pass
			############for IDL			
			############for IDL			
			Qry_IDL			=	"SELECT idl from hb_dht_head where voyage_id='"+str(voyage_id)+"' and idl='1'"
			cursor.execute(Qry_IDL)
			info_idl 		=	cursor.fetchall()
			try:
				idl 			= 	info_idl[0][0]
			except:
				idl = 0		
			if idl!='1':
				IDL_DATE = date_wise[counter][0]
				ILD_CHP = chp_date_wise[counter][0]				
			else:
				vg 				=	models.Voyage.objects.filter( id = voyage_id)[0]		
				tot_grade		=	vg.total_grades
				for w in range(0,tot_grade):
					try:				
						IDL_DATE = date_wise[counter][0]+1
						ILD_CHP  = chp_date_wise[counter][0]+1
					except:
						IDL_DATE = 0
						ILD_CHP  = 0

			pv_pass_data = {
				'cargo_grade'			:	ir.cargo_grade.cargo_grade_name,
				'quantity'				:	ir.quantity,
				'load_temp'				:	ir.load_temp,
				'discharge_temp'		:	ir.discharge_temp,
				'transit_temp_txt'		:	ir.transit_temp_txt,	
				'etd_load_port'			:	ir.etd_load_port,	
				'etd_discharge_port'	:	ir.etd_discharge_port,
				'chp_start_from'		:  	ir.chp_start_date,
				'chp_end_to'			: 	ir.chp_end_date,
				'foc'					:	ch_foc,
				#'date_wise'			:	date_wise[counter][0],
				'date_wise'				:	IDL_DATE,
				#'chp_date_wise'		:	chp_date_wise[counter][0]	
				'chp_date_wise'			:	ILD_CHP,					
				'pv'					:	ir.actual_benchmark,
			}
			#############################SUM of Actual Total and Benchmark Total###################
			actualtotal = (ir.maintain_temp+ir.raise_temp)			
			total_actual_total_eeoi = total_actual_total_eeoi + actualtotal
			#######################################################################################
			ctm_days_data 		= cl.GenPV1(pv_pass_data)
			#print "seeeeeeeeee",ctm_days_data
			ctm_days_sum+=ctm_days_data['ctm_act_days']			
			sum_data_cargo		=	cl.GenPV1(pv_pass_data)
			sum_cargo_heating 	=	sum_cargo_heating+ir.raise_temp	
			print '====',sum_cargo_heating
			#sum_data_cargo		=	cl.GenPV1(pv_pass_data)
			#sum_cargo_heating   =   sum_cargo_heating+sum_data_cargo['actual_raised']	
			#
			try:
				if idl!='1':
					delta_day = ((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 1)).days
				else:
					delta_day = ((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 2)).days
			except:
				delta_day = 0
						
			ir_details.append({
				'grade_id'				:	ir.id,
				'cargo_grade'			:	ir.cargo_grade.cargo_grade_name,
				'quantity'				:	ir.quantity,
				'load_temp'				:	ir.load_temp,
				'discharge_temp'		:	ir.discharge_temp,
				'transit_temp_txt'		:	ir.transit_temp_txt,
				'etd_load_port'			:	ir.etd_load_port,
				'etd_discharge_port'	:	ir.etd_discharge_port,
				'load_port'				:	ir.loading_port,
				'load_date'				:	ir.etd_load_port,
				'disch_port'			:	ir.discharging_port,
				'disch_date'			:	ir.etd_discharge_port,
				'quantity'				:	ir.quantity,
				'load_temp'				:	ir.load_temp,
				'trans_temp_lb'			:	ir.transit_temp_lb,
				'trans_temp_ub'			:	ir.transit_temp_ub,
				'trans_temp'			:	ir.trans_temp,
				'disch_temp'			:	ir.discharge_temp,
				'chp_start_from'		:	ir.chp_start_date,
				'chp_end_to'			:	ir.chp_end_date,
				'distance'				:	ir.laden_leg_distance,
				'foc'					:	ch_foc,
				#'date_wise'				:	date_wise[counter][0],
				'date_wise'				:	IDL_DATE,
				#'chp_date_wise'			:	chp_date_wise[counter][0]	
				'chp_date_wise'			:	ILD_CHP,		
				'pv'					:	1.0*ir.actual_benchmark,
				'pv_calc_fields'		:	cl.GenPV1(pv_pass_data),
				'act_day'				:	delta_day,
				'maintain_db'			:	ir.maintain_temp,
				'raise_db'				:	ir.raise_temp
				
				})
			
			
			
			diff_raise 			= (sum_cargo-sum_cargo_heating)
			#######################################################################################
			result_actual_total = total_actual_total_eeoi
			#######################################################################################

			#sum_of_act 	+= ((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 1)).days
			if idl!='1':
				Qry_AVG		=	"SELECT AVG(DATEDIFF(etd_discharge_port,etd_load_port)+1) as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
				cursor.execute(Qry_AVG)		
				IDLAVG 		=	cursor.fetchall()
				sum_of_act  =	IDLAVG[0][0]
			else:
				Qry_AVG		=	"SELECT AVG(DATEDIFF(etd_discharge_port,etd_load_port)+2) as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
				cursor.execute(Qry_AVG)		
				IDLAVG 		=	cursor.fetchall()
				sum_of_act  =	IDLAVG[0][0]


			sum_of_act = sum_of_act
			print '00000',sum_of_act
			#sum_of_act 	+= delta_day
			count 		+= 1.0
			#avg_act 	 = sum_of_act/count	
			try:
				avg_act  = float(sum_of_act)
			except:
				avg_act  = 0

			bench	     = (1.0*pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact)			
			totalbench   = voyage.total_bench
			e 						= models.eeoi()
			e.voyage 				= voyage
			e.cargo 				= ir
			e.no_of_day 		  	= delta_day
			e.actual_to_maintain  	= ir.maintain_temp
			e.actual_total        	= ir.maintain_temp+ir.raise_temp
			e.proj_projected 		= e.actual_total-ir.raise_temp			
			e.mtday_bench 			= ir.actual_benchmark					
			e.save()
			
			counter+=1

		#print sum_cargo_heating, "chalega"
		
		

		# raise1 = (sum_cargo-sum_cargo_heating)
		# print raise1
		# if raise1<0:
		# 	diff_raise = 0
		# else:
		# 	diff_raise = (sum_cargo-sum_cargo_heating)
		
		for ir in ir_details:
			if not total_foc:
				total_foc=0
			if add_sum ==  None:
				add_sum = 0

			#print ir['raise_db']
			try:
				ir['factor'] 		 = ir['pv_calc_fields']['ctm_act_days']/ctm_days_sum
			except:
				ir['factor']		=	0
			# ir['raise_maintain'] = ir['factor']*diff_raise


			raise_maintain = ir['factor']*diff_raise
			if raise_maintain<0:
				ir['raise_maintain'] = 0
			else:
				ir['raise_maintain'] = raise_maintain

			ir['total_actual']	 = ir['maintain_db'] + ir['raise_db']
			try:
				ir['actual_per_day'] = ir['raise_maintain']/ir['date_wise']
			except:
				ir['actual_per_day'] = 0
			
			#ir['new_maintain']	 = ir['factor'] * ((total_foc + add_sum) - sum_cargo_heating) #for calling from PV to EEOI
			#ir['total_new_proj'] = ir['raise_db'] + ir['new_maintain'] #for calling from PV to EEOI

			ir['new_maintain']	 = ir['factor'] * ((total_foc + Adt_foc) - sum_cargo_heating) #for calling from PV to EEOI			
			ir['total_new_proj'] = ir['pv_calc_fields']['actual_raised'] + ir['new_maintain'] #for calling from PV to EEOI
			#print '__________',ir['factor']
			ir['actual_total']	 = ir['total_new_proj'] #moved to EEOI
			ir['maintain_eeoi']	 = ir['total_actual'] #moved to EEOI	
			ir['raise'] 		 = ir['raise_db']
			ir['diff_main']		 = ir['maintain_db'] # from db
			ir['diff_proj']		 = ir['actual_total'] - ir['raise'] #for calculating Project Maintain 
			try:
				ir['act_day_bench']	 = ir['date_wise'] * ir['pv'] #for calculating Maintain Benchmark
			except:
				ir['act_day_bench']  = 0	
			ir['bench_total']	 = ir['act_day_bench'] + ir['raise']
			try:
				ir['actual_mday']	= ir['diff_main']/ir['date_wise']
			except:
				ir['actual_mday']   = 0
			try:	
				ir['proj_mday']	 = ir['diff_proj']/ir['date_wise']
			except:
				ir['proj_mday']  = 0		
			
			sum_maintain += ir['maintain_eeoi']	
			sum_raise += ir['raise'] 
			sum_actual_total += ir['actual_total']
			#print '=====',sum_actual_total
			sum_act_day_bench += ir['act_day_bench']
			sum_proj_mday += ir['proj_mday']
			sum_actual_mday += ir['actual_mday']
			sum_pv += ir['pv']
			distance = ir['distance']			
			#for saving from eeoi
			e=models.eeoi.objects.filter(voyage=voyage,cargo=ir['grade_id'])[0]
			e.proj_projected= ir['diff_proj']
			e.proj_total=ir['actual_total']
			e.bench_to_maintain=ir['act_day_bench']
			e.bench_to_raise=ir['raise']
			e.bench_total=ir['bench_total']
			e.mtday_actual=ir['actual_mday']
			e.mtday_proj=ir['proj_mday']
									
			e.save()
			#######################################################################################
			total_bench_total 	= total_bench_total + ir['bench_total']
			#print 'Raise Aaaya',ir['bench_total']
			#######################################################################################
		tot_bench 			= models.Voyage.objects.filter( id = voyage_id)[0]		
		cal_actual_maintain = avg_act*tot_bench.total_bench  #####2016-01-21

		e=models.eeoi.objects.filter(voyage=voyage)[0]
		e.amb_temp 				= amb_temp
		e.wind_temp 			= avg_wind_force
		e.deck_wetness 			= avg_deck_wetness
		e.net_fuel 				= ((avg_act * totalbench) + sum_raise)-sum_maintain
		e.prorated_actual		= ((sum_maintain/qty)*80000)
		e.prorated_proj			= ((sum_actual_total/qty)*80000)
		e.gms_day 				= ((sum_actual_mday/qty) * 1000)
		try:
			e.eeoi 	= ((sum_maintain)/(distance * qty))
		except ZeroDivisionError:
			e.eeoi  = 0
		
		try:
			eeoi_result = ((sum_maintain)/(distance * qty))
		except ZeroDivisionError:
			eeoi_result  = 0

		
		####################################for AVG and MUL ###################################	
		if avg_mul=="MUL":
			MUL = (cal_actual_maintain+sum_raise) #(sum_act_day_bench + sum_raise)
		elif avg_mul=="AVG":
			MUL = ((avg_act * totalbench) + sum_raise)


		if avg_mul == "MUL":
			net_fuel = sum_act_day_bench-(sum_maintain - sum_raise)
		elif avg_mul=="AVG":
			net_fuel = ((avg_act * totalbench) + sum_raise)-sum_maintain
		#######################################################################################
		e.total_pi 				= sum_maintain/((avg_act * totalbench) + sum_raise)*5.8
		################SUM of Actual Total and Benchmark Total
		e.total_act_total 		= result_actual_total
		e.total_bench_total 	= total_bench_total
		######################################################################################
		e.save()
		context = {
			'ir_details'			:	ir_details,
			'total_grades'			:	total_grades,	
			'qty'					:	qty,
			'total_foc'				:	total_foc,	
			'voyage_header_data'	:	voyage_header_data,	
			'sum_cargo'				:	sum_cargo,
			'sum_cargo_heating'		:	sum_cargo_heating,
			'diff_raise'			:	(sum_cargo-sum_cargo_heating),
			'ctm_days_sum'			:	ctm_days_sum,
			'total_bench'			:	totalbench,
			'additional_FO'			:	(total_foc + Adt_foc),
			'total_maintain'		:	((total_foc + Adt_foc) - sum_cargo_heating),
			'eeoi' 					:	"/hb/EEOI/?voyage="+ str(voyage_id),
			'hla' 					:	"/hb/view_hla/?voy_id="+ str(voyage_id),
			'voyage'				:	voyage,
			'ship_name' 			:	voyage.ship.ship_name,
		 	'total_grades' 			:	voyage.total_grades,
		 	'voyage_no' 			:	voyage.voyage_no,
		 	'ir_sum_qty'			: 	ir_sum_qty['quantity__sum'],	
		 	'avg_act'				: 	avg_act,
		 	'sum_maintain'			:	sum_maintain,
		 	'sum_raise'				:	sum_raise,
		 	'diff_maintain'			:	(sum_maintain - sum_raise),
		 	'sum_actual_total'		:	sum_actual_total,
		 	'project_maintain'		:	(sum_actual_total - sum_raise),
		 	'sum_act_day_bench'		:	sum_act_day_bench,
		 	'ben_total'				:	MUL,#((avg_act * totalbench) + sum_raise),
		 	'sum_proj_mday'			:	sum_proj_mday,
		 	'sum_actual_mday'		:	sum_actual_mday,
		 	'sum_pv'				:	totalbench,
		 	'net_fuel'				:	net_fuel,#((avg_act * totalbench) + sum_raise)-sum_maintain, #sum_act_day_bench-(sum_maintain - sum_raise)
		 	'distance'				:	distance,
		 	'eeoi_result'			:	eeoi_result,
		 	'amb_temp'				:	amb_temp,
		 	'wind_force'			:	avg_wind_force,
		 	'deck_wetness'			:	avg_deck_wetness,
		 	'prorated_actual'		:	((sum_maintain/qty)*80000),
		 	'prorated_proj'			:	((sum_actual_total/qty)*80000),
		 	'gms_per_day'			:	((sum_actual_mday/qty) * 1000),
		 	'benchmark_to_maintain'	:	cal_actual_maintain,#sum_act_day_bench,
		 	'view_pv' 				:	"/hb/view_pv/?voyage="+ str(voyage_id),
		 	'pi_total'				:	sum_maintain/((avg_act * totalbench) + sum_raise)*5.8,
		 	'ship_list'	         	: 	ship_li,
		 	'blank'					:	1		 	 	
		}	
		print sum_maintain

		
		return render_to_response("data_display/EEOI.html",context)
	else:
		ship_list = models.Ship.objects.all()
		ship_li = []
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})
		
		context = {
			'ir_details'         	: 	0,
			'voyage_header_data' 	: 	0,
			'blank'				 	: 	0,
			'ship_list'	         	: 	ship_li,
			'ir_details'			:	0,			
			'voyage_header_data'	:	0,		 	
		}
		return render_to_response("data_display/EEOI.html",context)



# def master_data(request):

# 	client = request.GET['client']
# 	pool   = models.Pool.objects.filter(client=client)
# 	ship=models.Ship.objects.filter(pool=pool)
# 	voyage=models.Voyage.objects.filter(ship=ship).exclude(pv_complete_date=None)
# 	voyage_det=[]
	
# 	for v in voyage:
# 		single_det=[]
# 		e_detail=[]
# 		e_det=models.eeoi.objects.filter(voyage=v).select_related('cargo')
# 		for e in e_det:
# 			print e.voyage
# 			e_detail.append({
# 				'no_of_day'				:	e.no_of_day,
# 				'actual_to_maintain'	:	e.actual_to_maintain,
# 				'actual_total'			:	e.actual_total,
# 				'proj_projected'		:	e.proj_projected,
# 				'proj_total'			:	e.proj_total,
# 				'bench_to_maintain'		:	e.bench_to_maintain,
# 				'bench_to_raise'		:	e.bench_to_raise,
# 				'bench_total'			:	e.bench_total,
# 				'mtday_actual'			:	e.mtday_actual,
# 				'mtday_proj'			:	e.mtday_proj,
# 				'mtday_bench'			:	e.mtday_bench,
# 				'load_temp'				:	e.cargo.load_temp,
# 				'grade_name'			: 	e.cargo.cargo_grade.cargo_grade_name,
# 				'amb_temp'				:	e.amb_temp,
# 				'wind_temp'				:	e.wind_temp,
# 				'deck_wetness'			:	e.deck_wetness,
# 				'net_fuel'				:	e.net_fuel,
# 				'prorated_actual'		:	e.prorated_actual,
# 				'prorated_proj'			:	e.prorated_proj,
# 				'gms_day'				:	e.gms_day,
# 				'eeoi'					:	e.eeoi,
# 				'total_pi'				:	e.total_pi,
					
# 				})

# 			if e.amb_temp:
# 				single_det.append({
# 				'amb_temp'				:	e.amb_temp,				
# 				'wind_temp'				:	e.wind_temp,
# 				'deck_wetness'			:	e.deck_wetness,
# 				'net_fuel'				:	e.net_fuel,
# 				'prorated_actual'		:	e.prorated_actual,
# 				'prorated_proj'			:	e.prorated_proj,
# 				'gms_day'				:	e.gms_day,
# 				'eeoi'					:	e.eeoi,
# 				'total_pi'				:	e.total_pi,
# 				})
# 		voyage_det.append({
# 		'ship'				:	v.ship.ship_name,
# 		'voyage_no'			:	v.voyage_no,
# 		'total_grades'		:	v.total_grades,
# 		'pv_complete_date'	:	str(v.pv_complete_date),
# 		'ee_detail'			:	e_detail,
# 		'single_det'		:	single_det
# 		})
# 	context={
# 	'voyage_det':voyage_det
# 	}
# 	return render_to_response('data_display/master_report.html',context)
def master_report(request):
	return render_to_response("data_display/master_report.html",{})

# def master_data(request):
# 	client 		= int(request.GET['client'])
# 	pv_start 	= request.GET['start_date']
# 	pv_end 		= request.GET['end_date']
# 	pool 		= int(request.GET['pool'])	

# 	# #Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'
# 	# if client!=0 and pv_start!='' and pv_end!='' and pool!=0:
# 	# 	print 'client ,pool and date'
# 	# 	query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'"
# 	# 	print query
# 	# if client!=0  and pv_start=='' and pv_end=='' and pool!=0:
# 	# 	print 'client and pool'
# 	# 	query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'"
# 	# 	print query
# 	# if client!=0 and pv_start!='' and pv_end!='' and pool==0:
# 	# 	print 'client and pv date'
# 	# 	query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"'"
# 	# 	print query
# 	# if client!=0 and pv_start=='' and pv_end=='' and pool==0:
# 	# 	print 'client'
# 	# 	query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"'"	
# 	# if client==0 and pv_start=='' and pv_end=='' and pool==0:
# 	# 	print 'all'
# 	# 	query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id"
# 	#Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'
# 	if client!=0 and pv_start!='' and pv_end!='' and pool!=0:
# 		print 'client ,pool and date'
# 		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'"
# 		print query
# 	if client!=0  and pv_start=='' and pv_end=='' and pool!=0:
# 		print 'client and pool'
# 		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'"
# 		print query
# 	if client!=0 and pv_start!='' and pv_end!='' and pool==0:
# 		print 'client and pv date'
# 		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"'"
# 		print query
# 	if client!=0 and pv_start=='' and pv_end=='' and pool==0:
# 		print 'client'
# 		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"'"	
# 	if client==0 and pv_start=='' and pv_end=='' and pool==0:
# 		print 'all'
# 		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id"
# 	if client==0 and pv_start!='' and pv_end!='' and pool==0:
# 		print 'Default Client with PV Start/End Date'
# 		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"'"


# 	cursor = connection.cursor()
# 	cursor.execute(query)
# 	rows = cursor.fetchall()
# 	#print query
# 	voyages=[]
# 	voyage_data=[]
# 	x=0
# 	# ship_name[0]										# actual_total[17]
# 	# client_id[1]										# proj_projected[18]
# 	# client_name[2]									# proj_total[19]
# 	# total_grades[3]									# bench_to_maintain[20]
# 	# voyage_no[4]										# bench_to_raise[21]
# 	# cargo_grade_name[5]								# bench_total[22]
# 	# loading_port[6]									# mtday_actual[23]
# 	# etb_load_port[7]									# mtday_proj[24]
# 	# discharging_port[8]								# mtday_bench[25]
# 	# eta_discharge_port[9]								# amb_temp[26]
# 	# blue_date[10]										# wind_temp[27]
# 	# quantity[11]										# deck_wetness[28]
# 	# load_temp[12]										# net_fuel[29]
# 	# trans_temp[13]									# prorated_actual[30]
# 	# discharge_temp[14]								# prorated_proj[31]
# 	# no_of_day[15]										# gms_day[32]
# 	# actual_to_maintain[16]							# eeoi[33]
# 	# [34]=total_pi 									# cargo_grade_no[36]
# 	#[37]total_bench
# 	#[38]laden_leg_distance

# 	quantity=0
# 	s_no = 1
# 	for row in rows:
		
# 		# print "client",client
# 		# print "clientrw",row[35]
# 		# quantity=0
# 		# if row[1] == client:
			
# 		if row[35] not in voyages:			
# 			voyages.append(row[35])		
			
# 			voyage_data.append({})
# 			voyage_data[x]['ship_name']				= row[0]
# 			voyage_data[x]['client_name']			= row[2]
# 			voyage_data[x]['total_grades']			= row[3]
# 			voyage_data[x]['voyage_no']				= row[4]
# 			voyage_data[x]['total_bench']			= row[37]
# 			voyage_data[x]['laden_leg_distance']	= row[38]
# 			if row[26]:				
# 				a1=row[26]				
# 				amb =round(a1,2)				
# 				voyage_data[x]['amb_temp']			= amb

# 			if row[27]:
# 				a2=row[27]				
# 				wind =round(a2,2)
# 				voyage_data[x]['wind_temp']			= wind

# 			if row[28]:
# 				a3=row[28]			
# 				deck =round(a3,2)

# 				voyage_data[x]['deck_wetness']		= deck

# 			if row[29]:
# 				a4=row[29]				
# 				net =round(a4,2)
# 				voyage_data[x]['net_fuel']			= net

# 			if row[30]:
# 				a5=row[30]				
# 				act =round(a5,2)
# 				voyage_data[x]['prorate_actual']	= act

# 			if row[31]:
# 				a6=row[31]				
# 				proj =round(a6,2)
# 				voyage_data[x]['prorated_proj']		= proj

# 			if row[32]:
# 				a7=row[33]				
# 				gms =round(a7,2)
# 				voyage_data[x]['gms_day']			= gms

# 			if row[33]:
# 				a8=row[33]				
# 				ee =("%.10f" % a8)
# 				voyage_data[x]['eeoi']				= ee

# 			if row[34]:
# 				a9=row[34]				
# 				pi =round(a9,2)
# 				voyage_data[x]['total_pi']			= pi

# 			if row[35]:
# 				voyage_data[x]['id']			= row[35]

# 			if row[40]:
# 				voyage_data[x]['pool_name']			= row[40]

				
# 			voyage_data[x]['s_no']= s_no
# 			voyage_data[x]['grade_data']=[]
# 			quantity=0

# 			x+=1
# 			s_no+=1
# 		gl=len(voyage_data[x-1]['grade_data'])
# 		# print gl
# 		# print "-------------------------",row[11]
# 		quantity=quantity+row[11]
# 		# print "------------------------------------->",quantity
# 		voyage_data[x-1]['grade_data'].append({})
# 		voyage_data[x-1]['grade_data'][gl]['cargo_grade_name']		= row[5]
# 		voyage_data[x-1]['grade_data'][gl]['loading_port']			= row[6]		
# 		voyage_data[x-1]['grade_data'][gl]['etd_load_port']			= str(row[7])
# 		voyage_data[x-1]['grade_data'][gl]['discharging_port']		= row[8]
# 		voyage_data[x-1]['grade_data'][gl]['etd_discharge_port']	= str(row[9])
# 		voyage_data[x-1]['grade_data'][gl]['quantity']				= row[11]
# 		voyage_data[x-1]['grade_data'][gl]['load_temp']				= row[12]
# 		voyage_data[x-1]['grade_data'][gl]['trans_temp']			= row[13]
# 		voyage_data[x-1]['grade_data'][gl]['discharge_temp']		= row[14]
# 		voyage_data[x-1]['grade_data'][gl]['no_of_day']				= row[15]
# 		try:
# 			if row[16]:
# 				b1=row[16]				
# 				maint = round(b1,2)
# 			else:
# 				maint = 0
# 			voyage_data[x-1]['grade_data'][gl]['actual_to_maintain'] 	= maint
# 		except:
# 				voyage_data[x-1]['grade_data'][gl]['actual_to_maintain'] 	= 0

# 		try:
# 			if row[17]:
# 				b2 		= row[17]				
# 				act_tot = round(b2,2)
# 			else:
# 				act_tot = 0
# 			voyage_data[x-1]['grade_data'][gl]['actual_total']		= act_tot
# 		except:
# 				voyage_data[x-1]['grade_data'][gl]['actual_total']  =  0

# 		try:
# 			if row[18]:
# 				b2 = row[18]				
# 				pp = round(b2,2)
# 			else:
# 				pp = 0
# 			voyage_data[x-1]['grade_data'][gl]['proj_projected']		= pp
# 		except:
# 				voyage_data[x-1]['grade_data'][gl]['proj_projected']	= 0

# 		try:
# 			if row[19]:
# 				b3 = row[19]				
# 				pt = 	round(b3,2)	
# 			else:
# 				pt= 0	
# 			voyage_data[x-1]['grade_data'][gl]['proj_total']			= pt
# 		except:
# 			voyage_data[x-1]['grade_data'][gl]['proj_total']			= 0

# 		try:
# 			if row[20]:
# 				b4 = row[20]				
# 				btm = round(b4,2)
# 			else:
# 				btm = 0
# 			voyage_data[x-1]['grade_data'][gl]['bench_to_maintain'] 	= btm
# 		except:
# 			voyage_data[x-1]['grade_data'][gl]['bench_to_maintain'] 	= 0

# 		try:
# 			if row[21]:
# 				b5  = row[21]				
# 				btr = round(b5,2)
# 			else:
# 				btr = 0
# 			voyage_data[x-1]['grade_data'][gl]['bench_to_raise']		= btr
# 		except:
# 			voyage_data[x-1]['grade_data'][gl]['bench_to_raise']		= 0

# 		try:
# 			if row[22]:
# 				b6 = row[22]				
# 				bt = round(b6,2)
# 			else:
# 				bt = 0
# 			voyage_data[x-1]['grade_data'][gl]['bench_total']			= bt			
# 		except:
# 			voyage_data[x-1]['grade_data'][gl]['bench_total']			= 0

# 		try:
# 			if row[23]:
# 				b7 		= row[23]				
# 				mtact 	= round(b7,2)
# 			else:
# 				mtact = 0
# 			voyage_data[x-1]['grade_data'][gl]['mtday_actual'] 			= mtact
# 		except:
# 			voyage_data[x-1]['grade_data'][gl]['mtday_actual'] 			= 0

# 		try:
# 			if row[24]:
# 				b8=row[24]				
# 				mtproj = round(b8,2)
# 			else:
# 				mtproj = 0
# 			voyage_data[x-1]['grade_data'][gl]['mtday_proj']			= mtproj
# 		except:
# 			voyage_data[x-1]['grade_data'][gl]['mtday_proj']			= 0


# 		if row[25]:
# 			b9 	 = row[25]				
# 			mtdb = round(b9,2)
# 		else:
# 			mtdb = 0
# 		try:
# 			voyage_data[x-1]['grade_data'][gl]['mtday_bench']  = mtdb
# 		except:
# 			voyage_data[x-1]['grade_data'][gl]['mtday_bench']  = 0

# 		voyage_data[x-1]['grade_data'][gl]['cargo_grade_no']		= row[36]
# 		#voyage_data[x-1]['grade_data'][gl]['laden_leg_distance']=row[38]
					
# 	context={
# 		'voyage_data':voyage_data
# 		}		
# 		#print len(voyage_data[0]['grade_data'])

# 	return HttpResponse(json.dumps(context))

def master_data(request):
	client 		= int(request.GET['client'])
	pv_start 	= request.GET['start_date']
	pv_end 		= request.GET['end_date']
	pool 		= int(request.GET['pool'])	
	
	#Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'
	if client!=0 and pv_start!='' and pv_end!='' and pool!=0:
		print 'client ,pool and date'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'"
		print query
	if client!=0  and pv_start=='' and pv_end=='' and pool!=0:
		print 'client and pool'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'"
		print query
	if client!=0 and pv_start!='' and pv_end!='' and pool==0:
		print 'client and pv date'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"'"
		print query
	if client!=0 and pv_start=='' and pv_end=='' and pool==0:
		print 'client'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"'"	
	if client==0 and pv_start=='' and pv_end=='' and pool==0:
		print 'all'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id"
	if client==0 and pv_start!='' and pv_end!='' and pool==0:
		print 'Default Client with PV Start/End Date'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"'"

	cursor 		= connection.cursor()
	cursor.execute(query)
	rows   		= cursor.fetchall()
	#print query
	voyages 	= []
	voyage_data = []
	x=0
	# ship_name[0]										# actual_total[17]
	# client_id[1]										# proj_projected[18]
	# client_name[2]									# proj_total[19]
	# total_grades[3]									# bench_to_maintain[20]
	# voyage_no[4]										# bench_to_raise[21]
	# cargo_grade_name[5]								# bench_total[22]
	# loading_port[6]									# mtday_actual[23]
	# etb_load_port[7]									# mtday_proj[24]
	# discharging_port[8]								# mtday_bench[25]
	# eta_discharge_port[9]								# amb_temp[26]
	# blue_date[10]										# wind_temp[27]
	# quantity[11]										# deck_wetness[28]
	# load_temp[12]										# net_fuel[29]
	# trans_temp[13]									# prorated_actual[30]
	# discharge_temp[14]								# prorated_proj[31]
	# no_of_day[15]										# gms_day[32]
	# actual_to_maintain[16]							# eeoi[33]
	# [34]=total_pi 									# cargo_grade_no[36]
	#[37]total_bench
	#[38]laden_leg_distance
	counter  = len(rows)+1	
	quantity = 0
	act_total  = 0
	proj_tot = 0
	tot_bench = 0
	s_no = 1
	for row in rows:
		
		
		
		# print "client",client
		# print "clientrw",row[35]
		# quantity=0
		# if row[1] == client:
			
		if row[35] not in voyages:			
			voyages.append(row[35])			
			voyage_data.append({})
			voyage_data[x]['ship_name']				= row[0]
			voyage_data[x]['client_name']			= row[2]
			voyage_data[x]['total_grades']			= row[3]
			voyage_data[x]['voyage_no']				= row[4]
			voyage_data[x]['total_bench']			= row[37]
			voyage_data[x]['laden_leg_distance']	= row[38]
			if row[26]:				
				a1=row[26]				
				amb =round(a1,2)					
				voyage_data[x]['amb_temp']			= amb
			else:
				voyage_data[x]['amb_temp']          = 0

			if row[27]:
				a2=row[27]				
				wind =round(a2,2)
				voyage_data[x]['wind_temp']			= wind

			if row[28]:
				a3=row[28]				
				deck =round(a3,2)								
				voyage_data[x]['deck_wetness']		= deck				

			if row[29]:
				a4=row[29]				
				net =round(a4,2)
				voyage_data[x]['net_fuel']			= net

			if row[30]:
				a5=row[30]				
				act =round(a5,2)
				voyage_data[x]['prorate_actual']	= act

			if row[31]:
				a6=row[31]				
				proj =round(a6,2)
				voyage_data[x]['prorated_proj']		= proj

			if row[32]:
				a7=row[33]				
				gms =round(a7,2)
				voyage_data[x]['gms_day']			= gms

			if row[33]:
				a8=row[33]				
				ee =("%.10f" % a8)
				voyage_data[x]['eeoi']				= ee

			if row[34]:
				a9=row[34]		
				pi =round(a9,2)
				voyage_data[x]['total_pi']			= pi

			if row[35]:
				voyage_data[x]['id']			= row[35]

			if row[40]:
				voyage_data[x]['pool_name']			= row[40]

				
			voyage_data[x]['s_no']= s_no
			voyage_data[x]['grade_data']=[]
			quantity=0
			act_total=0
			proj_tot =0
			tot_bench = 0

			x+=1
			s_no+=1
		gl = len(voyage_data[x-1]['grade_data'])
		
		quantity  = quantity+row[11]
		act_total = act_total+row[17]
		try:
			proj_tot = proj_tot+row[19]
		except:
			pass
		try:
			tot_bench = tot_bench+row[22]
		except:
			pass

		voyage_data[x-1]['tot_bench'] = tot_bench
		voyage_data[x-1]['tot_proj']								= proj_tot
		voyage_data[x-1]['tot_actual_total']						= act_total		
		voyage_data[x-1]['tot_quantity'] 							= quantity
		voyage_data[x-1]['grade_data'].append({})
		voyage_data[x-1]['grade_data'][gl]['cargo_grade_name']		= row[5]
		voyage_data[x-1]['grade_data'][gl]['loading_port']			= row[6]		
		voyage_data[x-1]['grade_data'][gl]['etd_load_port']			= str(row[7])
		voyage_data[x-1]['grade_data'][gl]['discharging_port']		= row[8]
		voyage_data[x-1]['grade_data'][gl]['etd_discharge_port']	= str(row[9])
		voyage_data[x-1]['grade_data'][gl]['quantity']				= row[11]
		voyage_data[x-1]['grade_data'][gl]['load_temp']				= row[12]
		voyage_data[x-1]['grade_data'][gl]['trans_temp']			= row[13]
		voyage_data[x-1]['grade_data'][gl]['discharge_temp']		= row[14]
		voyage_data[x-1]['grade_data'][gl]['no_of_day']				= row[15]

		
		try:
			if row[16]:
				b1=row[16]				
				maint = round(b1,2)
			else:
				maint = 0
			voyage_data[x-1]['grade_data'][gl]['actual_to_maintain'] 	= maint
		except:
				voyage_data[x-1]['grade_data'][gl]['actual_to_maintain'] 	= 0

		try:
			if row[17]:
				b2 		= row[17]				
				act_tot = round(b2,2)
			else:
				act_tot = 0
			voyage_data[x-1]['grade_data'][gl]['actual_total']		= act_tot
		except:
				voyage_data[x-1]['grade_data'][gl]['actual_total']  =  0

		try:
			if row[18]:
				b2 = row[18]				
				pp = round(b2,2)
			else:
				pp = 0
			voyage_data[x-1]['grade_data'][gl]['proj_projected']		= pp
			
		except:
				voyage_data[x-1]['grade_data'][gl]['proj_projected']	= 0

		try:
			if row[19]:
				b3 = row[19]				
				pt = 	round(b3,2)	
			else:
				pt= 0	
			voyage_data[x-1]['grade_data'][gl]['proj_total']			= pt
		except:
			voyage_data[x-1]['grade_data'][gl]['proj_total']			= 0

		try:
			if row[20]:
				b4 = row[20]				
				btm = round(b4,2)
			else:
				btm = 0
			voyage_data[x-1]['grade_data'][gl]['bench_to_maintain'] 	= btm
		except:
			voyage_data[x-1]['grade_data'][gl]['bench_to_maintain'] 	= 0

		try:
			if row[21]:
				b5  = row[21]				
				btr = round(b5,2)
			else:
				btr = 0
			voyage_data[x-1]['grade_data'][gl]['bench_to_raise']		= btr
		except:
			voyage_data[x-1]['grade_data'][gl]['bench_to_raise']		= 0

		try:
			if row[22]:
				b6 = row[22]				
				bt = round(b6,2)
			else:
				bt = 0
			voyage_data[x-1]['grade_data'][gl]['bench_total']			= bt			
		except:
			voyage_data[x-1]['grade_data'][gl]['bench_total']			= 0

		try:
			if row[23]:
				b7 		= row[23]				
				mtact 	= round(b7,2)
			else:
				mtact = 0
			voyage_data[x-1]['grade_data'][gl]['mtday_actual'] 			= mtact
		except:
			voyage_data[x-1]['grade_data'][gl]['mtday_actual'] 			= 0

		try:
			if row[24]:
				b8=row[24]				
				mtproj = round(b8,2)
			else:
				mtproj = 0
			voyage_data[x-1]['grade_data'][gl]['mtday_proj']			= mtproj
		except:
			voyage_data[x-1]['grade_data'][gl]['mtday_proj']			= 0


		if row[25]:
			b9 	 = row[25]				
			mtdb = round(b9,2)
		else:
			mtdb = 0
		try:
			voyage_data[x-1]['grade_data'][gl]['mtday_bench']  = mtdb
		except:
			voyage_data[x-1]['grade_data'][gl]['mtday_bench']  = 0

		voyage_data[x-1]['grade_data'][gl]['cargo_grade_no']		= row[36]
		#voyage_data[x-1]['grade_data'][gl]['laden_leg_distance']=row[38]
		voyage_id = row[35]
		
		#########################################################################
		######################## Export for Master Report #######################
	writeintoxl(voyage_data,pv_start,pv_end,client,pool,quantity)
					
	context={
		'voyage_data':voyage_data
		}		
		

	return HttpResponse(json.dumps(context))

def writeintoxl(voyage_data,pv_start,pv_end,client,pool,quantity):
	i = 10
	j = 1		
	select_dir  = os.path.dirname(__file__)				
	srcfile     = select_dir+'/static/master_report.xlsx' #template				
	dstroot     = select_dir+'/master_report.xlsx'				
	copyfile(srcfile, dstroot)		
	my_dir 	    =  os.path.dirname(__file__)	
	location    = (my_dir+'/master_report.xlsx')		
	wb 	   	    = load_workbook(my_dir+'/master_report.xlsx')							
	ws     	    = wb.get_sheet_by_name("EEOI")		
	thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))					
	my_style    = Style(font=Font(name='Calibri', size=9, bold=False),border=thin_border)
	
	###########################################################################################
	try:
		start_date 			= pv_start
		format_startdate  	= str(start_date)[0:10]
		format_start_date	= datetime.strptime(format_startdate, "%Y-%m-%d").strftime('%d/%b/%Y')
		ws.cell('A4').value = format_start_date
	except:
		pass	
	###########################################################################################
	try:
		end_date 			= pv_end
		format_enddate  	= str(end_date)[0:10]
		format_end_date		= datetime.strptime(format_enddate, "%Y-%m-%d").strftime('%d/%b/%Y')
		ws.cell('D4').value = format_end_date
	except:
		pass
	###########################################################################################
	try:
		client_id 			= client
		cl_nm  				= models.Client.objects.filter(id=client_id)[0]
		client_name 		= cl_nm.client_name	
		ws.cell('Q4').value = client_name
	except:
		pass		
	###########################################################################################
	pool_id 			= pool
	try:
		pool_nm 			= models.Pool.objects.filter(id=pool_id)[0]
		pool_name 			= pool_nm.pool_name
		ws.cell('F4').value = pool_name
	except:
		pass		
	
	sums = 0	
	
	thin_border 		  	  = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style    		  	  = Style(font=Font(name='Calibri', size=9, bold=False),border=thin_border)	
	_row_style    		  	  = Style(font=Font(name='Calibri', size=9, bold=True),border=thin_border)	
	
	
	qty =0
	actual_tot =0
	tot_proj = 0
	tot_bench = 0
	########################################################################################### 
	#print "======================================>",len(voyage_data)  

	for m in voyage_data:						
		thin_border 		  	  = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
		my_style    		  	  = Style(font=Font(name='Calibri', size=9, bold=False),border=thin_border)	
		_row_style    		  	  = Style(font=Font(name='Calibri', size=9, bold=True),border=thin_border)
		#print "--------------",i		
		ws.cell('A'+str(i)).value = j				
		ws.cell('B'+str(i)).value = m['ship_name']			
		ws.cell('C'+str(i)).value = m['voyage_no']
		try:
			ws.cell('R'+str(i)).value = m['net_fuel']
		except:
			pass
		try:
			ws.cell('S'+str(i)).value = m['total_pi']
		except:
			pass
		ws.cell('A'+str(i)).style = _row_style
		ws.cell('B'+str(i)).style = _row_style		
		ws.cell('C'+str(i)).style = _row_style			
		ws.cell('R'+str(i)).style = _row_style
		ws.cell('S'+str(i)).style = _row_style
		############### SUM of Qty #######################		
		ws.cell('I'+str(i)).value = m['tot_quantity']	
		ws.cell('I'+str(i)).style = _row_style		
		ws.cell('O'+str(i)).value = m['tot_actual_total']	
		ws.cell('O'+str(i)).style = _row_style
		ws.cell('P'+str(i)).value = m['tot_proj']	
		ws.cell('P'+str(i)).style = _row_style 	
		ws.cell('Q'+str(i)).value = m['tot_bench']	
		ws.cell('Q'+str(i)).style = _row_style 	 	
		##################################################

		# for x in xrange(0,gl):				
	 	for g in m['grade_data']:
	 		#print '------------------gradek andar',i				
	 		ws.cell('A'+str(i+1)).style = my_style		 		
			ws.cell('B'+str(i+1)).style = my_style
			ws.cell('C'+str(i+1)).style = my_style
			ws.cell('D'+str(i+1)).style = my_style
			ws.cell('E'+str(i+1)).style = my_style
			ws.cell('F'+str(i+1)).style = my_style
			ws.cell('G'+str(i+1)).style = my_style
			ws.cell('H'+str(i+1)).style = my_style			
			ws.cell('I'+str(i+1)).style = my_style
			ws.cell('O'+str(i+1)).style = my_style
			ws.cell('P'+str(i+1)).style = my_style
			ws.cell('L'+str(i+1)).style = my_style
			ws.cell('M'+str(i+1)).style = my_style
			ws.cell('R'+str(i+1)).style = my_style
			ws.cell('Q'+str(i+1)).style = my_style
			ws.cell('S'+str(i+1)).style = my_style
			ws.cell('J'+str(i+1)).style = my_style	
			ws.cell('K'+str(i+1)).style = my_style

			ws.cell('D'+str(i+1)).value = g['cargo_grade_name']				
			ws.cell('E'+str(i+1)).value = g['loading_port']					
			try:
				load_date_etb   		  = str(g['etd_load_port'])[0:10]
	 			load_etb_format 		  = datetime.strptime(load_date_etb, "%Y-%m-%d").strftime('%d/%b/%Y')	
	 			ws.cell('F'+str(i+1)).value = load_etb_format
	 		except:
	 			pass
	 		
	 		ws.cell('G'+str(i+1)).value = g['discharging_port']

	 		try:
	 			disch_date_eta 			  = str(g['etd_discharge_port'])[0:10]
	 			disch_date_format 		  = datetime.strptime(disch_date_eta, "%Y-%m-%d").strftime('%d/%b/%Y')	
	 			ws.cell('H'+str(i+1)).value = disch_date_format
	 		except:
	 			pass
	 		qty = qty +g['quantity']
			ws.cell('I'+str(i+1)).value = g['quantity']

			if g['load_temp']==0:
				g['load_temp'] = ''
			else:
				g['load_temp'] = g['load_temp']
			ws.cell('J'+str(i+1)).value = g['load_temp']

			if g['trans_temp']==0:
				g['trans_temp'] = ''
			else:
				g['trans_temp'] = g['trans_temp']				
			ws.cell('K'+str(i+1)).value = g['trans_temp']

			if  g['discharge_temp']==0:
				g['discharge_temp'] = ''
			else:
				g['discharge_temp'] =  g['discharge_temp']
			ws.cell('L'+str(i+1)).value = g['discharge_temp']

			actual_tot = actual_tot+ g['actual_total']			
			ws.cell('O'+str(i+1)).value = g['actual_total']
			tot_proj =tot_proj+g['proj_total']
			ws.cell('P'+str(i+1)).value = g['proj_total']

			tot_bench=tot_bench+g['bench_total']
			ws.cell('Q'+str(i+1)).value = g['bench_total']
			i=i+1

						
		i=i+1		
		j+=1

		
	_row_count 		= ws.max_row
	_styles 		= Style(font=Font(name='Calibri', size=11, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FBD4B4')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_row_qty    	= 'I'+str((_row_count))
	_row_load_temp  = 'J'+str((_row_count)) 
	_row_trans_temp = 'K'+str((_row_count))
	_row_disch_temp = 'L'+str((_row_count))
	_row_net_saving = 'R'+str((_row_count))
	_row_total_pi   = 'S'+str((_row_count))
	ws.cell('I'+str(_row_count+1)).value = qty
	ws.cell('A'+str(_row_count+1)).style = _styles
	ws.cell('B'+str(_row_count+1)).style = _styles
	ws.cell('C'+str(_row_count+1)).style = _styles
	ws.cell('D'+str(_row_count+1)).style = _styles
	ws.cell('E'+str(_row_count+1)).style = _styles
	ws.cell('F'+str(_row_count+1)).style = _styles
	ws.cell('G'+str(_row_count+1)).style = _styles
	ws.cell('H'+str(_row_count+1)).style = _styles
	ws.cell('I'+str(_row_count+1)).style = _styles
	ws.cell('J'+str(_row_count+1)).value = "=Average(J10:"+_row_load_temp+")"
	ws.cell('J'+str(_row_count+1)).style = _styles
	ws.cell('K'+str(_row_count+1)).value = "=Average(K10:"+_row_trans_temp+")"
	ws.cell('K'+str(_row_count+1)).style = _styles
	ws.cell('L'+str(_row_count+1)).value = "=Average(L10:"+_row_disch_temp+")"
	ws.cell('L'+str(_row_count+1)).style = _styles
	ws.cell('M'+str(_row_count+1)).style = _styles
	ws.cell('N'+str(_row_count+1)).style = _styles	
	ws.cell('O'+str(_row_count+1)).value = actual_tot
	ws.cell('O'+str(_row_count+1)).style = _styles
	ws.cell('P'+str(_row_count+1)).style = _styles
	ws.cell('P'+str(_row_count+1)).value = tot_proj 
	ws.cell('P'+str(_row_count+1)).style = _styles
	ws.cell('Q'+str(_row_count+1)).value = tot_bench 
	ws.cell('Q'+str(_row_count+1)).style = _styles
	ws.cell('R'+str(_row_count+1)).value = "=SUM(R10:"+_row_net_saving+")"
	ws.cell('R'+str(_row_count+1)).style = _styles
	ws.cell('S'+str(_row_count+1)).value = "=Average(S10:"+_row_total_pi+")"
	ws.cell('S'+str(_row_count+1)).style = _styles

	wb.save(my_dir+'/master_report.xlsx')
	return 1

def master_report_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	my_dir 	 	   					= os.path.dirname(__file__)	
	location 	   					= (my_dir+'/master_report.xlsx')
	filename 	   					= my_dir+'/master_report.xlsx' # Select your file here.
	download_name  					= "master_report.xlsx"
	wrapper        					= FileWrapper(open(filename))	
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response



def dht_entry(request):
	ships = models.Ship.objects.values_list('ship_name', 'id').all()
	return render_to_response('data_entry/dht_entry.html', {'ship': ships})

def update_pv(request):
	voyage 	 			= request.GET['voyage']
	cargo_no 			= request.GET['id']
	pv 					= request.GET['pv']	
	ir 					= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=cargo_no)[0]
	ir.actual_benchmark = pv
	ir.save()
	return HttpResponse(json.dumps("done"))

def update_bench(request):
	voyage 					= request.GET['voyage']		
	ben 					= request.GET['total_bench']
	date 					= request.GET['pv_date']
	maintain 				= request.GET['maintain']
	remark					= request.GET['remark']		
	act 					= models.Voyage.objects.filter(id=voyage)[0]
	act.total_bench			= ben
	act.pv_complete_date 	= date
	act.avg_maintain		= maintain
	act.remark 				= remark
	act.save()
	return HttpResponse(json.dumps("done"))

def update_actual_bench(request):
	voyage 					= request.GET['voyage']		
	ben1 					= request.GET['edit_total']	
	act1 					= models.Voyage.objects.filter(id=voyage)[0]
	act1.total_bench		= ben1			
	act1.save()
	return HttpResponse(json.dumps("done"))

def voyage_selecthandler(request):
	id_ship =  request.GET['id']
	ship_name =  models.Ship.objects.filter(id=id_ship)[0]
	voyages = models.Voyage.objects.filter(ship=ship_name)
	voyage_list = []
	for vg in voyages:
		voyage_list.append({
			'voyage_id': vg.id,
			'voyage_no': vg.voyage_no,
			})

	no_of_tanks = 0
	if ship_name.num_of_tanks > 0:
		no_of_tanks = ship_name.num_of_tanks
	else:
		no_of_tanks = 24
	context = {
		'voyage_list' : voyage_list,
		'no_of_tanks' : no_of_tanks
	}
	return HttpResponse(json.dumps(context))







def pool_selecthandler_ir(request):
	id_client=request.GET['id']
	# print request.POST['id']
	client=models.Client.objects.filter(id=id_client)
	pool=models.Pool.objects.filter(client=client)
	vms = models.Voyage_Manager.objects.filter(client = client)
	#print vms
	vm_list =[]
	pool_list = []
	for p in pool:
		pool_list.append({
			'pool_id':p.id,
			'pool_name':p.pool_name
			})

	for vm in vms:
		vm_list.append({
			'vm_id':vm.id,
			'vm_name':vm.vm_name
			})

	#print vm_list
	context = {
		'pool_list' : pool_list,
		'vm_list' : vm_list
	}
	return HttpResponse(json.dumps(context))


def master_report(request):
	client = models.Client.objects.values_list('client_name', 'id').all()	
	
	return render_to_response('data_display/master_report.html', {'client' : client })	







def curr_voyages(request):
	cursor 		=	connection.cursor()		
	Current_Voyage = []
	loop=1
	QryCurrent  = "SELECT cm.client_name,sh.ship_name,ir.etd_load_port,vm.vm_name,hv.voyage_no from hb_ship sh,hb_initialreport ir, hb_voyage_manager vm,hb_voyage hv,hb_client cm where ir.blue_date>='2015-07-06' and (ir.voyage_id=hv.id) and (hv.voyage_manager_id=vm.id) and (vm.client_id=cm.id) and (sh.id=hv.ship_id) group by ir.blue_date"
	cursor.execute(QryCurrent)
	q_data 	=	cursor.fetchall()	
	# return HttpResponse("testing")	
	for status in q_data:		
		Current_Voyage.append({
			'client'			:	status[0],
			'ship_name'			:	status[1],
			'etd_load_port'		:	status[2],
			'voyage_manager'	:	status[3],
			'voyage_no'			:	status[4],
			'loop'				:	loop,
			})				
		loop+=1		
		context = {
			'current_status'	:	Current_Voyage,			
		}
	
	#return HttpResponse(json.dumps(QryCurrent))	
	return render_to_response("data_display/curr_voyages.html",context)

def view_edit_ir(request):
	if 'voy_id' in request.GET:
		ship_list=models.Ship.objects.all()
		voyage = models.Voyage.objects.filter(id =  request.GET['voy_id'])[0]
		vm_id = voyage.voyage_manager_id
		vm = models.Voyage_Manager.objects.filter(id=vm_id)[0]
		if voyage.cancel_voyage==1:
			close = 'Cancel Voyage'
		else:
			close = ''		
		voyage_header_data = {
			'ship_name' : voyage.ship.ship_name,
			'pool'  : voyage.ship.pool.pool_name,
			'client'  : voyage.ship.pool.client.client_name,
			'voyage_no' : voyage.voyage_no,
			'heating_system' : voyage.heating_system,
			'total_grades' : voyage.total_grades,
			'vm' : vm.vm_name,
			'close' : close

		}
		ship_li=[]
		for sh in ship_list:
			ship_li.append({
				'ship_name' : sh.ship_name,
				'id'		: sh.id
			})
		pool = models.Pool.objects.all()	
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})	
		# all_grades = models.
		all_grades = models.Cargo_Grade.objects.values_list('cargo_grade_name', 'id', 'specific_gravity', 'pour_point', 'cloud_point').all()

		grades_IR = []

		IR = models.InitialReport.objects.filter(voyage = voyage).order_by('cargo_grade_no')
		for ir in IR:
			if ir.cargo_grade:
				grades_IR.append({
					'id'					: ir.id,
					'cargo_grade_id' 		: ir.cargo_grade.id,
					'cargo_grade_no' 		: ir.cargo_grade_no,
					'cargo_grade_name'		: ir.cargo_grade.cargo_grade_name,
					'pour_point' 			: find_cargo_props(ir.cargo_grade)['pour_point'],
					'cloud_point' 			: find_cargo_props(ir.cargo_grade)['cloud_point'],
					'specific_gravity' 		: find_cargo_props(ir.cargo_grade)['specific_gravity'],
					'etb_load_port' 		: ir.etb_load_port,
					'etd_load_port' 		: ir.etd_load_port,
					'eta_discharge_port' 	: ir.eta_discharge_port,
					'etd_discharge_port' 	: ir.etd_discharge_port,
					'load_port' 			: find_port(ir.load_port, ''),
					'discharge_port' 		: find_port(ir.discharge_port, ''),
					'quantity' 				: ir.quantity,
					'load_temp' 			: find_load_discharge_temp(ir)['load_temp'],
					'discharge_temp' 		: find_load_discharge_temp(ir)['discharge_temp'],
					'transit_temp_lb' 		: ir.transit_temp_lb,
					'transit_temp_ub' 		: ir.transit_temp_ub,
					'cargo_grade_no' 		: ir.cargo_grade_no,
					'load_temp_txt' 		: ir.load_temp_txt,
					'discharge_temp_txt' 	: ir.discharge_temp_txt,					
					'trans_temp' 			: ir.trans_temp,
					'quantity_txt' 			: ir.quantity_txt,
					'blue_date' 			: ir.blue_date,
					'laden_leg_distance' 	: ir.laden_leg_distance,
					'loading_port'			: ir.loading_port,
					'discharging_port' 		: ir.discharging_port,
					'blue_date'				: ir.blue_date,
				})
		context = {
			'voyage_header_data'	: voyage_header_data,
			'grades_IR'				: grades_IR,
			'all_grades'			: all_grades,
			'all_grades_json'		: json.dumps(list(all_grades)),
			'ship_list'				: ship_li,
			'blank'					: 1,
			'pool_list' 			: pool_list		
		}

		return render_to_response('data_display/view_edit_ir.html', context)
	else:
		ship_list=models.Ship.objects.all()
		ship_li=[]
		for sh in ship_list:
			ship_li.append({
			'ship_name'	: sh.ship_name,
			'id'		: sh.id
			})
		pool = models.Pool.objects.all()	
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})
		context = {
			'voyage_header_data'	: 0,
			'grades_IR' 			: 0,
			'all_grades' 			: 0,
			'all_grades_json' 		: 0,
			'blank'					: 0,
			'ship_list'				: ship_li,
			'pool_list' 			: pool_list,
		}
		return render_to_response('data_display/view_edit_ir.html', context)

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

def find_port(port, port_txt):
	if port:
		return port.port_name
	else:
		return port_txt

def find_load_discharge_temp(ir):
	temp = {}
	if ir.load_temp:
		temp['load_temp'] = ir.load_temp
	else:
		temp['load_temp'] = ir.load_temp_txt
	
	if ir.discharge_temp:
		temp['discharge_temp'] = ir.discharge_temp
	else:
		temp['discharge_temp'] = ir.discharge_temp_txt

	return temp

def find_cargo_grade(cargo):
	try:
		return cargo.cargo_grade.cargo_grade_name, cargo.cargo_grade_no
	except:
		return None, None
		
def view_dr(request):
	ship_list=models.Ship.objects.all()
	ship_li=[]
	for sh in ship_list:
		ship_li.append({
		'ship_name':sh.ship_name,
		'id'		:	sh.id
		})
	pool = models.Pool.objects.all()	
	pool_list = []
	for p in pool:
		pool_list.append({
			'id':p.id,
			'pool_name':p.pool_name
			})

	if 'voy_id' in request.GET:			
		voyage 		= models.Voyage.objects.filter(id=request.GET['voy_id'])[0]		
		ship_name 	= voyage.ship.ship_name
		voy_no 		= voyage.voyage_no

		DR_DATA = {
			'dht_head_array'			: [],
			'dht_trans_array' 			: [],
			'dht_grade_wise_full_data' 	: [],
			'daily_data' 				: [],
			'ship_list'					: ship_li,
			'ship_name'				 	: ship_name,
			'voy_no' 					: voy_no,
			'pool_list'					: pool_list,				
		}		

		dht_heads = models.DHT_head.objects.filter(voyage = voyage).select_related('next_port').order_by('date')
		dht_trans = models.DHT_tank_wise.objects.filter( dht_head = dht_heads).select_related('tank', 'cargo__cargo_grade')
		
		counter = 0
		for dht_head in dht_heads:
			#print dht_head.date
			dh_data = {
				'url' 							: 	"/hb/view_dht/?dht_id="+str(dht_head.id),
				'date'							:	(dht_head.date),
				'air_temp'						:	dht_head.air_temp,
				'sea_temp'						:	dht_head.sea_temp,
				'wind_force'					:	validate_wind_force(dht_head.wind_force),
				'deck_wetness'					:	dht_head.deck_wetness,
				'wind_direction'				:	dht_head.wind_direction,
				'lat'							:	dht_head.lat,
				'lon'							:	dht_head.lon,
				'vessel_speed'					:	dht_head.vessel_speed,
				'boiler_cargo_heating_foc'		:	dht_head.boiler_cargo_heating_foc,
				'boiler_non_cargo_heating_foc'	:	dht_head.boiler_non_cargo_heating_foc,
				'foc_me_aux'					:	dht_head.foc_me_aux,
				'fo_rob'						:	dht_head.fo_rob,
				'steam_pressure_dm'				:	dht_head.steam_pressure_dm,
				'condensate_temp_dm'			:	dht_head.condensate_temp_dm,
				'steam_temp_dm'					:	dht_head.steam_temp_dm,
				'next_port'						:	find_port(dht_head.next_port,dht_head.next_port_txt),
				'eta_next_port'					:	dht_head.eta_next_port,
				'heating_hours'					:	dht_head.heating_hours,
				'ch_FO'							:	dht_head.ch_FO,
				'ch_MGO'						:	dht_head.ch_MGO,
				'ch_LSFO'						:	dht_head.ch_LSFO,
				'ch_LSMGO'						:	dht_head.ch_LSMGO,
				'ch_total_consumption'			:	dht_head.ch_total_consumption,
				'power_FO'						:	dht_head.power_FO,
				'power_MGO'						:	dht_head.power_MGO,
				'power_LSFO'					:	dht_head.power_LSFO,
				'power_LSMGO'					:	dht_head.power_LSMGO,
				'power_total_consumption'		:	dht_head.power_total_consumption,
				'port_next'						:	dht_head.port_next,
				'remark'						:	dht_head.remark,
				'idl'							:	dht_head.idl
			}

			#############################ASR##########################################################################	
			#voyage_id = models.Voyage.objects.filter(id =  request.GET['voy_id'])[0]
			# dhthead = models.DHT_head.objects.filter(voyage = voyage_id).select_related('next_port').order_by('date')
			# dht_date = dhthead
			# print '===',dht_date.date

			# #for Actual Proj Temp	
			# query 	= "SELECT temperature,voyage_id,cargo_id,update_date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and update_date='"+str(dht_date)+"' group by cargo_id"
			# cursor 	= connection.cursor()
			# cursor.execute(query)
			# rws 	 = cursor.fetchall()
			# try:	
			# 	chp_temp = models.CargoHeatingPlan.objects.filter(update_date=rws[0][3])[0]
			# except:
			# 	chp_temp = 0	
			# voyage 		= models.Voyage.objects.filter(id=voyage_id)[0]
			# grd = voyage.total_grades
			# for g in range(0,grd):
			# 	irp 				  = models.InitialReport.objects.filter(voyage=rws[g][1],id=rws[g][2])[0]
			# 	irp.current_temp_proj = rws[g][0]
			# 	irp.save()	

			# quy     = "SELECT SUM(boiler_cargo_heating_foc) FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"'"
			# cursor 	= connection.cursor()
			# cursor.execute(quy)
			# rw 	    = cursor.fetchall()	
			# ve 		= models.Voyage.objects.filter(id=voyage_id)[0]
			# ve.foc_total_actual = rw[0]
			# ve.save()

			# qy      = "SELECT SUM(foc) FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"'"
			# cursor 	= connection.cursor()
			# cursor.execute(qy)
			# rs 	    = cursor.fetchall()	
			# v 		= models.Voyage.objects.filter(id=voyage_id)[0]
			# v.foc_total_proj = rs[0]
			# v.save()	

			# #########################################################################################################
			
			DHT_tank_wise = []
			for dt in dht_trans:
				if dt.dht_head_id == dht_head.id:
					DHT_tank_wise.append(dt)
			
			dht_trans_data=[]
			dht_grade_wise_data=[]
			for dht_id in DHT_tank_wise:
				dht_trans_data.append({					
					'tank'				:	dht_id.tank.tank_name,
					'cargo'				:	find_cargo_grade(dht_id.cargo)[0],
					'grade_no'			: 	find_cargo_grade(dht_id.cargo)[1],
					'quantity'			:	dht_id.quantity,
					'rt_top'			:	dht_id.rt_top,
					'rt_middle'			:	dht_id.rt_middle,
					'rt_bottom'			:	dht_id.rt_bottom,
					'mn_top'			:	dht_id.mn_top,
					'mn_middle'			:	dht_id.mn_middle,
					'mn_bottom'			:	dht_id.mn_bottom,
					'condensate_temp'	:	dht_id.condensate_temp,
					'avg_temp'			:	dht_id.avg_temp,
					'remote'			:	dht_id.remote,
					'manual' 			:	dht_id.manual,								
				})			
				
				if dht_id.remote==1:
					dht_grade_wise_data = find_remote_temp(DHT_tank_wise, dht_head.voyage.total_grades)			
				elif dht_id.remote==0 and dht_id.manual==0:		
					dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)		
				elif dht_id.manual==1:
					dht_grade_wise_data = find_manual_temp(DHT_tank_wise, dht_head.voyage.total_grades)			

			DR_DATA['daily_data'].append({
				'dht_head' 			: dh_data,
				'dht_trans' 		: dht_trans_data,
				'dht_grade_wise'	: dht_grade_wise_data,
				'url' 				: "/hb/view_dht/?dht_id="+str(dht_head.id),
				'ship_list'			: ship_li,
				'ship_name' 		: ship_name,
				'voy_no' 			: voy_no,
				'pool_list'			: pool_list,													
				})
			
			context={
				'DR_DATA'		 : DR_DATA,
				'ship_list'		 : ship_li,
				'dht_trans' 	 : dht_trans_data,
				'pool_list'		 : pool_list,	
			}
			
		return render_to_response('data_display/view_dr.html', DR_DATA)
	else:
		context={
		'ship_list'  : ship_li,
		'DR_DATA'    : 0,
		'blank'	     : 0,
		'pool_list'	 : pool_list,
		}
		return render_to_response('data_display/view_dr.html', context)


def welcome(request):
	return render_to_response('data_display/welcome.html')

def fo_lsfo_mgo(request):
	voys 		= models.Voyage.objects.filter(id = request.GET['voy_id'])[0]
	dht_head 	= models.DHT_head.objects.filter(voyage = voys).order_by('date')
	fo_lsfo=[]
	for fo in dht_head:
		fo_lsfo.append({
			'date' 	: 	fo.date,
			'fo'	:	fo.ch_FO,
			'lsfo'	:	fo.ch_LSFO,
			'mgo'	:	fo.ch_MGO,
			'lsmgo'	:	fo.ch_LSMGO
			})
		
		context={
		'fo_lsfo': fo_lsfo,		
		}

	return render_to_response('data_display/fo_lsfo_mgo.html',context)

def del_voyage(request):
	date = request.GET['date']	
	voyage = request.GET['v_id']
	date=datetime.strptime(date+" 00:00:00", "%Y-%m-%d %H:%M:%S")
	DHT = models.DHT_head.objects.filter(date=date,voyage_id=voyage)	
	for dh in DHT:		
		dh_tank = models.DHT_tank_wise.objects.filter(dht_head=dh)
		dh_tank.delete()
	DHT.delete()

	return HttpResponse(json.dumps('done'))


def view_base_dim(request):
	ship_list=models.Ship.objects.all()
	return render_to_response("data_display/view_dimension.html",{'ship_list':ship_list})

def find_dim(request):
	ship_id = int(request.GET['v_id'])
	print 'ghghg',ship_id
	tank = models.Tank_Dimension.objects.filter(ship_id=ship_id)
	tank_dim = []
	for tk in tank:
		tank_dim.append({
			'tank' : tk.tank.tank_name,
			'length' : tk.length,
			'breadth' : tk.breadth,
			'height' : tk.height
			})

	return HttpResponse(json.dumps(tank_dim))


def del_chp_voyage(request):	
	voyage    =   request.GET['voy_id']	
	from_date = request.GET['from_date']
	to_date   = request.GET['to_date']
	if from_date=='' and to_date=='':
		CHP       = models.CargoHeatingPlan.objects.filter(voyage_id=voyage)
		CHP.delete()
	else:
		CHP       = models.CargoHeatingPlan.objects.filter(voyage_id=voyage,date__gte=from_date,date__lte=to_date)
		CHP.delete()
	return HttpResponse(json.dumps('done'))


def del_gradewise_ir(request):
	ir_id 		 = request.GET['grade_id']
	ir_detail    = models.InitialReport.objects.filter(id=ir_id).first()
	voyages      = ir_detail.voyage_id
	cargo_id     = ir_detail.id
	dht_detail   = models.DHT_head.objects.filter(voyage_id=voyages)
	chk_dht_tank = models.DHT_tank_wise.objects.filter(dht_head_id=dht_detail,cargo_id=cargo_id)
	chk_dht_tank.delete()
	chp_del 	 = models.CargoHeatingPlan.objects.filter(voyage_id=voyages,cargo_id=cargo_id)
	chp_del.delete()
	ir_detail.delete()
	print "----"
	return HttpResponse(json.dumps("ok"));