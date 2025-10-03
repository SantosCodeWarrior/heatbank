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
from dateutil.relativedelta import relativedelta


def report(request):
	if request.user.is_authenticated():
		user       	  = models.Users.objects.filter(user=request.user)[0]
		user_type  	  = user.user_type
		vm_id      	  = user.voyage_manager_id
		shp_id     	  = user.ship_id
		cl_id      	  = user.client_id
		pool_id    	  = user.pool_id
		rpt 		  = request.GET['rpt']

		context={
		'cl_id'     : cl_id,
		'pool_id'   : pool_id,
		'vm_id'     : vm_id,
		'user_type' : user_type,
		}
		if rpt=="1":
			return render_to_response('champ/data_display/report.html',context)
		elif rpt=="2":
			return render_to_response('champ/data_display/report2.html',context)
		elif rpt=="3":
			return render_to_response('champ/data_display/report3.html',context)
	else:
		return HttpResponseRedirect('/champ/user_login')

def summary_details(request):
	n      		  = request.GET['time']
	client 		  = request.GET['client']
	pool_id		  = request.GET['pool']
	user_type     = request.GET['user_type']
	vm_id 		  = request.GET['vm_id']
	current_date  = datetime.now().date()
	month1        = datetime.strptime(str(current_date), "%Y-%m-%d").strftime('%m')
	year          = datetime.strptime(str(current_date), "%Y-%m-%d").strftime('%Y')
	time_range    = n
	month_trial   = time_range
	if month_trial=='03':
		month_first = '01'
		month_last  = '03'
	elif month_trial=='06':
		month_first = '04'
		month_last  = '06'
	elif month_trial=='09':
		month_first = '07'
		month_last  = '09'
	elif month_trial=='12':
		month_first = '01'
		month_last  = '12'
	eeoi_array    = []
	month_array   = []

	s_no 		  = 1
	for i in range(int(month_first),int(month_last)+1):
		monthDict   = {1:'Jan', 2:'Feb', 3:'Mar', 4:'Apr', 5:'May', 6:'Jun', 7:'Jul', 8:'Aug', 9:'Sep', 10:'Oct', 11:'Nov', 12:'Dec'}
		monthIndex  = i
		month_name  = monthDict[monthIndex]
		month_array.append({
			'month_name' : month_name,
			})

		cursor  	= connection.cursor()
		if user_type=='pool':
			QryCttq  = "SELECT SUM(ee.actual_total),sum(ee.proj_total),sum(ee.bench_total),ee.total_pi,sh.ship_name,vg.voyage_no,DATE_FORMAT(vg.max_etd_discharge,'%b') from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(i)+"' and month(vg.max_etd_discharge)<='"+str(i)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and sh.pool_id='"+str(pool_id)+"' and vg.cancel_voyage is null group by ee.voyage_id"
		elif user_type=='client':
			QryCttq  = "SELECT SUM(ee.actual_total),sum(ee.proj_total),sum(ee.bench_total),ee.total_pi,sh.ship_name,vg.voyage_no,DATE_FORMAT(vg.max_etd_discharge,'%b') from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(i)+"' and month(vg.max_etd_discharge)<='"+str(i)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and cl.id='"+str(client)+"' and vg.cancel_voyage is null group by ee.voyage_id"
		elif user_type=='voyage_manager':
			QryCttq  = "SELECT SUM(ee.actual_total),sum(ee.proj_total),sum(ee.bench_total),ee.total_pi,sh.ship_name,vg.voyage_no,DATE_FORMAT(vg.max_etd_discharge,'%b') from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(i)+"' and month(vg.max_etd_discharge)<='"+str(i)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and vg.voyage_manager_id='"+str(vm_id)+"' and vg.cancel_voyage is null group by ee.voyage_id"

		cursor.execute(QryCttq)
		eeoi_details  = cursor.fetchall()
		date_det 	  = []
		for ct in eeoi_details:
			#try:
			act_per_width  = round((ct[0]/100*10),0)
			proj_per_width = round((ct[1]/100*10),0)
			bnch_per_width = round((ct[2]/100*10),0)
			pi_per_width   = round((ct[3]/100*100+10),0)
			actual_total   = round(ct[0],1)
			proj_total     = round(ct[1],1)
			bench_total    = round(ct[2],1)
			pi_total       = round(ct[3],1)
			if ct[1]:
				variance       = (ct[0]-ct[1])/(ct[1])
				per_variance   = round(variance*100,2)
				vari_per_width = round(per_variance/100*50,0)
			month 		   = ct[6]
			# except:
			# 	variance       = 0
			# 	per_variance   = 0
			# 	actual_total   = 0
			# 	proj_total     = 0
			# 	bench_total    = 0
			# 	pi_total       = 0
			# 	per_width      = 0
			# 	act_per_width  = 0
			# 	proj_per_width = 0
			# 	bnch_per_width = 0
			# 	pi_per_width   = 0
			# 	vari_per_width = 0
			# 	month 		   = ''


			eeoi_array.append({
				'actual_total'   : actual_total,
				'proj_total'     : proj_total,
				'bench_total'    : bench_total,
				'per_variance'   : per_variance,
				'pi_total'       : pi_total,
				'act_per_width'  : act_per_width,
				'proj_per_width' : proj_per_width,
				'bnch_per_width' : bnch_per_width,
				'pi_per_width'   : pi_per_width,
				'vari_per_width' : vari_per_width,
				'month' 		 : month,
				'ship_name'      : ct[4],
				'voyage_no'      : ct[5],
				's_no'  	     : s_no,
				})
			s_no+=1

	context={
	'eeoi_array'  : eeoi_array,
	'month_array' : month_array,
	}
	return HttpResponse(json.dumps(context))


