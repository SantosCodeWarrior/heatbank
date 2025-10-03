from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse	
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
from collections import Counter
import numpy as np

#login page
from django.shortcuts import render_to_response
from django.contrib.auth import authenticate, login
#for uploading
from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import HttpResponseRedirect
from django.core.urlresolvers import reverse
from champ.forms import DocumentForm
# Create your views here.
def home(request):


   return render_to_response("base.html",{})

def current_voyage(request):
	cursor      = connection.cursor()
	date 		= datetime.now().strftime('%Y-%m-%d')
	Query 		= "SELECT v.id,sh.ship_name,v.voyage_no,ir.loading_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,v.id FROM hb_initialreport ir, hb_ship sh,hb_voyage v WHERE ir.blue_date>='"+str(date)+"' AND (v.ship_id=sh.id) AND (v.id=ir.voyage_id) GROUP BY v.id"
	cursor.execute(Query)
	curr_ir		= cursor.fetchall()

	Qry_Cnt		= "SELECT count(distinct(v.id)) as current_ship FROM hb_initialreport ir, hb_ship sh,hb_voyage v WHERE ir.blue_date>='"+str(date)+"' AND (v.ship_id=sh.id) AND (v.id=ir.voyage_id)"
	cursor.execute(Qry_Cnt)
	current_ship = cursor.fetchall()	
	cou=[]
	for c in current_ship:
		cou.append({
			'cou':c[0]
			})
	#==================================================================================================================================================================
	yesterday = datetime.now() - timedelta(days=120) #120 day
	prev_date = yesterday.strftime('%Y-%m-%d')	
	Qry_Cat	  = "SELECT sum(ee.actual_total), sum(ee.bench_total), sh.ship_name,hv.voyage_no,ee.net_fuel,ee.total_pi FROM hb_eeoi ee,hb_voyage hv,hb_ship sh where hv.pv_complete_date>='"+str(prev_date)+"' and (hv.id= ee.voyage_id)  and (sh.id=hv.ship_id) limit 2"
	#print Qry_Cat
	cursor.execute(Qry_Cat)
	net_fuel = cursor.fetchall()	
	net=[]	
	for n in net_fuel:
		net.append({
			'actual_total' 	: n[0],
			'total_bench'  	: n[1],			
			'ship_name' 	: n[2],
			'voyage_no' 	: n[3],
			'net' 			: n[4],
			'pi_total'		: n[5],
			})			

	#==================================================================================================================================================================
	ir = []
	s_no=1
	for curr in curr_ir:			
		ir.append({
			'ship_name' 			: curr[1],
			'voyage_no' 			: curr[2],
			'loading_port' 			: curr[3],
			'discharging_port'		: curr[4],
			'eta_discharge_port'	: curr[5],
			's_no'				  	: s_no,
			'link' 					: "/champ/view_hla/?voy_id="+ str(curr[7]),

			})		
		s_no+=1
		context={
			'ir' : ir,
			'current_ship' : cou,
			'net_fuel' : net,
		}
	return render_to_response('champ/data_display/current_voyage.html',context)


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
			'total_grades' 		: voyage.total_grades			
		}
		
		ship_list = models.Ship.objects.all()
		ship_li   = []
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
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
			
			# PROJECTED FOC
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

								proj_foc += fc
							print 'Temp:',proj_foc
						except:
							pass
			else:
				proj_heating_hours=None
				proj_foc=None

			try:
				total_foc_till_date_proj += proj_foc
				total_foc_till_date +=record.boiler_cargo_heating_foc
			except:
				pass
			
			if flag_date == False:
				proj_foc = None
			
			daily_data.append({
				'url' 							: "/champ/view_dht/?dht_id",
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
				'eta_next_port' 				: record.eta_next_port_txt,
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
			
			sum_fo 		+= record.ch_FO 
			sum_lsfo 	+= record.ch_LSFO
			sum_mgo 	+= record.ch_MGO
			sum_lsmgo	+= record.ch_LSMGO
			# grades=None
			if len_remote!=0:
				grades = find_remote_temp(dht_tank, voyage.total_grades)
			elif len_default!=0:		
				grades = find_grade_temp(dht_tank, voyage.total_grades)				
			elif len_manual!=0:
				grades = find_manual_temp(dht_tank, voyage.total_grades)			
			#grades = find_grade_temp(dht_tank,voyage.total_grades)			
			
			for i in xrange(0, voyage.total_grades):				
				grades[i]['proj_temp'] = daily_grade_data_proj[i][counter]['temp']
				daily_grade_data[i].append( grades[i])

			if record.boiler_cargo_heating_foc:
				total_actual_foc += record.boiler_cargo_heating_foc			
			counter += 1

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
			'url_fo'				: "/champ/fo_lsfo_mgo/?voy_id="+str(voyage),		
		}
		return render_to_response('champ/data_display/view_hla.html', context)
	else:
		ship_list = models.Ship.objects.all()
		ship_li=[]
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})
		context = {
			'voyage_header_data' : 0,			
			'blank'				 : 0,
			'ship_list'	         : ship_li
		}
		return render_to_response('champ/data_display/view_hla.html', context)

		# return HttpResponse(daily_grade_data_proj)
