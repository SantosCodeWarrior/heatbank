from django.shortcuts import render
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
import decimal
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
from hb import check_user_type

#####################################################################################

warnings.filterwarnings("ignore")

def view_chp_base(request):
	if check_user_type.check_valid(request.user):
		ship_array = models.Ship.objects.all()
		ship_list  = []

		for s in ship_array:
			ship_list.append({
				'id'          : s.id,
				'ship_name'   : s.ship_name,
				'pool_name'   : s.pool.pool_name,
				'client_name' : s.pool.client.client_name
				})
		
		return render_to_response('data_display/view_chp_base.html',{'ship_list':ship_list})
	else:
		return HttpResponseRedirect('/hb/user_login')


def get_chp_details(request):
	plan 		 		= []
	voy_id 	 	 		= request.GET['voy_id']
	#voy_id 				= request.GET['id']
	voyage 				= models.Voyage.objects.filter( id = voy_id )
	last_chp_date      	= models.InitialReport.objects.filter(voyage = voyage ).order_by('-chp_end_date')[0].chp_end_date
	latest_update_date 	= models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=last_chp_date ).order_by('-update_date')[0].update_date
	chp 				= models.CargoHeatingPlan.objects.filter(voyage = voyage,update_date__gte=latest_update_date).exclude(total_foc=None).order_by('date').select_related('cargo')	
	forAdditionalFOC	= models.CargoHeatingPlan.objects.filter(voyage = voyage, date__gt=last_chp_date).order_by('date').select_related('cargo')
	IR 					= models.InitialReport.objects.filter(voyage = voyage)[0]
	counter 		    = -1
	chp_data 		    = []
	grade_data 		    = []
	prev_date 		    = chp[0].date
	prev_cargo_no 	    = []
	x 					= 0
	extrafoc  			= []

	ir_details 			= models.InitialReport.objects.filter(voyage = voyage).order_by('cargo_grade_no')
	ir_list 			= []
	for c in ir_details:
		try:
			f_etb_load_port  = (c.etb_load_port).strftime('%d-%b-%Y')
		except:
			f_etb_load_port = ''


		try:
			f_etd_load_port  = (c.etd_load_port).strftime('%d-%b-%Y')
		except:
			f_etd_load_port  = ""	
		try:
			f_eta_disch_port = (c.eta_discharge_port).strftime('%d-%b-%Y')
		except:
			f_eta_disch_port = ""	
		try:
			f_etd_disch_port = (c.etd_discharge_port).strftime('%d-%b-%Y')
		except:
			f_etd_disch_port = ""	

		f_chp_start_date = (c.chp_start_date).strftime('%d-%b-%Y')
		f_chp_end_date   = (c.chp_end_date).strftime('%d-%b-%Y')
		#print '--------',f_etb_load_port
		if c.specific_gravity!=None:
			sg = c.specific_gravity
		else:
			sg = ''

		if c.melting_point!=None:
			mp = c.melting_point
		else:
			mp = ''


		ir_list.append({
			'cargo_grade_no' 		: c.cargo_grade_no,
			'cargo_grade_name' 		: c.cargo_grade.cargo_grade_name,
			#'pour_point' 			: find_cargo_props(c.cargo_grade)['pour_point'],
			#'cloud_point' 			: find_cargo_props(c.cargo_grade)['cloud_point'],
			'specific_gravity' 		: sg, #c.specific_gravity,#find_cargo_props(ir.cargo_grade)['specific_gravity'],
			'etb_load_port' 		: str(f_etb_load_port),
			'etd_load_port' 		: str(f_etd_load_port),
			'eta_discharge_port' 	: str(f_eta_disch_port),
			'etd_discharge_port' 	: str(f_etd_disch_port),
			#'load_port' 			: find_port(c.load_port, ''),
			#'discharge_port' 		: find_port(c.discharge_port, ''),
			'quantity' 				: c.quantity,
			#'load_temp' 			: find_load_discharge_temp(c)['load_temp'],
			#'discharge_temp' 		: find_load_discharge_temp(c)['discharge_temp'],
			'transit_temp_lb' 		: c.transit_temp_lb,
			'transit_temp_ub' 		: c.transit_temp_ub,
			'cargo_grade_no' 		: c.cargo_grade_no,
			'load_temp_txt' 		: c.load_temp_txt,
			'discharge_temp_txt' 	: c.discharge_temp_txt,
			'transit_temp_txt'		: str(c.transit_temp_txt),
			'quantity_txt' 			: c.quantity_txt,					
			'laden_leg_distance' 	: c.laden_leg_distance,
			'loading_port'			: c.loading_port,
			'discharging_port'		: c.discharging_port,
			'trans_temp' 			: c.trans_temp,
			'p_pt' 					: c.pour_point,
			'melting_point'			: mp, #c.melting_point,
			'chp_start' 			: str(f_chp_start_date),
			'chp_end'				: str(f_chp_end_date),
			
			})
		
		
	ss = 0
	for ch in chp:
		if ch.cargo.cargo_grade_no not in prev_cargo_no:
			if ch.condensate_temp:
				cond_temp = ch.condensate_temp
			else:
				cond_temp = 0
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
				'condensate_temp' 		: cond_temp,
				})

		if ch.date != prev_date or counter == -1:
			ss+=ch.total_foc
			chp_data.append({
				'date' 				: str(ch.date)[0:10],
				'cargo_qty' 		: ch.cargo_qty,
				'condensate_temp' 	: ch.condensate_temp,
				'heat_from' 		: ch.heat_from,
				'heat_to' 			: ch.heat_to,
				'boiler_load' 		: ch.boiler_load,
				'boiler_eff' 		: ch.boiler_eff,
				'heating_hours' 	: ch.heating_hours,
				'grade_temp' 		: {ch.cargo.cargo_grade_no : ch.temperature},
				'foc' 				: {ch.cargo.cargo_grade_no : ch.foc},
				'cond_temp' 		: {ch.cargo.cargo_grade_no : ch.condensate_temp},
				'total_foc' 		: ch.total_foc,
				'power_pack' 		: ch.power_pack,

				})
			counter += 1
		else:
			chp_data[counter]['grade_temp'][ch.cargo.cargo_grade_no] = ch.temperature
			chp_data[counter]['foc'][ch.cargo.cargo_grade_no] = ch.foc
			chp_data[counter]['cond_temp'][ch.cargo.cargo_grade_no] = ch.condensate_temp
			#print '-----------',chp_data[counter]['grade_temp'][ch.cargo.cargo_grade_no]

		#print '--------',chp_data[counter]['grade_temp'][ch.cargo.cargo_grade_no]		
		prev_date = ch.date	


	context = {
		'grade_data' : grade_data,
		'chp_data'   : chp_data,
	}

	#print '-------',grade_data,'----',chp_data

	return HttpResponse(json.dumps(context))