def quarterwise_report_details(request):
	qr   		  = request.GET['qr']
	user_type     = request.GET['user_type']
	vm_id    	  = request.GET['vm_id']
	cl_id    	  = request.GET['cl_id']
	pool_id    	  = request.GET['pool_id']
	current_date  = datetime.now().date()
	month1        = datetime.strptime(str(current_date), "%Y-%m-%d").strftime('%m')
	year          = datetime.strptime(str(current_date), "%Y-%m-%d").strftime('%Y')
	if user_type=='client':
		time_status    = models.report_heading.objects.filter(client_id=cl_id).first()
	elif user_type=='voyage_manager':
		vm_details  = models.Voyage_Manager.objects.filter(id=vm_id).first()
 		cl_idd  	= vm_details.client.id
		time_status = models.report_heading.objects.filter(client_id=cl_idd).first()
	head1 		   = ''
	head2 		   = ''
	head3 		   = ''
	head4 		   = ''
	head5 		   = ''
	foreword       = None
	going_forward  = None
	comparison     = None
	perform  	   = None
	bunker_rate	   = 0
	net_saving_usd = 0
	if qr=='Q1':
		time_range = '03'
	elif qr=='Q2':
		time_range = '06'
	elif qr=='Q3':
		time_range = '09'
	elif qr=='Annual':
		time_range = '12'
	#time_status.timex
	month_trial   = time_range #'03','06','09', Annual Report
	if month_trial=='03':
		monthfirst = '01'
		monthlast  = month_trial
		head_tag   = '1-'+str(year)
		hcaption   = 'QUARTERLY REPORT'
	if month_trial=='06':
		monthfirst = '04'
		monthlast  = month_trial
		head_tag   = '2-'+str(year)
		hcaption    = 'QUARTERLY REPORT'
	if month_trial=='09':
		monthfirst = '07'
		monthlast  = month_trial
		head_tag   = '3-'+str(year)
		hcaption   = 'QUARTERLY REPORT'
	if month_trial=='12':
		monthfirst = '01'
		monthlast  = month_trial
		head_tag   = '12-'+str(year)
		hcaption   = 'Annual REPORT'

	sum_qty                 = 0
	tag                     = 0
	caption                 = 0
	clients                 = 0
	heading                 = 0
	cl_name                 = 0
	tot_save                = 0
	sum_cons                = 0
	sum_act                 = 0
	sum_proj                = 0
	sum_no                  = 0
	sum_raise               = 0
	sum_act_main            = 0
	tot_save1               = 0
	monthly                 = []
	compare_array           = []
	var                     = 0
	sum_pi                  = 0
	sum_day                 = 0
	sum_no1                 = 0
	sum_act1                = 0
	sum_proj1               = 0
	sum_cons1               = 0
	prev_year               = 0
	n                       = 0
	mt_per_day              = 0
	avg_load_temp           = 0
	avg_disch_temp          = 0
	sum_of_variace          = 0
	avg_of_pi               = 0
	sum_cox                 = 0
	sum_sox                 = 0
	sum_nox                 = 0
	counter_for_quarterly   = 0
	total_distance          = 0
	counters                = 0
	logo                    = ''
	wind_temp               = 0
	carbon_footprint        = 0
	amb_temp                = 0
	deck_temp               = 0
	avg_pi                  = 0
	variance                = 0
	cox                     = 0
	nox                     = 0
	sox                     = 0
	view_single_cox         = 0
	view_single_sox         = 0
	view_single_nox         = 0
	width                   = 0
	height                  = 0
	total_fuel              = 0
	head                    = ''
	sum_saving_usd          = 0
	ct1 					= 0
	b_rate 		   			= 0
	net_rate 	   			= 0
	sum_avg_pi 				= 0

	if time_range=='03':
		_range = '01'
		start_date = str(year)+'-'+'01-01'
		end_date   = str(year)+'-'+'03-31'
	elif time_range=='06':
		_range = '04'
		start_date = str(year)+'-'+'04-01'
		end_date   = str(year)+'-'+'06-30'
	elif time_range=='09':
		_range = '07'
		start_date = str(year)+'-'+'07-01'
		end_date   = str(year)+'-'+'09-30'

	if month_trial>=_range and month_trial<=time_range:
		if user_type== 'pool':
			client_details = models.Ship.objects.filter(pool_id=pool_id).first()
		elif user_type == 'client':
			client_details = models.Client.objects.filter(id=cl_id).first()
		elif user_type == 'voyage_manager':
			client_details = models.Voyage_Manager.objects.filter(id=vm_id).first()


		tag            = head_tag  # '1-'+str(year)
		caption        = hcaption  # 'QUARTERLY REPORT'
		if user_type == 'pool':
			clients    = client_details.pool.pool_name
			client     = pool_id
			cl_name    = client_details.pool.pool_name
		elif user_type == 'client':
			clients    = client_details.client_name
			client     = cl_id
			cl_name    = client_details.client_name
		elif user_type == 'voyage_manager':
			clients    = client_details.vm_name
			client     = vm_id
			cl_name    = client_details.vm_name

		month_first    = monthfirst
		month_last     = monthlast
		if monthlast=='03':
			heading = 'first '
		elif monthlast =='06':
			heading = 'second '
		elif monthlast == '09':
			heading = 'third '

		tot_save       = 0
		sum_cons       = 0
		sum_act        = 0
		sum_proj       = 0
		sum_no         = 0
		sum_raise      = 0
		sum_act_main   = 0
		sum_qty        = 0
		mt_day         = 0
		sum_act_mt     = 0
		sum_day        = 0
		sum_lt         = 0
		sum_dt         = 0
		sum_eeoi       = 0
		#########################
		sum_act1       = 0
		sum_proj1      = 0
		sum_no1        = 0
		sum_act_main1  = 0
		sum_qty1       = 0
		sum_day1       = 0
		sum_cons1      = 0
		sum_single_cox = 0
		sum_single_sox = 0
		sum_single_nox = 0
		fuel   		   = 0
		b_rate 		   = 0
		net_rate 	   = 0
		total_avg_pi   = 0
		total_cout_pi  = 0
		#########################
		if time_range=='03':
			month_first_date = '01'
			month_last_date  = '03'
		elif time_range=='06':
			month_first_date = '04'
			month_last_date  = '06'
		elif time_range=='09':
			month_first_date = '07'
			month_last_date  = '09'
		elif time_range=='12':
			month_first_date = '01'
			month_last_date  = '12'

		for n in range(int(month_first_date),int(month_last_date)+1):
			cursor     = connection.cursor()
			if user_type=='pool':
				QryCt 	   = "SELECT sum(ir.quantity),count(ee.total_pi),sum(ee.actual_total),sum(ee.proj_total),sum(ee.actual_to_maintain), max(ir.laden_leg_distance) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and sh.pool_id='"+str(pool_id)+"' and vg.cancel_voyage is null group by ee.voyage_id"
			elif user_type=='client':
				QryCt 	   = "SELECT sum(ir.quantity),count(ee.total_pi),sum(ee.actual_total),sum(ee.proj_total),sum(ee.actual_to_maintain), max(ir.laden_leg_distance) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and cl.id='"+str(client)+"' and vg.cancel_voyage is null group by ee.voyage_id"
			elif user_type=='voyage_manager':
				QryCt 	   = "SELECT sum(ir.quantity),count(ee.total_pi),sum(ee.actual_total),sum(ee.proj_total),sum(ee.actual_to_maintain), max(ir.laden_leg_distance) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and vg.voyage_manager_id='"+str(vm_id)+"' and vg.cancel_voyage is null group by ee.voyage_id"

			#print QryCt
			cursor.execute(QryCt)
			counter    = cursor.fetchall()
			qty        = 0
			total_ship = 0
			act        = 0
			proj       = 0
			act_main   = 0
			distance   = 0
			for v in counter:
				qty+=v[0]
				act+=v[2]
				proj+=v[3]
				act_main+=v[4]
				if v[5]:
					distance+=v[5]
				if v[5]:
					single_eeoi = (v[2]/(v[5]*v[0]))
					single_cox  = (100-(single_eeoi)*3.11*1000000*7)
					single_sox  = (100-(single_eeoi)*0.057*1000000*500)
					single_nox  = (100-(single_eeoi)*0.02*1000000*250)
					if single_cox>0 or single_sox>0 or single_nox>0:
						sum_single_cox+=single_cox
						sum_single_sox+=single_sox
						sum_single_nox+=single_nox
						counters+=1
				if v[1]>0:
					sh=v[1]
					total_ship+=1
			no_of_voyages = total_ship
			sum_act+=act
			sum_proj+=proj
			sum_no+=no_of_voyages
			sum_act_main+=act_main
			sum_qty+=qty



			total_distance+= distance
			try:
				total_eeoi = (act)/(distance*qty)
			except:
				pass

			try:
				if user_type == 'pool':
					Qry        = "SELECT AVG(ir.trans_temp),AVG(ir.load_temp),AVG(ir.discharge_temp) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and sh.pool_id='"+str(pool_id)+"' and ir.trans_temp<>'' and ir.discharge_temp<>'' and ir.load_temp<>'' and vg.cancel_voyage is null"
				elif user_type == 'client':
					Qry        = "SELECT AVG(ir.trans_temp),AVG(ir.load_temp),AVG(ir.discharge_temp) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and cl.id='"+str(client)+"' and ir.trans_temp<>'' and ir.discharge_temp<>'' and ir.load_temp<>'' and vg.cancel_voyage is null"
				elif user_type == 'voyage_manager':
					Qry        = "SELECT AVG(ir.trans_temp),AVG(ir.load_temp),AVG(ir.discharge_temp) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and vg.voyage_manager_id='"+str(vm_id)+"' and ir.trans_temp<>'' and ir.discharge_temp<>'' and ir.load_temp<>'' and vg.cancel_voyage is null"
				cursor.execute(Qry)
				tt         = cursor.fetchall()
				load_temp  = tt[0][1]
				trans_temp = tt[0][0]
				disch_temp = tt[0][2]
				sum_lt+=load_temp
				sum_dt+=disch_temp
			except:
				pass

			cursor         = connection.cursor()
			if user_type=='pool':
				QryCtt     = "SELECT sum((ee.no_of_day))/count(ee.no_of_day),(sum(ee.no_of_day))/count(ee.no_of_day)*(vg.total_bench),(sum(ee.bench_to_maintain)),vg.avg_maintain,(sum(ee.bench_to_raise)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and sh.pool_id='"+str(pool_id)+"' and vg.cancel_voyage is null group by ee.voyage_id"
			elif user_type=='client':
				QryCtt     = "SELECT sum((ee.no_of_day))/count(ee.no_of_day),(sum(ee.no_of_day))/count(ee.no_of_day)*(vg.total_bench),(sum(ee.bench_to_maintain)),vg.avg_maintain,(sum(ee.bench_to_raise)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and cl.id='"+str(client)+"' and vg.cancel_voyage is null group by ee.voyage_id"
			elif user_type=='voyage_manager':
				QryCtt     = "SELECT sum((ee.no_of_day))/count(ee.no_of_day),(sum(ee.no_of_day))/count(ee.no_of_day)*(vg.total_bench),(sum(ee.bench_to_maintain)),vg.avg_maintain,(sum(ee.bench_to_raise)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and vg.voyage_manager_id='"+str(vm_id)+"' and vg.cancel_voyage is null group by ee.voyage_id"

			cursor.execute(QryCtt)
			counter    = cursor.fetchall()
			sum_of_day = 0
			maintain1  = 0
			maintain   = 0
			main1 	   = 0
			main2 	   = 0
			z1    	   = 0
			zz    	   = 0
			bench_array = []

			for xz in counter:
				sum_of_day+=xz[0]
				if xz[3]=='MUL':
					maintain1+=xz[2]
					main1=xz[2]
					# print '_____ML',main1
					ac = main1+xz[4]
					z1+=ac
				if xz[3]=='AVG':
					maintain+=xz[1]
					main2=xz[1]
					# print '_____AV',main2
					ac1 = main2+xz[4]
					zz+=ac1

			bench_total_cons = zz+z1
			if sum_of_day:
				avg_bench = (maintain+maintain1)/sum_of_day
				sum_day+=sum_of_day

			tot_cons = bench_total_cons
			sum_cons+=tot_cons

			try:
				if user_type=='pool':
					Qry2     = "SELECT (SUM(ee.actual_to_maintain)),(sum(ee.proj_projected)),(SUM(ee.bench_to_maintain)),(SUM(vg.total_bench)),(SUM(ee.bench_to_raise)),(SUM(ee.eeoi)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and sh.pool_id='"+str(pool_id)+"' and vg.cancel_voyage is null"
				elif user_type=='client':
					Qry2     = "SELECT (SUM(ee.actual_to_maintain)),(sum(ee.proj_projected)),(SUM(ee.bench_to_maintain)),(SUM(vg.total_bench)),(SUM(ee.bench_to_raise)),(SUM(ee.eeoi)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and cl.id='"+str(client)+"' and vg.cancel_voyage is null"
				elif user_type=='voyage_manager':
					Qry2     = "SELECT (SUM(ee.actual_to_maintain)),(sum(ee.proj_projected)),(SUM(ee.bench_to_maintain)),(SUM(vg.total_bench)),(SUM(ee.bench_to_raise)),(SUM(ee.eeoi)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and vg.voyage_manager_id='"+str(vm_id)+"' and vg.cancel_voyage is null"

				cursor   = connection.cursor()
				cursor.execute(Qry2)
				tt2      = cursor.fetchall()
				if sum_of_day:
					act_mt  = tt2[0][0]/sum_of_day
					proj_mt = tt2[0][1]/sum_of_day

				fo_cons_raise = tt2[0][4]
				sum_raise+=fo_cons_raise
			except:
				pass
			#####################################
			cursor   = connection.cursor()
			if user_type=='pool':
				QryCtw   = "SELECT sum((ee.no_of_day))/count(ee.no_of_day) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and sh.pool_id='"+str(pool_id)+"' and ee.no_of_day<>'0'and ee.no_of_day is not null and vg.cancel_voyage is null group by ee.voyage_id"
			elif user_type=='client':
				QryCtw   = "SELECT sum((ee.no_of_day))/count(ee.no_of_day) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and cl.id='"+str(client)+"' and ee.no_of_day<>'0'and ee.no_of_day is not null and vg.cancel_voyage is null group by ee.voyage_id"
			elif user_type=='voyage_manager':
				QryCtw   = "SELECT sum((ee.no_of_day))/count(ee.no_of_day) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and vg.voyage_manager_id='"+str(vm_id)+"' and ee.no_of_day<>'0'and ee.no_of_day is not null and vg.cancel_voyage is null group by ee.voyage_id"

			cursor.execute(QryCtw)
			counterx = cursor.fetchall()
			sumofday = 0
			for xxz in counterx:
				sumofday+=xxz[0]
			counter_for_calc = sumofday

			cursor = connection.cursor()
			if user_type=='pool':
				Qr11   = "SELECT (sum(ee.amb_temp)),(sum(ee.wind_temp)),(sum(ee.deck_wetness)),(sum(ee.total_pi)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and sh.pool_id='"+str(pool_id)+"' and (ee.amb_temp is not null or ee.wind_temp is not null or ee.deck_wetness is not null) and vg.cancel_voyage is null and vg.pv_complete_date is not null group by ee.voyage_id "
			elif user_type=='client':
				Qr11   = "SELECT (sum(ee.amb_temp)),(sum(ee.wind_temp)),(sum(ee.deck_wetness)),(sum(ee.total_pi)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and cl.id='"+str(client)+"' and (ee.amb_temp is not null or ee.wind_temp is not null or ee.deck_wetness is not null) and vg.cancel_voyage is null and vg.pv_complete_date is not null group by ee.voyage_id "
			elif user_type=='voyage_manager':
				Qr11   = "SELECT (sum(ee.amb_temp)),(sum(ee.wind_temp)),(sum(ee.deck_wetness)),(sum(ee.total_pi)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and vg.voyage_manager_id='"+str(vm_id)+"' and (ee.amb_temp is not null or ee.wind_temp is not null or ee.deck_wetness is not null) and vg.cancel_voyage is null and vg.pv_complete_date is not null group by ee.voyage_id "

			cursor.execute(Qr11)
			ty     = cursor.fetchall()
			indx   = 0
			amb    = 0
			wind   = 0
			deck   = 0
			ca     = 0
			cw     = 0
			cd     = 0
			pi     = 0
			for cx in ty:
				if cx[0]>0:
					amb+=cx[0]
					ca+=1
				if cx[1]>0:
					wind+=cx[1]
					cw+=1
				if cx[2]>0:
					deck+=cx[2]
					cd+=1
				if cx[3]>0:
					indx+=cx[3]
					pi+=1
			counter_for_amb  = ca
			counter_for_wind = cw
			counter_for_deck = cd
			counter_for_pi   = pi
			if counter_for_amb:
				amb_temp = amb/counter_for_amb
			if counter_for_wind:
				wind_temp = wind/counter_for_wind
			if counter_for_deck:
				deck_temp = deck/counter_for_deck
			if counter_for_pi:
				avg_pi =  indx/counter_for_pi
			net_saving = (tot_cons-act)
			tot_save+=net_saving
			if net_saving:
				avg_pii = avg_pi
				sum_avg_pi+=avg_pi
			else:
				avg_pii = 0
				sum_avg_pi = 0


			############### Comparison Yearly #####################
			prev_year = (int(year) -1)
			cursor     = connection.cursor()
			if user_type=='pool':
				QryCt      = "SELECT sum(ir.quantity),count(ee.total_pi),sum(ee.actual_total),sum(ee.proj_total),sum(ee.actual_to_maintain),ee.total_pi from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(prev_year)+"' and sh.pool_id='"+str(pool_id)+"' and vg.cancel_voyage is null group by ee.voyage_id"
			elif user_type=='client':
				QryCt      = "SELECT sum(ir.quantity),count(ee.total_pi),sum(ee.actual_total),sum(ee.proj_total),sum(ee.actual_to_maintain),ee.total_pi from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(prev_year)+"' and cl.id='"+str(client)+"' and vg.cancel_voyage is null group by ee.voyage_id"
			elif user_type=='voyage_manager':
				QryCt      = "SELECT sum(ir.quantity),count(ee.total_pi),sum(ee.actual_total),sum(ee.proj_total),sum(ee.actual_to_maintain),ee.total_pi from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(prev_year)+"' and vg.voyage_manager_id='"+str(vm_id)+"' and vg.cancel_voyage is null group by ee.voyage_id"

			cursor.execute(QryCt)
			counter     = cursor.fetchall()
			qty1        = 0
			total_ship1 = 0
			act1        = 0
			proj1       = 0
			act_main1   = 0
			pi 			= 0
			ct 			= 0
			for v in counter:
				ct+=v[1]
				pi+=v[5]
				qty1+=v[0]
				act1+=v[2]
				proj1+=v[3]
				act_main1+=v[4]
				if v[1]>0:
					sh=v[1]
					total_ship1+=1
			no_of_voyages1 = total_ship1
			sum_act1+=act1
			sum_proj1+=proj1
			sum_no1+=no_of_voyages1
			sum_act_main1+=act_main1
			sum_qty1+=qty1
			total_cout_pi+=ct
			total_avg_pi+=pi

			cursor      = connection.cursor()
			if user_type=='pool':
				QryCttq     = "SELECT sum((ee.no_of_day))/count(ee.no_of_day),(sum(ee.no_of_day))/count(ee.no_of_day)*(vg.total_bench),(sum(ee.bench_to_maintain)),vg.avg_maintain,(sum(ee.bench_to_raise)),ee.total_pi from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(prev_year)+"' and sh.pool_id='"+str(pool_id)+"' and ee.no_of_day<>'0'and ee.no_of_day is not null and vg.cancel_voyage is null group by ee.voyage_id"
			elif user_type=='client':
				QryCttq     = "SELECT sum((ee.no_of_day))/count(ee.no_of_day),(sum(ee.no_of_day))/count(ee.no_of_day)*(vg.total_bench),(sum(ee.bench_to_maintain)),vg.avg_maintain,(sum(ee.bench_to_raise)),ee.total_pi from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(prev_year)+"' and cl.id='"+str(client)+"' and ee.no_of_day<>'0'and ee.no_of_day is not null and vg.cancel_voyage is null group by ee.voyage_id"
			elif user_type=='voyage_manager':
				QryCttq     = "SELECT sum((ee.no_of_day))/count(ee.no_of_day),(sum(ee.no_of_day))/count(ee.no_of_day)*(vg.total_bench),(sum(ee.bench_to_maintain)),vg.avg_maintain,(sum(ee.bench_to_raise)),ee.total_pi from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(prev_year)+"' and vg.voyage_manager_id='"+str(vm_id)+"' and ee.no_of_day<>'0'and ee.no_of_day is not null and vg.cancel_voyage is null group by ee.voyage_id"

			cursor.execute(QryCttq)
			counter1    = cursor.fetchall()
			sum_of_day1 = 0
			maintain11  = 0
			maintain2   = 0

			main1 = 0
			main2 = 0
			z12   = 0
			zz2   = 0
			pi 	  = 0
			for xz1 in counter1:
				# if xz1:
				# 	pi+=xz1[5]
				# else:
				# 	pass
				sum_of_day+=xz1[0]
				if xz1[3]=='MUL':
					maintain11+=xz1[2]
					main1=xz1[2]
					#print '_____ML',main1
					ac1 = main1+xz1[4]
					z12+=ac1
				if xz1[3]=='AVG':
					maintain2+=xz1[1]
					main2=xz1[1]
					#print '_____AV',main2
					ac1=main2+xz1[4]
					zz2+=ac1

			bench_total_cons1 = zz2+z12

			if sum_of_day1:
				avg_bench=(maintain2+maintain11)/sum_of_day1
				sum_day1+=sum_of_day1

			tot_cons1=bench_total_cons1
			sum_cons1+=tot_cons1
			net_saving1=(tot_cons1-act1)
			tot_save1+=net_saving1


			monthDict   = {1:'Jan', 2:'Feb', 3:'Mar', 4:'Apr', 5:'May', 6:'Jun', 7:'Jul', 8:'Aug', 9:'Sep', 10:'Oct', 11:'Nov', 12:'Dec'}
			monthIndex  = n
			month_name  = monthDict[monthIndex]
			try:
				variance = ((act-proj)/(proj)*100)
				var+=variance
				sum_pi+=avg_pi
				cox = net_saving*3.11
				sox = net_saving*0.02
				nox = net_saving*0.057
			except:
				pass

			cursor       = connection.cursor()
			if user_type=='pool':
				QryFuel      = "SELECT sum(ee.net_fuel) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(prev_year)+"'"
			elif user_type=='client':
				QryFuel      = "SELECT sum(ee.net_fuel) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(prev_year)+"'"
			elif user_type=='voyage_manager':
				QryFuel      = "SELECT sum(ee.net_fuel) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(prev_year)+"'"

			cursor.execute(QryFuel)
			fuel_details = cursor.fetchall()
			for f in fuel_details:
				fuel+=f[0]
			total_fuel = fuel

			try:
				load_temp       = round(load_temp,1)
				trans_temp      = round(trans_temp,1)
				disch_temp      = round(disch_temp,1)
				fo_cons_raise   = round(fo_cons_raise,1)
			except:
				load_temp       = 0
				trans_temp      = 0
				disch_temp      = 0
				fo_cons_raise   = 0

			cursor       = connection.cursor()
			QryPrice     = "SELECT price FROM hb_bunker_price Where month>='"+str(n)+"' and month<='"+str(n)+"' and year='"+str(year)+"'"
			cursor.execute(QryPrice)
			price_details = cursor.fetchall()
			for p in price_details:
				bunker_rate    = p[0]
				net_saving_usd =(net_saving*p[0])
				sum_saving_usd+=net_saving_usd
			if net_saving:
				br 	= bunker_rate
				b_rate+=br
				net_rate = round(b_rate,1)

			cursor     = connection.cursor()
			if user_type=='pool':
				QCtt	   = "SELECT COUNT(ee.total_pi) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and sh.pool_id='"+str(pool_id)+"' group by ee.voyage_id"
			elif user_type=='client':
				QCtt	   = "SELECT COUNT(ee.total_pi) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and cl.id='"+str(client)+"' group by ee.voyage_id"
			elif user_type=='voyage_manager':
				QCtt	   = "SELECT COUNT(ee.total_pi) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and vg.voyage_manager_id='"+str(vm_id)+"' group by ee.voyage_id"

			cursor.execute(QCtt)
			check_vess = cursor.fetchall()


			try:
				divide_counter = check_vess[0][0]
				ct1+=divide_counter
			except:
				pass

			if net_saving:
				grph_cox = cox
				grph_nox = nox
				grph_sox = sox
				vari     = round(variance,1)
				br 		 = bunker_rate
			else:
				grph_cox = 0
				grph_nox = 0
				grph_sox = 0
				vari     = 0
				br       = 0

			cursor     = connection.cursor()
			if user_type=='pool':
				QryPI      = "SELECT (sum(ee.total_pi)/count(ee.total_pi)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and vg.cancel_voyage is null"
			elif user_type=='client':
				QryPI      = "SELECT (sum(ee.total_pi)/count(ee.total_pi)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and vg.cancel_voyage is null"
			elif user_type=='voyage_manager':
				QryPI      = "SELECT (sum(ee.total_pi)/count(ee.total_pi)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.max_etd_discharge)>='"+str(n)+"' and month(vg.max_etd_discharge)<='"+str(n)+"' and year(vg.max_etd_discharge)='"+str(year)+"' and vg.cancel_voyage is null"

			cursor.execute(QryPI)
			fetch_pi = cursor.fetchall()
			for i in fetch_pi:
				current_avg_pi = i[0]


			monthly.append({
			'total_voyages'  : no_of_voyages,
			'act'            : round(act,1),
			'proj'           : round(proj,1),
			'qty'            : round(qty,1),
			'load_temp'      : load_temp,
			'trans_temp'     : trans_temp,
			'disch_temp'     : disch_temp,
			'amb_temp'       : round(amb_temp,1),
			'wind_temp'      : round(wind_temp,1),
			'deck_temp'      : round(deck_temp,1),
			'avg_pi'         : round(avg_pi,1),
			'tot_cons'       : round(tot_cons,1),
			'fo_cons_raise'  : fo_cons_raise,
			'month_name'     : month_name+' '+ str(year),
			'net_saving'     : round(net_saving,1),
			'variance'       : vari,
			'cox'            : round(cox,1),
			'sox'            : round(sox,1),
			'nox'            : round(nox,1),
			'net_saving_usd' : round(net_saving_usd,1),
			'bunker_rate'    : round(br,1),#round(bunker_rate,1),
			'gph_avg_pii'    : round(avg_pii,1),
			'grph_cox'		 : round(grph_cox,1),
			'grph_nox'		 : round(grph_nox,1),
			'grph_sox'		 : round(grph_sox,1),
			'pie_month'		 : month_name,
			})
	try:
		mt_per_day     = sum_act_main/sum_day
		avg_load_temp  = sum_lt/ct1
		avg_disch_temp = sum_dt/ct1
		sum_of_variace = var/ct1
		avg_of_pi      = sum_pi/ct1
		#compare_total  = total_avg_pi/total_cout_pi
	except:
		pass

	prev_caption_quater = 0
	curr_caption_quater = 0



	try:
		view_single_cox = sum_single_cox/counters
		view_single_sox = sum_single_sox/counters
		view_single_nox = sum_single_nox/counters
	except:
		pass


	carbon_footprint = (total_fuel*3.11)+(total_fuel*0.057) + (total_fuel*0.02)

	if n==3:
		prev_caption_quater   = 'Q1 '+str(prev_year)
		curr_caption_quater   = 'Q1 '+str(year)
		counter_for_quarterly = '1'
		head                  = 'Q1'

	elif n==6:
		prev_caption_quater   = 'Q2 '+str(prev_year)
		curr_caption_quater   = 'Q2 '+str(year)
		counter_for_quarterly = '2'
		head                  = 'Q2'
	elif n==9:
		prev_caption_quater   = 'Q3 '+str(prev_year)
		curr_caption_quater   = 'Q3 '+str(year)
		counter_for_quarterly = '3'
		head                  = 'Q3'

	if head=='Q1':
		caption_prev = '1<sup>st</sup> Quarter ' +str(prev_year)
		caption_curr = '1<sup>st</sup> Quarter ' +str(year)
	elif head=='Q2':
		caption_prev = '2<sup>nd</sup> Quarter ' +str(prev_year)
		caption_curr = '2<sup>nd</sup> Quarter ' +str(year)
	elif head=='Q3':
		caption_prev = '3<sup>rd</sup> Quarter ' +str(prev_year)
		caption_curr = '3<sup>rd</sup> Quarter ' +str(year)

	#compare_prev_year_pi_total = compare_total
	#curr_pi 				   = current_avg_pi
	compare_array.append({
		'sum_no1'        : sum_no1,
		'sum_act1'       : round(sum_act1,1),
		'sum_proj1'      : round(sum_proj1,1),
		'sum_cons1'      : round(sum_cons1,1),
		'tot_save1'      : round(tot_save1,1),
		'sum_no'         : sum_no,
		'sum_act'        : round(sum_act,1),
		'sum_proj'       : round(sum_proj,1),
		'sum_cons'       : round(sum_cons,1),
		'tot_save'       : round(tot_save,1),
		'prev_year'      : prev_year,
		'current_year'   : year,
		'caption_prev'   : caption_prev,
		'caption_curr'   : caption_curr,
		#'comp_pi_total'  : round(compare_prev_year_pi_total,1),
		#'curr_pi' 		 : round(curr_pi,1),
		})

	######### Designing Part ##############################
	if user_type=='pool':
		cl_details = models.Pool.objects.filter(id=pool_id).first()
		img_id =  cl_details.client.id
		if img_id=='30':
			compare_display = 'none'
		else:
			compare_display = ''
	elif user_type=='client':
		img_id = cl_id
		if img_id=='30':
			compare_display = 'none'
		else:
			compare_display = ''

	elif user_type=='voyage_manager':
		cl_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
		img_id =  cl_details.ship.pool.client.id
		if img_id=='30':
			compare_display = 'none'
		else:
			compare_display = ''


	if img_id=='6':
		logo   = '/static/champ_static/logo/navig8.png'
		width  = '180'
		height = '60'

	elif img_id=='1':
		logo   = '/static/champ_static/logo/teekay.png'
		width  = '100'
		height = '60'

	elif img_id=='29':
		logo   = '/static/champ_static/logo/shell.png'
		width  = '130'
		height = '110'

	elif img_id=='7':
		logo   = '/static/champ_static/logo/stenaweco.png'
		width  = '160'
		height = '60'

	elif img_id=='5':
		logo   = '/static/champ_static/logo/stenabulk.png'
		width  = '160'
		height = '60'

	elif img_id=='3':
		logo   = '/static/champ_static/logo/bp.png'
		width  = '140'
		height = '120'

	elif img_id=='8' or pool_id=='59' or pool_id=='60' or pool_id=='61':
		logo   = "/static/champ_static/logo/ultranav.png"
		width  = '165'
		height = '30'

	elif img_id=='9':
		logo   = "/static/champ_static/logo/torm.jpg"
		width  = '105'
		height = '70'

	elif img_id=='30':
		logo   = "/static/champ_static/logo/cargill.png"
		width  = '155'
		height = '40'

	elif img_id=='12':
		logo   = "/static/champ_static/logo/sts.png"
		width  = '145'
		height = '50'


	if user_type=='pool':
		if time_range=='03':
			qr = '03'
		elif time_range=='06':
			qr = '06'
		elif time_range=='09':
			qr = '09'
		details   = models.report_heading.objects.filter(client_id=img_id,pool_id=pool_id,timex=qr).first()
	elif user_type=='client':
		if time_range=='03':
			qr = '03'
		elif time_range=='06':
			qr = '06'
		elif time_range=='09':
			qr = '09'
		details   = models.report_heading.objects.filter(client_id=img_id,timex=qr).first()
	elif user_type=='voyage_manager':
		vm_details = models.Voyage_Manager.objects.filter(id=vm_id).first()
		client_id  = vm_details.client.id
		if time_range=='03':
			qr = '03'
		elif time_range=='06':
			qr = '06'
		elif time_range=='09':
			qr = '09'
		details   = models.report_heading.objects.filter(client_id=client_id,timex=qr).first()
	try:
		if details.head1:
			foreword      = details.head1
		if details.head5:
			going_forward = details.head5
		if details.head4:
			comparison    = details.head4
		if details.head2:
			perform       = details.head2
	except:
		pass

	################# for Ultranav
	if cl_id=='8':
		show_button = 'block'
	else:
		show_button = 'none'

	if user_type=='pool':
		cl_id = pool_id
	elif user_type=='client':
		cl_id = cl_id
	elif user_type=='voyage_manager':
		cl_id = vm_id

	if cl_id=='7':
		target = '25%'
	elif cl_id=='30':
		target = '25%'
	elif cl_id=='60':
		target = '25%'
	else:
		target = '15%'

	if ct1:
	    total_avg_vessel_pg = sum_avg_pi/ct1
	else:
	    total_avg_vessel_pg = 0


	context={
	'tag'            		: 'Q'+str(tag),
	'caption'        		: caption,
	'client'         		: clients,
	'monthly'        		: monthly,
	'heading'        		: heading,
	'cl_name'        		: cl_name,
	'tota_saving'    		: round(tot_save,1),
	'json_monthly'   		: json.dumps(monthly),
	'tot_save'       		: round(tot_save,1),
	'sum_cons'       		: round(sum_cons,1),
	'sum_act'        		: round(sum_act,1),
	'sum_proj'       		: round(sum_proj,1),
	'sum_no'         		: sum_no,
	'sum_raise'      		: round(sum_raise,1),
	'sum_act_main'   		: round(sum_act_main,1),
	'sum_qty'        		: round(sum_qty,1),
	'per_day'        		: round(mt_per_day,2),
	'avg_load_temp'  		: round(avg_load_temp,1),
	'avg_disch_temp' 		: round(avg_disch_temp,1),
	'prev_year'      		: prev_year,
	'year'           		: year,
	'prev_heading'   		: prev_caption_quater,
	'curr_heading'   		: curr_caption_quater,
	'sum_of_variace' 		: round(sum_of_variace,1),
	'avg_of_pi'      		: round(avg_of_pi,1),
	'sum_saving_usd' 		: round(sum_saving_usd,1),
	#####################################################
	'compare_array'         : compare_array,
	'json_compare'          : json.dumps(compare_array),
	'counter_for_quarterly' : counter_for_quarterly,
	#####################################################
	'per_cox'          		: round(view_single_cox,1),
	'per_sox'          		: round(view_single_sox,1),
	'per_nox'          		: round(view_single_nox,1),
	'head'             		: head,
	'total_fuel'       		: round(total_fuel,1),
	'carbon_footprint' 		: round(carbon_footprint,1),
	'logo'             		: logo,
	'width'            		: width,
	'height'           		: height,
	'going_forward'    		: going_forward,
	'comparison'       		: comparison,
	'foreword'         		: foreword,
	'perform' 		   		: perform,
	'time_range' 	   		: time_range,
	'user_type'		   		: cl_id,
	'show_button'      		: show_button,
	'client' 		   		: user_type,
	'start_date' 			: start_date,
	'end_date' 				: end_date,
	'target' 				: target,
	'compare_display'       : compare_display,
	'net_rate' 				: net_rate,
	'last_sum_voyage'		: sum_no,
	'total_avg_vessel_pg'   : round(total_avg_vessel_pg,1),
	}

	return HttpResponse(json.dumps(context))