def getChpDataForHla(voyage):	
	latest_date = models.CargoHeatingPlan.objects.filter(voyage = voyage).order_by('-update_date')[0]
	latest_date = latest_date.update_date
	chp_date=models.InitialReport.objects.filter(voyage=voyage).order_by('-chp_end_date')[0]

	chps = models.CargoHeatingPlan.objects.filter(voyage = voyage, update_date = latest_date).order_by('date', 'cargo_id')
	chpt = models.CargoHeatingPlan.objects.filter(voyage = voyage, update_date = latest_date,date__lte=chp_date.chp_end_date).order_by('date', 'cargo_id')
	chpa = models.CargoHeatingPlan.objects.filter(voyage = voyage, update_date = latest_date,date__gt=chp_date.chp_end_date).order_by('date', 'cargo_id')
	add_foc=0
	for ch in chpa:
		if ch.foc is None:
			ch.foc=0
		add_foc +=ch.foc
	
	prev_date = chps[0].date
	today = date.today()
	chp_data = []
	counter = -1
	total_foc = 0
	for chp in chps:
		chp_data.append({
				'date': chp.date,
				'grade_temp' : [chp.temperature],
				'grade_foc' : [chp.foc],
				'grade_condensate_temp' : [chp.condensate_temp],
				'heating_hours' : [chp.heating_hours],				
				})
	# for chp in chps:
	# 	if chp.date != prev_date or counter == -1:
	for cht in chpt:
		if cht.foc is None:
			cht.foc=0
		total_foc += cht.foc			
		counter += 1

		# else:
		# 	#print counter
		# 	chp_data[counter]['grade_temp'].append( chp.temperature )
		# 	chp_data[counter]['grade_foc'].append( chp.foc )
		# 	chp_data[counter]['grade_condensate_temp'].append( chp.condensate_temp )
		print "chp",chp_data
	return {
		'total_foc' : total_foc,
		'chp_table' : chp_data,
		'add_foc'	:	add_foc
	}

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
					
					if(min_temp > rec.rt_top and rec.rt_top > 0):
						if rec.rt_top > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_top

					if(min_temp > rec.rt_middle and rec.rt_middle > 0):
					  	if rec.rt_middle > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_middle
					
					if(min_temp > rec.rt_bottom and rec.rt_bottom > 0):
					  	if rec.rt_bottom > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_bottom

					if(min_temp > rec.mn_top and rec.mn_top > 0):
					  	if rec.mn_top > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_top
					
					if(min_temp > rec.mn_middle and rec.mn_middle > 0):
					  	if rec.mn_middle > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_middle

					if(min_temp > rec.mn_bottom and rec.mn_bottom > 0):
					  	if rec.mn_bottom > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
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
						
		grade_temp.append({
			'avg_temp' : temp,			
			'quantity' : qty,
			'name' : name,
			'min_temp' : min_temp,			
			})	

	return grade_temp
#==========================================
#for remote only
def find_remote_temp(dht_tw, total_grades ):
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
					
					if(min_temp > rec.rt_top and rec.rt_top > 0):
						if rec.rt_top > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_top

					if(min_temp > rec.rt_middle and rec.rt_middle > 0):
					  	if rec.rt_middle > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_middle
					
					if(min_temp > rec.rt_bottom and rec.rt_bottom > 0):
					  	if rec.rt_bottom > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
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
					
					if(min_temp > rec.mn_top and rec.mn_top > 0):
						if rec.mn_top > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_top

					if(min_temp > rec.mn_middle and rec.mn_middle > 0):
					  	if rec.mn_middle > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_middle
					
					if(min_temp > rec.mn_bottom and rec.mn_bottom > 0):
					  	if rec.mn_bottom > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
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
			'min_temp' : min_temp
			})

	return manual_temp



def view_dht(request):
	dht_head = models.DHT_head.objects.filter(id = request.GET['dht_id'])[0]
	DHT_tank_wise = models.DHT_tank_wise.objects.filter(dht_head = dht_head)

	count 			= models.DHT_tank_wise.objects.filter(dht_head= dht_head).count()
	remote 			= models.DHT_tank_wise.objects.filter(dht_head=dht_head,remote=1)	
	manual 			= models.DHT_tank_wise.objects.filter(dht_head=dht_head,manual=1)
	default 		= models.DHT_tank_wise.objects.filter(dht_head=dht_head,remote=0, manual=0)		
	len_remote 		= len(remote)
	len_manual      = len(manual)
	len_default     = len(default)
	# print 'Remote', len_remote
	# print 'manual', len_manual
	# print 'Default', len_default

	ship_name 		= dht_head.voyage.ship.ship_name
	tank 			= dht_head.voyage.ship.num_of_tanks
	voy_no 			= dht_head.voyage.voyage_no
	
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
	return render_to_response('champ/data_display/View_DHT.html', contest)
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

def view_base_chp(request):
	vessel_list = models.Ship.objects.all()
	return render_to_response("champ/data_display/view_chp.html", { 'vessel_list' : vessel_list })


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
	voy_id = request.GET['id']
	voyage = models.Voyage.objects.filter( id = voy_id )
	lud = models.CargoHeatingPlan.objects.filter( voyage = voyage ).order_by('-update_date')[0].update_date
	ced = models.InitialReport.objects.filter( voyage = voyage ).order_by('-chp_end_date')[0].chp_end_date
	#print 'fyfy',lud
	chp = models.CargoHeatingPlan.objects.filter( voyage = voyage, update_date = lud,date__lt=ced).order_by('date').select_related('cargo')
	IR = models.InitialReport.objects.filter(voyage = voyage)[0]
	counter = -1
	chp_data = []
	grade_data = []
	prev_date = chp[0].date
	prev_cargo_no = []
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
				'cgn' 					: ch.cargo.cargo_grade_no
				})

		if ch.date != prev_date or counter == -1:
			chp_data.append({
				'date' : str(ch.date)[0:10],
				'qty' : ch.cargo_qty,
				'condensate_temp' : ch.condensate_temp,
				'heat_from' : ch.heat_from,
				'heat_to' : ch.heat_to,
				'boiler_load' : ch.boiler_load,
				'boiler_eff' : ch.boiler_eff,
				'heating_hours' : ch.heating_hours,
				'temp' : {ch.cargo.cargo_grade_no : ch.temperature},
				'foc' : {ch.cargo.cargo_grade_no : ch.foc}
				})
			counter += 1

		else:
			chp_data[counter]['temp'][ch.cargo.cargo_grade_no] = ch.temperature
			chp_data[counter]['foc'][ch.cargo.cargo_grade_no] = ch.foc
		prev_date = ch.date

	context = {
		'grade_data' : grade_data,
		'chp_data' : chp_data
	}
	#print("--- %s seconds ---" % (time.time() - start_time))
	return HttpResponse(json.dumps(context))

#First we have to select all gathered information from IR,CHP and Total DHT
def view_pv(request):	
	ship_list 		=   models.Ship.objects.all()
	ship_li = []
	for sh in ship_list:
		ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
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

		Query 			=	"SELECT max(update_date) as update_date from hb_cargoheatingplan where voyage_id='"+voyage_id+"'"
		cursor.execute(Query)
		latest_date 	=	cursor.fetchone()[0]	
		#pass the latest date of CHP_Plan
		Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' group by cargo_id"
		cursor.execute(Qry_Dnt)
		focs = cursor.fetchall()
		#sum of quantity
		Qry_Cnt			=	"SELECT sum(quantity) as quantity from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
		cursor.execute(Qry_Cnt)
		qty = cursor.fetchone()[0]
		#to get END DATE from Initital Report
		Query_CHP		=	"SELECT max(chp_end_date) as end_date from hb_initialreport where voyage_id='"+voyage_id+"'"
		cursor.execute(Query_CHP)
		end_date 		=	cursor.fetchone()[0]
		end_date        =	end_date			
		#sum of total grade wise FOC from hb_cargoheatingplan
		Qry_Pnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' and date<='"+str(end_date)+"'"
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
		#print 'Additional:',Adt_foc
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
		Qry_Tny		 =	"SELECT AVG(sea_temp) as avg_sea_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and (sea_temp<>'' or sea_temp<>0)"
		cursor.execute(Qry_Tny)
		avg_sea_temp = cursor.fetchone()[0]
		#for additional FO
		Qry_Apt			=	"SELECT additional_FO from hb_initialreport where voyage_id='"+str(voyage_id)+"' limit 1"
		cursor.execute(Qry_Apt)
		add_sum 		=	cursor.fetchone()[0]	
		#print amb_temp
		Qry_Wny			=	"SELECT AVG(air_temp) as avg_air_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and (air_temp<>0 or air_temp<>'')"
		cursor.execute(Qry_Wny)
		avg_air_temp 	=	cursor.fetchone()[0]	

		amb_temp 		=	(avg_sea_temp + avg_air_temp)/2
		sum_cargo 		= 	sum_cargo_heating
		
		#Calculation for PV and DHT
		Qry_Lst			=	"SELECT SUM(ch_FO) as sum_ch_FO, SUM(ch_MGO) as sum_ch_MGO, SUM(ch_LSFO) as sum_ch_LSFO, SUM(ch_LSMGO) as sum_ch_LSMGO from hb_dht_head where voyage_id='"+str(voyage_id)+"'"
		cursor.execute(Qry_Lst)
		sum_ch_FO 		=	cursor.fetchall()		
		fo    			=   sum_ch_FO[0][0]
		mgo   			=   sum_ch_FO[0][1]
		lsfo  			=   sum_ch_FO[0][2]
		lsmgo 			=   sum_ch_FO[0][3]
		
		act_fo=fo+mgo+lsfo+lsmgo
		
		chp_fo=total_foc*(fo/act_fo)
		chp_mgo=total_foc*(mgo/act_fo)
		chp_lsfo=total_foc*(lsfo/act_fo)
		chp_lsmgo=total_foc*(lsmgo/act_fo)
		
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
		for ir in IR_status:
			fact = 1
			if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
				fact = 0.75
			else:
				fact = 1
			if ir.trans_temp is None:
				pv = 0
			else:
				if ir.actual_benchmark is None:							
					pv = pv_cal(ir.trans_temp,amb_temp,ir.quantity)
					pv=pv*fact;					
				else:					
					pv=ir.actual_benchmark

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
				'foc'					:	focs[counter][0],
				'date_wise'				:	date_wise[counter][0],
				'chp_date_wise'			:	chp_date_wise[counter][0]				
			}
			
			ctm_days_data = cl.GenPV1(pv_pass_data)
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
				'foc'				:	focs[counter][0],
				'date_wise'			:	date_wise[counter][0],
				'chp_date_wise'		: 	chp_date_wise[counter][0],			
				'pv'				:	1.0*pv,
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
		diff_raise = (sum_cargo-sum_cargo_heating)
		for ir in ir_details:
			
			if add_sum ==  None:
				add_sum = 0

			ir['factor'] 		 = ir['pv_calc_fields']['ctm_act_days']/ctm_days_sum
			ir['raise_maintain'] = ir['factor']*diff_raise
			ir['total_actual']	 = ir['raise_maintain'] + ir['pv_calc_fields']['actual_raised']
			ir['actual_per_day'] = ir['raise_maintain']/ir['date_wise']
			ir['new_maintain']	 = ir['factor'] * ((total_foc + add_sum) - sum_cargo_heating) #for calling from PV to EEOI
			ir['total_new_proj'] = ir['pv_calc_fields']['actual_raised'] + ir['new_maintain'] #for calling from PV to EEOI
		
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
			'diff_raise'			:	(sum_cargo-sum_cargo_heating),
			'ctm_days_sum'			:	ctm_days_sum,
			'total_bench'			:	totalbench,
			'additional_FO'			:	(total_foc + add_sum),
			'total_maintain'		:	((total_foc + add_sum) - sum_cargo_heating),
			'eeoi' 					:	"/champ/EEOI/?voyage="+ str(voyage_id),
			'hla' 					:	"/champ/view_hla/?voy_id="+ str(voyage_id),
			'ir'					:	"/champ/view_edit_ir/?voy_id="+ str(voyage_id),
			'view_chp'				:	"/champ/view_chp/?voyage="+ str(voyage_id),
			'ship_list'				:   ship_li,
			'blank'					:   1,
			'pv_date'				:	pv_complete.pv_complete_date,	
			'remark'				:	pv_complete.remark,
			'chp_fo' 				:	chp_fo,
			'chp_mgo' 				:	chp_mgo,
			'chp_lsfo' 				:	chp_lsfo,
			'chp_lsmgo' 			:	chp_lsmgo
		}
		
		return render_to_response("champ/data_display/view_pv.html",context)
	else:
		ship_list = models.Ship.objects.all()
		ship_li = []
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})
		context = {
			'ir_details'         : 0,
			'voyage_header_data' : 0,
			'blank'				 : 0,
			'ship_list'	         : ship_li
		}

	return render_to_response("champ/data_display/view_pv.html",context)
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
		Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' group by cargo_id"
		cursor.execute(Qry_Dnt)
		focs = cursor.fetchall()
		#print 'FOC :',focs
		#sum of quantity
		Qry_Cnt			=	"SELECT sum(quantity) as quantity from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
		cursor.execute(Qry_Cnt)
		qty = cursor.fetchone()[0]
		#sum of total grade wise FOC from hb_cargoheatingplan
		Qry_Pnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' and date<='"+str(end_date)+"'"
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
		amb_temp 		=	(avg_sea_temp + avg_air_temp)/2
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
		
		e =	models.eeoi.objects.filter(voyage=voyage).delete()	
		for ir in IR_status:
			fact = 1
			if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
				fact = 0.75
			else:
				fact = 1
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
				'foc'					:	focs[counter][0],
				'date_wise'				:	date_wise[counter][0],
				'chp_date_wise'			: 	chp_date_wise[counter][0],			
				'pv'					:	ir.actual_benchmark,
			}
			
			ctm_days_data 		= cl.GenPV1(pv_pass_data)
			ctm_days_sum+=ctm_days_data['ctm_act_days']			
			sum_data_cargo		=	cl.GenPV1(pv_pass_data)
			sum_cargo_heating 	=	sum_cargo_heating+ir.raise_temp	
			#			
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
				'foc'					:	focs[counter][0],
				'date_wise'				:	date_wise[counter][0],
				'chp_date_wise'			:	chp_date_wise[counter][0],
				'pv'					:	1.0*ir.actual_benchmark,
				'pv_calc_fields'		:	cl.GenPV1(pv_pass_data),
				'act_day'				:	((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 1)).days,
				'maintain_db'			:	ir.maintain_temp,
				'raise_db'				:	ir.raise_temp
				
				})
			
			sum_of_act 	+= ((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 1)).days
			count 		+= 1.0
			avg_act 	 = sum_of_act/count			
			bench	     = (1.0*pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact)			
			totalbench   = voyage.total_bench
			e 						= models.eeoi()
			e.voyage 				= voyage
			e.cargo 				= ir
			e.no_of_day 		  	= ((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 1)).days
			e.actual_to_maintain  	= ir.maintain_temp
			e.actual_total        	= ir.maintain_temp+ir.raise_temp
			e.proj_projected 		= e.actual_total-ir.raise_temp
			e.mtday_bench 			= ir.actual_benchmark

			
			
			e.save()
			
			counter+=1


			
		#print sum_cargo_heating, "chalega"
		diff_raise = (sum_cargo-sum_cargo_heating)
		for ir in ir_details:
			
			if add_sum ==  None:
				add_sum = 0
			#print ir['raise_db']
			ir['factor'] 		 = ir['pv_calc_fields']['ctm_act_days']/ctm_days_sum
			ir['raise_maintain'] = ir['factor']*diff_raise
			ir['total_actual']	 = ir['maintain_db'] + ir['raise_db']
			ir['actual_per_day'] = ir['raise_maintain']/ir['date_wise']
			ir['new_maintain']	 = ir['factor'] * ((total_foc + add_sum) - sum_cargo_heating) #for calling from PV to EEOI
			ir['total_new_proj'] = ir['raise_db'] + ir['new_maintain'] #for calling from PV to EEOI
			ir['actual_total']	 = ir['total_new_proj'] #moved to EEOI
			ir['maintain_eeoi']	 = ir['total_actual'] #moved to EEOI	
			ir['raise'] 		 = ir['raise_db']
			ir['diff_main']		 = ir['maintain_db'] # from db
			ir['diff_proj']		 = ir['actual_total'] - ir['raise'] #for calculating Project Maintain 
			ir['act_day_bench']	 = ir['date_wise'] * ir['pv'] #for calculating Maintain Benchmark
			ir['bench_total']	 = ir['act_day_bench'] + ir['raise']
			ir['actual_mday']	 = ir['diff_main']/ir['date_wise']
			ir['proj_mday']		 = ir['diff_proj']/ir['date_wise']		
			
			sum_maintain += ir['maintain_eeoi']	
			sum_raise += ir['raise'] 
			sum_actual_total += ir['actual_total']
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
		e=models.eeoi.objects.filter(voyage=voyage)[0]
		e.amb_temp 				= amb_temp
		e.wind_temp 			= avg_wind_force
		e.deck_wetness 			= avg_deck_wetness
		e.net_fuel 				= ((avg_act * totalbench) + sum_raise)-sum_maintain
		e.prorated_actual		= ((sum_maintain/qty)*80000)
		e.prorated_proj			= ((sum_actual_total/qty)*80000)
		e.gms_day 				= ((sum_actual_mday/qty) * 1000)
		e.eeoi 					= ((sum_maintain)/(distance * qty))
		e.total_pi 				= sum_maintain/((avg_act * totalbench) + sum_raise)*5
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
			'additional_FO'			:	(total_foc + add_sum),
			'total_maintain'		:	((total_foc + add_sum) - sum_cargo_heating),
			'eeoi' 					:	"/champ/EEOI/?voyage="+ str(voyage_id),
			'hla' 					:	"/champ/view_hla/?voy_id="+ str(voyage_id),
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
		 	'ben_total'				:	((avg_act * totalbench) + sum_raise),#(sum_act_day_bench + sum_raise),
		 	'sum_proj_mday'			:	sum_proj_mday,
		 	'sum_actual_mday'		:	sum_actual_mday,
		 	'sum_pv'				:	totalbench,
		 	'net_fuel'				:	((avg_act * totalbench) + sum_raise)-sum_maintain,
		 	'distance'				:	distance,
		 	'eeoi_result'			:	((sum_maintain)/(distance * qty)),
		 	'amb_temp'				:	amb_temp,
		 	'wind_force'			:	avg_wind_force,
		 	'deck_wetness'			:	avg_deck_wetness,
		 	'prorated_actual'		:	((sum_maintain/qty)*80000),
		 	'prorated_proj'			:	((sum_actual_total/qty)*80000),
		 	'gms_per_day'			:	((sum_actual_mday/qty) * 1000),
		 	'benchmark_to_maintain'	:	sum_act_day_bench,
		 	'view_pv' 				:	"/champ/view_pv/?voyage="+ str(voyage_id),
		 	'pi_total'				:	sum_maintain/((avg_act * totalbench) + sum_raise)*5,
		 	'ship_list'	         	: 	ship_li,
		 	'blank'					:	1		 	 	
		}	


		
		return render_to_response("champ/data_display/EEOI.html",context)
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
		return render_to_response("champ/data_display/EEOI.html",context)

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

def ship_selecthandler(request):
	id_pool=request.GET['id']
	#print request.POST['id']
	pool=models.Pool.objects.filter(id=id_pool)
	ship=models.Ship.objects.filter(pool=pool)
	ship_list=[]
	for s in ship:
		ship_list.append({
			'ship_id':s.id,
			'ship_name':s.ship_name
			})

	return HttpResponse(json.dumps(ship_list))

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
	return render_to_response("champ/data_display/master_report.html",{})

def master_data(request):
	client 		= 5 #int(request.GET['client'])
	pv_start 	= '2015-01-01'#request.GET['start_date']
	pv_end 		= '2015-09-30'#request.GET['end_date']
	pool 		=  0 #int(request.GET['pool'])	
	print client
	#Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'
	if client!=0 and pv_start!='' and pv_end!='' and pool!=0:
		print 'pool and date'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id"
	if client!=0  and pv_start=='' and pv_end=='' and pool!=0:
		print 'client and pool'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'"
		print query
	if client!=0 and pv_start!='' and pv_end!='' and pool==0:
		print 'client and pv date'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.pv_complete_date between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"'"
		print query
	if client!=0 and pv_start=='' and pv_end=='' and pool==0:
		print 'client'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"'"	
	if client==0 and pv_start=='' and pv_end=='' and pool==0:
		print 'all'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id"

	cursor = connection.cursor()
	cursor.execute(query)
	rows = cursor.fetchall()	
	voyages=[]
	voyage_data=[]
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

	quantity=0
	s_no = 1
	for row in rows:
		
		# print "client",client
		# print "clientrw",row[35]
		# quantity=0
		# if row[1] == client:
			
		if row[35] not in voyages:
			print "aya"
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

			# if row[40]:
			# 	voyage_data[x]['pool_name']			= row[40]
				
			voyage_data[x]['s_no']= s_no
			voyage_data[x]['grade_data']=[]
			quantity=0

			x+=1
			s_no+=1
		gl=len(voyage_data[x-1]['grade_data'])
		# print gl
		# print "-------------------------",row[11]
		quantity=quantity+row[11]
		# print "------------------------------------->",quantity
		voyage_data[x-1]['grade_data'].append({})
		voyage_data[x-1]['grade_data'][gl]['cargo_grade_name']		= row[5]
		voyage_data[x-1]['grade_data'][gl]['loading_port']			= row[6]		
		voyage_data[x-1]['grade_data'][gl]['etb_load_port']			= str(row[7])
		voyage_data[x-1]['grade_data'][gl]['discharging_port']		= row[8]
		voyage_data[x-1]['grade_data'][gl]['eta_discharge_port']	= str(row[9])
		voyage_data[x-1]['grade_data'][gl]['quantity']				= row[11]
		voyage_data[x-1]['grade_data'][gl]['load_temp']				= row[12]
		voyage_data[x-1]['grade_data'][gl]['trans_temp']			= row[13]
		voyage_data[x-1]['grade_data'][gl]['discharge_temp']		= row[14]
		voyage_data[x-1]['grade_data'][gl]['no_of_day']				= row[15]
		try:
			if row[16]:
				b1=row[16]				
				maint =round(b1,2)
			voyage_data[x-1]['grade_data'][gl]['actual_to_maintain'] 	= maint
		except:
				voyage_data[x-1]['grade_data'][gl]['actual_to_maintain'] 	= 0

		try:
			if row[17]:
				b2=row[17]				
				act_tot =round(b2,2)
			voyage_data[x-1]['grade_data'][gl]['actual_total']		= act_tot
		except:
				voyage_data[x-1]['grade_data'][gl]['actual_total']  =  0

		try:
			if row[18]:
				b2=row[16]				
				pp =round(b2,2)
			voyage_data[x-1]['grade_data'][gl]['proj_projected']		= pp
		except:
				voyage_data[x-1]['grade_data'][gl]['proj_projected']	= 0

		try:
			if row[19]:
				b3=row[19]				
				pt =round(b3,2)		
			voyage_data[x-1]['grade_data'][gl]['proj_total']			= pt
		except:
			voyage_data[x-1]['grade_data'][gl]['proj_total']			= 0

		try:
			if row[20]:
				b4=row[20]				
				btm =round(b4,2)
			voyage_data[x-1]['grade_data'][gl]['bench_to_maintain'] 	= btm
		except:
			voyage_data[x-1]['grade_data'][gl]['bench_to_maintain'] 	= 0

		try:
			if row[21]:
				b5=row[21]				
				btr =round(b5,2)
			voyage_data[x-1]['grade_data'][gl]['bench_to_raise']		= btr
		except:
			voyage_data[x-1]['grade_data'][gl]['bench_to_raise']		= 0

		try:
			if row[22]:
				b6=row[22]				
				bt =round(b6,2)
			voyage_data[x-1]['grade_data'][gl]['bench_total']			= bt
		except:
			voyage_data[x-1]['grade_data'][gl]['bench_total']			= 0

		try:
			if row[23]:
				b7=row[23]				
				mtact =round(b7,2)
			voyage_data[x-1]['grade_data'][gl]['mtday_actual'] 			= mtact
		except:
			voyage_data[x-1]['grade_data'][gl]['mtday_actual'] 			= 0

		try:
			if row[24]:
				b8=row[24]				
				mtproj =round(b8,2)
			voyage_data[x-1]['grade_data'][gl]['mtday_proj']			= mtproj
		except:
			voyage_data[x-1]['grade_data'][gl]['mtday_proj']			= 0


		if row[25]:
			b9=row[25]				
			mtdb =round(b9,2)
		try:
			voyage_data[x-1]['grade_data'][gl]['mtday_bench']  = mtdb
		except:
			voyage_data[x-1]['grade_data'][gl]['mtday_bench']  = 0

		voyage_data[x-1]['grade_data'][gl]['cargo_grade_no']		= row[36]
		
					
	context={
		'voyage_data':voyage_data
		}		
		#print len(voyage_data[0]['grade_data'])

	return HttpResponse(json.dumps(context))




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
	
	return render_to_response('champ/data_display/master_report.html', {'client' : client })	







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
	return render_to_response("champ/data_display/curr_voyages.html",context)

def view_edit_ir(request):
	if 'voy_id' in request.GET:
		ship_list=models.Ship.objects.all()
		voyage = models.Voyage.objects.filter(id =  request.GET['voy_id'])[0]
		voyage_header_data = {
			'ship_name' : voyage.ship.ship_name,
			'pool'  : voyage.ship.pool.pool_name,
			'client'  : voyage.ship.pool.client.client_name,
			'voyage_no' : voyage.voyage_no,
			'heating_system' : voyage.heating_system,
			'total_grades' : voyage.total_grades
		}
		ship_li=[]
		for sh in ship_list:
			ship_li.append({
				'ship_name' : sh.ship_name,
				'id'		: sh.id
			})
		# all_grades = models.
		all_grades = models.Cargo_Grade.objects.values_list('cargo_grade_name', 'id', 'specific_gravity', 'pour_point', 'cloud_point').all()

		grades_IR = []

		IR = models.InitialReport.objects.filter(voyage = voyage).order_by('cargo_grade_no')
		for ir in IR:
			if ir.cargo_grade:
				grades_IR.append({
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
			'blank'					: 1			
		}

		return render_to_response('champ/data_display/view_edit_ir.html', context)
	else:
		ship_list=models.Ship.objects.all()
		ship_li=[]
		for sh in ship_list:
			ship_li.append({
			'ship_name'	: sh.ship_name,
			'id'		: sh.id
			})
		context = {
			'voyage_header_data'	: 0,
			'grades_IR' 			: 0,
			'all_grades' 			: 0,
			'all_grades_json' 		: 0,
			'blank'					: 0,
			'ship_list'				: ship_li
		}
		return render_to_response('champ/data_display/view_edit_ir.html', context)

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
		}		

		dht_heads = models.DHT_head.objects.filter(voyage = voyage).select_related('next_port').order_by('date')
		dht_trans = models.DHT_tank_wise.objects.filter( dht_head = dht_heads).select_related('tank', 'cargo__cargo_grade')
		
		counter = 0
		for dht_head in dht_heads:
			#print dht_head.date
			dh_data = {
				'url' 							: 	"/champ/view_dht/?dht_id="+str(dht_head.id),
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
				'ship_list'			: ship_li,
				'ship_name' 		: ship_name,
				'voy_no' 			: voy_no,													
				})
			
			context={
				'DR_DATA'		 : DR_DATA,
				'ship_list'		 : ship_li,
				'dht_trans' 	 : dht_trans_data,	
			}
			
		return render_to_response('champ/data_display/view_dr.html', DR_DATA)
	else:
		context={
		'ship_list': ship_li,
		'DR_DATA'  : 0,
		'blank'	   : 0
		}
		return render_to_response('champ/data_display/view_dr.html', context)


def welcome(request):
	return render_to_response('champ/data_display/welcome.html')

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

	return render_to_response('champ/data_display/fo_lsfo_mgo.html',context)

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
	return render_to_response("champ/data_display/view_dimension.html",{'ship_list':ship_list})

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

def view_base_asr(request):
	client_list = models.Client.objects.all()

	return render_to_response("champ/data_display/view_asr.html", { 'client_list' : client_list })

def view_asr(request):
	
	client_id = 5#int(request.GET['id'])
	today = request.GET['today']
	
	query = None
	
	if client_id == 0:
		query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,ir.etb_load_port,ir.eta_discharge_port,ir.blue_date,ir.etd_load_port,ir.discharge_temp,ir.current_temp_actual,ir.current_temp_proj,vg.foc_total_actual,vg.foc_total_proj,cg.cargo_grade_name,ir.loading_port as load_port,ir.discharging_port as discharge_port,vg.voyage_no,vg.total_grades,vm.vm_name, ir.etd_discharge_port,cg.cargo_grade_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id  join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id where ir.blue_date > '%s' " % (str(today))
		print query
	else:
		query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,ir.etb_load_port,ir.eta_discharge_port,ir.blue_date,ir.etd_load_port,ir.discharge_temp,ir.current_temp_actual,ir.current_temp_proj,vg.foc_total_actual,vg.foc_total_proj,cg.cargo_grade_name,ir.loading_port as load_port,ir.discharging_port as discharge_port,vg.voyage_no,vg.total_grades,vm.vm_name, ir.etd_discharge_port,cg.cargo_grade_name from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id  join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id where ir.blue_date > '%s' and pl.client_id = '%s' " % (str(today), client_id)

	#join hb_port pt on pt.id=ir.load_port_id join hb_port dpt on dpt.ID=ir.discharge_port_id
	cursor = connection.cursor()
	cursor.execute(query)
	rows = cursor.fetchall()	

	voyages = []
	voyage_data = []

	x = 0
	for row in rows:
		if (client_id==0 or row[1] == client_id):
			# print voyages, row[0]
			
			if row[0] not in voyages:
				# print voyage_data[0]['grade_data']
				voyages.append(str(row[0]))
				voyage_data.append({})
				voyage_data[x]['ship_name'] = row[0]
				try:
					voyage_data[x]['manager_name'] = row[17]
				except:
					voyage_data[x]['manager_name'] = ''
				voyage_data[x]['voyage_no'] = row[15]
				voyage_data[x]['total_grades'] = row[16]
				voyage_data[x]['foc_total_actual'] = row[10]
				voyage_data[x]['foc_total_proj'] = row[11]
				voyage_data[x]['client_name'] = row[2]
				voyage_data[x]['grade_data'] = []
				x += 1
			
			gl = len(voyage_data[x-1]['grade_data'])
			print gl
			# print "l = %d, gl = %d" % (l, gl)

			voyage_data[x-1]['grade_data'].append({})
			voyage_data[x-1]['grade_data'][gl]['cargo_grade_name'] = row[12]
			voyage_data[x-1]['grade_data'][gl]['load_port_name'] = row[13]
			voyage_data[x-1]['grade_data'][gl]['load_port_etb'] = str(row[3])
			voyage_data[x-1]['grade_data'][gl]['load_port_etd'] = str(row[6])
			voyage_data[x-1]['grade_data'][gl]['discharge_port_name'] = row[14]
			voyage_data[x-1]['grade_data'][gl]['discharge_port_eta'] = str(row[4])
			voyage_data[x-1]['grade_data'][gl]['discharge_port_etd'] = str(row[18])
			voyage_data[x-1]['grade_data'][gl]['temp_actual'] = row[8]
			# if row[9]:
			# 	a=row[9]
			# 	temp =round(a,2)
			voyage_data[x-1]['grade_data'][gl]['temp_proj'] = row[9]
			voyage_data[x-1]['grade_data'][gl]['discharge_temp'] = row[7]

	#print "done"

	context = {
		'voyage_data' : voyage_data
	}
	return HttpResponse(json.dumps(context))

def completed_voyages(request):
	cursor  = connection.cursor()
	date 	= datetime.now().strftime('%Y-%m-%d')
	#query 	= "SELECT v.id,sh.ship_name,v.voyage_no,ir.eta_discharge_port,v.pv_complete_date,v.id,ee.total_pi FROM hb_initialreport ir, hb_ship sh,hb_voyage v,hb_eeoi ee WHERE v.pv_complete_date>='"+str(date)+"' AND (v.ship_id=sh.id) AND (v.id=ir.voyage_id) and (v.id=ee.voyage_id) GROUP BY v.id;"
	query 	= "SELECT v.id,sh.ship_name,v.voyage_no,ir.eta_discharge_port,v.pv_complete_date,v.id,ee.total_pi FROM hb_initialreport ir, hb_ship sh,hb_voyage v,hb_eeoi ee WHERE  (v.ship_id=sh.id) AND (v.id=ir.voyage_id) and (v.id=ee.voyage_id) GROUP BY v.id;"
	print 'AAA',query	
	cursor.execute(query)
	completed_voyages	= cursor.fetchall()
	eeoi_complete =[]
	s_no = 1

	for v in completed_voyages:
		if v[6]>=3 and v[6]<4.5:
			color = "yellow"
		if v[6]>0 and v[6]<3:
			color = "green"
		if v[6]>=4.5:
			color = "red"
		eeoi_complete.append({
			'ship_name' : v[1],
			'voyage_no' : v[2],
			'eta_dsich' : v[3],
			'total_pi'  : v[6],
			'ce_date'	: v[4],
			's_no'		: s_no,
			'color'	    : color,
			})
		s_no+=1
	context={
		'eeoi_complete' : eeoi_complete,
	}
	
	return render_to_response('champ/data_display/completed_voyages.html',context)

def bct(request):

	return render_to_response('champ/data_display/bct.html')

def filter(request):
	cursor  = connection.cursor()
	query = "SELECT sh.ship_name,cl.id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,vm.vm_name,vg.total_bench,ir.laden_leg_distance,ir.voyage_id from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id order by ir.id"
	cursor.execute(query)
	filters	= cursor.fetchall()
	filter_complete =[]
	s_no = 1

	for v in filters:		
		filter_complete.append({
			'ship_name' : v[0],
			'voy_no'    : v[4],
			'grade_name': v[5],			
			'load_port' : v[6],
			'disch_date': v[7],
			'disch_port': v[8],
			'load_temp' : v[12],
			'trans_temp': v[13],
			'disch_temp': v[14],
			'vm'		: v[17],
			'url'		: "/champ/view_hla/?voy_id="+ str(v[20]),
			's_no'		: s_no,			
			})
		s_no+=1
		print v[1]
	context={
		'filter_complete' : filter_complete,
	}

	return render_to_response('champ/data_display/filter.html',context)



def View_Report(request):
	cursor  = connection.cursor()	
	ship    = 2
	query   = "SELECT docQ88,types,ship,id FROM hb_uploader where ship='"+str(ship)+"' and types='MR'"		
	cursor.execute(query)
	view	= cursor.fetchall()
	view_rt = []
	for r in view:		
		view_rt.append({
			'MR_URL'	: r[0][2:],
			'rt_pdf'  	: r[0],
			'type' 		: r[1],
			'ship' 		: r[2],
			'MR'		: 'Teekay Monthly Report 2015',
			})
		

	qry   = "SELECT docQ88,types,ship,id FROM hb_uploader where ship='"+str(ship)+"' and types='QR'"	
	cursor.execute(qry)
	view1	= cursor.fetchall()
	view_rt1 = []
	for r in view1:
		view_rt1.append({
			'QR_URL'	: r[0][2:],
			'rt_pdf'  	: r[0],
			'type' 		: r[1],
			'ship' 		: r[2],
			'QR'		: 'Teekay Quarterly Report 2015',
			})	
		

	qy   = "SELECT docQ88,types,ship,id FROM hb_uploader where ship='"+str(ship)+"' and types='AR'"		
	cursor.execute(qy)
	view2	= cursor.fetchall()
	view_rt2 = []
	for r in view2:
		view_rt2.append({
			'AR_URL'	: r[0][2:],
			'rt_pdf'  	: r[0],
			'type' 		: r[1],
			'ship' 		: r[2],
			'AR'		: 'Teekay Annual Report 2015',
			})
		context={
		'view_rt2' : view_rt2,
		'view_rt1' : view_rt1,
		'view_rt'  : view_rt,		
		}

	return render_to_response('champ/data_display/View_Report.html',context)
	#return HttpResponse(json.dumps('done'))


# def login_user(request):
#     state = "Please log in below..."
#     username = password = ''
#     if request.POST:
#         username = request.POST.get('username')
#         password = request.POST.get('password')
#         print username
#         print password
#         user = authenticate(username=username, password=password)
#         if user is not None:
#             if user.is_active:
#                 login(request, user)
#                 state = "You're successfully logged in!"
#             else:
#                 state = "Your account is not active, please contact the site admin."
#         else:
#             state = "Your username and/or password were incorrect."

#     return render_to_response('data_display/auth.html',{'state':state, 'username': username})

def login(request):
	return render_to_response("champ/data_display/login/login.html",{})


def login_user(request):
	if request.method == 'POST':

		username = json.loads(request.POST['user_name'])
		password = json.loads(request.POST['password'])	
		
		
		user = authenticate(username = username, password = password)
		if user:
			print "usr hein"
			if user.is_active:
				login(request, user)
				print "is is_active"
				return HttpResponse(json.dumps('loggedin'))
				# return HttpResponse("here")

			else:
				return HttpResponse(json.dumps("account disabled"))

		else:
			return HttpResponse(json.dumps("invalid"))
	
	else:
		if request.user.is_authenticated():
			return HttpResponseRedirect('/champ/home')
		return render_to_response('champ/data_display/auth.html',  RequestContext(request, {}))


# def user_logout(request):
# 	logout(request)
# 	return HttpResponseRedirect('/hb/user_login')



# def user_entry(request):
# 	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
# 		print "chala"
# 		if request.method == 'POST':
# 			user_data = (request.POST)
# 			# errors = validate_user_entry(user_data)
# 			# print errors
# 			if True:
# 				un = user_data['username']
# 				ps = user_data['password']
# 				email = user_data['email']

# 				user = User.objects.create_user(username=un,
# 	                                 email=email,
# 	                                 password=ps)

# 				# user.save()
# 				user_model = models.Users()

# 				# user_model.username = un
# 				# user_model.password = ps
# 				# user_model.email = email
# 				# user_model.set_password(user_model.password)

# 				user_model.user = user
				
# 				user_model.user_type = user_data['user_type']
				
# 				if user_data['user_type'] == 'ship':
# 					ship = models.Ship.objects.filter(id = user_data['obj_id'])[0]
# 					user_model.ship = ship

# 				elif user_data['user_type'] == 'charterer':
# 					charterer = models.Charterer.objects.filter(id = user_data['obj_id'])[0]
# 					user_model.charterer = charterer

# 				elif user_data['user_type'] == 'receiver':
# 					receiver = models.Receiver.objects.filter(id = user_data['obj_id'])[0]
# 					user_model.receiver = receiver

# 				elif user_data['user_type'] == 'client':
# 					client = models.Client.objects.filter(id = user_data['obj_id'])[0]
# 					user_model.client = client
# 				elif user_data['user_type']=='pool':
# 					pool=models.Pool.objects.filter(id=user_data['obj_id'])[0]
# 					user_model.pool=pool
# 				else:
# 					voyage_manager = models.Voyage_Manager.objects.filter(id = user_data['obj_id'])[0]
# 					user_model.voyage_manager = voyage_manager
				
				
# 				user_model.save()

# 				return HttpResponse(json.dumps('done'))

# 			else:
# 				return HttpResponse(errors)

# 		else:
# 			return render( request, 'data_entry_forms/data_entry_users.html', {})
# 	else:
# 		print "nahi cghjkhjkhjkhkjhj"
# 	return HttpResponseRedirect('/vast/user_login')

# def validate_user_entry(user_data):
# 	errors = []
# 	if not user_data['user_type']:
# 		errors.append("Enter user type.")

# 	if not user_data['ship_id'] and not user_data['voyage_manager_id'] and not user_data['pool_id'] and not user_data['charterer_id'] and not user_data['reciever_id'] and not user_data['client_id']:
# 		errors.append("Enter at least one of the type of the ids.")

# 	if not user_data['first_name']:
# 		errors.append("Enter User first name.")

# 	if not user_data['last_name']:
# 		errors.append("Enter User last name.")

# 	if not user_data['email']:
# 		errors.append("Enter User email.")

# 	if not user_data['username']:
# 		errors.append("Enter username.")

def usertype_selecthandler(request):
	# if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
	
	if True:
		data=json.loads(request.GET['client_type'])
		
		if data=='1':
			list2=list(models.Client.objects.values_list('id','client_name').all())
		elif data=='2':
			list2=list(models.Pool.objects.values_list('id','pool_name').all())
		elif data=='3':
			list2=list(models.Voyage_Manager.objects.values_list('id','vm_name').all())
		elif data=='4':
			list2=list(models.Ship.objects.values_list('id','ship_name').all())
		# elif data=='5':
		# 	list2=list(models.Charterer.objects.values_list('id','charterer_name').all())
		# elif data=='6':
		# 	list2=list(models.Receiver.objects.values_list('id','receiver_name').all())
		resp_data={}
		resp_data['list']=list2
		resp_data['type']=data
		list2=json.dumps(resp_data)
		return HttpResponse(list2)
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/home')
	else:
		return HttpResponseRedirect('/champ/user_login')

def save_user(request):
	# if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':	
	if True:
		user_type=request.GET['client_type']
		client_name=request.GET['client_name']
		user_name=request.GET['user_name']
		password=request.GET['password']
		#
		user_model=models.Users()
		user_model.user_name=json.loads(user_name)
		user_model.password=json.loads(password)
		#
		if user_type=='1':
			user_model.client=models.Client.objects.filter(id=json.loads(client_name))
			user_model.ship=''
			user_model.voyage_manager=''
			user_model.pool=''
		elif user_type=='2':
			user_model.client=''
			user_model.ship=''
			user_model.voyage_manager=''
			user_model.pool=models.Pool.objects.filter(id=json.loads(client_name))
		elif user_type=='3':
			user_model.client=''
			user_model.ship=''
			user_model.voyage_manager=models.Voyage_Manager.objects.filter(id=json.loads(client_name))
			user_model.pool=''
		elif user_type=='4':
			user_model.client=''
			user_model.ship=models.Ship.objects.filter(id=json.loads(client_name))
			user_model.voyage_manager=''
			user_model.pool=''
		user_model.save()
		return HttpResponse(json.dumps('done'))

	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/home')
	else:
		return HttpResponseRedirect('/champ/user_login')