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
from hb import check_user_type
from hb import prorate_engine

from openpyxl.styles import PatternFill, GradientFill
from openpyxl.styles import PatternFill
#####################################################################################

warnings.filterwarnings("ignore")

# Create your views here.

def view_hla(request):
	if check_user_type.check_valid(request.user):
		if 'voy_id' in request.GET:
			voyage 		= models.Voyage.objects.filter(id = request.GET['voy_id'])[0]
			dht_head 	= models.DHT_head.objects.filter(voyage = voyage).order_by('date')

			# cursor = connection.cursor()
			# QryFOC = "SELECT sum(fo_cons) from hb_prorated_cons where voyage_id='"+str(voyage)+"' and date='"+str(record.date)+"' group by date"
			# cursor.execute(QryFOC)
			# focs = cursor.fetchall()
			# for x in focs:
			# 	api_prorated_foc = x[0]

			try:
				if voyage.ship.hot_water==1:
					hot_water = 'checked'
				else:
					hot_water = ''
			except:
				hot_water = ''

			try:
				if voyage.ship.heating_coil_flag==1:
					heating_flag = 'checked'
				else:
					heating_flag = ''
			except:
				heating_flag = ''

			try:
				if voyage.ship.deck_mounted_flag==1:
					deck_flag = 'checked'
				else:
					deck_flag = ''
			except:
				deck_flag = ''

			voyage_header_data = {
				'id'        		: voyage.id,
				'ship_name'      	: voyage.ship.ship_name,
				'ship_id'      	    : voyage.ship.id,
				'pool'         		: voyage.ship.pool,
				'pool_id'           : voyage.ship.pool.id,
				'client'        	: voyage.ship.pool.client.client_name,
				'voyage_no'      	: voyage.voyage_no,
				'heating_system'  	: voyage.heating_system,
				'total_grades'    	: voyage.total_grades,
				'rating'      		: voyage.rating,
				'max_temp'			: voyage.max_temp,
				'no_of_day' 		: voyage.no_of_day,
				'tot_voyages'		: voyage.total_grades,
				'hot_water'         : hot_water,
				'deck_flag'         : deck_flag,
				'heating_flag'      : heating_flag,
			}

			ship_list = models.Ship.objects.all()
			ship_li   = []
			for sh in ship_list:
				ship_li.append({
				'ship_name' : sh.ship_name,
				'id'		: sh.id,
				'pool_name' : sh.pool.pool_name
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
			daily_grade_cons 			= []
			daily_grade_data_prorated 	= []
			#daily_grade_name = []

			for i in xrange(0, voyage.total_grades):
				daily_grade_data.append([])
				daily_grade_cons.append([])
				daily_grade_data_proj.append([])
				daily_grade_data_prorated.append([])
				#daily_grade_name.append([])
			chpdata = None
			try:
				chpdata = getChpDataForHla(voyage)
			except:
				pass

			
			IR = models.InitialReport.objects.filter(voyage = voyage).order_by('cargo_grade_no')
			try:
				
				for ir in IR:					
					check = models.eeoi.objects.filter(voyage_id=voyage).count()
					# if check>0:
					# 	trans_temp = ir.trans_temp
					# else:
					# 	trans_temp = str(ir.ir_transit_temp_lb)+' ~ '+str(ir.ir_transit_temp_ub)
					if check>0:
						trans_temp = ir.trans_temp
					else:
						trans_temp = str(ir.ir_transit_temp_lb)+' ~ '+str(ir.ir_transit_temp_ub)
						if ir.ir_transit_temp_lb and ir.ir_transit_temp_ub:
							trans_temp = str(ir.ir_transit_temp_lb)+' ~ '+str(ir.ir_transit_temp_ub)
						else:
							trans_temp = ''
					grades_IR.append({
						'cargo_grade_no' 		: ir.cargo_grade_no,
						'cargo_grade_name' 		: ir.cargo_grade.cargo_grade_name,
						'pour_point' 			: find_cargo_props(ir.cargo_grade)['pour_point'],
						'cloud_point' 			: find_cargo_props(ir.cargo_grade)['cloud_point'],
						'specific_gravity' 		: ir.specific_gravity,#find_cargo_props(ir.cargo_grade)['specific_gravity'],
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
						'trans_temp' 			: trans_temp,
						'p_pt' 					: ir.pour_point,
						'melting_point'			: ir.melting_point,
						#'kv_temp'				: ir.kv_temp,
						#'kv' 					: ir.kv,
						})
			except:
				pass


			total_actual_foc 			= 0
			counter 					= 0
			total_foc_till_date 		= 0
			total_foc_till_date_proj 	= 0
			sum_fo 						= 0
			sum_lsfo 					= 0
			sum_mgo 					= 0
			sum_lsmgo					= 0
			sum_ulsfo 					= 0
			sum_vlsfo					= 0
			sum_lsmdo                   = 0
			total_bench_till_date 		= 0
			total_bench_vef_till_date 	= 0
			sum_avg = 0
			msg = ''
			flag_maintain={}
			flag_maintain_2={}
			for record in dht_head:
				dht_tank 	= models.DHT_tank_wise.objects.filter(dht_head = record)
				proj_data 	= models.CargoHeatingPlan.objects.filter(voyage = voyage, date = record.date).order_by('-update_date', 'cargo')
				prorata_dat = models.prorated_cons.objects.filter(voyage = voyage, date = record.date).order_by('date', 'cargo')
				remote   	= models.DHT_tank_wise.objects.filter(remote=1,dht_head = record)
				manual 		= models.DHT_tank_wise.objects.filter(manual=1,dht_head = record)
				default 	= models.DHT_tank_wise.objects.filter(remote=0, manual=0,dht_head = record)
				len_remote 	= len(remote)
				len_manual  = len(manual)
				len_default = len(default)
				date_dht 	= record.date - timedelta(days=1)
				bunker_check = models.bunker_details.objects.filter(voyage_id=voyage,date=date_dht)
				if bunker_check:
					bunker_valid=3
				else:
					bunker_valid=0
				#Projected Temp across old and new Chps
				for i in xrange(0, voyage.total_grades):

					flag_is_done = False
					try:
						for pj in proj_data:
							cg_name = pj.cargo.cargo_grade.cargo_grade_name
							if pj.cargo.cargo_grade_no == i + 1:
								if flag_is_done:
									break
								flag_is_done = True
								try:
									daily_grade_data_proj[i].append({ 'temp' : pj.temperature})
								except:
									daily_grade_data_proj[i].append({ 'temp' : None})

								try:
									daily_grade_cons[i].append({ 't_cons' : pj.foc})
								except:
									daily_grade_cons[i].append({ 't_cons' : None})

								# try:
								# 	daily_grade_name[i].append({ 'cg_grade_name' : cg_name})
								# except:
								# 	daily_grade_name[i].append({ 'cg_grade_name' : None})



						for ptr in prorata_dat:
						    if ptr.cargo.cargo_grade_no == i + 1:
						        daily_grade_data_prorated[i].append({ 'foc_cons' : ptr.fo_cons})

					except:
						pass

					if flag_is_done == False:
						daily_grade_data_proj[ i ].append({ 'temp' : None})
						daily_grade_cons[i].append({'t_cons' : None})
						daily_grade_data_prorated[i].append({ 'foc_cons' : None})
						#daily_grade_name[i].append({ 'cg_grade_name' : None})


				proj_data = models.CargoHeatingPlan.objects.filter( voyage = voyage, date = record.date)

				proj_foc= 0
				proj_heating_hours = 0
				heating_hours = 0
				proj_sea_temp 		= ''
				proj_air_temp 		= ''
				proj_wind_force 	= ''
				proj_wind_dir 		= ''
				rec_hours 			= ''
				api_total_foc = ''
				api_prorated_foc = ''


				flag_date = False
				if chpdata!=None:
					for chp in chpdata['chp_table']:
						if chp['date']==record.date:
							flag_date = True
							try:
								for hh in chp['heating_hours']:
									proj_heating_hours = hh
								for fc in chp['grade_foc']:
									#proj_foc = fc
									#print 'Temp:',proj_foc
									try:
										chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
										chp_end_date = str(chp_date.chp_end_date)[0:20]
										latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
										latest_date  = latest_date.update_date
									except:
										latest_date  = ""
									#chps         = models.CargoHeatingPlan.objects.filter(voyage = voyage,update_date__gte=latest_date).exclude(total_foc=None).order_by('date', 'cargo_id')
									if chp['idl']!=None and chp['idl']!='0':
										yah = models.CargoHeatingPlan.objects.filter(voyage_id = voyage,idl = record.id,update_date__gte=latest_date).first()
										proj_foc = yah.total_foc
									else:
										proj_foc = fc

									api_data 	 = models.api_chp.objects.filter(voyage = voyage, date = record.date).first()
									if api_data:
									    api_total_foc = api_data.total_foc
									else:
									    continue
								for st in chp['sea_temp']:
									proj_sea_temp = st
								for at in chp['air_temp']:
									proj_air_temp = at
								for wf in chp['wind_force']:
									proj_wind_force = wf
								for wd in chp['wind_dir']:
									proj_wind_dir   = wd
								for hr in chp['rec_hours']:
									rec_hours = hr
							except:
								pass
				else:
					proj_heating_hours=None
					proj_foc=''

				try:
					total_foc_till_date_proj += proj_foc

				except:
					pass

				try:
					total_foc_till_date +=record.boiler_cargo_heating_foc
				except:
					pass

				cursor = connection.cursor()
				QryFOC = "SELECT sum(fo_cons) from hb_prorated_cons where voyage_id='"+str(voyage)+"' and date='"+str(record.date)+"' group by date"
				cursor.execute(QryFOC)
				focs = cursor.fetchall()
				for x in focs:
					api_prorated_foc = x[0]

				try:
					bench_cons,flag_maintain,bench_grade=daily_benchmark.get_benchmark_cons_for_day(record,flag_maintain,'normal')
					bench_vef_cons,flag_maintain_2,bench_grade_vef=daily_benchmark.get_benchmark_cons_for_day(record,flag_maintain_2,'vef')
					total_bench_till_date+=bench_cons
					total_bench_vef_till_date+=bench_vef_cons
					msg = ''
				except:
					bench_cons = 0
					bench_vef_cons = 0
					msg = 'No Temperature in IR to generate Daily Benchmark'


				try:
					api_data 	  = models.api_chp.objects.filter(voyage = voyage, date = record.date).first()
					api_total_foc = api_data.total_foc
				except:
					api_total_foc = ''
				#print '_______________',bench_cons,'______',record,'______',flag_maintain

				# daily_grade_data[i].append({'bench_cons':b['bench_cons']})
				if flag_date == False:
					proj_foc = None
				# print "--------------------------->",bench_cons
				if record.follow_remark!=None and  record.follow_remark!="":
					color_side = 'red'
				else:
					color_side = 'white'
				daily_data.append({
					'url' 							: "/hb/view_dht/?dht_id="+str(record.id),
					'date' 							: (record.date),
					'sea_temp' 						: record.sea_temp,
					'air_temp' 						: record.air_temp,
					'wind_force' 					: record.wind_force,
					'id'							: record.id,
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
					'benchmark'						: bench_cons,
					'total_bench_till_date' 		: total_bench_till_date,
					'benchmark_vef'					: bench_vef_cons,
					'total_bench_vef_till_date' 	: total_bench_vef_till_date,
					'voyage_id'						: record.voyage_id,
					'bunker_valid'					: bunker_valid,
					'proj_sea_temp'					: proj_sea_temp,
					'proj_air_temp'					: proj_air_temp,
					'proj_wind_force'				: proj_wind_force,
					'proj_wind_dir'					: proj_wind_dir,
					'rec_hours' 					: rec_hours,
					'api_proj_foc'					: api_total_foc,
					'api_prorated_foc'				: api_prorated_foc,
					'follow_remark'					: record.follow_remark,
					'color_side'					: color_side,
					'total_gradess'			   		: voyage.total_grades,
				})
				#print '=====',proj_foc
				if counter!=0:
					# if daily_data[counter]['valid']==0:
					daily_data[counter]['valid']=vf.validate_foc(daily_data[counter-1]['id'],record.id,record.voyage_id)
					if daily_data[counter]['valid']!=0:
						daily_data[counter]['valid']=daily_data[counter]['valid']['final_valid']

						if bunker_valid==3:
							daily_data[counter]['valid'] = bunker_valid
							#print '_______',bunker_valid
					else:
						daily_data[counter]['valid']='2'
					#print '____data wala____',daily_data[counter]['valid']
				else:
					daily_data[counter]['valid'] = '2'
					#print '____NA wala______',daily_data[counter]['valid']

				
				sum_fo+=(record.ch_FO+record.power_FO)
				#else:
					#sum_fo+=0
				#if record.ch_LSFO:
				sum_lsfo+=(record.ch_LSFO+record.power_LSFO)
				#else:
					#sum_lsfo+=0

				#if record.ch_MGO:
				sum_mgo+=(record.ch_MGO+record.power_MGO)
				#else:
				#	sum_mgo+=0
				#if record.ch_LSMGO:
				sum_lsmgo+=(record.ch_LSMGO+record.power_LSMGO)
				#else:
				#	sum_lsmgo+=0

				#if record.ch_ulsfo:
				sum_ulsfo+=(record.ch_ulsfo+record.power_ulsfo)
				#else:
				#	sum_ulsfo+=0

				#if record.ch_vlsfo:
				sum_vlsfo+=(record.power_vlsfo+record.ch_vlsfo)
				#else:
				#	sum_vlsfo+=0
				#if record.ch_MDO:
				sum_lsmdo+=(record.ch_MDO+record.power_MDO)
				#else:
				#	sum_lsmdo+=0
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
					grades[i]['chp_focs']  = daily_grade_cons[i][counter]['t_cons']
					
					
					try:
					    grades[i]['prorata_foc'] = daily_grade_data_prorated[i][counter]['foc_cons']
					except:
					    grades[i]['prorata_foc'] = ''
					# if len(bench_grade)>i-1:
					# 	grades[i]['bench_cons']=0
					# else:
					try:
						grades[i]['bench_cons']=bench_grade[i]['bench_cons']
					except:
						grades[i]['bench_cons']=0.0
					daily_grade_data[i].append( grades[i])


				if record.boiler_cargo_heating_foc:
					total_actual_foc += record.boiler_cargo_heating_foc
				counter += 1
			for d in daily_grade_data:
				try:
					d[0]['diff']=0.0
					d[0]['proj_diff']=0.0
				except:
					pass
				for j in xrange(0,len(d)):
					if j!=0:
						if d[j]['avg_temp'] and d[j-1]['avg_temp']:
							# print (float(d[j]['avg_temp'])-float(d[j-1]['avg_temp']))
							d[j]['diff']=(float(d[j]['avg_temp'])-float(d[j-1]['avg_temp']))
						else:
							d[j]['diff']=0.0
						if d[j]['proj_temp'] and d[j-1]['proj_temp']:
							d[j]['proj_diff']=(float(d[j]['proj_temp'])-float(d[j-1]['proj_temp']))
							proj_valid=d[j]['diff']-(float(d[j]['proj_temp'])-float(d[j-1]['proj_temp']))
							if proj_valid<0.5 and proj_valid>-0.5:
								d[j]['valid']='color:black;font-weight:bold;'
							else:
								d[j]['valid']='color:red;font-weight:bold;'
						else:
							d[j]['proj_diff']=None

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
						# prorate_engine.prorate_data(daily_data)
			final_hla_data={
			'daily_data'			: daily_data,
			'chpdata'				: chpdata,
			'daily_grade_data'		: daily_grade_data,
			'daily_grade_data_proj'	: daily_grade_data_proj,
			
			}

			try:
				prorate_engine.prorate_data(final_hla_data,voyage,chpdata)
			except:
				pass

			context= {
				'voyage_header_data' 	   : voyage_header_data,
				'grades_IR' 			   : grades_IR,
				'daily_data' 			   : daily_data,
				'chpdata' 				   : chpdata,
				'total_actual_foc' 		   : total_actual_foc,
				'daily_grade_data' 		   : daily_grade_data,
				'json_temp' 			   : json.dumps(daily_grade_data),
				'daily_grade_data_proj'    : daily_grade_data_proj,
				'ship_list'				   : ship_li,
				'blank'					   : 1,
				'sum_fo'				   : sum_fo,
				'sum_lsfo'				   : sum_lsfo,
				'sum_mgo'				   : sum_mgo,
				'sum_lsmgo'				   : sum_lsmgo,
				'sum_ulsfo'				   : sum_ulsfo,
				'sum_vlsfo'				   : sum_vlsfo,
				'sum_lsmdo'				   : sum_lsmdo,
				'url_fo'				   : "/hb/fo_lsfo_mgo/?voy_id="+str(voyage),
				'pv' 					   : "/hb/view_pv/?voyage="+ str(voyage),
				'daily_heating'			   : "/hb/daily_heating/?voyage_id="+ str(voyage),
				'hla' 					   : "/hb/view_hla/?voy_id="+ str(voyage),
				'ir'					   : "/hb/view_edit_ir/?voy_id="+ str(voyage),
				'view_chp'				   : "/hb/view_base_chp/?voy_id="+ str(voyage),
				'pool_list' 			   :  pool_list,
				'total_foc_till_date_proj' : total_foc_till_date_proj,
				'view_rob_detail'		   : "/hb/view_base_rob/?voyage_id="+ str(voyage),
				'view_dht_detail'		   : "/hb/view_dr/?voy_id="+ str(voyage),
				'bunker_detail'			   : "/hb/bunker_pg/?voy_id="+ str(voyage),
				'daily_grade_data_prorated': daily_grade_data_prorated,
				'msg' 					   : msg,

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
				'pool_name' : sh.pool.pool_name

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
	else:
		return HttpResponseRedirect('/hb/user_login')


def getChpDataForHla(voyage):
	chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
	chp_end_date = str(chp_date.chp_end_date)[0:20]
	latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
	latest_date  = latest_date.update_date
	#date__lte=chp_date.chp_end_date,in chps
	chps         = models.CargoHeatingPlan.objects.filter(voyage = voyage,update_date__gte=latest_date).exclude(total_foc=None).order_by('date', 'cargo_id')
	chpt         = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date,update_date=latest_date).order_by('date', 'cargo_id')
	chpa 	     = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__gt=chp_date.chp_end_date).order_by('date', 'cargo_id')

	add_foc 	 = 0
	for ch in chpa:
		if ch.foc is None:
			ch.foc=0
		add_foc +=ch.foc

	prev_date 	= chps[0].date
	today 		= date.today()
	chp_data 	= []
	counter 	= -1
	total_foc 	= 0
	for chp in chps:
		if chp.sea_temp:
			sea_temp = chp.sea_temp
		else:
			sea_temp = ''
		if chp.air_temp:
			air_temp = chp.air_temp
		else:
			air_temp = ''
		if chp.wind_force:
			wind_force = chp.wind_force
		else:
			wind_force = ''
		if chp.wind_dir:
			wind_dir = chp.wind_dir
		else:
			wind_dir = ''
		if chp.rec_heating_hours:
			rec_hours = chp.rec_heating_hours
		else:
			rec_hours = ''
		chp_data.append({
			'date' 					: chp.date,
			'grade_temp' 			: [chp.temperature],
			'grade_foc' 			: [chp.total_foc],
			'grade_condensate_temp' : [chp.condensate_temp],
			'heating_hours' 		: [chp.heating_hours],
			'idl'                   : chp.idl,
			'sea_temp' 				: [sea_temp],
			'air_temp' 				: [air_temp],
			'wind_dir'				: [wind_dir],
			'wind_force' 			: [wind_force],
			'rec_hours' 			: [rec_hours],
		})


	for cht in chpt:
		if cht.foc is None:
			cht.foc=0
		total_foc += cht.foc
		counter += 1
	sum_total_foc_add_foc = (total_foc+add_foc)
	return {
		'total_foc' : total_foc,
		'chp_table' : chp_data,
		'add_foc'	: add_foc,
		'sum_total_foc_add_foc' : sum_total_foc_add_foc
	}


# def get_fuel_detail(request):
# 	if check_user_type.check_valid(request.user):
# 		dhtID  		= request.GET['current_id']
# 		prevID 		= request.GET['prev_dht_id']
# 		voyage_id   = request.GET['voyage_id']
# 		fo_details  = vf.validate_foc(prevID,dhtID,voyage_id)
# 		# print fo_details

# 		dht_head=models.DHT_head.objects.filter(id=dhtID).first()
# 		initial_robs=get_initial_rob(dht_head.voyage)
# 		dhts=models.DHT_head.objects.filter(voyage=dht_head.voyage).order_by('date')
# 		flag_maintain={}
# 		flag_maintain_2={}


# 		total_benchmark={
# 			'hsfo' : 0.0,
# 			'lsfo' : 0.0,
# 			'lsmgo' : 0.0,
# 			'mgo' : 0.0,
# 			'mdo' : 0.0,
# 			'hsfo_vef' : 0.0,
# 			'lsfo_vef' : 0.0,
# 			'lsmgo_vef' : 0.0,
# 			'mgo_vef' : 0.0,
# 			'mdo_vef' : 0.0,
# 		}
# 		bunkering_details,total_bunkering=get_bunkering_before(dht_head,initial_robs['initial_rob_date'])
# 		bench_today=0.0
# 		bench_today_vef=0.0
# 		current_total_hsfo=0.0
# 		current_total_lsfo=0.0
# 		current_total_lsmgo=0.0
# 		current_total_mgo=0.0
# 		current_total_mdo=0.0
# 		for d in dhts:

# 			if d.date<=dht_head.date:
# 				if d.date<dht_head.date:
# 					dht_current_rob=models.DHT_ROBS.objects.filter(dht=d).first()
# 					if dht_current_rob:
# 						current_total_hsfo+=dht_current_rob.me_hsfo+dht_current_rob.ae_hsfo+dht_current_rob.tank_hsfo+dht_current_rob.blst_hsfo+dht_current_rob.boiler_other_hsfo
# 						current_total_lsfo+=dht_current_rob.me_lsfo+dht_current_rob.ae_lsfo+dht_current_rob.tank_lsfo+dht_current_rob.blst_lsfo+dht_current_rob.boiler_other_lsfo
# 						current_total_lsmgo+=dht_current_rob.me_lsmgo+dht_current_rob.ae_lsmgo+dht_current_rob.tank_lsmgo+dht_current_rob.blst_lsmgo+dht_current_rob.boiler_other_lsmgo
# 						current_total_mgo+=dht_current_rob.me_mgo+dht_current_rob.ae_mgo+dht_current_rob.tank_mgo+dht_current_rob.blst_mgo+dht_current_rob.boiler_other_mgo
# 						current_total_mdo+=dht_current_rob.me_mdo+dht_current_rob.ae_mdo+dht_current_rob.tank_mdo+dht_current_rob.blst_mdo+dht_current_rob.boiler_other_mdo
# 					benchmark,flag_maintain,bench_grade=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain,'normal')
# 					benchmark=split_bench_mark(d,benchmark)
# 					benchmark_vef,flag_maintain_2,bench_grade=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain_2,'vef')
# 					benchmark_vef=split_bench_mark(d,benchmark_vef)
# 					#print '_________>>',benchmark
# 					if benchmark:
# 						total_benchmark['hsfo'] += benchmark['hsfo']
# 						total_benchmark['lsfo'] += benchmark['lsfo']
# 						total_benchmark['lsmgo'] += benchmark['lsmgo']
# 						total_benchmark['mgo'] += benchmark['mgo']
# 						total_benchmark['mdo'] += benchmark['mdo']
# 					if benchmark_vef:
# 						total_benchmark['hsfo_vef'] += benchmark_vef['hsfo']
# 						total_benchmark['lsfo_vef'] += benchmark_vef['lsfo']
# 						total_benchmark['lsmgo_vef'] += benchmark_vef['lsmgo']
# 						total_benchmark['mgo_vef'] += benchmark_vef['mgo']
# 						total_benchmark['mdo_vef'] += benchmark_vef['mdo']
# 				elif d.date==dht_head.date:
# 					bench_today,flag_maintain,bench_grade=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain,'normal')
# 					bench_today_vef,flag_maintain_2,bench_grade=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain_2,'vef')
# 		hsfo_rob_prev_bench=initial_robs['initial_rob_hsfo']-total_benchmark['hsfo']-current_total_hsfo+total_bunkering['bunker_hsfo']
# 		lsfo_rob_prev_bench=initial_robs['initial_rob_lsfo']-total_benchmark['lsfo']-current_total_lsfo+total_bunkering['bunker_lsfo']
# 		lsmgo_rob_prev_bench=initial_robs['initial_rob_lsmgo']-total_benchmark['lsmgo']-current_total_lsmgo+total_bunkering['bunker_lsmgo']
# 		mgo_rob_prev_bench=initial_robs['initial_rob_mgo']-total_benchmark['mgo']-current_total_mgo+total_bunkering['bunker_mgo']
# 		mdo_rob_prev_bench=initial_robs['initial_rob_mdo']-total_benchmark['mdo']-current_total_mdo+total_bunkering['bunker_mdo']
# 		# print "total_benchmark",total_benchmark
# 		hsfo_rob_prev_bench_vef=initial_robs['initial_rob_hsfo']-total_benchmark['hsfo_vef']-current_total_hsfo+total_bunkering['bunker_hsfo']
# 		lsfo_rob_prev_bench_vef=initial_robs['initial_rob_lsfo']-total_benchmark['lsfo_vef']-current_total_lsfo+total_bunkering['bunker_lsfo']
# 		lsmgo_rob_prev_bench_vef=initial_robs['initial_rob_lsmgo']-total_benchmark['lsmgo_vef']-current_total_lsmgo+total_bunkering['bunker_lsmgo']
# 		mgo_rob_prev_bench_vef=initial_robs['initial_rob_mgo']-total_benchmark['mgo_vef']-current_total_mgo+total_bunkering['bunker_mgo']
# 		mdo_rob_prev_bench_vef=initial_robs['initial_rob_mdo']-total_benchmark['mdo_vef']-current_total_mdo+total_bunkering['bunker_mdo']


# 		#---------------------------------------------------------------------#
# 		fo_details['hsfo_rob_prev_bench']=hsfo_rob_prev_bench
# 		fo_details['lsfo_rob_prev_bench']=lsfo_rob_prev_bench
# 		fo_details['lsmgo_rob_prev_bench']=lsmgo_rob_prev_bench
# 		fo_details['mgo_rob_prev_bench']=mgo_rob_prev_bench
# 		fo_details['mdo_rob_prev_bench']=mdo_rob_prev_bench
# 		#---------------------------------------------------------------------#
# 		fo_details['hsfo_rob_prev_bench_vef']=hsfo_rob_prev_bench_vef
# 		fo_details['lsfo_rob_prev_bench_vef']=lsfo_rob_prev_bench_vef
# 		fo_details['lsmgo_rob_prev_bench_vef']=lsmgo_rob_prev_bench_vef
# 		fo_details['mgo_rob_prev_bench_vef']=mgo_rob_prev_bench_vef
# 		fo_details['mdo_rob_prev_bench_vef']=mdo_rob_prev_bench_vef


# 		bench_today=split_bench_mark(dht_head,bench_today)
# 		bench_today_vef=split_bench_mark(dht_head,bench_today_vef)
# 		# #---------------------------------------------------------------------#
# 		fo_details['hsfo_bench_now']=fo_details['hsfo_total_now']-fo_details['cargo_hsfo']+bench_today['hsfo']
# 		fo_details['lsfo_bench_now']=fo_details['lsfo_total_now']-fo_details['cargo_lsfo']+bench_today['lsfo']
# 		fo_details['lsmgo_bench_now']=fo_details['lsmgo_total_now']-fo_details['cargo_lsmgo']+bench_today['lsmgo']
# 		fo_details['mgo_bench_now']=fo_details['mgo_total_now']-fo_details['cargo_mgo']+bench_today['mgo']
# 		fo_details['mdo_bench_now']=fo_details['mdo_total_now']-fo_details['cargo_mdo']+bench_today['mdo']

# 		#---------------------------------------------------------------------------
# 		fo_details['hsfo_bench_vef_now']=fo_details['hsfo_total_now']-fo_details['cargo_hsfo']+bench_today_vef['hsfo']
# 		fo_details['lsfo_bench_vef_now']=fo_details['lsfo_total_now']-fo_details['cargo_lsfo']+bench_today_vef['lsfo']
# 		fo_details['lsmgo_bench_vef_now']=fo_details['lsmgo_total_now']-fo_details['cargo_lsmgo']+bench_today_vef['lsmgo']
# 		fo_details['mgo_bench_vef_now']=fo_details['mgo_total_now']-fo_details['cargo_mgo']+bench_today_vef['mgo']
# 		fo_details['mdo_bench_vef_now']=fo_details['mdo_total_now']-fo_details['cargo_mdo']+bench_today_vef['mdo']


# 		fo_details['current_hsfo_bench_rob']=fo_details['hsfo_rob_prev_bench']-fo_details['hsfo_bench_now']
# 		fo_details['current_lsfo_bench_rob']=fo_details['lsfo_rob_prev_bench']-fo_details['lsfo_bench_now']
# 		fo_details['current_lsmgo_bench_rob']=fo_details['lsmgo_rob_prev_bench']-fo_details['lsmgo_bench_now']
# 		fo_details['current_mgo_bench_rob']=fo_details['mgo_rob_prev_bench']-fo_details['mgo_bench_now']
# 		fo_details['current_mdo_bench_rob']=fo_details['mdo_rob_prev_bench']-fo_details['mdo_bench_now']

# 		fo_details['current_hsfo_bench_vef_rob']=fo_details['hsfo_rob_prev_bench_vef']-fo_details['hsfo_bench_vef_now']
# 		fo_details['current_lsfo_bench_vef_rob']=fo_details['lsfo_rob_prev_bench_vef']-fo_details['lsfo_bench_vef_now']
# 		fo_details['current_lsmgo_bench_vef_rob']=fo_details['lsmgo_rob_prev_bench_vef']-fo_details['lsmgo_bench_vef_now']
# 		fo_details['current_mgo_bench_vef_rob']=fo_details['mgo_rob_prev_bench_vef']-fo_details['mgo_bench_vef_now']
# 		fo_details['current_mdo_bench_vef_rob']=fo_details['mdo_rob_prev_bench_vef']-fo_details['mdo_bench_vef_now']

# 		fo_details['bench_today_vef_hsfo']=bench_today_vef['hsfo']
# 		fo_details['bench_today_vef_lsfo']=bench_today_vef['lsfo']
# 		fo_details['bench_today_vef_lsmgo']=bench_today_vef['lsmgo']
# 		fo_details['bench_today_vef_mgo']=bench_today_vef['mgo']
# 		fo_details['bench_today_vef_mdo']=bench_today_vef['mdo']

# 		fo_details['bench_today_hsfo']=bench_today['hsfo']
# 		fo_details['bench_today_lsfo']=bench_today['lsfo']
# 		fo_details['bench_today_lsmgo']=bench_today['lsmgo']
# 		fo_details['bench_today_mgo']=bench_today['mgo']
# 		fo_details['bench_today_mdo']=bench_today['mdo']

# 		fo_details['bunker_details']=bunkering_details

# 		return HttpResponse(json.dumps(fo_details))
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

def get_fuel_detail(request):
	if check_user_type.check_valid(request.user):
		dhtID  		= request.GET['current_id']
		prevID 		= request.GET['prev_dht_id']
		voyage_id   = request.GET['voyage_id']
		fo_details  = vf.validate_foc(prevID,dhtID,voyage_id)
		# print fo_details

		dht_head=models.DHT_head.objects.filter(id=dhtID).first()
		initial_robs=get_initial_rob(dht_head.voyage)
		dhts=models.DHT_head.objects.filter(voyage=dht_head.voyage).order_by('date')
		flag_maintain={}
		flag_maintain_2={}


		total_benchmark={
			'hsfo'       : 0.0,
			'lsfo'       : 0.0,
			'vlsfo'      : 0.0,
			'ulsfo'      : 0.0,
			'mgo'        : 0.0,
			'lsmgo'      : 0.0,
			'mdo'        : 0.0,

			'hsfo_vef'   : 0.0,
			'lsfo_vef'   : 0.0,
			'vlsfo_vef'  : 0.0,
			'ulsfo_vef'  : 0.0,
			'mgo_vef'    : 0.0,
			'lsmgo_vef'  : 0.0,
			'mdo_vef'    : 0.0,
		}
		bunkering_details,total_bunkering=get_bunkering_before(dht_head,initial_robs['initial_rob_date'])
		bench_today=0.0
		bench_today_vef=0.0
		current_total_hsfo=0.0
		current_total_lsfo=0.0
		current_total_lsmgo=0.0
		current_total_mgo=0.0
		current_total_mdo=0.0
		current_total_vlsfo=0.0
		current_total_ulsfo=0.0

		for d in dhts:
			if d.date<=dht_head.date:
				if d.date<dht_head.date:
					dht_current_rob=models.DHT_ROBS.objects.filter(dht=d).first()
					if dht_current_rob:
						current_total_hsfo+=dht_current_rob.me_hsfo+dht_current_rob.ae_hsfo+dht_current_rob.tank_hsfo+dht_current_rob.blst_hsfo+dht_current_rob.boiler_other_hsfo+dht_current_rob.other_hsfo+dht_current_rob.power_hsfo
						current_total_lsfo+=dht_current_rob.me_lsfo+dht_current_rob.ae_lsfo+dht_current_rob.tank_lsfo+dht_current_rob.blst_lsfo+dht_current_rob.boiler_other_lsfo+dht_current_rob.other_lsfo+dht_current_rob.power_lsfo
						current_total_lsmgo+=dht_current_rob.me_lsmgo+dht_current_rob.ae_lsmgo+dht_current_rob.tank_lsmgo+dht_current_rob.blst_lsmgo+dht_current_rob.boiler_other_lsmgo+dht_current_rob.other_lsmgo+dht_current_rob.power_lsmgo
						current_total_mgo+=dht_current_rob.me_mgo+dht_current_rob.ae_mgo+dht_current_rob.tank_mgo+dht_current_rob.blst_mgo+dht_current_rob.boiler_other_mgo+dht_current_rob.other_mgo+dht_current_rob.power_mgo
						current_total_mdo+=dht_current_rob.me_mdo+dht_current_rob.ae_mdo+dht_current_rob.tank_mdo+dht_current_rob.blst_mdo+dht_current_rob.boiler_other_mdo+dht_current_rob.power_mdo
						current_total_vlsfo+=dht_current_rob.me_vlsfo+dht_current_rob.ae_vlsfo+dht_current_rob.tank_vlsfo+dht_current_rob.blst_vlsfo+dht_current_rob.boiler_other_vlsfo+dht_current_rob.other_vlsfo+dht_current_rob.power_vlsfo
						current_total_ulsfo+=dht_current_rob.me_ulsfo+dht_current_rob.ae_ulsfo+dht_current_rob.tank_ulsfo+dht_current_rob.blst_ulsfo+dht_current_rob.boiler_other_ulsfo+dht_current_rob.other_ulsfo+dht_current_rob.power_ulsfo
					benchmark,flag_maintain,bench_grade=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain,'normal')
					benchmark=split_bench_mark(d,benchmark)
					benchmark_vef,flag_maintain_2,bench_grade=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain_2,'vef')
					benchmark_vef=split_bench_mark(d,benchmark_vef)
					#print '_________>>',benchmark
					if benchmark:
						total_benchmark['hsfo']+= benchmark['hsfo']
						total_benchmark['lsfo']+= benchmark['lsfo']
						total_benchmark['lsmgo']+= benchmark['lsmgo']
						total_benchmark['mgo']+= benchmark['mgo']
						total_benchmark['mdo']+= benchmark['mdo']
						total_benchmark['vlsfo']+= benchmark['vlsfo']
						total_benchmark['ulsfo']+= benchmark['ulsfo']
					if benchmark_vef:
						total_benchmark['hsfo_vef']+= benchmark_vef['hsfo']
						total_benchmark['lsfo_vef']+= benchmark_vef['lsfo']
						total_benchmark['lsmgo_vef']+= benchmark_vef['lsmgo']
						total_benchmark['mgo_vef']+= benchmark_vef['mgo']
						total_benchmark['mdo_vef']+= benchmark_vef['mdo']
						total_benchmark['vlsfo_vef']+= benchmark_vef['vlsfo']
						total_benchmark['ulsfo_vef']+= benchmark_vef['ulsfo']
				elif d.date==dht_head.date:
					bench_today,flag_maintain,bench_grade=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain,'normal')
					bench_today_vef,flag_maintain_2,bench_grade=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain_2,'vef')
		hsfo_rob_prev_bench  = initial_robs['initial_rob_hsfo']-total_benchmark['hsfo']-current_total_hsfo+total_bunkering['bunker_hsfo']
		lsfo_rob_prev_bench  = initial_robs['initial_rob_lsfo']-total_benchmark['lsfo']-current_total_lsfo+total_bunkering['bunker_lsfo']
		lsmgo_rob_prev_bench = initial_robs['initial_rob_lsmgo']-total_benchmark['lsmgo']-current_total_lsmgo+total_bunkering['bunker_lsmgo']
		mgo_rob_prev_bench   = initial_robs['initial_rob_mgo']-total_benchmark['mgo']-current_total_mgo+total_bunkering['bunker_mgo']
		mdo_rob_prev_bench   = initial_robs['initial_rob_mdo']-total_benchmark['mdo']-current_total_mdo+total_bunkering['bunker_mdo']
		vlsfo_rob_prev_bench = initial_robs['initial_rob_vlsfo']-total_benchmark['vlsfo']-current_total_vlsfo+total_bunkering['bunker_vlsfo']
		ulsfo_rob_prev_bench = initial_robs['initial_rob_ulsfo']-total_benchmark['ulsfo']-current_total_ulsfo+total_bunkering['bunker_ulsfo']

		# print "total_benchmark",total_benchmark
		hsfo_rob_prev_bench_vef  = initial_robs['initial_rob_hsfo']-total_benchmark['hsfo_vef']-current_total_hsfo+total_bunkering['bunker_hsfo']
		lsfo_rob_prev_bench_vef  = initial_robs['initial_rob_lsfo']-total_benchmark['lsfo_vef']-current_total_lsfo+total_bunkering['bunker_lsfo']
		lsmgo_rob_prev_bench_vef = initial_robs['initial_rob_lsmgo']-total_benchmark['lsmgo_vef']-current_total_lsmgo+total_bunkering['bunker_lsmgo']
		mgo_rob_prev_bench_vef   = initial_robs['initial_rob_mgo']-total_benchmark['mgo_vef']-current_total_mgo+total_bunkering['bunker_mgo']
		mdo_rob_prev_bench_vef   = initial_robs['initial_rob_mdo']-total_benchmark['mdo_vef']-current_total_mdo+total_bunkering['bunker_mdo']
		vlsfo_rob_prev_bench_vef = initial_robs['initial_rob_vlsfo']-total_benchmark['vlsfo_vef']-current_total_vlsfo+total_bunkering['bunker_vlsfo']
		ulsfo_rob_prev_bench_vef = initial_robs['initial_rob_ulsfo']-total_benchmark['ulsfo_vef']-current_total_ulsfo+total_bunkering['bunker_ulsfo']


		#---------------------------------------------------------------------#
		fo_details['hsfo_rob_prev_bench']  	   = hsfo_rob_prev_bench
		fo_details['lsfo_rob_prev_bench']  	   = lsfo_rob_prev_bench
		fo_details['lsmgo_rob_prev_bench'] 	   = lsmgo_rob_prev_bench
		fo_details['mgo_rob_prev_bench']   	   = mgo_rob_prev_bench
		fo_details['mdo_rob_prev_bench']   	   = mdo_rob_prev_bench
		fo_details['mdo_rob_prev_bench']   	   = mdo_rob_prev_bench
		fo_details['vlsfo_rob_prev_bench'] 	   = vlsfo_rob_prev_bench
		fo_details['ulsfo_rob_prev_bench'] 	   = ulsfo_rob_prev_bench
		#---------------------------------------------------------------------#
		fo_details['hsfo_rob_prev_bench_vef']  = hsfo_rob_prev_bench_vef
		fo_details['lsfo_rob_prev_bench_vef']  = lsfo_rob_prev_bench_vef
		fo_details['lsmgo_rob_prev_bench_vef'] = lsmgo_rob_prev_bench_vef
		fo_details['mgo_rob_prev_bench_vef']   = mgo_rob_prev_bench_vef
		fo_details['mdo_rob_prev_bench_vef']   = mdo_rob_prev_bench_vef
		fo_details['vlsfo_rob_prev_bench_vef'] = vlsfo_rob_prev_bench_vef
		fo_details['ulsfo_rob_prev_bench_vef'] = ulsfo_rob_prev_bench_vef

		bench_today     = split_bench_mark(dht_head,bench_today)
		bench_today_vef = split_bench_mark(dht_head,bench_today_vef)
		# #---------------------------------------------------------------------#
		fo_details['hsfo_bench_now']  				= fo_details['hsfo_total_now']-fo_details['cargo_hsfo']+bench_today['hsfo']
		fo_details['lsfo_bench_now']  				= fo_details['lsfo_total_now']-fo_details['cargo_lsfo']+bench_today['lsfo']
		fo_details['lsmgo_bench_now'] 				= fo_details['lsmgo_total_now']-fo_details['cargo_lsmgo']+bench_today['lsmgo']
		fo_details['mgo_bench_now']   				= fo_details['mgo_total_now']-fo_details['cargo_mgo']+bench_today['mgo']
		fo_details['mdo_bench_now']   				= fo_details['mdo_total_now']-fo_details['cargo_mdo']+bench_today['mdo']
		fo_details['vlsfo_bench_now'] 				= fo_details['vlsfo_total_now']-fo_details['cargo_vlsfo']+bench_today['vlsfo']
		fo_details['ulsfo_bench_now'] 				= fo_details['ulsfo_total_now']-fo_details['cargo_ulsfo']+bench_today['ulsfo']
		#---------------------------------------------------------------------------
		fo_details['hsfo_bench_vef_now'] 			= fo_details['hsfo_total_now']-fo_details['cargo_hsfo']+bench_today_vef['hsfo']
		fo_details['lsfo_bench_vef_now'] 			= fo_details['lsfo_total_now']-fo_details['cargo_lsfo']+bench_today_vef['lsfo']
		fo_details['lsmgo_bench_vef_now'] 			= fo_details['lsmgo_total_now']-fo_details['cargo_lsmgo']+bench_today_vef['lsmgo']
		fo_details['mgo_bench_vef_now'] 			= fo_details['mgo_total_now']-fo_details['cargo_mgo']+bench_today_vef['mgo']
		fo_details['mdo_bench_vef_now'] 			= fo_details['mdo_total_now']-fo_details['cargo_mdo']+bench_today_vef['mdo']
		fo_details['vlsfo_bench_vef_now'] 			= fo_details['vlsfo_total_now']-fo_details['cargo_vlsfo']+bench_today_vef['vlsfo']
		fo_details['ulsfo_bench_vef_now'] 			= fo_details['ulsfo_total_now']-fo_details['cargo_ulsfo']+bench_today_vef['ulsfo']


		fo_details['current_hsfo_bench_rob']  		= fo_details['hsfo_rob_prev_bench']-fo_details['hsfo_bench_now']
		fo_details['current_lsfo_bench_rob']  		= fo_details['lsfo_rob_prev_bench']-fo_details['lsfo_bench_now']
		fo_details['current_lsmgo_bench_rob'] 		= fo_details['lsmgo_rob_prev_bench']-fo_details['lsmgo_bench_now']
		fo_details['current_mgo_bench_rob']   		= fo_details['mgo_rob_prev_bench']-fo_details['mgo_bench_now']
		fo_details['current_mdo_bench_rob']   		= fo_details['mdo_rob_prev_bench']-fo_details['mdo_bench_now']
		fo_details['current_vlsfo_bench_rob'] 		= fo_details['vlsfo_rob_prev_bench']-fo_details['vlsfo_bench_now']
		fo_details['current_ulsfo_bench_rob'] 		= fo_details['ulsfo_rob_prev_bench']-fo_details['ulsfo_bench_now']

		fo_details['current_hsfo_bench_vef_rob']  	= fo_details['hsfo_rob_prev_bench_vef']-fo_details['hsfo_bench_vef_now']
		fo_details['current_lsfo_bench_vef_rob']  	= fo_details['lsfo_rob_prev_bench_vef']-fo_details['lsfo_bench_vef_now']
		fo_details['current_lsmgo_bench_vef_rob'] 	= fo_details['lsmgo_rob_prev_bench_vef']-fo_details['lsmgo_bench_vef_now']
		fo_details['current_mgo_bench_vef_rob']   	= fo_details['mgo_rob_prev_bench_vef']-fo_details['mgo_bench_vef_now']
		fo_details['current_mdo_bench_vef_rob']   	= fo_details['mdo_rob_prev_bench_vef']-fo_details['mdo_bench_vef_now']
		fo_details['current_vlsfo_bench_vef_rob'] 	= fo_details['vlsfo_rob_prev_bench_vef']-fo_details['vlsfo_bench_vef_now']
		fo_details['current_ulsfo_bench_vef_rob'] 	= fo_details['ulsfo_rob_prev_bench_vef']-fo_details['ulsfo_bench_vef_now']

		fo_details['bench_today_vef_hsfo']  		= bench_today_vef['hsfo']
		fo_details['bench_today_vef_lsfo']  		= bench_today_vef['lsfo']
		fo_details['bench_today_vef_lsmgo'] 		= bench_today_vef['lsmgo']
		fo_details['bench_today_vef_mgo']   		= bench_today_vef['mgo']
		fo_details['bench_today_vef_mdo']   		= bench_today_vef['mdo']
		fo_details['bench_today_vef_vlsfo'] 		= bench_today_vef['vlsfo']
		fo_details['bench_today_vef_ulsfo'] 		= bench_today_vef['ulsfo']

		fo_details['bench_today_hsfo']  			= bench_today['hsfo']
		fo_details['bench_today_lsfo']  			= bench_today['lsfo']
		fo_details['bench_today_lsmgo'] 			= bench_today['lsmgo']
		fo_details['bench_today_mgo']   			= bench_today['mgo']
		fo_details['bench_today_mdo']   			= bench_today['mdo']
		fo_details['bench_today_vlsfo'] 			= bench_today['vlsfo']
		fo_details['bench_today_ulsfo'] 			= bench_today['ulsfo']

		fo_details['bunker_details'] 				= bunkering_details
		return HttpResponse(json.dumps(fo_details))
	else:
		return HttpResponseRedirect('/hb/user_login')


# def split_bench_mark(dht, benchmark_total):
# 	dht_robs=models.DHT_ROBS.objects.filter(dht=dht).first()
# 	if dht_robs:
# 		cargo_hsfo = dht_robs.cargo_hsfo
# 		cargo_lsfo = dht_robs.cargo_lsfo
# 		cargo_lsmgo = dht_robs.cargo_lsmgo
# 		cargo_mgo = dht_robs.cargo_mgo
# 		cargo_mdo = dht_robs.cargo_mdo
# 		total_actual_foc = cargo_hsfo + cargo_lsfo + cargo_lsmgo + cargo_mgo + cargo_mdo
# 		if total_actual_foc > 0:
# 			benchmark = {
# 				'hsfo' : (cargo_hsfo/total_actual_foc) * benchmark_total,
# 				'lsfo' : (cargo_lsfo/total_actual_foc) * benchmark_total,
# 				'lsmgo' : (cargo_lsmgo/total_actual_foc) * benchmark_total,
# 				'mgo' : (cargo_mgo/total_actual_foc) * benchmark_total,
# 				'mdo' : (cargo_mdo/total_actual_foc) * benchmark_total,
# 			}
# 		else:
# 			benchmark={
# 				'hsfo' : benchmark_total,
# 				'lsfo' : 0.0,
# 				'lsmgo' : 0.0,
# 				'mgo' : 0.0,
# 				'mdo' : 0.0,
# 			}
# 		return benchmark
# 	else:
# 		return None

# def get_initial_rob(voyage):
# 	initial_dht=models.DHT_head.objects.filter(voyage=voyage).order_by('date').first()
# 	dht_robs=models.DHT_ROBS.objects.filter(dht__voyage=voyage).order_by('dht__date')
# 	initial_rob = None
# 	for dht_rob in dht_robs:
# 		if dht_rob.rob_hsfo + dht_rob.rob_lsfo+dht_rob.rob_lsmgo+dht_rob.rob_mgo+dht_rob.rob_mdo > 0:
# 			initial_rob = dht_rob
# 			break
# 	dht_robs = initial_rob

# 	if dht_robs:
# 		# print "dhtttttttt intital",dht_robs.dht.date,dht_robs.rob_hsfo
# 		initial_rob_hsfo=dht_robs.rob_hsfo+dht_robs.cargo_hsfo
# 		initial_rob_lsfo=dht_robs.rob_lsfo+dht_robs.cargo_lsfo
# 		initial_rob_lsmgo=dht_robs.rob_lsmgo+dht_robs.cargo_lsmgo
# 		initial_rob_mgo=dht_robs.rob_mgo+dht_robs.cargo_mgo
# 		initial_rob_mdo=dht_robs.rob_mdo+dht_robs.cargo_mdo
# 		initial_robs={
# 			'initial_rob_hsfo'		:	initial_rob_hsfo,
# 			'initial_rob_lsfo'		:	initial_rob_lsfo,
# 			'initial_rob_lsmgo'		:	initial_rob_lsmgo,
# 			'initial_rob_mgo'		:	initial_rob_mgo,
# 			'initial_rob_mdo'		:	initial_rob_mdo,
# 			'initial_rob_date'		:	dht_robs.dht.date
# 		}
# 	return initial_robs

# def get_bunkering_before(dht,initial_date):
# 	bunkering_details=models.bunker_details.objects.filter(date__lt=dht.date,date__gte=initial_date,voyage=dht.voyage)
# 	bunkering_det=[]
# 	total_bunkering = {
# 		'bunker_hsfo'	:	0.0,
# 		'bunker_lsfo'	:	0.0,
# 		'bunker_lsmgo'	:	0.0,
# 		'bunker_mgo'	:	0.0,
# 		'bunker_mdo'	:	0.0
# 	}
# 	if bunkering_details:
# 		for b in bunkering_details:
# 			total_bunkering['bunker_hsfo']+=b.hsfo
# 			total_bunkering['bunker_lsfo']+=b.lsfo
# 			total_bunkering['bunker_lsmgo']+=b.lsmgo
# 			total_bunkering['bunker_mgo']+=b.mgo
# 			total_bunkering['bunker_mdo']+=b.mdo
# 			bunkering_det.append({
# 			'date'			:   str(b.date),
# 			'hsfo'	:	b.hsfo,
# 			'lsfo'	:	b.lsfo,
# 			'lsmgo'	:	b.lsmgo,
# 			'mgo'	:	b.mgo,
# 			'mdo'	:	b.mdo
# 			})
# 	return bunkering_det,total_bunkering

def split_bench_mark(dht, benchmark_total):
	dht_robs=models.DHT_ROBS.objects.filter(dht=dht).first()
	if dht_robs:
		cargo_hsfo 	= dht_robs.cargo_hsfo
		cargo_lsfo 	= dht_robs.cargo_lsfo
		cargo_lsmgo = dht_robs.cargo_lsmgo
		cargo_mgo 	= dht_robs.cargo_mgo
		cargo_mdo 	= dht_robs.cargo_mdo
		cargo_vlsfo = dht_robs.cargo_vlsfo
		cargo_ulsfo = dht_robs.cargo_ulsfo
		total_actual_foc = cargo_hsfo + cargo_lsfo + cargo_lsmgo + cargo_mgo + cargo_mdo + cargo_vlsfo + cargo_ulsfo
		if total_actual_foc > 0:
			benchmark = {
				'hsfo'  : (cargo_hsfo/total_actual_foc) * benchmark_total,
				'lsfo'  : (cargo_lsfo/total_actual_foc) * benchmark_total,
				'lsmgo' : (cargo_lsmgo/total_actual_foc) * benchmark_total,
				'mgo'   : (cargo_mgo/total_actual_foc) * benchmark_total,
				'mdo'   : (cargo_mdo/total_actual_foc) * benchmark_total,
				'vlsfo' : (cargo_vlsfo/total_actual_foc) * benchmark_total,
				'ulsfo' : (cargo_ulsfo/total_actual_foc) * benchmark_total,
			}
		else:
			benchmark={
				'hsfo'  : benchmark_total,
				'lsfo'  : 0.0,
				'lsmgo' : 0.0,
				'mgo'   : 0.0,
				'mdo'   : 0.0,
				'vlsfo' : 0.0,
				'ulsfo' : 0.0,
			}
		return benchmark
	else:
		return None

def get_initial_rob(voyage):
	initial_dht=models.DHT_head.objects.filter(voyage=voyage).order_by('date').first()
	dht_robs=models.DHT_ROBS.objects.filter(dht__voyage=voyage).order_by('dht__date')
	initial_rob = None
	for dht_rob in dht_robs:
		if dht_rob.rob_hsfo + dht_rob.rob_lsfo+dht_rob.rob_lsmgo+dht_rob.rob_mgo+dht_rob.rob_mdo+dht_rob.rob_vlsfo+dht_rob.rob_ulsfo > 0:
			initial_rob = dht_rob
			break
	dht_robs = initial_rob

	if dht_robs:
		# print "dhtttttttt intital",dht_robs.dht.date,dht_robs.rob_hsfo
		initial_rob_hsfo=dht_robs.rob_hsfo+dht_robs.cargo_hsfo
		initial_rob_lsfo=dht_robs.rob_lsfo+dht_robs.cargo_lsfo
		initial_rob_lsmgo=dht_robs.rob_lsmgo+dht_robs.cargo_lsmgo
		initial_rob_mgo=dht_robs.rob_mgo+dht_robs.cargo_mgo
		initial_rob_mdo=dht_robs.rob_mdo+dht_robs.cargo_mdo
		initial_rob_vlsfo=dht_robs.rob_vlsfo+dht_robs.cargo_vlsfo
		initial_rob_ulsfo=dht_robs.rob_ulsfo+dht_robs.cargo_ulsfo
		initial_robs={
			'initial_rob_hsfo'		: initial_rob_hsfo,
			'initial_rob_lsfo'		: initial_rob_lsfo,
			'initial_rob_lsmgo'		: initial_rob_lsmgo,
			'initial_rob_mgo'		: initial_rob_mgo,
			'initial_rob_mdo'		: initial_rob_mdo,
			'initial_rob_vlsfo'		: initial_rob_vlsfo,
			'initial_rob_ulsfo'		: initial_rob_ulsfo,
			'initial_rob_date'		: dht_robs.dht.date

		}
	return initial_robs

def get_bunkering_before(dht,initial_date):
	bunkering_details=models.bunker_details.objects.filter(date__lt=dht.date,date__gte=initial_date,voyage=dht.voyage)
	bunkering_det=[]
	total_bunkering = {
		'bunker_hsfo'	: 0.0,
		'bunker_lsfo'	: 0.0,
		'bunker_lsmgo'	: 0.0,
		'bunker_mgo'	: 0.0,
		'bunker_mdo'	: 0.0,
		'bunker_vlsfo'  : 0.0,
		'bunker_ulsfo'  : 0.0,
	}
	if bunkering_details:
		for b in bunkering_details:
			total_bunkering['bunker_hsfo']+=b.hsfo
			total_bunkering['bunker_lsfo']+=b.lsfo
			total_bunkering['bunker_lsmgo']+=b.lsmgo
			total_bunkering['bunker_mgo']+=b.mgo
			total_bunkering['bunker_mdo']+=b.mdo
			total_bunkering['bunker_vlsfo']+=b.vlsfo
			total_bunkering['bunker_ulsfo']+=b.ulsfo
			bunkering_det.append({
			'date'	: str(b.date),
			'hsfo'	: b.hsfo,
			'lsfo'	: b.lsfo,
			'lsmgo'	: b.lsmgo,
			'mgo'	: b.mgo,
			'mdo'	: b.mdo,
			'vlsfo' : b.vlsfo,
			'ulsfo' : b.ulsfo,
			})
	return bunkering_det,total_bunkering


def pool_handler(request):
	if check_user_type.check_valid(request.user):
		pool = models.Pool.objects.all()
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
	else:
		return HttpResponseRedirect('/hb/user_login')

def ship_handler(request):
	if check_user_type.check_valid(request.user):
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
	else:
		return HttpResponseRedirect('/hb/user_login')

def voyage_handler(request):
	if check_user_type.check_valid(request.user):
		ship_id 	= request.GET['id']
		ship 		= models.Ship.objects.filter(id=ship_id)
		voyage_list = models.Voyage.objects.filter(ship=ship)
		voyage 		= []
		for v in voyage_list:
			voyage.append({
				'id':v.id,
				'voyage_no':v.voyage_no,
				})
		return HttpResponse(json.dumps(voyage))
	else:
		return HttpResponseRedirect('/hb/user_login')

def dht_select(request):
	if check_user_type.check_valid(request.user):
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
	else:
		return HttpResponseRedirect('/hb/user_login')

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

def view_dht(request):
	if check_user_type.check_valid(request.user):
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
		total_ch_fo = float(dht_head.ch_FO) + float(dht_head.ch_MGO) + float(dht_head.ch_LSFO) + float(dht_head.ch_LSMGO)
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
			'boiler_cargo_heating_foc'		:	total_ch_fo,#dht_head.boiler_cargo_heating_foc,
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
			'fo_total'						:	total_ch_fo,#dht_head.boiler_cargo_heating_foc,
			'only_total'					: 	total_ch_fo,#dht_head.boiler_cargo_heating_foc

		}

		#dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)
		if len_remote==count:
			dht_grade_wise_data = find_remote_temp(DHT_tank_wise, dht_head.voyage.total_grades)

		elif len_default==count:
			dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)

		elif len_manual==count:
			dht_grade_wise_data = find_manual_temp(DHT_tank_wise, dht_head.voyage.total_grades)

		################################################################################################################################################################################################################################################
		check_rem  = 0
		check_man  = 0
		check_both = 0
		check_faren = 0
		show = ''
		for dht_id in DHT_tank_wise:
			if dht_id.avg_temp>80:
				check_faren = 'checked'
				show = 'block'
			else:
				check_faren = ''
				show = 'none'
			if dht_id.remote!=0 and dht_id.manual==0:
				check_rem = 'checked'
			elif dht_id.remote==0 and dht_id.manual==0:
				check_rem = 'checked'
				check_man = 'checked'
				#check_both = 'checked'
			elif dht_id.remote==0 and dht_id.manual!=0:
				check_man = 'checked'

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
			'dht_grade_wise_data' 	: dht_grade_wise_data,
			'check_rem'				: check_rem,
			'check_both'			: check_both,
			'check_man'				: check_man,
			'check_faren' 			: check_faren,
			'show'					: show,
		}
		return render_to_response('data_display/View_DHT.html', contest)
		return HttpResponse(json.dumps(contest))
	else:
		return HttpResponseRedirect('/hb/user_login')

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
	if check_user_type.check_valid(request.user):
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
	else:
		return HttpResponseRedirect('/hb/user_login')

def view_base_chp(request):
	if check_user_type.check_valid(request.user):
		vessel_list = models.Ship.objects.all()
		pool = models.Pool.objects.all()
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})
		return render_to_response("data_display/view_chp.html", { 'vessel_list' : vessel_list ,'pool_list' :pool_list})
	else:
		return HttpResponseRedirect('/hb/user_login')


def voyage_selecthandler_chp(request):
	if check_user_type.check_valid(request.user):
		id_ship =  request.GET['ship_id']
		voyages = models.Voyage.objects.filter(ship_id=id_ship)
		voyage_list = []
		for vg in voyages:
			voyage_list.append({
				'voy_id': vg.id,
				'voy_no': vg.voyage_no,
				})

		return HttpResponse(json.dumps(voyage_list))
	else:
		return HttpResponseRedirect('/hb/user_login')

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
	if check_user_type.check_valid(request.user):
		if 'id' in request.GET:
			voy_id 				= request.GET['id']
			voyage 				= models.Voyage.objects.filter( id = voy_id )
			last_chp_date      	= models.InitialReport.objects.filter(voyage = voyage ).order_by('-chp_end_date')[0].chp_end_date
			latest_update_date 	= models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=last_chp_date ).order_by('-update_date')[0].update_date
			chp 				= models.CargoHeatingPlan.objects.filter(voyage = voyage,update_date__gte=latest_update_date).order_by('date', 'cargo')
			#chp 				= models.CargoHeatingPlan.objects.filter(voyage = voyage).order_by('-update_date').select_related('cargo')
			forAdditionalFOC	= models.CargoHeatingPlan.objects.filter(voyage = voyage, date__gt=last_chp_date).order_by('date').select_related('cargo')
			# for f in forAdditionalFOC:
				# print f.foc
			IR 					= models.InitialReport.objects.filter(voyage = voyage)[0]
			counter 		    = -1
			chp_data 		    = []
			grade_data 		    = []
			prev_date 		    = chp[0].date
			prev_cargo_no 	    = []
			x 					= 0
			extrafoc  			= []

			for ch in chp:
				try:
					f_etb_load_port  = (ch.cargo.etb_load_port).strftime('%d-%b-%Y')
				except:
					f_etb_load_port = ''


				try:
					f_etd_load_port  = (ch.cargo.etd_load_port).strftime('%d-%b-%Y')
				except:
					f_etd_load_port  = ""	
				try:
					f_eta_disch_port = (ch.cargo.eta_discharge_port).strftime('%d-%b-%Y')
				except:
					f_eta_disch_port = ""	
				try:
					f_etd_disch_port = (ch.cargo.etd_discharge_port).strftime('%d-%b-%Y')
				except:
					f_etd_disch_port = ""	

				f_chp_start_date = (ch.cargo.chp_start_date).strftime('%d-%b-%Y')
				f_chp_end_date   = (ch.cargo.chp_end_date).strftime('%d-%b-%Y')
				#print '--------',f_etb_load_port
				if ch.cargo.specific_gravity!=None:
					sg = ch.cargo.specific_gravity
				else:
					sg = ''

				if ch.cargo.melting_point!=None:
					mp = ch.cargo.melting_point
				else:
					mp = ''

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

						'cargo_grade_no' 		: ch.cargo.cargo_grade_no,
						'cargo_grade_name' 		: ch.cargo.cargo_grade.cargo_grade_name,
						#'pour_point' 			: find_cargo_props(c.cargo_grade)['pour_point'],
						#'cloud_point' 			: find_cargo_props(c.cargo_grade)['cloud_point'],
						'specific_gravity' 		: sg, #c.specific_gravity,#find_cargo_props(ir.cargo_grade)['specific_gravity'],
						'etb_load_port' 		: str(f_etb_load_port),
						'etd_load_port' 		: str(f_etd_load_port),
						'eta_discharge_port' 	: str(f_eta_disch_port),
						'etd_discharge_port' 	: str(f_etd_disch_port),
						#'load_port' 			: find_port(c.load_port, ''),
						#'discharge_port' 		: find_port(c.discharge_port, ''),
						'quantity' 				: ch.cargo.quantity,
						#'load_temp' 			: find_load_discharge_temp(c)['load_temp'],
						#'discharge_temp' 		: find_load_discharge_temp(c)['discharge_temp'],
						'transit_temp_lb' 		: ch.cargo.transit_temp_lb,
						'transit_temp_ub' 		: ch.cargo.transit_temp_ub,
						'cargo_grade_no' 		: ch.cargo.cargo_grade_no,
						'load_temp_txt' 		: ch.cargo.load_temp_txt,
						'discharge_temp_txt' 	: ch.cargo.discharge_temp_txt,
						'transit_temp_txt'		: str(ch.cargo.transit_temp_txt),
						'quantity_txt' 			: ch.cargo.quantity_txt,					
						'laden_leg_distance' 	: ch.cargo.laden_leg_distance,
						'loading_port'			: ch.cargo.loading_port,
						'discharging_port'		: ch.cargo.discharging_port,
						'trans_temp' 			: ch.cargo.trans_temp,
						'p_pt' 					: ch.cargo.pour_point,
						'melting_point'			: mp, #c.melting_point,
						'chp_start' 			: str(f_chp_start_date),
						'chp_end'				: str(f_chp_end_date),
						'cargo_id'				: IR.id,
						'id' 					: ch.id,  # CHP record ID
						})

				if ch.date != prev_date or counter == -1:					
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
						'cond_temp' 		: {ch.cargo.cargo_grade_no : ch.condensate_temp},
						'total_foc' 		: ch.total_foc,
						'power_pack' 		: ch.power_pack,
						'cargo_id'			: ch.cargo_id,
						'id' 				: ch.id,  # CHP record ID

						})
					counter += 1
				else:
					chp_data[counter]['temp'][ch.cargo.cargo_grade_no] = ch.temperature
					chp_data[counter]['foc'][ch.cargo.cargo_grade_no] = ch.foc
					chp_data[counter]['cond_temp'][ch.cargo.cargo_grade_no] = ch.condensate_temp

				prev_date = ch.date

			#aa = sorted(grade_data, reverse=True)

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
	else:
		return HttpResponseRedirect('/hb/user_login')

# def view_pv(request):
# 	if check_user_type.check_valid(request.user):
# 		owner  = 0
# 		chater = 0
# 		ship_list 		=   models.Ship.objects.all()
# 		ship_li = []
# 		flag_maintain={}
# 		for sh in ship_list:
# 			ship_li.append({
# 				'ship_name' : sh.ship_name,
# 				'id'		: sh.id
# 				})

# 		pool = models.Pool.objects.all()
# 		pool_list = []
# 		for p in pool:
# 			pool_list.append({
# 				'id':p.id,
# 				'pool_name':p.pool_name
# 				})
# 		if 'voyage' in request.GET:
# 			cursor          =	connection.cursor()
# 			voyage_id		=	request.GET['voyage']
# 			valid_voyage    =	models.Voyage.objects.filter( id = voyage_id,max_etd_discharge__gt=datetime.now().date()).count()
# 			if valid_voyage>0:
# 			    return HttpResponse(json.dumps("<script> location.replace('/hb/view_pv/');alert('Voyage not completed.')</script>"))
# 			else:
# 			    pass

# 			voyage 			=	models.Voyage.objects.filter( id = voyage_id)[0]
# 			IR_status		=	models.InitialReport.objects.filter(voyage = voyage)
# 			pv_complete 	=	models.Voyage.objects.filter(id=voyage_id)[0]
# 			total_grades	=	voyage.total_grades
# 			ship_list 		=	models.Ship.objects.all()
# 			voyage_header_data = {
# 				'ship_name'			:	voyage.ship.ship_name,
# 				'ship_id'			:	voyage.ship.id,
# 				'pool_id'			:	voyage.ship.pool.id,
# 				'voyage_id'			:	voyage.id,
# 				'pool'				:	voyage.ship.pool,
# 				'client'			:	voyage.ship.pool.client.client_name,
# 				'voyage_no'			:	voyage.voyage_no,
# 				'heating_system'	:	voyage.heating_system,
# 				'total_grades'		:	voyage.total_grades
# 			}


# 			#to get END DATE from Initital Report
# 			Query_CHP		=	"SELECT max(chp_end_date) as end_date from hb_initialreport where voyage_id='"+voyage_id+"'"
# 			cursor.execute(Query_CHP)
# 			end_date 		=	cursor.fetchone()[0]
# 			end_date        =	end_date

# 			Query 			=	"SELECT max(update_date) as update_date from hb_cargoheatingplan where voyage_id='"+voyage_id+"' and date<='"+str(end_date)+"'"
# 			cursor.execute(Query)
# 			latest_date 	=	cursor.fetchone()[0]
# 			#pass the latest date of CHP_Plan
# 			Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date<='"+str(end_date)+"' and update_date='"+str(latest_date)+"' group by cargo_id"
# 			cursor.execute(Qry_Dnt)
# 			focs = cursor.fetchall()
# 			#print Qry_Dnt
# 			#sum of quantity
# 			Qry_Cnt			=	"SELECT sum(quantity) as quantity from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
# 			cursor.execute(Qry_Cnt)
# 			qty = cursor.fetchone()[0]

# 			#sum of total grade wise FOC from hb_cargoheatingplan
# 			Qry_Pnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"'  and date<='"+str(end_date)+"' and update_date='"+str(latest_date)+"'"
# 			cursor.execute(Qry_Pnt)
# 			total_foc 		=	cursor.fetchone()[0]
# 			#print Qry_Pnt
# 			#sum of Additional FOC from CHP
# 			Qry_Adt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date>'"+str(end_date)+"'"
# 			cursor.execute(Qry_Adt)
# 			Adt_foc 		=	cursor.fetchone()[0]
# 			if Adt_foc:
# 				Adt_foc = Adt_foc
# 			else:
# 				Adt_foc = 0
# 			#print 'Additional:',Qry_Adt
# 			#subtract of grade wise eta_load_date and etd_discharge_date from hb_initialreport
# 			Qry_Dct			=	"SELECT DATEDIFF(etd_discharge_port,default_etd_load_port)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
# 			cursor.execute(Qry_Dct)
# 			date_wise 		=	cursor.fetchall()

# 			#sum of Boiler_cargo_heating_foc from DHT Head
# 			Qry_Cat			=	"SELECT sum(Boiler_cargo_heating_foc) as Boiler_cargo_heating_foc from hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' limit 1"
# 			cursor.execute(Qry_Cat)
# 			sum_cargo_heating =	cursor.fetchone()[0]
# 			#difference between Start Date and End Date of CHP
# 			Qry_Dt			=	"SELECT DATEDIFF(chp_end_date,chp_start_date)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
# 			cursor.execute(Qry_Dt)
# 			chp_date_wise 	=	cursor.fetchall()
# 			#Average of sea_temp and air_temp from DHT_Head
# 			Qry_Tny		 =	"SELECT AVG(sea_temp) as avg_sea_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and (sea_temp<>'' or sea_temp<>0)"
# 			cursor.execute(Qry_Tny)
# 			avg_sea_temp = cursor.fetchone()[0]
# 			#for additional FO
# 			Qry_Apt			=	"SELECT additional_FO from hb_initialreport where voyage_id='"+str(voyage_id)+"' limit 1"
# 			cursor.execute(Qry_Apt)
# 			add_sum 		=	cursor.fetchone()[0]
# 			#print 'Additional FO:',add_sum
# 			#print amb_temp
# 			Qry_Wny			=	"SELECT AVG(air_temp) as avg_air_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and (air_temp<>0 or air_temp<>'')"
# 			cursor.execute(Qry_Wny)
# 			avg_air_temp 	=	cursor.fetchone()[0]
# 			if avg_sea_temp==None and avg_air_temp!=None:
# 			 	amb_temp 		=	(0 + avg_air_temp)
# 			elif avg_sea_temp!=None and avg_air_temp==None:
# 				amb_temp 		=	(0 + avg_sea_temp)
# 			elif avg_sea_temp!=None and avg_air_temp!=None:
# 				amb_temp 		=	((avg_air_temp + avg_sea_temp)/2)
# 			sum_cargo 		= 	sum_cargo_heating

# 			#Calculation for PV and DHT
# 			Qry_Lst			=	"SELECT SUM(ch_FO) as sum_ch_FO, SUM(ch_MGO) as sum_ch_MGO, SUM(ch_LSFO) as sum_ch_LSFO, SUM(ch_LSMGO) as sum_ch_LSMGO from hb_dht_head where voyage_id='"+str(voyage_id)+"'"
# 			cursor.execute(Qry_Lst)
# 			sum_ch_FO 		=	cursor.fetchall()
# 			fo    			=   sum_ch_FO[0][0]
# 			mgo   			=   sum_ch_FO[0][1]
# 			lsfo  			=   sum_ch_FO[0][2]
# 			lsmgo 			=   sum_ch_FO[0][3]
# 			if fo:
# 				fo = fo
# 			else:
# 				fo = 0
# 			if mgo:
# 				mgo = mgo
# 			else:
# 				mgo = 0
# 			if lsfo:
# 				lsfo = lsfo
# 			else:
# 				lsfo = 0
# 			if lsmgo:
# 				lsmgo = lsmgo
# 			else:
# 				lsmgo = 0
# 			act_fo = fo+mgo+lsfo+lsmgo

# 			if act_fo!=0:
# 				try:
# 					chp_fo 	= total_foc*(fo/act_fo)
# 				except:
# 					chp_fo 	= 0
# 				try:
# 					chp_mgo = total_foc*(mgo/act_fo)
# 				except:
# 					chp_mgo = 0
# 				try:
# 					chp_lsfo = total_foc*(lsfo/act_fo)
# 				except:
# 					chp_lsfo = 0
# 				try:
# 					chp_lsmgo = total_foc*(lsmgo/act_fo)
# 				except:
# 					chp_lsmgo = 0
# 			else:
# 				chp_fo 		= 0
# 				chp_mgo 	= 0
# 				chp_lsfo 	= 0
# 				chp_lsmgo 	= 0

# 			#for checking client name
# 			#print voyage.ship.pool.client.client_name
# 			if(voyage.ship.pool.client.client_name=="Navig8 Chemical" or voyage.ship.pool.client.client_name=="Stena Weco"):
# 				pv_cal = cl.Benchmark_VEG
# 			elif(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
# 				pv_cal = cl.Benchmark
# 			else:
# 				pv_cal=cl.Benchmark

# 			ir_details 			= []
# 			counter 			= 0
# 			ctm_days_sum 		= 0
# 			sum_cargo_heating 	= 0
# 			totalbench 			= 0
# 			ct 					= 0

# 			dht_details = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
# 			combined_dic_benchmark = {}
# 			for dh in dht_details:
# 				_, _, grade_wise_bench = daily_benchmark.get_benchmark_cons_for_day(dh,flag_maintain,'normal')
# 				for grade_det in grade_wise_bench:
# 					if grade_det['grade_no'] in combined_dic_benchmark:
# 						combined_dic_benchmark[grade_det['grade_no']]['total_bm']+= grade_det['bench_cons']
# 						#print "1st code date-",dh.date,"grade-",grade_det['grade_no'],"cons.",grade_det['bench_cons']
# 						if grade_det['bench_cons']!=0:
# 							combined_dic_benchmark[grade_det['grade_no']]['count']+= 1.0
# 					else:
# 						combined_dic_benchmark[grade_det['grade_no']] = {}
# 						combined_dic_benchmark[grade_det['grade_no']]['total_bm'] = grade_det['bench_cons']

# 						if grade_det['bench_cons']==0.0:
# 							combined_dic_benchmark[grade_det['grade_no']]['count'] = 0.0
# 						else:
# 							combined_dic_benchmark[grade_det['grade_no']]['count'] = 1.0
# 						#print 'KAHA H ye',dh.date,grade_det['bench_cons']
# 					# print "--------------------",combined_dic_benchmark[grade_det['grade_no']]['count']

# 			for gd in combined_dic_benchmark:
# 				#print "XXXXXXXXXXXXXXXXXXXXXXXXXXX",combined_dic_benchmark[gd]['count'],combined_dic_benchmark[grade_det['grade_no']]['total_bm']
# 				if combined_dic_benchmark[gd]['count']==0.0:
# 					combined_dic_benchmark[gd]['avg_bm']=0
# 				else:
# 					combined_dic_benchmark[gd]['avg_bm'] = combined_dic_benchmark[gd]['total_bm'] / combined_dic_benchmark[gd]['count']


# 			for ir in IR_status:
# 				fact = 1
# 				if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
# 					fact = 1
# 					#print 'calculation:',fact
# 				else:
# 					fact = 1
# 				if ir.trans_temp is None:
# 					pv = 0
# 				else:
# 					if ir.actual_benchmark is None:
# 						# pv = pv_cal(ir.trans_temp,amb_temp,ir.quantity)
# 						# pv=pv*fact;
# 						#print '--==',pv
# 						pv=ir.actual_benchmark
# 					else:
# 						pv=ir.actual_benchmark
# 				try:
# 					if focs:
# 						ch_foc=focs[counter][0]
# 					else:
# 						ch_foc=0
# 				except:
# 					ch_foc = 0

# 				############for IDL
# 				Qry_IDL		=	"SELECT idl from hb_dht_head where voyage_id='"+str(voyage_id)+"' and idl='1'"
# 				cursor.execute(Qry_IDL)
# 				info_idl 	=	cursor.fetchall()
# 				try:
# 					idl 	= 	info_idl[0][0]
# 				except:
# 					idl = 0
# 				if idl!='1':
# 					try:
# 						IDL_DATE = date_wise[counter][0]
# 					except:
# 						pass
# 					try:
# 						ILD_CHP = chp_date_wise[counter][0]
# 					except:
# 						pass
# 				else:
# 					vg 				 =	models.Voyage.objects.filter( id = voyage_id)[0]
# 					tot_grade		 =	vg.total_grades
# 					for w in range(0,tot_grade):
# 						try:
# 							IDL_DATE = date_wise[counter][0]
# 							ILD_CHP  = chp_date_wise[counter][0]
# 						except:
# 							IDL_DATE = 0
# 							ILD_CHP  = 0
# 				# chart_prop=0
# 				# chart_own=0
# 				check_appo = models.apportionment_export.objects.filter(cargo_id_id=ir.id).count()
# 				# print "***************************",check_appo
# 				appo_prop_cons   = "SELECT sum(prop_charter_cons),sum(prop_owner_cons) from hb_apportionment_export where cargo_id_id='"+str(ir.id)+"' group by cargo_id_id"
# 				cursor.execute(appo_prop_cons)
# 				appo_details     = cursor.fetchall()
# 				if not total_foc:
# 					total_foc=0
# 				total_chp_foc = total_foc + Adt_foc
# 				# print "=======888888888888888888888888============================",appo_details[0][0]
# 				if check_appo>0 and total_chp_foc>appo_details[0][0]:
# 					for x in appo_details:
# 						prop_charter = x[0]
# 						prop_owner   = x[1]
# 						# print "*",prop_charter,prop_owner
# 				else:
# 					prop_charter=-1
# 					prop_owner=-1
# 						# chart_prop+=prop_charter
# 						# chart_own+=prop_owner
# 				#print "*------------",prop_charter,prop_owner

# 				#print pv
# 				pv_pass_data = {
# 					'voyage_id' 		 :  ir.voyage_id,
# 					'cargo_grade'		 :	ir.cargo_grade.cargo_grade_name,
# 					'quantity'			 :	ir.quantity,
# 					'load_temp'			 :	ir.load_temp,
# 					'discharge_temp'	 :	ir.discharge_temp,
# 					'trans_temp'		 :	ir.trans_temp,
# 					'etd_load_port'		 :	ir.etd_load_port,
# 					'etd_discharge_port' :	ir.etd_discharge_port,
# 					'chp_start_from'	 :  ir.chp_start_date,
# 					'chp_end_to'		 : 	ir.chp_end_date,
# 					'foc'				 :	ch_foc,
# 					'date_wise'			 :	IDL_DATE,
# 					'chp_date_wise'		 :	ILD_CHP,
# 					'discharge_temp_pv'  :  ir.discharge_temp_pv,
# 					'check_appo'		 :	check_appo,
# 					'chart_prop'		 :  prop_charter,
# 					'own_prop'		 	 :  prop_owner,
# 				}
# 				pv_calc =0
# 				#print pv_pass_data['cargo_grade']
# 				pv_raise = 1
# 				ctm_days_data = cl.GenPV1(pv_pass_data)
# 				ctm_days_sum+=ctm_days_data['ctm_act_days']

# 				sum_data_cargo		= cl.GenPV1(pv_pass_data)
# 				sum_cargo_heating   = sum_cargo_heating+sum_data_cargo['actual_raised']

# 				pv_raise = 	cl.GenPV1(pv_pass_data)
# 				act_raise = (ir.discharge_temp - ir.load_temp)*ir.quantity*0.00007
# 				raise_apo = pv_raise['actual_raised'] - act_raise
# 				days = pv_pass_data['date_wise']
# 				try:
# 				    bench_appo = raise_apo/days
# 				except:
# 				    bench_appo = 0
# 				#print "llllllllllllllll",bench_appo
# 				# print "----",act_raise,"raise",pv_raise['actual_raised'],"bench_appo",bench_appo
# 				if bench_appo>0:
# 					vare = bench_appo
# 				else:
# 					vare = 0
# 				#print "666666666666666666",vare
# 				# print  "------act_raise",act_raise,"-----",pv_raise['actual_raised'],"raise_apo",raise_apo
# 				# print "*************",pv_pass_data['check_appo']
# 				if pv_pass_data['check_appo']>0:
# 					if combined_dic_benchmark[ir.cargo_grade_no]['avg_bm']==0.0:
# 						vare = 0
# 						bench_day = combined_dic_benchmark[ir.cargo_grade_no]['avg_bm'] - vare
# 					else:
# 						bench_day = combined_dic_benchmark[ir.cargo_grade_no]['avg_bm'] - vare
# 					# print "==========",bench_day
# 				else:
# 					bench_day = combined_dic_benchmark[ir.cargo_grade_no]['avg_bm']
# 					# print "----------",bench_day
# 				# bench_day = combined_dic_benchmark[ir.cargo_grade_no]['avg_bm']


# 				ir_details.append({
# 					'cargo_grade'		: ir.cargo_grade.cargo_grade_name,
# 					'quantity'			: ir.quantity,
# 					'load_temp'			: ir.load_temp,
# 					'discharge_temp'	: ir.discharge_temp,
# 					'trans_temp'		: ir.trans_temp,
# 					'etd_load_port'		: ir.etd_load_port,
# 					'etd_discharge_port': ir.etd_discharge_port,
# 					'chp_start_from'	: ir.chp_start_date,
# 					'chp_end_to'		: ir.chp_end_date,
# 					'foc'				: ch_foc,
# 					'date_wise'			: IDL_DATE,
# 					'chp_date_wise'		: ILD_CHP,
# 					'pv'				: pv,#1.0*pv,
# 					'pv_calc_fields'	: pv_raise,#cl.GenPV1(pv_pass_data),
# 					'grade_no'			: ir.cargo_grade_no,
# 					'pv_cal'			: bench_day, #pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact,
# 					'raise'				: ctm_days_data['actual_raised'],
# 					'discharge_temp_pv' : ir.discharge_temp_pv,
# 					'percent_factor' 	: ir.percent_factor,
# 					})




# 				if ir.actual_benchmark is None:
# 					try:
# 						bench	 = (1.0*pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact)
# 						totalbench += bench
# 					except:
# 						totalbench = 0.0
# 				else:
# 					bench=ir.actual_benchmark
# 					totalbench += bench
# 				counter+=1
# 				ct+=1

# 			raise1 = (sum_cargo-sum_cargo_heating)
# 			if raise1<0:
# 				diff_raise = 0
# 			else:
# 				diff_raise = (sum_cargo-sum_cargo_heating)

# 			# voy = models.Voyage.objects.filter(id=voyage_id)[0]
# 			# tg  = voy.total_grades
# 			for ir in ir_details:
# 				if not total_foc:
# 					total_foc=0
# 				if add_sum ==  None:
# 					add_sum = 0
# 				try:
# 					ir['factor'] = ir['pv_calc_fields']['ctm_act_days']/ctm_days_sum
# 				except:
# 					ir['factor'] =	0

# 				#ir['diff_main']=(sum_maintain - sum_raise)*ir['percent_factor']
# 				#ir['maintain_eeoi']=ir['diff_main']+ir['raise']
# 				# print "*------------",ir.prop_charter

# 				if ir['pv_calc_fields']['maintain_cons']!=-1:
# 					ir['raise_maintain']=ir['pv_calc_fields']['maintain_cons']
# 				else:
# 					raise_maintain = ir['factor']*diff_raise #*ir['percent_factor']
# 					if raise_maintain<0:
# 						ir['raise_maintain'] = 0
# 					else:
# 						ir['raise_maintain'] = raise_maintain
# 					# if pv_pass_data['']==0:
# 					# 	print '_______',ir['pv_calc_fields']['actual_raised']
# 					# 	ir['pv_calc_fields']['own']  = raise_maintain
# 					# 	ir['pv_calc_fields']['ch']   = ir['pv_calc_fields']['actual_raised']
# 					#print '_____',ir['pv_calc_fields']['own']


# 				ir['total_actual']	 = ir['raise_maintain'] + ir['pv_calc_fields']['actual_raised']
# 				try:
# 					ir['actual_per_day'] = ir['raise_maintain']/ir['date_wise']
# 				except:
# 					ir['actual_per_day'] = 0

# 				ir['new_maintain']	 = ir['factor'] * ((total_foc + add_sum) - sum_cargo_heating) #for calling from PV to EEOI
# 				ir['total_new_proj'] = ir['pv_calc_fields']['actual_raised'] + ir['new_maintain'] #for calling from PV to EEOI
# 				#print '_________',ir['total_new_proj']
# 				# #################################:-2015-12-16-:#######################################
# 				# ir_temp 			 = models.InitialReport.objects.filter(voyage_id=voyage_id,cargo_grade_no=ir['grade_no'])[0]
# 				# ir_temp.project_temp = ir['total_new_proj']
# 				# ir_temp.save()
# 				# ######################################################################################
# 				ir_db 				 = models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=ir['grade_no'])[0]
# 				ir_db.raise_temp 	 = ir['raise']
# 				ir_db.maintain_temp  = ir['raise_maintain']
# 				ir_db.save()

# 				if voyage.total_bench is None or voyage.total_bench==0:
# 					totalbench=totalbench
# 				else:
# 					totalbench=voyage.total_bench
# 			for i in ir_details:
# 				if i['percent_factor']!=0:
# 					#print "ikjsbahihjbsuahd",i['percent_factor']
# 					i['raise_maintain']=diff_raise*i['percent_factor']
# 					i['actual_per_day'] = i['raise_maintain']/i['date_wise']
# 					i['total_actual']=i['raise_maintain']+i['pv_calc_fields']['actual_raised']
# 				# 	diff_raise  = i['raise_maintain']
# 				# 	sum_cargo   = diff_raise + i['raise']
# 				# 	ir_b 				 = models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=i['grade_no'])[0]
# 				# 	ir_b.maintain_temp   = diff_raise
# 				# 	ir_b.save()

# 			# print "-------",total_foc,"-------",Adt_foc, "--------",sum_cargo_heating


# 			#print '------------>',diff_raise
# 			context = {
# 				'ir_details'			:	ir_details,
# 				'total_grades'			:	total_grades,
# 				'qty'					:	qty,
# 				'total_foc'				:	total_foc,
# 				'voyage_header_data'	:	voyage_header_data,
# 				'sum_cargo'				:	sum_cargo,
# 				'sum_cargo_heating'		:	sum_cargo_heating,
# 				'diff_raise'			:	diff_raise,
# 				'ctm_days_sum'			:	ctm_days_sum,
# 				'total_bench'			:	totalbench,
# 				'additional_FO'			:	total_foc+Adt_foc,
# 				'total_maintain'		:	((total_foc + Adt_foc) - sum_cargo_heating),
# 				'eeoi' 					:	"/hb/EEOI/?voyage="+ str(voyage_id),
# 				'hla' 					:	"/hb/view_hla/?voy_id="+ str(voyage_id),
# 				'ir'					:	"/hb/view_edit_ir/?voy_id="+ str(voyage_id),
# 				'view_chp'				:	"/hb/view_chp/?voyage="+ str(voyage_id),
# 				'ship_list'				:   ship_li,
# 				'blank'					:   1,
# 				'pv_date'				:	pv_complete.pv_complete_date,
# 				'remark'				:	pv_complete.remark,
# 				'chp_fo' 				:	chp_fo,
# 				'chp_mgo' 				:	chp_mgo,
# 				'chp_lsfo' 				:	chp_lsfo,
# 				'chp_lsmgo' 			:	chp_lsmgo,
# 				'view_chp'				: 	"/hb/view_base_chp/?voy_id="+ str(voyage_id),
# 				'pool_list' 			: 	pool_list,
# 				'remark_for_pv'			:	pv_complete.remark_for_pv,
# 				'column_for_pv'			: 	pv_complete.column_for_pv,
# 			}

# 			return render_to_response("data_display/view_pv.html",context)
# 		else:
# 			ship_list = models.Ship.objects.all()
# 			ship_li = []
# 			for sh in ship_list:
# 				ship_li.append({
# 				'ship_name' : sh.ship_name,
# 				'id'		: sh.id
# 				})
# 			pool = models.Pool.objects.all()
# 			pool_list = []
# 			for p in pool:
# 				pool_list.append({
# 					'id':p.id,
# 					'pool_name':p.pool_name
# 					})
# 			context = {
# 				'ir_details'         : 0,
# 				'voyage_header_data' : 0,
# 				'blank'				 : 0,
# 				'ship_list'	         : ship_li,
# 				'pool_list' 		 : pool_list,
# 			}

# 		return render_to_response("data_display/view_pv.html",context)
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')
# 	#return HttpResponse(json.dumps(pv_details))

def view_pv(request):
	if check_user_type.check_valid(request.user):
		owner  = 0
		chater = 0
		ship_list 		=   models.Ship.objects.all()
		ship_li = []
		flag_maintain={}
		for sh in ship_list:
			ship_li.append({
				'ship_name' : sh.ship_name,
				'id'		: sh.id,
				'pool_name' : sh.pool.pool_name,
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
			valid_voyage    =	models.Voyage.objects.filter( id = voyage_id,max_etd_discharge__gt=datetime.now().date()).count()
			if valid_voyage>0:
			    return HttpResponse(json.dumps("<script> location.replace('/hb/view_pv/');alert('Voyage not completed.')</script>"))
			else:
			    pass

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

			Query 			=	"SELECT max(update_date) as update_date from hb_cargoheatingplan where voyage_id='"+voyage_id+"' and date<='"+str(end_date)+"'"
			cursor.execute(Query)
			latest_date 	=	cursor.fetchone()[0]
			#pass the latest date of CHP_Plan
			Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date<='"+str(end_date)+"' and update_date='"+str(latest_date)+"' group by cargo_id"
			cursor.execute(Qry_Dnt)
			focs = cursor.fetchall()
			#print Qry_Dnt
			#sum of quantity
			Qry_Cnt			=	"SELECT sum(quantity) as quantity from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
			cursor.execute(Qry_Cnt)
			qty = cursor.fetchone()[0]

			#sum of total grade wise FOC from hb_cargoheatingplan
			Qry_Pnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date<='"+str(end_date)+"' and update_date='"+str(latest_date)+"'"
			cursor.execute(Qry_Pnt)
			total_foc 		=	cursor.fetchone()[0]
			#print Qry_Pnt
			#sum of Additional FOC from CHP
			Qry_Adt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date>'"+str(end_date)+"'"
			cursor.execute(Qry_Adt)
			Adt_foc 		=	cursor.fetchone()[0]
			if Adt_foc:
				Adt_foc = Adt_foc
			else:
				Adt_foc = 0

			#print 'Additional:',Qry_Adt
			#subtract of grade wise eta_load_date and etd_discharge_date from hb_initialreport
			Qry_Dct			=	"SELECT DATEDIFF(etd_discharge_port,default_etd_load_port)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
			cursor.execute(Qry_Dct)
			date_wise 		=	cursor.fetchall()

			#sum of Boiler_cargo_heating_foc from DHT Head
			Qry_Cat			=	"SELECT sum(Boiler_cargo_heating_foc) as Boiler_cargo_heating_foc from hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' limit 1"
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
			if avg_sea_temp==None and avg_air_temp!=None:
			 	amb_temp 		=	(0 + avg_air_temp)
			elif avg_sea_temp!=None and avg_air_temp==None:
				amb_temp 		=	(0 + avg_sea_temp)
			elif avg_sea_temp!=None and avg_air_temp!=None:
				amb_temp 		=	((avg_air_temp + avg_sea_temp)/2)

			# if voyage.bp_formula!=1:
			# 	if voyage.cost_clause=='All consumption on Charterers Account':
			# 		sum_cargo = 0.0
			# 	elif voyage.cost_clause=='All consumption on Owners Account':
			sum_cargo 		= 	sum_cargo_heating
			# 	else:
			# 		sum_cargo 		= 	sum_cargo_heating
			# print '========;;',voyage.bp_formula,'====',voyage.cost_clause

			#Calculation for PV and DHT
			Qry_Lst			=	"SELECT SUM(ch_FO) as sum_ch_FO, SUM(ch_MGO) as sum_ch_MGO, SUM(ch_LSFO) as sum_ch_LSFO, SUM(ch_LSMGO) as sum_ch_LSMGO, SUM(ch_ULSFO) as sum_ch_ulsfo, SUM(ch_VLSFO) as sum_ch_vlsfo, SUM(power_FO) as sum_power_fo, SUM(power_MGO) as sum_power_mgo, SUM(power_LSFO) as sum_power_lsfo, SUM(power_LSMGO) as sum_power_lsmgo, SUM(power_ulsfo) as sum_power_ulsfo, SUM(power_vlsfo) as sum_power_vlsfo, SUM(power_LSMDO) as sum_power_lsmdo, SUM(ch_MDO) as sum_ch_mdo from hb_dht_head where voyage_id='"+str(voyage_id)+"'"
			cursor.execute(Qry_Lst)
			sum_ch_FO 		=	cursor.fetchall()
			fo    			=   sum_ch_FO[0][0]
			lsfo  			=   sum_ch_FO[0][2]
			vlsfo 			=   sum_ch_FO[0][5]
			ulsfo 			=   sum_ch_FO[0][4]
			mgo   			=   sum_ch_FO[0][1]
			lsmgo 			=   sum_ch_FO[0][3]
			lsmdo			=   sum_ch_FO[0][13]

			fo_pck			= sum_ch_FO[0][6]
			lsfo_pck 		= sum_ch_FO[0][8]
			vlsfo_pck 		= sum_ch_FO[0][11]
			ulsfo_pck 		= sum_ch_FO[0][10]
			mgo_pck  		= sum_ch_FO[0][7]
			lsmgo_pck 		= sum_ch_FO[0][9]
			lsmdo_pck 		= sum_ch_FO[0][12]

			#print '======FO PACk',sum_ch_FO[0][6],'=======LSFO PCK', sum_ch_FO[0][8],'=====VLSFO PCK',sum_ch_FO[0][11],'=====ULSFO PCK',sum_ch_FO[0][10],'=====MGO PCK',sum_ch_FO[0][7],'=====LSMGO PCK',sum_ch_FO[0][9],'=====MDO PCK',sum_ch_FO[0][12],

			#print '======FO',sum_ch_FO[0][0],'=======LSFO', sum_ch_FO[0][2],'=====VLSFO',sum_ch_FO[0][5],'=====ULSFO',sum_ch_FO[0][4],'=====MGO',sum_ch_FO[0][1],'=====LSMGO',sum_ch_FO[0][3],'=====MDO',sum_ch_FO[0][13]


			if fo:
				fo = fo
			else:
				fo = 0
			if mgo:
				mgo = mgo
			else:
				mgo = 0
			if lsfo:
				lsfo = lsfo
			else:
				lsfo = 0
			if lsmgo:
				lsmgo = lsmgo
			else:
				lsmgo = 0
			if ulsfo:
				ulsfo = ulsfo
			else:
				ulsfo = 0
			if vlsfo:
				vlsfo = vlsfo
			else:
				vlsfo = 0

			if lsmdo:
				lsmdo = lsmdo
			else:
				lsmdo = 0

			if fo_pck:
				fo_pck = fo_pck
			else:
				fo_pck = 0

			if mgo_pck:
				mgo_pck = mgo_pck
			else:
				mgo_pck = 0

			if lsfo_pck:
				lsfo_pck = lsfo_pck
			else:
				lsfo_pck = 0

			if lsmgo_pck:
				lsmgo_pck = lsmgo_pck
			else:
				lsmgo_pck = 0

			if ulsfo_pck:
				ulsfo_pck = ulsfo_pck
			else:
				ulsfo_pck = 0

			if vlsfo_pck:
				vlsfo_pck = vlsfo_pck
			else:
				vlsfo_pck = 0

			if lsmdo_pck:
				lsmdo_pck = lsmdo_pck
			else:
				lsmdo_pck = 0

			act_fo = fo+mgo+lsfo+lsmgo+vlsfo+ulsfo+lsmdo+fo_pck+mgo_pck+lsfo_pck+lsmgo_pck+ulsfo_pck+vlsfo_pck+lsmdo_pck
			if act_fo!=0:
				try:
					chp_fo 	= total_foc*(fo/act_fo)
				except:
					chp_fo 	= 0
				try:
					chp_mgo = total_foc*(mgo/act_fo)
				except:
					chp_mgo = 0
				try:
					chp_lsfo = total_foc*(lsfo/act_fo)
				except:
					chp_lsfo = 0
				try:
					chp_lsmgo = total_foc*(lsmgo/act_fo)
				except:
					chp_lsmgo = 0
				try:
					chp_vlsfo = total_foc*(vlsfo/act_fo)
				except:
					chp_vlsfo = 0
				try:
					chp_ulsfo = total_foc*(ulsfo/act_fo)
				except:
					chp_ulsfo = 0

				try:
					chp_lsmdo = total_foc*(lsmdo/act_fo)
				except:
					chp_lsmdo = 0

				try:
					chp_fo_pck = total_foc*(fo_pck/act_fo)
				except:
					chp_fo_pck = 0

				try:
					chp_lsfo_pck = total_foc*(lsfo_pck/act_fo)
				except:
					chp_lsfo_pck = 0

				try:
					chp_mgo_pck = total_foc*(mgo_pck/act_fo)
				except:
					chp_mgo_pck = 0

				try:
					chp_vlsfo_pck = total_foc*(vlsfo_pck/act_fo)
				except:
					chp_vlsfo_pck = 0

				try:
					chp_ulsfo_pck = total_foc*(ulsfo_pck/act_fo)
				except:
					chp_ulsfo_pck = 0

				try:
					chp_lsmgo_pck = total_foc*(lsmgo_pck/act_fo)
				except:
					chp_lsmgo_pck = 0

				try:
					chp_lsmdo_pck = total_foc*(lsmdo_pck/act_fo)
				except:
					chp_lsmdo_pck = 0


			else:
				chp_fo 		     = 0
				chp_mgo 	     = 0
				chp_lsfo 	     = 0
				chp_lsmgo 	     = 0
				chp_ulsfo	     = 0
				chp_vlsfo 	     = 0
				chp_lsmdo 		 = 0
				chp_fo_pck    	 = 0
				chp_lsfo_pck     = 0
				chp_mgo_pck      = 0
				chp_vlsfo_pck    = 0
				chp_ulsfo_pck    = 0
				chp_lsmgo_pck    = 0
				chp_lsmdo_pck    = 0

			#for checking client name
			#print voyage.ship.pool.client.client_name
			if(voyage.ship.pool.client.client_name=="Navig8 Chemical" or voyage.ship.pool.client.client_name=="Stena Weco"):
				pv_cal = cl.Benchmark_VEG
			elif(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
				pv_cal = cl.Benchmark
			else:
				pv_cal=cl.Benchmark

			ir_details 			= []
			counter 			= 0
			ctm_days_sum 		= 0
			sum_cargo_heating 	= 0
			totalbench 			= 0
			ct 					= 0

			dht_details = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
			combined_dic_benchmark = {}
			for dh in dht_details:
				_, _, grade_wise_bench = daily_benchmark.get_benchmark_cons_for_day(dh,flag_maintain,'normal')
				for grade_det in grade_wise_bench:
					if grade_det['grade_no'] in combined_dic_benchmark:
						combined_dic_benchmark[grade_det['grade_no']]['total_bm']+= grade_det['bench_cons']
						#print "1st code date-",dh.date,"grade-",grade_det['grade_no'],"cons.",grade_det['bench_cons']
						if grade_det['bench_cons']!=0:
							combined_dic_benchmark[grade_det['grade_no']]['count']+= 1.0
					else:
						combined_dic_benchmark[grade_det['grade_no']] = {}
						combined_dic_benchmark[grade_det['grade_no']]['total_bm'] = grade_det['bench_cons']

						if grade_det['bench_cons']==0.0:
							combined_dic_benchmark[grade_det['grade_no']]['count'] = 0.0
						else:
							combined_dic_benchmark[grade_det['grade_no']]['count'] = 1.0
						#print 'KAHA H ye',dh.date,grade_det['bench_cons']
					# print "--------------------",combined_dic_benchmark[grade_det['grade_no']]['count']

			for gd in combined_dic_benchmark:
				#print "XXXXXXXXXXXXXXXXXXXXXXXXXXX",combined_dic_benchmark[gd]['count'],combined_dic_benchmark[grade_det['grade_no']]['total_bm']
				if combined_dic_benchmark[gd]['count']==0.0:
					combined_dic_benchmark[gd]['avg_bm']=0
				else:
					combined_dic_benchmark[gd]['avg_bm'] = combined_dic_benchmark[gd]['total_bm'] / combined_dic_benchmark[gd]['count']


			for ir in IR_status:
				fact = 1
				if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
					fact = 1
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
				Qry_IDL		=	"SELECT idl from hb_dht_head where voyage_id='"+str(voyage_id)+"' and idl='1'"
				cursor.execute(Qry_IDL)
				info_idl 	=	cursor.fetchall()
				try:
					idl 	= 	info_idl[0][0]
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
					vg 				 =	models.Voyage.objects.filter( id = voyage_id)[0]
					tot_grade		 =	vg.total_grades
					for w in range(0,tot_grade):
						try:
							IDL_DATE = date_wise[counter][0]
							ILD_CHP  = chp_date_wise[counter][0]
						except:
							IDL_DATE = 0
							ILD_CHP  = 0
				# chart_prop=0
				# chart_own=0
				check_appo = models.apportionment_export.objects.filter(cargo_id_id=ir.id).count()
				#print "***************************",check_appo
				appo_prop_cons   = "SELECT sum(prop_charter_cons),sum(prop_owner_cons) from hb_apportionment_export where cargo_id_id='"+str(ir.id)+"' group by cargo_id_id"
				cursor.execute(appo_prop_cons)
				appo_details     = cursor.fetchall()
				if not total_foc:
					total_foc=0
				total_chp_foc = total_foc + Adt_foc
				#print "=======888888888888888888888888============================",appo_details[0][0]
				#print '-----CHP FOC',total_chp_foc,'_____APPO FOC',appo_details[0][0]
				if check_appo>0 and total_chp_foc>appo_details[0][0]:
					for x in appo_details:
						prop_charter = x[0]
						prop_owner   = x[1]
						#print "___",prop_charter,'_______',prop_owner
				else:
					prop_charter=-1
					prop_owner=-1
						# chart_prop+=prop_charter
						# chart_own+=prop_owner
				#print "*------------",prop_charter,prop_owner
				try:
					if ir.voyage.cost_clause=='All consumption on Charterers Account':
						cost_log = 'charter'
					elif ir.voyage.cost_clause=='All consumption on Owners Account':
						cost_log = 'owner'
					else:
						cost_log = ''
				except:
					cost_log = ''

				#print pv
				pv_pass_data = {
					'voyage_id' 		 : ir.voyage_id,
					'cargo_grade'		 : ir.cargo_grade.cargo_grade_name,
					'quantity'			 : ir.quantity,
					'load_temp'			 : ir.load_temp,
					'discharge_temp'	 : ir.discharge_temp,
					'trans_temp'		 : ir.trans_temp,
					'etd_load_port'		 : ir.etd_load_port,
					'etd_discharge_port' : ir.etd_discharge_port,
					'chp_start_from'	 : ir.chp_start_date,
					'chp_end_to'		 : ir.chp_end_date,
					'foc'				 : ch_foc,
					'date_wise'			 : IDL_DATE,
					'chp_date_wise'		 : ILD_CHP,
					'discharge_temp_pv'  : ir.discharge_temp_pv,
					'check_appo'		 : check_appo,
					'chart_prop'		 : prop_charter,
					'own_prop'		 	 : prop_owner,
					'bp_formula' 		 : ir.voyage.bp_formula,
					'cost_list'			 : cost_log
				}
				pv_calc =0
				#print pv_pass_data['cargo_grade']
				pv_raise = 1
				ctm_days_data = cl.GenPV1(pv_pass_data)
				ctm_days_sum+=ctm_days_data['ctm_act_days']
				#print '==========',ctm_days_data['ctm_act_days']

				sum_data_cargo		= cl.GenPV1(pv_pass_data)
				sum_cargo_heating   = sum_cargo_heating+sum_data_cargo['actual_raised']

				pv_raise = 	cl.GenPV1(pv_pass_data)
				act_raise = (ir.discharge_temp - ir.load_temp)*ir.quantity*0.00007
				raise_apo = pv_raise['actual_raised'] - act_raise
				days = pv_pass_data['date_wise']
				try:
				    bench_appo = raise_apo/days
				except:
				    bench_appo = 0
				#print "llllllllllllllll",bench_appo
				#print "----",act_raise,"raise",pv_raise['actual_raised'],"bench_appo",bench_appo
				if bench_appo>0:
					vare = bench_appo
				else:
					vare = 0
				#print "666666666666666666",vare
				# print  "------act_raise",act_raise,"-----",pv_raise['actual_raised'],"raise_apo",raise_apo
				# print "*************",pv_pass_data['check_appo']
				if pv_pass_data['check_appo']>0:
					if combined_dic_benchmark[ir.cargo_grade_no]['avg_bm']==0.0:
						vare = 0
						bench_day = combined_dic_benchmark[ir.cargo_grade_no]['avg_bm'] - vare
					else:
						bench_day = combined_dic_benchmark[ir.cargo_grade_no]['avg_bm'] - vare
					# print "==========",bench_day
				else:
					try:
						bench_day = combined_dic_benchmark[ir.cargo_grade_no]['avg_bm']
					except:
						bench_day = 0.0
					# print "----------",bench_day
				# bench_day = combined_dic_benchmark[ir.cargo_grade_no]['avg_bm']


				ir_details.append({
					'cargo_grade'		: ir.cargo_grade.cargo_grade_name,
					'quantity'			: ir.quantity,
					'load_temp'			: ir.load_temp,
					'discharge_temp'	: ir.discharge_temp,
					'trans_temp'		: ir.trans_temp,
					'etd_load_port'		: ir.etd_load_port,
					'etd_discharge_port': ir.etd_discharge_port,
					'chp_start_from'	: ir.chp_start_date,
					'chp_end_to'		: ir.chp_end_date,
					'foc'				: ch_foc,
					'date_wise'			: IDL_DATE,
					'chp_date_wise'		: ILD_CHP,
					'pv'				: pv,#1.0*pv,
					'pv_calc_fields'	: pv_raise,#cl.GenPV1(pv_pass_data),
					'grade_no'			: ir.cargo_grade_no,
					'pv_cal'			: bench_day, #pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact,
					'raise'				: ctm_days_data['actual_raised'],
					'discharge_temp_pv' : ir.discharge_temp_pv,
					'percent_factor' 	: ir.percent_factor,
					})




				if ir.actual_benchmark is None:
					try:
						bench = (1.0*pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact)
					except:
						bench = 0.0
					totalbench += bench
				else:
					bench=ir.actual_benchmark
					totalbench += bench
				counter+=1
				ct+=1

			try:
				raise1 = (sum_cargo-sum_cargo_heating)
			except:
				raise1 = 0.0
			# print '========',sum_cargo_heating,'========;;',sum_cargo

			if raise1<0:
				diff_raise = 0
			else:
				# try:
				# 	if ir.voyage.bp_formula!=0 or ir.voyage.bp_formula==None:
				# 	    diff_raise = (sum_cargo-sum_cargo_heating)
				# 	else:
				# 		if cost_log=='charter':
				# 			diff_raise = 0.0
				# 		elif cost_log=='owner':
				# 			diff_raise = (sum_cargo-sum_cargo_heating)
				# 		else:
				# 			diff_raise = (sum_cargo-sum_cargo_heating)
				# except:
				diff_raise = (sum_cargo-sum_cargo_heating)

			# voy = models.Voyage.objects.filter(id=voyage_id)[0]
			# tg  = voy.total_grades

			for ir in ir_details:
				if not total_foc:
					total_foc=0
				if add_sum ==  None:
					add_sum = 0
				try:
					ir['factor'] = ir['pv_calc_fields']['ctm_act_days']/ctm_days_sum
				except:
					ir['factor'] =	0

				#ir['diff_main']=(sum_maintain - sum_raise)*ir['percent_factor']
				#ir['maintain_eeoi']=ir['diff_main']+ir['raise']
				# print "*------------",ir.prop_charter

				if ir['pv_calc_fields']['maintain_cons']!=-1:
					ir['raise_maintain']=ir['pv_calc_fields']['maintain_cons']
				else:
					raise_maintain = ir['factor']*diff_raise #*ir['percent_factor']

					if raise_maintain<0:
						ir['raise_maintain'] = 0
					else:
						ir['raise_maintain'] = raise_maintain

					# if pv_pass_data['']==0:
					# 	print '_______',ir['pv_calc_fields']['actual_raised']
					# 	ir['pv_calc_fields']['own']  = raise_maintain
					# 	ir['pv_calc_fields']['ch']   = ir['pv_calc_fields']['actual_raised']
					#print '_____',ir['pv_calc_fields']['own']

				ir['total_actual']	 = ir['raise_maintain'] + ir['pv_calc_fields']['actual_raised']
				try:
					ir['actual_per_day'] = ir['raise_maintain']/ir['date_wise']
				except:
					ir['actual_per_day'] = 0

				ir['new_maintain']	 = ir['factor'] * ((total_foc + add_sum) - sum_cargo_heating) #for calling from PV to EEOI
				ir['total_new_proj'] = ir['pv_calc_fields']['actual_raised'] + ir['new_maintain'] #for calling from PV to EEOI
				#print '_________',ir['total_new_proj']
				# #################################:-2015-12-16-:#######################################
				# ir_temp 			 = models.InitialReport.objects.filter(voyage_id=voyage_id,cargo_grade_no=ir['grade_no'])[0]
				# ir_temp.project_temp = ir['total_new_proj']
				# ir_temp.save()
				# ######################################################################################
				ir_db 				 = models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=ir['grade_no'])[0]
				ir_db.raise_temp 	 = ir['raise']
				ir_db.maintain_temp  = ir['raise_maintain']

				ir_db.save()

				if voyage.total_bench is None or voyage.total_bench==0:
					totalbench=totalbench
				else:
					totalbench=voyage.total_bench
			for i in ir_details:
				if i['percent_factor']!=0:
					#print "ikjsbahihjbsuahd",i['percent_factor'],"======",diff_raise,"====",i['raise'],"====",diff_raise

					i['raise_maintain']=diff_raise*i['percent_factor']
					i['actual_per_day'] = i['raise_maintain']/i['date_wise']
					i['total_actual']=i['raise_maintain']+i['pv_calc_fields']['actual_raised']
					#diff_raise  = i['raise_maintain']
					# sum_cargo   = diff_raise + i['raise']
					# print "========riseeeeeeeeeeeee",diff_raise,"====",i['raise'],"sumcargo==========",sum_cargo
					# ir_b 				 = models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=i['grade_no'])[0]
					# ir_b.maintain_temp   = diff_raise
					# ir_b.save()



			# print "-------",total_foc,"-------",Adt_foc, "--------",sum_cargo_heating
			vgx = models.Voyage.objects.filter(id=voyage_id).first()
			bp_flag = vgx.bp_formula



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
				'view_appo'				:	"/hb/apportion_final/?voyage_id="+ str(voyage_id),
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
				'remark_for_pv'			:	pv_complete.remark_for_pv,
				'column_for_pv'			: 	pv_complete.column_for_pv,
				'chp_ulsfo'				: 	chp_ulsfo,
				'chp_vlsfo'				: 	chp_vlsfo,
				'chp_lsmdo' 			: 	chp_lsmdo,
				'chp_fo_pck'			: 	chp_fo_pck,
				'chp_lsfo_pck'			: 	chp_lsfo_pck,
				'chp_mgo_pck'			: 	chp_mgo_pck,
				'chp_vlsfo_pck'			: 	chp_vlsfo_pck,
				'chp_ulsfo_pck'			: 	chp_ulsfo_pck,
				'chp_lsmgo_pck'			: 	chp_lsmgo_pck,
				'chp_lsmdo_pck'			: 	chp_lsmdo_pck,
				'bp_flag'				:   bp_flag,
			}

			return render_to_response("data_display/view_pv.html",context)
		else:
			ship_list = models.Ship.objects.all()
			ship_li = []
			for sh in ship_list:
				ship_li.append({
				'ship_name' : sh.ship_name,
				'id'		: sh.id,
				'pool_name' : sh.pool.pool_name,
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
	else:
		return HttpResponseRedirect('/hb/user_login')
	#return HttpResponse(json.dumps(pv_details))

def EEOI(request):
	if check_user_type.check_valid(request.user):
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
			IR_status		=	models.InitialReport.objects.filter(voyage = voyage_id)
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
			# try:
			Query_CHP		=	"SELECT max(chp_end_date) as end_date from hb_initialreport where voyage_id='"+voyage_id+"'"
			cursor.execute(Query_CHP)
			end_date 		=	cursor.fetchone()[0]
			end_date        =	end_date
			#get the consumption of the latest CHP uploaded excluded additional consumption

			Query 			=	"SELECT max(update_date) as update_date from hb_cargoheatingplan where voyage_id='"+voyage_id+"' and date<='"+str(end_date)+"'"
			cursor.execute(Query)
			latest_date 	=	cursor.fetchone()[0]


			#pass the latest date of CHP_Plan
			Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date<='"+str(end_date)+"' and update_date='"+str(latest_date)+"' group by cargo_id"
			cursor.execute(Qry_Dnt)
			focs = cursor.fetchall()
			#print 'FOC :',focs
			#sum of quantity
			Qry_Cnt			=	"SELECT sum(quantity) as quantity from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
			cursor.execute(Qry_Cnt)
			qty 			= cursor.fetchone()[0]
			#sum of total grade wise FOC from hb_cargoheatingplan
			Qry_Pnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date<='"+str(end_date)+"' and update_date='"+str(latest_date)+"'"
			cursor.execute(Qry_Pnt)
			total_foc 		=	cursor.fetchone()[0]
			#print 'additional fo____',total_foc
			#sum of Additional FOC from CHP
			Qry_Adt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date>'"+str(end_date)+"'"
			cursor.execute(Qry_Adt)
			Adt_foc 		=	cursor.fetchone()[0]
			if Adt_foc:
				Adt_foc = Adt_foc
			else:
				Adt_foc = 0
			#subtract of grade wise eta_load_date and etd_discharge_date from hb_initialreport
			Qry_Dct			=	"SELECT DATEDIFF(etd_discharge_port,default_etd_load_port)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
			cursor.execute(Qry_Dct)
			date_wise 		=	cursor.fetchall()
			#sum of Boiler_cargo_heating_foc from DHT Head
			Qry_Cat			=	"SELECT sum(Boiler_cargo_heating_foc) as Boiler_cargo_heating_foc from hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' limit 1"
			cursor.execute(Qry_Cat)
			sum_cargo_heating =	cursor.fetchone()[0]
			#difference between Start Date and End Date of CHP
			Qry_Dt			=	"SELECT DATEDIFF(chp_end_date,chp_start_date)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
			cursor.execute(Qry_Dt)
			chp_date_wise 	=	cursor.fetchall()
			#Average of sea_temp and air_temp from DHT_Head
			Qry_Tny			=	"SELECT AVG(sea_temp) as avg_sea_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and sea_temp<>''"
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
			# try:
			# 	amb_temp  =	(avg_sea_temp + avg_air_temp)/2
			# except:
			# 	amb_temp   = avg_sea_temp
			try:
				if avg_sea_temp==None and avg_air_temp!=None:
				 	amb_temp 		=	(0 + avg_air_temp)
				elif avg_sea_temp!=None and avg_air_temp==None:
					amb_temp 		=	(0 + avg_sea_temp)
				elif avg_sea_temp!=None and avg_air_temp!=None:
					amb_temp 		=	((avg_air_temp + avg_sea_temp)/2)
			except:
				amb_temp = 0.0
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
			Qry_AVG = "SELECT AVG(DATEDIFF(etd_discharge_port,default_etd_load_port)+1) as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' and etd_discharge_port<>null and default_etd_load_port<>null"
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
			bnch_tot = 0

			#e =	models.eeoi.objects.filter(voyage=voyage).delete()

			for ir in IR_status:
				fact = 1
				if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
					fact = 1
				else:
					fact = 1

				try:
					if focs:
						ch_foc=focs[counter][0]
					else:
						ch_foc=0
				except:
					ch_foc  = 0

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

				check_appo = models.apportionment_export.objects.filter(cargo_id_id=ir.id).count()
				# print "***************************",check_appo
				appo_prop_cons   = "SELECT sum(prop_charter_cons),sum(prop_owner_cons) from hb_apportionment_export where cargo_id_id='"+str(ir.id)+"' group by cargo_id_id"
				cursor.execute(appo_prop_cons)
				appo_details     = cursor.fetchall()
				if not total_foc:
					total_foc=0
				total_chp_foc = total_foc + Adt_foc
				# print "=======888888888888888888888888============================",appo_details[0][0]
				if check_appo>0 and total_chp_foc>appo_details[0][0]:
					for x in appo_details:
						prop_charter = x[0]
						prop_owner   = x[1]
						# print "*",prop_charter,prop_owner
				else:
					prop_charter=-1
					prop_owner=-1

				try:
					if ir.voyage.cost_clause=='All consumption on Charterers Account':
						cost_log = 'charter'
					elif ir.voyage.cost_clause=='All consumption on Owners Account':
						cost_log = 'owner'
					else:
						cost_log = ''
				except:
					cost_log = ''

				pv_pass_data = {
					'cargo_grade'		 : ir.cargo_grade.cargo_grade_name,
					'quantity'			 : ir.quantity,
					'load_temp'			 : ir.load_temp,
					'discharge_temp'	 : ir.discharge_temp,
					'transit_temp_txt'	 : ir.transit_temp_txt,
					'etd_load_port'		 : ir.etd_load_port,
					'etd_discharge_port' : ir.etd_discharge_port,
					'chp_start_from'	 : ir.chp_start_date,
					'chp_end_to'		 : ir.chp_end_date,
					'foc'				 : ch_foc,
					#'date_wise'			:	date_wise[counter][0],
					'date_wise'			 : IDL_DATE,
					#'chp_date_wise'		:	chp_date_wise[counter][0]
					'chp_date_wise'		 : ILD_CHP,
					'pv'				 : ir.actual_benchmark,
					'discharge_temp_pv'  : ir.discharge_temp_pv,
					'check_appo'		 : check_appo,
					'chart_prop'		 : prop_charter,
					'own_prop'		 	 : prop_owner,
					'bp_formula' 		 : ir.voyage.bp_formula,
					'cost_list'  		 : cost_log,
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

				try:

					if idl!='1':
						#delta_day = ((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 1)).days
						delta_day = date_wise[counter][0]
					else:
						#delta_day = ((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 2)).days
						delta_day = date_wise[counter][0]+1
				except:
					delta_day = 0

				try:
					pvs = (1.0*ir.actual_benchmark)
				except:
					pvs = 0

				try:
					max_dist = models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('-laden_leg_distance').first()
					maximum_distance = max_dist.laden_leg_distance
				except:
					maximum_distance = 0.0

				pv_raise = 	cl.GenPV1(pv_pass_data)
				bnch_tot+=pvs
				try:
				    avg_bench = bnch_tot #(bench_to_maintain)/avg_act
				except:
				    avg_bench = 0

				try:
					cost_loggx = ir.voyage.cost_clause
				except:
					cost_loggx = ''

				try:
					bpx_for = ir.voyage.bp_formula
				except:
					bpx_for = None


				ir_details.append({
					'grade_id'				: ir.id,
					'cargo_grade'			: ir.cargo_grade.cargo_grade_name,
					'quantity'				: ir.quantity,
					'load_temp'				: ir.load_temp,
					'discharge_temp'		: ir.discharge_temp,
					'transit_temp_txt'		: ir.transit_temp_txt,
					'etd_load_port'			: ir.etd_load_port,
					'etd_discharge_port'	: ir.etd_discharge_port,
					'load_port'				: ir.loading_port,
					'load_date'				: ir.etd_load_port,
					'disch_port'			: ir.discharging_port,
					'disch_date'			: ir.etd_discharge_port,
					'quantity'				: ir.quantity,
					'load_temp'				: ir.load_temp,
					'trans_temp_lb'			: ir.transit_temp_lb,
					'trans_temp_ub'			: ir.transit_temp_ub,
					'trans_temp'			: ir.trans_temp,
					'disch_temp'			: ir.discharge_temp,
					'chp_start_from'		: ir.chp_start_date,
					'percent_factor'		: ir.percent_factor,
					'chp_end_to'			: ir.chp_end_date,
					'distance'				: maximum_distance,#ir.laden_leg_distance,
					'foc'					: ch_foc,
					#'date_wise'			: date_wise[counter][0],
					'date_wise'				: IDL_DATE,
					#'chp_date_wise'		: chp_date_wise[counter][0]
					'chp_date_wise'			: ILD_CHP,
					'pv'					: pvs,#1.0*ir.actual_benchmark,
					'pv_calc_fields'		: pv_raise,
					'act_day'				: delta_day,
					'maintain_db'			: ir.maintain_temp,
					'raise_db'				: ir.raise_temp,
					'discharge_temp_pv' 	: ir.discharge_temp_pv,
					'bp_formula'			: bpx_for, #ir.voyage.bp_formula,
					'cost_gen'		 		: cost_loggx, #ir.voyage.cost_clause,

					})

				####################################################
				try:
					diff_raise 	= (sum_cargo-sum_cargo_heating)
				except:
					diff_raise  = 0.0
				####################################################
				result_actual_total = total_actual_total_eeoi
				####################################################

				#sum_of_act 	+= ((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 1)).days
				if idl!='1':
					Qry_AVG		=	"SELECT AVG(DATEDIFF(etd_discharge_port,default_etd_load_port)+1) as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
					cursor.execute(Qry_AVG)
					IDLAVG 		=	cursor.fetchall()
					sum_of_act  =	IDLAVG[0][0]
				else:
					Qry_AVG		=	"SELECT AVG(DATEDIFF(etd_discharge_port,default_etd_load_port)+2) as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
					cursor.execute(Qry_AVG)
					IDLAVG 		=	cursor.fetchall()
					sum_of_act  =	IDLAVG[0][0]


				sum_of_act = sum_of_act
				#print '00000',sum_of_act
				#sum_of_act 	+= delta_day
				count 		+= 1.0
				#avg_act 	 = sum_of_act/count
				try:
					avg_act  = float(sum_of_act)
				except:
					avg_act  = 0

				try:
					bench	     			= (1.0*pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact)
				except:
					bench = 0.0

				totalbench   			= voyage.total_bench
				e 						= models.eeoi()
				e.voyage 				= voyage
				e.cargo 				= ir
				e.no_of_day 		  	= delta_day
				e.actual_to_maintain  	= ir.maintain_temp
				e.actual_total        	= ir.maintain_temp+ir.raise_temp
				e.proj_projected 		= e.actual_total-ir.raise_temp
				e.mtday_bench 			= ir.actual_benchmark

				#e.save()

				counter+=1

			#print sum_cargo_heating, "chalega"
			totbench = models.Voyage.objects.filter( id = voyage_id)[0]
			tb       = totbench.total_bench
			raise_maintain = 0
			for ir in ir_details:
				try:
					if not total_foc:
						total_foc=0
					if add_sum ==  None:
						add_sum = 0
				except:
					pass

				#print ir['raise_db']
				try:
					ir['factor'] 		 = ir['pv_calc_fields']['ctm_act_days']/ctm_days_sum
				except:
					ir['factor']		=	0
				# ir['raise_maintain'] = ir['factor']*diff_raise
				if ir['pv_calc_fields']['maintain_cons']!=-1:
					ir['raise_maintain']=ir['pv_calc_fields']['maintain_cons']
				else:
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
				try:
					ir['new_maintain']	 = ir['factor'] * ((total_foc + Adt_foc) - sum_cargo_heating) #for calling from PV to EEOI
					ir['total_new_proj'] = ir['pv_calc_fields']['actual_raised'] + ir['new_maintain'] #for calling from PV to EEOI
					ir['actual_total']	 = ir['total_new_proj'] #moved to EEOI
					ir['maintain_eeoi']	 = ir['total_actual'] #moved to EEOI
					# print '---------------------------------->',ir['percent_factor']
					ir['raise'] 		 = ir['raise_db']
					ir['diff_main']		 = ir['maintain_db'] #from db

					ir['diff_proj']		 = ir['actual_total'] - ir['raise'] #for calculating Project Maintain
				except:
					pass

				# try:
				# 	ir['act_day_bench']	 = ir['date_wise'] * ir['pv'] #for calculating Maintain Benchmark
				# except:
				# 	ir['act_day_bench']  = 0
				try:
					if ir['bp_formula']!=1 or ir['bp_formula']==None:
						ir['act_day_bench']	 = ir['date_wise'] * ir['pv'] #for calculating Maintain Benchmark
					else:
						if cost_gen=='All consumption on Charterers Account':
							ir['act_day_bench'] = 0.0
						elif cost_gen=='All consumption on Owners Account':
							ir['act_day_bench'] = ir['date_wise'] * ir['pv']
						else:
							ir['act_day_bench'] = ir['date_wise'] * ir['pv']
				except:
					ir['act_day_bench']  = ir['date_wise'] * ir['pv'] # phele 0.0 tha qki bp_formula k saath chal raha tha

				try:
					ir['bench_total']	 = ir['act_day_bench'] + ir['raise']
				except:
					ir['bench_total']	 = 0

				try:
					ir['actual_mday']	= ir['diff_main']/ir['date_wise']
				except:
					ir['actual_mday']   = 0
				try:
					ir['proj_mday']	 = ir['diff_proj']/ir['date_wise']
				except:
					ir['proj_mday']  = 0

				try:
					sum_maintain += ir['maintain_eeoi']
					sum_raise += ir['raise']
					sum_actual_total += ir['actual_total']
					diff_main = (sum_maintain - sum_raise)
					#print '=====',sum_actual_total
					sum_act_day_bench += ir['act_day_bench']
					#diff_projx 	   = (sum_actual_total - sum_raise)
					#sum_proj_mday  = diff_projx/avg_act
					sum_proj_mday += ir['proj_mday']
					sum_actual_mday += ir['actual_mday']
					#sum_actual_mday=(diff_main)/(avg_act) #ir['actual_mday'] 2018-07-03
					sum_pv += ir['pv']
				except:
					pass
				distance = ir['distance']

				#######################################################################################
				if ir['bench_total']!=0:
					total_bench_total 	= total_bench_total + ir['bench_total']
				else:
					total_bench_total   = (tb*avg_act)

				#######################################################################################
			tot_bench 			= models.Voyage.objects.filter( id = voyage_id)[0]
			try:
				cal_actual_maintain = avg_act*tot_bench.total_bench  #####2016-01-21
			except:
				cal_actual_maintain = 0

			try:
				max_qty        = models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('-laden_leg_distance').first()
				max_distance   = max_qty.laden_leg_distance
				distance_cover = ((sum_maintain)/(max_distance * qty))

			except:
				distance_cover = 0

			try:
				e.eeoi 	= distance_cover
			except ZeroDivisionError:
				e.eeoi  = 0

			try:
				eeoi_result = distance_cover
			except ZeroDivisionError:
				eeoi_result  = 0

			####################################for AVG and MUL ##################################
# 			if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
			if avg_mul=="MUL":
				MUL = (sum_act_day_bench + sum_raise)
			elif avg_mul=="AVG":
				MUL = ((avg_act * totalbench) + sum_raise)

			# if avg_mul == "MUL":
			# 	net_fuel = sum_act_day_bench-(sum_maintain - sum_raise)
			# 	bench_to_maintain=sum_act_day_bench
			# 	#print "sum",sum_act_day_bench
			# elif avg_mul=="AVG":
			#net_fuel = ((avg_act * totalbench) + sum_raise)-sum_maintain
			nt_fuel = sum_act_day_bench-(sum_maintain - sum_raise)
			if nt_fuel>0:
				net_fuel = nt_fuel
			else:
				net_fuel = 0.0


			bench_to_maintain= sum_act_day_bench#avg_act * totalbench
			print '________',net_fuel

			###################################2016-08-04######################################################
			for ir in ir_details:
				#print '------->',ir['maintain_eeoi'],"--------->",sum_maintain,"----->",ir['percent_factor']
				if ir['percent_factor']!=0:
					#ir['diff_main']=(sum_maintain - sum_raise)*ir['percent_factor']
					ir['diff_main']         = diff_raise*ir['percent_factor'] #(sum_maintain - sum_raise)*ir['percent_factor']
					ir['actual_mday'] = ir['diff_main']/ir['date_wise']
					ir['maintain_eeoi']=ir['diff_main']+ir['raise']
				#print ir['maintain_eeoi']

			try:
				qty 			 = qty
				total_foc 		 = total_foc
				additional_foc   = (total_foc + Adt_foc)
				total_maintain 	 = ((total_foc + Adt_foc) - sum_cargo_heating)
				project_maintain = (sum_actual_total - sum_raise)
				net_fuel 		 = net_fuel
				MUL 			 = MUL
				prorated_actual  = ((sum_maintain/qty)*80000)
				prorated_proj	 = ((sum_actual_total/qty)*80000)
			 	gms_per_day		 = ((sum_actual_mday/qty) * 1000)
			 	pi_total 		 = sum_maintain/((avg_act * totalbench) + sum_raise)*5.8
			except:
				qty 			 = 0
				total_foc 		 = 0
				additional_foc 	 = 0
				total_maintain 	 = 0
				project_maintain = 0
				MUL 			 = 0
				net_fuel 		 = 0
				prorated_actual  = 0
				prorated_proj 	 = 0
				gms_per_day 	 = 0
				pi_total 		 = 0

			#try:
			    #avg_bench = (bench_to_maintain)/avg_act
			#except:
			   # avg_bench = 0
			try:
				amb_tp = amb_temp
			except:
				amb_tp = 0.0

			try:
				sum_of_ch = (sum_cargo-sum_cargo_heating)
			except:
				sum_of_ch = 0


			context = {
				'ir_details'			:	ir_details,
				'total_grades'			:	total_grades,
				'qty'					:	qty,
				'total_foc'				:	total_foc,
				'voyage_header_data'	:	voyage_header_data,
				'sum_cargo'				:	sum_cargo,
				'sum_cargo_heating'		:	sum_cargo_heating,
				'diff_raise'			:	sum_of_ch, #(sum_cargo-sum_cargo_heating),
				'ctm_days_sum'			:	ctm_days_sum,
				'total_bench'			:	totalbench,
				'additional_FO'			:	additional_foc,#(total_foc + Adt_foc),
				'total_maintain'		:	total_maintain,#((total_foc + Adt_foc) - sum_cargo_heating),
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
			 	'sum_pv'				:	avg_bench,#totalbench,
			 	'net_fuel'				:	net_fuel,#((avg_act * totalbench) + sum_raise)-sum_maintain, #sum_act_day_bench-(sum_maintain - sum_raise)
			 	'distance'				:	distance,
			 	'eeoi_result'			:	eeoi_result,
			 	'amb_temp'				:	amb_tp,
			 	'wind_force'			:	avg_wind_force,
			 	'deck_wetness'			:	avg_deck_wetness,
			 	'prorated_actual'		:	prorated_actual,#((sum_maintain/qty)*80000),
			 	'prorated_proj'			:	prorated_proj,#((sum_actual_total/qty)*80000),
			 	'gms_per_day'			:	gms_per_day,#((sum_actual_mday/qty) * 1000),
			 	'benchmark_to_maintain'	:	cal_actual_maintain,#sum_act_day_bench,
			 	'bench_to_maintain'		:	bench_to_maintain,#edited  by ankit to display benchmark to maintain properly
			 	'view_pv' 				:	"/hb/view_pv/?voyage="+ str(voyage_id),
			 	'pi_total'				:	pi_total,#sum_maintain/((avg_act * totalbench) + sum_raise)*5.8,
			 	'ship_list'	         	: 	ship_li,
			 	'blank'					:	1
			}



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
	else:
		return HttpResponseRedirect('/hb/user_login')

def call_EEOI(request):
	if check_user_type.check_valid(request.user):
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
			IR_status		=	models.InitialReport.objects.filter(voyage = voyage_id)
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
			Query_CHP		=	"SELECT max(chp_end_date) as end_date from hb_initialreport where voyage_id='"+voyage_id+"'"
			cursor.execute(Query_CHP)
			end_date 		=	cursor.fetchone()[0]
			end_date        =	end_date
			#get the consumption of the latest CHP uploaded excluded additional consumption
			Query 			=	"SELECT max(update_date) as update_date from hb_cargoheatingplan where voyage_id='"+voyage_id+"' and date<='"+str(end_date)+"'"
			cursor.execute(Query)
			latest_date 	=	cursor.fetchone()[0]

			#pass the latest date of CHP_Plan
			Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date<='"+str(end_date)+"' and update_date='"+str(latest_date)+"' group by cargo_id"
			cursor.execute(Qry_Dnt)
			focs = cursor.fetchall()
			#print 'FOC :',focs
			#sum of quantity
			Qry_Cnt			=	"SELECT sum(quantity) as quantity from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
			cursor.execute(Qry_Cnt)
			qty 			= cursor.fetchone()[0]
			#sum of total grade wise FOC from hb_cargoheatingplan
			Qry_Pnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date<='"+str(end_date)+"' and update_date='"+str(latest_date)+"'"
			cursor.execute(Qry_Pnt)
			total_foc 		=	cursor.fetchone()[0]
			#print 'additional fo____',total_foc
			#sum of Additional FOC from CHP
			Qry_Adt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and date>'"+str(end_date)+"'"
			cursor.execute(Qry_Adt)
			Adt_foc 		=	cursor.fetchone()[0]
			if Adt_foc:
				Adt_foc = Adt_foc
			else:
				Adt_foc = 0
			#subtract of grade wise eta_load_date and etd_discharge_date from hb_initialreport
			Qry_Dct			=	"SELECT DATEDIFF(etd_discharge_port,default_etd_load_port)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
			cursor.execute(Qry_Dct)
			date_wise 		=	cursor.fetchall()
			#sum of Boiler_cargo_heating_foc from DHT Head
			Qry_Cat			=	"SELECT sum(Boiler_cargo_heating_foc) as Boiler_cargo_heating_foc from hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' limit 1"
			cursor.execute(Qry_Cat)
			sum_cargo_heating =	cursor.fetchone()[0]
			#difference between Start Date and End Date of CHP
			Qry_Dt			=	"SELECT DATEDIFF(chp_end_date,chp_start_date)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
			cursor.execute(Qry_Dt)
			chp_date_wise 	=	cursor.fetchall()
			#Average of sea_temp and air_temp from DHT_Head
			Qry_Tny			=	"SELECT AVG(sea_temp) as avg_sea_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and sea_temp<>''"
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
			Qry_AVG = "SELECT AVG(DATEDIFF(etd_discharge_port,default_etd_load_port)+1) as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' and etd_discharge_port<>null and default_etd_load_port<>null"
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
			bnch_tot=0

			e =	models.eeoi.objects.filter(voyage=voyage).delete()

			for ir in IR_status:
				fact = 1
				if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
					fact = 1
				else:
					fact = 1

				try:
					if focs:
						ch_foc=focs[counter][0]
					else:
						ch_foc=0
				except:
					ch_foc  = 0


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

				check_appo = models.apportionment_export.objects.filter(cargo_id_id=ir.id).count()
				# print "***************************",check_appo
				appo_prop_cons   = "SELECT sum(prop_charter_cons),sum(prop_owner_cons) from hb_apportionment_export where cargo_id_id='"+str(ir.id)+"' group by cargo_id_id"
				cursor.execute(appo_prop_cons)
				appo_details     = cursor.fetchall()
				if not total_foc:
					total_foc=0
				total_chp_foc = total_foc + Adt_foc
				# print "=======888888888888888888888888============================",appo_details[0][0]
				if check_appo>0 and total_chp_foc>appo_details[0][0]:
					for x in appo_details:
						prop_charter = x[0]
						prop_owner   = x[1]
						# print "*",prop_charter,prop_owner
				else:
					prop_charter=-1
					prop_owner=-1

				try:
					if ir.voyage.cost_clause=='All consumption on Charterers Account':
						cost_log = 'charter'
					elif ir.voyage.cost_clause=='All consumption on Owners Account':
						cost_log = 'owner'
					else:
						cost_log = ''
				except:
					cost_log = ''

				pv_pass_data = {
					'cargo_grade'		: ir.cargo_grade.cargo_grade_name,
					'quantity'			: ir.quantity,
					'load_temp'			: ir.load_temp,
					'discharge_temp'	: ir.discharge_temp,
					'transit_temp_txt'	: ir.transit_temp_txt,
					'etd_load_port'		: ir.etd_load_port,
					'etd_discharge_port': ir.etd_discharge_port,
					'chp_start_from'	: ir.chp_start_date,
					'chp_end_to'		: ir.chp_end_date,
					'foc'				: ch_foc,
					#'date_wise'			:	date_wise[counter][0],
					'date_wise'			: IDL_DATE,
					#'chp_date_wise'	 	:	chp_date_wise[counter][0]
					'chp_date_wise'		: ILD_CHP,
					'pv'				: ir.actual_benchmark,
					'discharge_temp_pv'	: ir.discharge_temp_pv,
					'check_appo'		: check_appo,
					'chart_prop'		: prop_charter,
					'own_prop'		 	: prop_owner,
					'bp_formula' 		: ir.voyage.bp_formula,
					'cost_list'  		: cost_log,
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
				#print '====',sum_cargo_heating
				#sum_data_cargo		=	cl.GenPV1(pv_pass_data)
				#sum_cargo_heating   =   sum_cargo_heating+sum_data_cargo['actual_raised']
				#
				try:

					if idl!='1':
						#delta_day = ((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 1)).days
						delta_day = date_wise[counter][0]
					else:
						#delta_day = ((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 2)).days
						delta_day = date_wise[counter][0]+1
				except:
					delta_day = 0

				try:
					pvs = (1.0*ir.actual_benchmark)
				except:
					pvs = 0

				pv_raise = 	cl.GenPV1(pv_pass_data)
				bnch_tot+=pvs
				try:
				    avg_bench = bnch_tot #(bench_to_maintain)/avg_act
				except:
				    avg_bench = 0

				try:
				    cost_loggx = ir.voyage.cost_clause
				except:
				    cost_loggx = ''

				ir_details.append({
					'grade_id'				: ir.id,
					'cargo_grade'			: ir.cargo_grade.cargo_grade_name,
					'quantity'				: ir.quantity,
					'load_temp'				: ir.load_temp,
					'discharge_temp'		: ir.discharge_temp,
					'transit_temp_txt'		: ir.transit_temp_txt,
					'etd_load_port'			: ir.etd_load_port,
					'etd_discharge_port'	: ir.etd_discharge_port,
					'load_port'				: ir.loading_port,
					'load_date'				: ir.etd_load_port,
					'disch_port'			: ir.discharging_port,
					'disch_date'			: ir.etd_discharge_port,
					'quantity'				: ir.quantity,
					'load_temp'				: ir.load_temp,
					'trans_temp_lb'			: ir.transit_temp_lb,
					'trans_temp_ub'			: ir.transit_temp_ub,
					'trans_temp'			: ir.trans_temp,
					'disch_temp'			: ir.discharge_temp,
					'chp_start_from'		: ir.chp_start_date,
					'chp_end_to'			: ir.chp_end_date,
					'distance'				: ir.laden_leg_distance,
					'foc'					: ch_foc,
					#'date_wise'			: date_wise[counter][0],
					'date_wise'				: IDL_DATE,
					#'chp_date_wise'		: chp_date_wise[counter][0]
					'chp_date_wise'			: ILD_CHP,
					'pv'					: pvs,#1.0*ir.actual_benchmark,
					'pv_calc_fields'		: pv_raise,
					'act_day'				: delta_day,
					'maintain_db'			: ir.maintain_temp,
					'raise_db'				: ir.raise_temp,
					'discharge_temp_pv'		: ir.discharge_temp_pv,
					'percent_factor'		: ir.percent_factor,
					'voyage_id' 			: ir.voyage_id,
					'bp_formula'			: ir.voyage.bp_formula,
					'cost_gen'		 		: cost_loggx#ir.voyage.cost_clause,

					})

				####################################################
				try:
					diff_raise = (sum_cargo-sum_cargo_heating)
				except:
					diff_raise = 0.0
				####################################################
				result_actual_total = total_actual_total_eeoi
				####################################################

				#sum_of_act 	+= ((ir.etd_discharge_port-ir.etd_load_port) + timedelta(days = 1)).days
				if idl!='1':
					Qry_AVG		=	"SELECT AVG(DATEDIFF(etd_discharge_port,default_etd_load_port)+1) as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
					cursor.execute(Qry_AVG)
					IDLAVG 		=	cursor.fetchall()
					sum_of_act  =	IDLAVG[0][0]
				else:
					Qry_AVG		=	"SELECT AVG(DATEDIFF(etd_discharge_port,default_etd_load_port)+2) as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
					cursor.execute(Qry_AVG)
					IDLAVG 		=	cursor.fetchall()
					sum_of_act  =	IDLAVG[0][0]


				sum_of_act = sum_of_act
				#print '00000',sum_of_act
				#sum_of_act 	+= delta_day
				count 		+= 1.0
				#avg_act 	 = sum_of_act/count
				try:
					avg_act  = float(sum_of_act)
				except:
					avg_act  = 0

				bench	     			= (1.0*pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact)
				totalbench   			= voyage.total_bench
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
			totbench = models.Voyage.objects.filter( id = voyage_id)[0]
			tb       = totbench.total_bench
			raise_maintain = 0
			for ir in ir_details:
				try:
					if not total_foc:
						total_foc=0
					if add_sum ==  None:
						add_sum = 0
				except:
					pass

				#print ir['raise_db']
				try:
					ir['factor'] 		 = ir['pv_calc_fields']['ctm_act_days']/ctm_days_sum
				except:
					ir['factor']		=	0
				# ir['raise_maintain'] = ir['factor']*diff_raise

				if ir['pv_calc_fields']['maintain_cons']!=-1:
					ir['raise_maintain']=ir['pv_calc_fields']['maintain_cons']
				else:
					raise_maintain = ir['factor']*diff_raise
				if raise_maintain<0:
					ir['raise_maintain'] = 0
				else:
					ir['raise_maintain'] = raise_maintain

				ir['total_actual']	 = ir['maintain_db'] + ir['raise_db']
				#print '____',ir['total_actual']
				try:
					ir['actual_per_day'] = ir['raise_maintain']/ir['date_wise']
				except:
					ir['actual_per_day'] = 0

				#ir['new_maintain']	 = ir['factor'] * ((total_foc + add_sum) - sum_cargo_heating) #for calling from PV to EEOI
				#ir['total_new_proj'] = ir['raise_db'] + ir['new_maintain'] #for calling from PV to EEOI
				try:
					ir['new_maintain']	 = ir['factor'] * ((total_foc + Adt_foc) - sum_cargo_heating) #for calling from PV to EEOI
					ir['total_new_proj'] = ir['pv_calc_fields']['actual_raised'] + ir['new_maintain'] #for calling from PV to EEOI
					ir['actual_total']	 = ir['total_new_proj'] #moved to EEOI
					ir['maintain_eeoi']	 = ir['total_actual']#moved to EEOI
					ir['raise'] 		 = ir['raise_db']
					ir['diff_main']		 = ir['maintain_db'] # from db
					ir['diff_proj']		 = ir['actual_total'] - ir['raise'] #for calculating Project Maintain
				except:
					pass

				# try:
				# 	ir['act_day_bench']	 = ir['date_wise'] * ir['pv'] #for calculating Maintain Benchmark
				# except:
				# 	ir['act_day_bench']  = 0

				try:
					if ir['bp_formula']!=1 or ir['bp_formula']==None:
						ir['act_day_bench']	 = ir['date_wise'] * ir['pv'] #for calculating Maintain Benchmark
					else:
						if cost_gen=='All consumption on Charterers Account':
							ir['act_day_bench'] = 0.0
						elif cost_gen=='All consumption on Owners Account':
							ir['act_day_bench'] = ir['date_wise'] * ir['pv']
						else:
							ir['act_day_bench'] = ir['date_wise'] * ir['pv']
				except:
					ir['act_day_bench']  = ir['date_wise'] * ir['pv'] # phele 0.0 tha qki bp_formula k saath chal

				try:
					ir['bench_total']	 = ir['act_day_bench'] + ir['raise']
				except:
					ir['bench_total']	 = 0

				try:
					ir['actual_mday']	= ir['diff_main']/ir['date_wise']
				except:
					ir['actual_mday']   = 0
				try:
					ir['proj_mday']	 = ir['diff_proj']/ir['date_wise']
				except:
					ir['proj_mday']  = 0

				# try:
				# 	sum_maintain += ir['maintain_eeoi']
				# 	sum_raise += ir['raise']
				# 	sum_actual_total += ir['actual_total']
				# 	#print '=====',sum_actual_total
				# 	sum_act_day_bench += ir['act_day_bench']
				# 	sum_proj_mday += ir['proj_mday']
				# 	sum_actual_mday += ir['actual_mday']
				# 	sum_pv += ir['pv']
				# except:
				# 	pass
				try:
					sum_maintain+= ir['maintain_eeoi']
					sum_raise+= ir['raise']
					sum_actual_total+= ir['actual_total']
					diff_main = (sum_maintain - sum_raise)
					#print '=====',sum_actual_total
					sum_act_day_bench += ir['act_day_bench']
					diff_projx 	   = (sum_actual_total - sum_raise)
					#sum_proj_mday  = diff_projx/avg_act
					sum_proj_mday += ir['proj_mday']
					sum_actual_mday+=ir['actual_mday'] # (diff_main)/(avg_act) 2018-07-03
					sum_pv += ir['pv']
					#print '_________...',ir['maintain_eeoi'],'_____',sum_maintain

				except:
					pass
				distance = ir['distance']
				#for saving from eeoi
				e=models.eeoi.objects.filter(voyage=voyage,cargo=ir['grade_id'])[0]
				try:
					e.proj_projected= ir['diff_proj']
					e.proj_total=ir['actual_total']
					e.bench_to_maintain=ir['act_day_bench']
					e.bench_to_raise=ir['raise']
					e.bench_total=ir['bench_total']
					e.mtday_actual=ir['actual_mday']
					e.mtday_proj=ir['proj_mday']

					e.save()
				except:
					pass


				#######################################################################################
				if ir['bench_total']!=0:
					total_bench_total 	= total_bench_total + ir['bench_total']
				else:
					total_bench_total   = (tb*avg_act)

				#######################################################################################
			tot_bench 			= models.Voyage.objects.filter( id = voyage_id)[0]
			try:
				cal_actual_maintain = avg_act*tot_bench.total_bench  #####2016-01-21
			except:
				cal_actual_maintain = 0

			e = models.eeoi.objects.filter(voyage=voyage)[0]
			e.amb_temp 				= amb_temp
			e.wind_temp 			= avg_wind_force
			e.deck_wetness 			= avg_deck_wetness


			try:
				e.prorated_actual		= ((sum_maintain/qty)*80000)
			except:
				e.prorated_actual = 0

			try:
				e.prorated_proj			= ((sum_actual_total/qty)*80000)
			except:
				e.prorated_proj			= 0

			try:
				e.gms_day 				= ((sum_actual_mday/qty) * 1000)
			except:
				e.gms_day  = 0

			try:
				max_qty        = models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('-laden_leg_distance').first()
				max_distance   = max_qty.laden_leg_distance
				distance_cover = ((sum_maintain)/(max_distance * qty))
			except:
				distance_cover = 0

			try:
				e.eeoi 	= distance_cover
			except ZeroDivisionError:
				e.eeoi  = 0

			try:
				eeoi_result = distance_cover
			except ZeroDivisionError:
				eeoi_result  = 0

			####################################for AVG and MUL ##################################
			#if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
 			if avg_mul=="MUL":
				MUL = (sum_act_day_bench + sum_raise)
			elif avg_mul=="AVG":
				MUL = ((avg_act * totalbench) + sum_raise)

			# if avg_mul == "MUL":
			# 	net_fuel = sum_act_day_bench-(sum_maintain - sum_raise)
			# 	bench_to_maintain=sum_act_day_bench
			# 	#print "sum",sum_act_day_bench
			# elif avg_mul=="AVG":
			#net_fuel = ((avg_act * totalbench) + sum_raise)-sum_maintain
			nt_fuel = sum_act_day_bench-(sum_maintain - sum_raise)
			if nt_fuel>0:
				net_fuel = nt_fuel
			else:
				net_fuel = 0.0
			bench_to_maintain= sum_act_day_bench#avg_act * totalbench
			print '________',net_fuel

			###################################2016-08-04######################################################

				#print ir['maintain_eeoi']
			#################################################################################################


			try:
				e.net_fuel 			= net_fuel
				#print '============',net_fuel
			except:
				e.net_fuel 				= 0
			######################################################################################
			try:
				e.total_pi 	= sum_maintain/((avg_act * totalbench) + sum_raise)*5.8
			except:
				e.total_pi  = 0
			####################SUM of Actual Total and Benchmark Total###########################
			e.total_act_total 		= result_actual_total
			e.total_bench_total 	= total_bench_total
			######################################################################################
			e.save()
			for ir in ir_details:
				if ir['percent_factor']!=0:
					#ir['diff_main'] 	= (sum_maintain - sum_raise) * ir['percent_factor']
					ir['diff_main']         = diff_raise*ir['percent_factor'] #(sum_maintain - sum_raise)*ir['percent_factor']
					#print '____',ir['diff_main']
					ir['maintain_eeoi'] = ir['diff_main']+ir['raise']
					ir['actual_mday']	= ir['diff_main']/ir['date_wise']
					ee = models.eeoi.objects.filter(voyage=ir['voyage_id'],cargo=ir['grade_id']).first()
					ee.actual_to_maintain  	= ir['diff_main']
					ee.actual_total = ir['maintain_eeoi']
					ee.mtday_actual = ir['actual_mday']
					#print '____',ir['actual_mday']
					#print '___',ir['voyage_id'],'__',ir['diff_main'],'_____',ir['grade_id']
					ee.save()
			######################################################################################
			#return render_to_response("data_display/EEOI.html",context)
			return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def master_data(request):
	import pytz
	utc = pytz.UTC
	client 		  = int(request.POST['client'])
	pv_start 	  = request.POST['start_date']
	pv_end 	      = request.POST['end_date']
	pool 		  = int(request.POST['pool'])
	master_report = request.POST['master_report']	
	get_vessel    = int(request.POST['get_vessel'])
	add_tag 	  = int(request.POST['add_tag'])
	vessel_pools  = request.POST['vessel_pools']
	grade_list	  = request.POST['grade_list']
	#print '------------',grade_list
 	

	if client!=0 and pv_start!='' and pv_end!='' and pool!=0 and get_vessel==0 and vessel_pools=='0':
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,vm.vm_name,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.max_etd_discharge between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
		# print query
	if client!=0  and pv_start=='' and pv_end=='' and pool!=0 and get_vessel!=0 and vessel_pools=='0':
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,vm.vm_name,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"' and pl.id='"+str(pool)+"' and sh.id='"+str(get_vessel)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
		# print query
	if client!=0 and pv_start!='' and pv_end!='' and pool==0 and get_vessel!=0 and vessel_pools=='0':
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,vm.vm_name,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.max_etd_discharge between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and sh.id='"+str(get_vessel)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
		# print query
	if client!=0 and pv_start!='' and pv_end!='' and pool==0 and get_vessel==0 and vessel_pools=='0':
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,vm.vm_name,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.max_etd_discharge between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
		#print query
	if client!=0 and pv_start=='' and pv_end=='' and pool==0 and get_vessel==0 and vessel_pools=='0':
		# print 'client'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,vm.vm_name,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
	if client==0 and pv_start=='' and pv_end=='' and pool==0 and get_vessel==0 and vessel_pools=='0':
		# print 'all'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,vm.vm_name,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
	if client==0 and pv_start!='' and pv_end!='' and pool==0 and get_vessel==0 and vessel_pools=='0':
		# print 'Default Client with PV Start/End Date'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,vm.vm_name,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.max_etd_discharge between '"+str(pv_start)+"' and '"+str(pv_end)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
		# print query
	if client!=0 and pv_start!='' and pv_end!='' and pool!=0 and get_vessel!=0 and vessel_pools=='0':
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,vm.vm_name,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.max_etd_discharge between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and sh.id='"+str(get_vessel)+"' and pl.id='"+str(pool)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
		# print query
	if client!=0 and pv_start!='' and pv_end!='' and pool==0 and get_vessel==0 and vessel_pools=='0':
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,vm.vm_name,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.max_etd_discharge between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
		# print query
	if client!=0 and pv_start=='' and pv_end=='' and pool==0 and grade_name!=0 and vessel_pools=='0':
		# print 'Default Client with PV Start/End Date'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,vm.vm_name,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where ir.cargo_grade_id='"+str(grade_name)+"' and cl.id='"+str(client)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
# 		# print query
	if client!=0 and pv_start=='' and pv_end=='' and pool!=0 and get_vessel==0 and vessel_pools=='0':
		# print 'Default Client with PV Start/End Date'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"' and pl.id='"+str(pool)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
# 		# print query
	if client!=0 and pv_start!='' and pv_end!='' and pool!=0 and get_vessel==0 and vessel_pools!='0':
		# print 'Default Client with PV Start/End Date'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cl.id='"+str(client)+"' and pl.id='"+str(pool)+"' and sh.vessel_pool='"+str(vessel_pools)+"' and vg.max_etd_discharge between '"+str(pv_start)+"' and '"+str(pv_end)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
 	#print query
 	if client==0 and pv_start=='' and pv_end=='' and pool==0 and get_vessel==0 and vessel_pools=='0' and grade_list!='0':
		# print 'Default Client with PV Start/End Date'
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain,vg.heating_instruction,vg.remark_for_pv,ir.eta_discharge_port,sh.heating_coil_flag,sh.deck_mounted_flag,vg.late_nomination,vg.crude_oil_wash from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where cg.id='"+str(grade_list)+"' and vg.cancel_voyage is null order by vg.max_etd_discharge,ee.id"
 	#print '--------',query
	
	cursor 		= connection.cursor()
	cursor.execute(query)
	rows   		= cursor.fetchall()
	#print query
	voyages 	= []
	voyage_data = []
	x 			= 0

	counter           = len(rows)+1
	quantity          = 0
	act_total         = 0
	proj_tot          = 0
	tot_bench         = 0
	main_tot          = 0
	proj_maint        = 0
	total_proj_tot    = 0
	total_tot_bnch    = 0
	total_raise       = 0
	total_act_per_day = 0
	tot_mtday_projx   = 0
	tot_bench_dayx    = 0
	tot_amb_tempx     = 0
	s_no 			  = 1
	act_raise_total   = 0
	proj_raise_total  = 0
	bnch_raise_total  = 0
	acc         	  = 0
	acc1        	  = 0
	proj1       	  = 0
	proj        	  = 0
	bench1      	  = 0
	bench       	  = 0
	s_act 	= 0
	for row in rows:
		if row[35] not in voyages:
			voyages.append(row[35])

			voyage_data.append({})
			voyage_data[x]['bench_to_maintain'] 	= row[40]
			voyage_data[x]['ship_name']				= row[0]
			voyage_data[x]['client_name']			= row[2]
			voyage_data[x]['total_grades']			= row[3]
			voyage_data[x]['voyage_no']				= row[4]
			voyage_data[x]['total_bench']			= row[37]
			voyage_data[x]['laden_leg_distance']	= row[38]
			voyage_data[x]['avg_mul']				= row[41]
			voyage_data[x]['vm_name']				= row[45]
			act_tot 		= models.eeoi.objects.filter(voyage_id=row[35]).aggregate(Sum('actual_total'))
			proj_tot 		= models.eeoi.objects.filter(voyage_id=row[35]).aggregate(Sum('proj_total'))
			bnch_tot 		= models.eeoi.objects.filter(voyage_id=row[35]).aggregate(Sum('bench_total'))
			sum_act_total 	= act_tot['actual_total__sum']
			sum_projs_total = proj_tot['proj_total__sum']
			sum_bnch_total  = bnch_tot['bench_total__sum']
			

			try:
				if row[48]==1 and row[49]!=1:
					voyage_data[x]['cow_late_color'] 	= '#ffdde1'
					voyage_data[x]['late_icon']			= 'L'
				elif row[48]!=1 and row[49]==1:
					voyage_data[x]['cow_late_color'] 	= '#48b1bf'
					voyage_data[x]['late_icon']			= 'C'
				elif row[48]==1 and row[49]==1:
					voyage_data[x]['cow_late_color'] 	= '#f45c43'
					voyage_data[x]['late_icon']			= 'L&C'

				else:
					voyage_data[x]['cow_late_color'] 	= '#FBEC5D'
					voyage_data[x]['late_icon']			= ''
			except:
				voyage_data[x]['cow_late_color'] 		= '#FBEC5D'
				voyage_data[x]['late_icon']				= ''

			try:
				if row[46]==1:
					vess_type = 'Heating Coils'
					voyage_data[x]['heating_system']	= vess_type
				if row[47]==1:
					vess_type = 'Deck Heaters'
					voyage_data[x]['heating_system']	= vess_type
			except:
				voyage_data[x]['heating_system']		= ""


			try:
				qty 	 		 = "SELECT ee.total_act_total/avg(ee.no_of_day),ee.proj_total/(ee.no_of_day),ee.total_bench_total/avg(ee.no_of_day) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.max_etd_discharge between '"+str(pv_start)+"' and '"+str(pv_end)+"' and cl.id='"+str(client)+"' and vg.id='"+str(row[35])+"' and vg.cancel_voyage is null group by sh.ship_name;"
				cursor 	 		 = connection.cursor()
				cursor.execute(qty)
				get_calc 		 = cursor.fetchone()
				act_raise_total  = get_calc[0]
				proj_raise_total = get_calc[1]
				bnch_raise_total = get_calc[2]
			except:
				act_raise_total  = 0
				proj_raise_total = 0
				bnch_raise_total = 0

			#try:
			dht_detail1  = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('ch_FO'))
			dht_detail2  = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('ch_LSFO'))
			dht_detail3  = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('ch_MGO'))
			dht_detail4  = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('ch_LSMGO'))
			dht_detail5  = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('ch_MDO'))
			dht_detail6  = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('ch_vlsfo'))
			dht_detail7  = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('ch_ulsfo'))

			dht_detail8  = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('power_FO'))
			dht_detail9  = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('power_LSFO'))
			dht_detail10 = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('power_MGO'))
			dht_detail11 = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('power_LSMGO'))
			dht_detail12 = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('power_MDO'))
			dht_detail13 = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('power_LSMDO'))
			dht_detail14 = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('power_vlsfo'))
			dht_detail15 = models.DHT_head.objects.filter(voyage_id=row[35]).aggregate(Sum('power_ulsfo'))

			# aa = dht_detail1['ch_FO__sum']
			# bb = dht_detail2['ch_LSFO__sum']
			# gg = dht_detail6['ch_vlsfo__sum']
			# hh = dht_detail7['ch_ulsfo__sum']
			# cc = dht_detail3['ch_MGO__sum']
			# ee = dht_detail4['ch_LSMGO__sum']
			# ff = dht_detail5['ch_MDO__sum']
			aa  = dht_detail1['ch_FO__sum']
			bb  = dht_detail2['ch_LSFO__sum']
			gg  = dht_detail6['ch_vlsfo__sum']
			hh  = dht_detail7['ch_ulsfo__sum']
			cc  = dht_detail3['ch_MGO__sum']
			ee  = dht_detail4['ch_LSMGO__sum']
			ff  = dht_detail5['ch_MDO__sum']

			pg  = dht_detail8['power_FO__sum']
			pb  = dht_detail9['power_LSFO__sum']
			pc  = dht_detail10['power_MGO__sum']
			ph  = dht_detail11['power_LSMGO__sum']
			pa  = dht_detail12['power_MDO__sum']
			pd  = dht_detail13['power_LSMDO__sum']
			pe  = dht_detail14['power_vlsfo__sum']
			pf  = dht_detail15['power_ulsfo__sum']
			#fuel1 = (aa+bb+gg+hh)
			#fuel2 = (cc+ee+ff)
			try:
				fuel_details 	= (aa+pg)#(aa+bb+gg+hh+pb+pe+pf+pg)
				gas_details  	= (cc+ee+ff+pa+pc+pd)
				diesel_details 	= (pa+pd)
				lsfo_details 	= (bb+gg+hh+pb+pe+pf)
			except:
				fuel_details 	= 0.0
				gas_details 	= 0.0
				diesel_details 	= 0.0
				lsfo_details 	= 0.0

			total_cons  	= (fuel_details+gas_details+diesel_details+lsfo_details)
			
			try:
				factor 		= row[29]/total_cons
			except:
				factor 		= 0

			fuel_fac 	 	= factor*fuel_details
			gas_fac  	 	= factor*gas_details
			diesel_fac 	 	= factor*diesel_details
			lsfo_fac     	= factor*lsfo_details

			try:
				a_factor 	= sum_act_total/total_cons
			except:
				a_factor    = 0

			a_fuel_fac 	 	= a_factor*fuel_details
			a_gas_fac  	 	= a_factor*gas_details
			a_diesel_fac 	= a_factor*diesel_details
			a_lsfo_fac     	= a_factor*lsfo_details

			try:
				p_factor 	= sum_projs_total/total_cons
			except:
				p_factor  	= 0

			p_fuel_fac 	 	= p_factor*fuel_details
			p_gas_fac  	 	= p_factor*gas_details
			p_diesel_fac 	= p_factor*diesel_details
			p_lsfo_fac     	= p_factor*lsfo_details

			try:
				b_factor 	= sum_bnch_total/total_cons
			except:
				b_factor 	= 0

			b_fuel_fac 	 	= b_factor*fuel_details
			b_gas_fac  	 	= b_factor*gas_details
			b_diesel_fac 	= b_factor*diesel_details
			b_lsfo_fac     	= b_factor*lsfo_details
			
			try:
				voyage_data[x]['a_fuel_factor'] 	= a_fuel_fac
				voyage_data[x]['a_gas_factor']  	= a_gas_fac
				voyage_data[x]['a_diesel_factor'] 	= a_diesel_fac
				voyage_data[x]['a_lsfo_factor']		= a_lsfo_fac

				voyage_data[x]['p_fuel_factor'] 	= p_fuel_fac
				voyage_data[x]['p_gas_factor']  	= p_gas_fac
				voyage_data[x]['p_diesel_factor'] 	= p_diesel_fac
				voyage_data[x]['p_lsfo_factor']		= p_lsfo_fac

				voyage_data[x]['b_fuel_factor'] 	= b_fuel_fac
				voyage_data[x]['b_gas_factor']  	= b_gas_fac
				voyage_data[x]['b_diesel_factor'] 	= b_diesel_fac
				voyage_data[x]['b_lsfo_factor']		= b_lsfo_fac

				try:
					var = (sum_act_total-sum_projs_total)/(sum_projs_total)
					voyage_data[x]['variance']     	= var*100
				except:
					voyage_data[x]['variance']  	= 0.0		

				voyage_data[x]['fuel_factor'] 	= fuel_fac
				voyage_data[x]['gas_factor']  	= gas_fac
				voyage_data[x]['diesel_factor'] = diesel_fac
				voyage_data[x]['lsfo_factor']	= lsfo_fac
			except:
				voyage_data[x]['fuel_factor'] 	= 0
				voyage_data[x]['gas_factor']  	= 0
				voyage_data[x]['diesel_factor'] = 0
				voyage_data[x]['lsfo_factor']	= 0

				voyage_data[x]['a_fuel_factor'] 	= 0
				voyage_data[x]['a_gas_factor']  	= 0
				voyage_data[x]['a_diesel_factor'] 	= 0
				voyage_data[x]['a_lsfo_factor']		= 0



			try:
			    voyage_data[x]['heating_instruction'] = row[42]
			except:
			    voyage_data[x]['heating_instruction'] = ''

			try:
			    voyage_data[x]['remark_for_pv']	= row[43]
			except:
			    voyage_data[x]['remark_for_pv']	= ''

			if row[26]:
				a1=row[26]
				amb =round(a1,2)
				voyage_data[x]['amb_temp']			= amb
			else:
				voyage_data[x]['amb_temp']			= 0

			if row[27]:
				a2=row[27]
				wind =round(a2,2)
				voyage_data[x]['wind_temp']			= wind
			else:
			   voyage_data[x]['wind_temp']			= 0

			if row[28]:
				a3=row[28]
				deck =round(a3,2)
				voyage_data[x]['deck_wetness']		= deck
			else:
				voyage_data[x]['deck_wetness']		= '-'

			if row[29]:
				a4=row[29]
				net =round(a4,2)
				voyage_data[x]['net_fuel']			= net
			else:
				voyage_data[x]['net_fuel']	 = 0


			if row[30]:
				a5=row[30]
				act =round(a5,2)
				voyage_data[x]['prorate_actual']	= act
			else:
			    voyage_data[x]['prorate_actual']  = 0

			if row[31]:
				a6=row[31]
				proj =round(a6,2)
				voyage_data[x]['prorated_proj']	= proj
			else:
			    voyage_data[x]['prorated_proj']	= 0

			if row[32]:
				a7=row[32]
				gms =round(a7,2)
				voyage_data[x]['gms_day']		= gms
			else:
				voyage_data[x]['gms_day']		= 0


			if row[33]:
				a8=row[33]
				ee =("%.10f" % a8)
				voyage_data[x]['eeoi']			= ee
			else:
				voyage_data[x]['eeoi']			= '-'

			if row[34]:
				a9=row[34]
				pi =round(a9,2)
				voyage_data[x]['total_pi']		= pi

			if row[35]:
				voyage_data[x]['id']			= row[35]

			if row[40]:
				voyage_data[x]['pool_name']		= row[40]


			voyage_data[x]['pv_complete_date']	= str(row[39])
			voyage_data[x]['voyage_id'] 		= row[35]
			voyage_data[x]['s_no'] 		        = s_no
			voyage_data[x]['grade_data']        = []
			quantity  = 0
			act_total = 0
			proj_tot  = 0
			tot_bench = 0
			main_tot  = 0
			bench_maintain_total = 0
			proj_maint = 0
			t_bench = 0
			total_proj_tot = 0
			total_tot_bnch = 0
			total_raise    = 0
			total_act_per_day  =0
			tot_mtday_projx = 0
			tot_bench_dayx = 0
			x+=1
			s_no+=1

		gl 			= len(voyage_data[x-1]['grade_data'])
		avg_mul		= voyage_data[x-1]['avg_mul']
		quantity	= quantity+row[11]
		act_total  	= act_total+row[17]

		try:
			proj_tot = proj_tot+row[19]
		except:
			pass


		try:
			c	   	    = models.eeoi.objects.filter(voyage_id=row[35]).aggregate(Avg('no_of_day'))
			avg_day     = c['no_of_day__avg']
			bench_man   = (avg_day*row[37])
			t_bench     = t_bench+row[21]
			#tot_bench  = (t_bench+(avg_day*row[37])) #for average
			if row[41]=="MUL":
				sums_bench  = models.eeoi.objects.filter(voyage_id=row[35]).aggregate(Sum('bench_total'))
				sum_of_bnch = sums_bench['bench_total__sum']
				tot_bench   = sum_of_bnch
			elif row[41]=="AVG":
				tot_bench  = (t_bench+(avg_day*row[37]))

		except:
			pass

		main_tot+=row[16]
		proj_maint+=row[18]
		total_proj_tot+=row[19]
		total_tot_bnch+=row[20]
		total_raise+=row[21]
		total_act_per_day+=row[23]
		tot_mtday_projx+=row[24]
		#print '------------->>>>>',row[23]

		if row[25] is not None:
		    tot_bench_dayx+=row[25]

		voyage_data[x-1]['tot_bench'] 								= tot_bench
		voyage_data[x-1]['tot_proj']								= proj_tot
		voyage_data[x-1]['tot_actual_total']						= act_total
		voyage_data[x-1]['tot_quantity'] 							= quantity
		voyage_data[x-1]['maintain_total'] 							= main_tot
		voyage_data[x-1]['proj_maintain_total'] 					= proj_maint
		voyage_data[x-1]['total_proj_tot'] 							= total_proj_tot
		voyage_data[x-1]['total_tot_bnch'] 							= total_tot_bnch
		voyage_data[x-1]['total_raises'] 							= total_raise
		voyage_data[x-1]['tot_actual_per_day'] 						= total_act_per_day
		voyage_data[x-1]['tot_mtday_projx'] 					    = tot_mtday_projx
		voyage_data[x-1]['tot_bench_dayx'] 					    	= tot_bench_dayx

		voyage_data[x-1]['act_raise_total']   						= act_raise_total
		voyage_data[x-1]['proj_raise_total'] 	 					= proj_raise_total
		voyage_data[x-1]['bnch_raise_total'] 	 					= bnch_raise_total

		voyage_data[x-1]['grade_data'].append({})
		voyage_data[x-1]['grade_data'][gl]['cargo_grade_name']		= row[5]
		voyage_data[x-1]['grade_data'][gl]['loading_port']			= row[6]
		voyage_data[x-1]['grade_data'][gl]['etd_load_port']			= str(row[7])
		voyage_data[x-1]['grade_data'][gl]['discharging_port']		= row[8]
		voyage_data[x-1]['grade_data'][gl]['etd_discharge_port']	= str(row[9])
		voyage_data[x-1]['grade_data'][gl]['eta_discharge_port']	= str(row[44])
		voyage_data[x-1]['grade_data'][gl]['quantity']				= row[11]
		voyage_data[x-1]['grade_data'][gl]['load_temp']				= row[12]
		voyage_data[x-1]['grade_data'][gl]['trans_temp']			= row[13]
		voyage_data[x-1]['grade_data'][gl]['discharge_temp']		= row[14]

		if row[15]!=None:
			nofday= row[15]
		else:
			nofday = 0
		voyage_data[x-1]['grade_data'][gl]['no_of_day']				= nofday
		#voyage_data[x-1]['grade_data'][gl]['no_of_day']			= row[15]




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
			# print "----------------------"
			# print "bench to maitain",btm
			bench_maintain_total=bench_maintain_total+btm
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
			voyage_data[x-1]['grade_data'][gl]['mtday_proj']	= mtproj
		except:
			voyage_data[x-1]['grade_data'][gl]['mtday_proj']	= 0

		try:
			acc = (act_tot)/(nofday)
		except:
			acc = 0
		#print '--------',act_tot,'----',nofday

		try:
			proj = (pt)/nofday
		except:
			proj = 0

		try:
			benchxx     = (bt)/nofday
		except:
			benchxx 	= 0

		voyage_data[x-1]['grade_data'][gl]['actual_raise']      = acc
		voyage_data[x-1]['grade_data'][gl]['projected_raise']   = proj
		voyage_data[x-1]['grade_data'][gl]['bench_raisec']      = benchxx

		if row[25]:
			b9 	 = row[25]
			mtdb = round(b9,2)
		else:
			mtdb = 0
		try:
			voyage_data[x-1]['grade_data'][gl]['mtday_bench']  	= mtdb
		except:
			voyage_data[x-1]['grade_data'][gl]['mtday_bench']  	= 0

		voyage_data[x-1]['grade_data'][gl]['cargo_grade_no']   	= row[36]
		voyage_data[x-1]['grade_data'][gl]['voyage_id'] 		= row[35]
		voyage_data[x-1]['bench_maintain_tot'] 					= bench_maintain_total
		voyage_data[x-1]['avg_of_day'] 							= avg_day

	######################## Export for Master Report #######################
	if add_tag==0:
		writeintoxl(voyage_data,pv_start,pv_end,client,pool,quantity)
		print '--------Default Export'
	elif add_tag==34:
		write_additional_export(voyage_data,pv_start,pv_end,client,pool,quantity)
		print '--------Additional Export'
	elif add_tag==555:
		write_other_export(voyage_data,pv_start,pv_end,client,pool,quantity)
		print '--------For Other Export'
	elif add_tag==666:
		write_extra_other_export(voyage_data,pv_start,pv_end,client,pool,quantity)
		print '--------For Other Extra Export'
	else:
		print ''

	context={
		'voyage_data':voyage_data
	}

	return HttpResponse(json.dumps(context))

def writeintoxl(voyage_data,pv_start,pv_end,client,pool,quantity):
	i = 12
	j = 1
	select_dir  = os.path.dirname(__file__)
	srcfile     = select_dir+'/static/Master_Report.xlsx' #template
	dstroot     = select_dir+'/Master_Report.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	    = os.path.dirname(__file__)
	location    = (my_dir+'/Master_Report.xlsx')
	wb 	   	    = load_workbook(my_dir+'/Master_Report.xlsx')
	ws     	    = wb.get_sheet_by_name("EEOI")
	thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style    = Style(font=Font(name='Calibri', size=9, bold=False),border=thin_border)
 	img 		= Image(select_dir+'/static/1/img/1.png')
 	ws.add_image(img, 'A1')
 	_averge_actual_m_day = 0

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
		client_id 			 = client
		cl_nm  				 = models.Client.objects.filter(id=client_id)[0]
		client_name 		 = cl_nm.client_name
		ws.cell('Q4').value  = client_name
		ws.cell('AL4').value = client_name
	except:
		pass
	###########################################################################################
	pool_id 				= pool
	try:
		pool_nm 			= models.Pool.objects.filter(id=pool_id)[0]
		pool_name 			= pool_nm.pool_name
		ws.cell('F4').value = pool_name
	except:
		pass

	sums = 0

	_styles4 	 = Style(font=Font(name='Calibri', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='ffd966')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_styles5 	 = Style(font=Font(name='Calibri', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF0000')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_styles6 	 = Style(font=Font(name='Calibri', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='99ff66')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))

	thin_border  = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	#thin_border 	= Style(font=Font(name='Calibri', size=8, bold=True, color = "FFFFFF"),fill=PatternFill(patternType='solid', fgColor=Color(rgb='0066b3')),border=Border(left=Side(style='thin',border_style=BORDER_THIN, color='c1bdbd'),right=Side(style='thin', border_style=BORDER_THIN, color='c1bdbd'),top=Side(style='thin', border_style=BORDER_THIN, color='c1bdbd'),bottom=Side(style='thin', border_style=BORDER_THIN, color='c1bdbd')),alignment=Alignment(horizontal='center'))
	my_style     = Style(font=Font(name='Calibri', size=9, bold=False),border=thin_border)
	_row_style   = Style(font=Font(name='Calibri', size=9, bold=True),border=thin_border)


	qty   		 = 0
	actual_tot   = 0
	tot_proj     = 0
	tot_bench    = 0
	tot_proj_tot = 0
	bench_total  = 0
	raise_tot    = 0
	main_totx 	 = 0
	mtx 		 = 0
	###########################################################################################
	#print "======================================>",len(voyage_data)
	avg       	 = 0
	proj_avg  	 = 0
	bench_avg 	 = 0
	a    		 = 0
	rt   		 = 0
	ac   		 = 0
	pro  		 = 0
	bnch 		 = 0
	v11 		 = 0
	v12 		 = 0
	v13 		 = 0
	for m in voyage_data:
		thin_border 		= Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
		my_style    		= Style(font=Font(name='Calibri', size=9, bold=False),border=thin_border)
		_row_style    		= Style(font=Font(name='Calibri', size=9, bold=True),border=thin_border)
		srow_style    		= Style(font=Font(name='Calibri', size=9, bold=True),border=thin_border,alignment=Alignment(horizontal='center'))
		vrow_style    		= Style(font=Font(name='Calibri', size=9, bold=True),border=thin_border,alignment=Alignment(vertical='center'))
		#vrow_style    		= Style(font=Font(name='Calibri', size=9, bold=True),border=thin_border,alignment=Alignment(vertical='center'),fill=PatternFill(patternType='solid', fgColor=Color(rgb='ffd966')))
		
			
		ws.row_dimensions[(i)].height = 20
		sum_cc = len(m['grade_data'])
		for c in range(0,int(sum_cc)):
			v = int(i+1)+int(c)
			ws.cell('AK'+str(i)).value  = "=SUM(AK"+str(i+1)+":AK"+str(v)+")"
			ws.cell('AL'+str(i)).value  = "=SUM(AL"+str(i+1)+":AL"+str(v)+")"
			ws.cell('AM'+str(i)).value  = "=SUM(AM"+str(i+1)+":AM"+str(v)+")"
					
		
		ws.cell('A'+str(i)).value = j			
 	
		ee=0
		for t in range(0,m['total_grades']):
			mergw1 = ('BB'+str(i)+':BB'+str(i+ee+1))
			ws.merge_cells(mergw1)	

			ee+=1
			
		ws.cell('B'+str(i)).value = str(m['ship_name'])+'_'+str(m['voyage_no'])		
		try:
			ws.cell('C'+str(i)).value = m['heating_system']
		except:
			ws.cell('C'+str(i)).value = ""

		try:
			ws.cell('AQ'+str(i)).value = m['net_fuel']
		except:
			pass
		try:
			ws.cell('AV'+str(i)).value = m['total_pi']
		except:
			pass

		if m['late_icon']=='L':
			ws.cell('B'+str(i)).style = _styles4
		elif m['late_icon']=='C':
			ws.cell('B'+str(i)).style = _styles5
		elif m['late_icon']=='L&C':
			ws.cell('B'+str(i)).style = _styles6
		else:
			ws.cell('B'+str(i)).style = _row_style

		ws.cell('BB'+str(i)).style = vrow_style		
		ws.cell('A'+str(i)).style  = srow_style		
		ws.cell('C'+str(i)).style  = _row_style
		ws.cell('R'+str(i)).style  = _row_style
		ws.cell('AH'+str(i)).style = _row_style		
		ws.cell('J'+str(i)).value  = m['tot_quantity']
		ws.cell('J'+str(i)).style  = _row_style
		
		ws.cell('AD'+str(i)).value  = m['b_fuel_factor']
		ws.cell('AD'+str(i)).style  = _row_style

		ws.cell('AF'+str(i)).value  = m['b_gas_factor']
		ws.cell('AF'+str(i)).style  = _row_style

		ws.cell('AG'+str(i)).value  = m['b_diesel_factor']
		ws.cell('AG'+str(i)).style  = _row_style

		ws.cell('AE'+str(i)).value  = m['b_lsfo_factor']
		ws.cell('AE'+str(i)).style  = _row_style
		
		ws.cell('O'+str(i)).value  = m['maintain_total']
		ws.cell('O'+str(i)).style  = _row_style		

		ws.cell('P'+str(i)).value  = m['tot_actual_total']
		ws.cell('P'+str(i)).style  = _row_style

		ws.cell('Q'+str(i)).value  = m['a_fuel_factor']
		ws.cell('Q'+str(i)).style  = _row_style

		ws.cell('R'+str(i)).value  = m['a_lsfo_factor']
		ws.cell('R'+str(i)).style  = _row_style

		ws.cell('S'+str(i)).value  = m['a_gas_factor']
		ws.cell('S'+str(i)).style  = _row_style

		ws.cell('T'+str(i)).value  = m['a_diesel_factor']
		ws.cell('T'+str(i)).style  = _row_style

		# ws.cell('R'+str(i)).value  = m['tot_proj']
		# ws.cell('R'+str(i)).style  = _row_style		

		ws.cell('N'+str(i)).value  = m['avg_of_day']
		ws.cell('N'+str(i)).style  = _row_style

		ws.cell('U'+str(i)).value  = m['proj_maintain_total']
		ws.cell('U'+str(i)).style  = _row_style

		ws.cell('V'+str(i)).value  = m['tot_proj']#m['total_proj_tot']
		ws.cell('V'+str(i)).style  = _row_style

		variance_tot_proj 		   = ((m['tot_actual_total']-m['tot_proj'])/m['tot_actual_total'])*100
		ws.cell('AN'+str(i)).value = abs(variance_tot_proj)
		#print '-------',m['tot_actual_total'],'-----',m['tot_proj'],'----',variance_tot_proj



		ws.cell('W'+str(i)).value  = m['p_fuel_factor']
		ws.cell('W'+str(i)).style  = _row_style

		ws.cell('X'+str(i)).value  = m['p_lsfo_factor']
		ws.cell('X'+str(i)).style  = _row_style

		ws.cell('Y'+str(i)).value  = m['p_gas_factor']
		ws.cell('Y'+str(i)).style  = _row_style

		ws.cell('Z'+str(i)).value  = m['p_diesel_factor']
		ws.cell('Z'+str(i)).style  = _row_style

		ws.cell('AA'+str(i)).value  = m['total_tot_bnch']
		ws.cell('AA'+str(i)).style  = _row_style
		
		ws.cell('AB'+str(i)).value  = m['total_raises']
		ws.cell('AB'+str(i)).style  = _row_style

		ws.cell('AC'+str(i)).value  = m['tot_bench']
		ws.cell('AC'+str(i)).style  = _row_style

		ws.cell('AH'+str(i)).value  = m['tot_actual_per_day']
		ws.cell('AH'+str(i)).style  = _row_style
		#print '------->>>>>>>>>', m['tot_actual_per_day']

		ws.cell('AI'+str(i)).value  = m['tot_mtday_projx']
		ws.cell('AI'+str(i)).style  = _row_style

		
		ws.cell('AP'+str(i)).value  = m['wind_temp']
		ws.cell('AP'+str(i)).style  = _row_style

		ws.cell('AJ'+str(i)).value  = m['tot_bench_dayx']
		ws.cell('AJ'+str(i)).style  = _row_style

		ws.cell('AO'+str(i)).value  = m['amb_temp']
		ws.cell('AO'+str(i)).style  = _row_style

		ws.cell('AP'+str(i)).value  = m['wind_temp']
		ws.cell('AP'+str(i)).style  = _row_style

		ws.cell('AQ'+str(i)).value  = m['deck_wetness']
		ws.cell('AQ'+str(i)).style  = _row_style

		ws.cell('AR'+str(i)).value  = m['net_fuel']
		ws.cell('AR'+str(i)).style  = _row_style

		ws.cell('AS'+str(i)).value  = m['prorate_actual']
		ws.cell('AS'+str(i)).style  = _row_style

		ws.cell('AT'+str(i)).value  = m['prorated_proj']
		ws.cell('AT'+str(i)).style  = _row_style

		ws.cell('AU'+str(i)).value  = m['gms_day']
		ws.cell('AU'+str(i)).style  = _row_style

		ws.cell('AV'+str(i)).value  = m['laden_leg_distance']
		ws.cell('AV'+str(i)).style  = _row_style		

		ws.cell('BB'+str(i)).value  = m['vm_name']
		#ws.cell('BB'+str(i)).style  = _row_style

		ws.cell('C'+str(i)).style   = _row_style
		ws.cell('D'+str(i)).style   = _row_style
		ws.cell('E'+str(i)).style   = _row_style
		ws.cell('F'+str(i)).style   = _row_style
		ws.cell('G'+str(i)).style   = _row_style
		ws.cell('H'+str(i)).style   = _row_style
		ws.cell('I'+str(i)).style   = _row_style
		ws.cell('J'+str(i)).style   = _row_style
		ws.cell('K'+str(i)).style   = _row_style
		ws.cell('L'+str(i)).style   = _row_style
		ws.cell('M'+str(i)).style   = _row_style
		ws.cell('N'+str(i)).style   = _row_style

		ws.cell('Y'+str(i)).style  	= _row_style
		ws.cell('Z'+str(i)).style  	= _row_style
		ws.cell('AA'+str(i)).style  = _row_style
		ws.cell('AB'+str(i)).style  = _row_style
		ws.cell('AO'+str(i)).style  = _row_style

		ws.cell('AK'+str(i)).style  = _row_style
		ws.cell('AL'+str(i)).style  = _row_style
		ws.cell('AM'+str(i)).style  = _row_style

		ws.cell('AK'+str(i)).number_format 	= '0.00'
		ws.cell('AL'+str(i)).number_format 	= '0.00'
		ws.cell('AM'+str(i)).number_format 	= '0.00'
		ws.cell('AN'+str(i)).number_format 	= '0.00'

		try:
			ws.cell('AW'+str(i)).value  = round(float(m['eeoi']),10)
			ws.cell('AW'+str(i)).style  = _row_style			
		except:
			ws.cell('AW'+str(i)).value  = ''

		try:
	  		ws.cell('AX'+str(i)).value  = round(m['fuel_factor'],1)
			ws.cell('AX'+str(i)).style  = _row_style
		except:
			ws.cell('AX'+str(i)).value  = ''
			ws.cell('AX'+str(i)).style  = _row_style
			
		try:			
			ws.cell('AY'+str(i)).value  = round(m['lsfo_factor'],1) #round(float(m['eeoi'])*3.11*1000000*7,1)
			ws.cell('AY'+str(i)).style  = _row_style
		except:
			ws.cell('AY'+str(i)).value  = ''
			ws.cell('AY'+str(i)).style  = _row_style

		try:
			ws.cell('AZ'+str(i)).value  = round(m['gas_factor'],1)#round(float(m['eeoi'])*0.057*1000000*500,1)
			ws.cell('AZ'+str(i)).style  = _row_style
		except:
			ws.cell('AZ'+str(i)).value  = ''
			ws.cell('AZ'+str(i)).style  = _row_style

		try:
			ws.cell('BA'+str(i)).value  = round(m['diesel_factor'],1)
			ws.cell('BA'+str(i)).style  = _row_style
		except:
			ws.cell('BA'+str(i)).value  = ''
			ws.cell('BA'+str(i)).style  = _row_style
	
		ws.cell('AI'+str(i)).style  = _row_style		
		ws.cell('AJ'+str(i)).style  = _row_style		
		ws.cell('AN'+str(i)).style  = _row_style
		ws.cell('AO'+str(i)).style  = _row_style
		ws.cell('AP'+str(i)).style  = _row_style
		ws.cell('AQ'+str(i)).style  = _row_style
		ws.cell('AR'+str(i)).style  = _row_style
		ws.cell('AS'+str(i)).style  = _row_style
		ws.cell('AT'+str(i)).style  = _row_style
		ws.cell('AU'+str(i)).style  = _row_style
		ws.cell('AV'+str(i)).style  = _row_style
		ws.cell('AW'+str(i)).style  = _row_style
		ws.cell('AX'+str(i)).style  = _row_style
		ws.cell('AY'+str(i)).style  = _row_style
		ws.cell('AZ'+str(i)).style  = _row_style
		ws.cell('BA'+str(i)).style  = _row_style
		ws.cell('AH'+str(i)).style  = _row_style
		ws.cell('AI'+str(i)).style  = _row_style
		ws.cell('AJ'+str(i)).style  = _row_style
		#ws.cell('AK'+str(i)).style  = _row_style
		#ws.cell('AL'+str(i)).style  = _row_style
		ws.cell('AM'+str(i)).style  = _row_style

		avg+=m['tot_actual_per_day']
		proj_avg+=m['tot_mtday_projx']
		bench_avg+=m['tot_bench_dayx']
		if (m['ship_name']):
			rt+=1


		ws.cell('J'+str(i)).number_format  = '0.0'
		ws.cell('K'+str(i)).number_format  = '0.0'		
		ws.cell('M'+str(i)).number_format  = '0.0'
		ws.cell('N'+str(i)).number_format  = '0.0'
		ws.cell('M'+str(i)).number_format  = '0.0'
		ws.cell('L'+str(i)).number_format  = '0.0'
		ws.cell('I'+str(i)).number_format  = '0.0'
		ws.cell('P'+str(i)).number_format  = '0.00'
		ws.cell('O'+str(i)).number_format  = '0.00'
		ws.cell('Q'+str(i)).number_format  = '0.00'
		ws.cell('Q'+str(i)).number_format  = '0.00'
		ws.cell('U'+str(i)).number_format  = '0.00'
		ws.cell('V'+str(i)).number_format  = '0.00'
		ws.cell('W'+str(i)).number_format  = '0.00'
		ws.cell('AH'+str(i)).number_format = '0.00'
		ws.cell('AI'+str(i)).number_format = '0.00'
		ws.cell('Q'+str(i)).number_format  = '0.00'
		ws.cell('R'+str(i)).number_format  = '0.00'
		ws.cell('S'+str(i)).number_format  = '0.00'
		ws.cell('T'+str(i)).number_format  = '0.00'
		ws.cell('W'+str(i)).number_format  = '0.00'
		ws.cell('X'+str(i)).number_format  = '0.00'
		ws.cell('Y'+str(i)).number_format  = '0.00'
		ws.cell('Z'+str(i)).number_format  = '0.00'		
		ws.cell('AA'+str(i)).number_format = '0.00'
		ws.cell('AB'+str(i)).number_format = '0.00'
		ws.cell('AC'+str(i)).number_format = '0.00'
		ws.cell('AD'+str(i)).number_format = '0.00'
		ws.cell('AE'+str(i)).number_format = '0.00'
		ws.cell('AF'+str(i)).number_format = '0.00'
		ws.cell('AG'+str(i)).number_format = '0.00'
		ws.cell('AN'+str(i)).number_format = '0.00'
		ws.cell('AO'+str(i)).number_format = '0.00'
		ws.cell('AP'+str(i)).number_format = '0.00'
		ws.cell('AQ'+str(i)).number_format = '0.00'
		ws.cell('AR'+str(i)).number_format = '0.00'
		ws.cell('AS'+str(i)).number_format = '0.00'
		ws.cell('AT'+str(i)).number_format = '0.00'
		ws.cell('AV'+str(i)).number_format = '0.000000000'
		ws.cell('AW'+str(i)).number_format = '0.00'
		ws.cell('AX'+str(i)).number_format = '0.00'
		ws.cell('AY'+str(i)).number_format = '0.00'
		ws.cell('AZ'+str(i)).number_format = '0.00'

		##################################################
		a=a+m['tot_bench'] # sirf bench mark total lega,agar gradewise benchmark zero hai toh (no of day ka * aur bench mark) ko multiply kar k mujhe total_benchmark milenga

	 	ac=0
	 	for g in m['grade_data']:
			ws.row_dimensions[(i)].height = 20
	 		ws.cell('A'+str(i+1)).style   = my_style
			ws.cell('B'+str(i+1)).style   = my_style
			ws.cell('C'+str(i+1)).style   = my_style
			ws.cell('D'+str(i+1)).style   = my_style
			ws.cell('E'+str(i+1)).style   = my_style
			ws.cell('F'+str(i+1)).style   = my_style
			ws.cell('G'+str(i+1)).style   = my_style
			ws.cell('H'+str(i+1)).style   = my_style
			ws.cell('I'+str(i+1)).style   = my_style
			ws.cell('O'+str(i+1)).style   = my_style
			ws.cell('P'+str(i+1)).style   = my_style
			ws.cell('K'+str(i+1)).style   = my_style
			ws.cell('L'+str(i+1)).style   = my_style			
			ws.cell('M'+str(i+1)).style   = my_style
			ws.cell('N'+str(i+1)).style   = my_style
			ws.cell('R'+str(i+1)).style   = my_style
			ws.cell('Q'+str(i+1)).style   = my_style
			ws.cell('S'+str(i+1)).style   = my_style
			ws.cell('T'+str(i+1)).style   = my_style
			ws.cell('J'+str(i+1)).style   = my_style
			ws.cell('K'+str(i+1)).style   = my_style
			ws.cell('AG'+str(i+1)).style  = my_style
			ws.cell('U'+str(i+1)).style   = my_style
			ws.cell('V'+str(i+1)).style   = my_style
			ws.cell('W'+str(i+1)).style   = my_style
			ws.cell('X'+str(i+1)).style   = my_style
			ws.cell('Y'+str(i+1)).style   = my_style
			ws.cell('Z'+str(i+1)).style   = my_style
			ws.cell('AA'+str(i+1)).style  = my_style
			ws.cell('AB'+str(i+1)).style  = my_style
			ws.cell('AC'+str(i+1)).style  = my_style
			ws.cell('AD'+str(i+1)).style  = my_style
			ws.cell('AE'+str(i+1)).style  = my_style
			ws.cell('AF'+str(i+1)).style  = my_style
			ws.cell('AG'+str(i+1)).style  = my_style
			ws.cell('AH'+str(i+1)).style  = my_style
			ws.cell('AI'+str(i+1)).style  = my_style
			ws.cell('AO'+str(i+1)).style  = my_style
			ws.cell('AP'+str(i+1)).style  = my_style
			ws.cell('AQ'+str(i+1)).style  = my_style
			ws.cell('AR'+str(i+1)).style  = my_style
			ws.cell('AS'+str(i+1)).style  = my_style
			ws.cell('AT'+str(i+1)).style  = my_style
			ws.cell('AU'+str(i+1)).style  = my_style
			ws.cell('AV'+str(i+1)).style  = my_style
			ws.cell('AW'+str(i+1)).style  = my_style
			ws.cell('AX'+str(i+1)).style  = my_style
			ws.cell('AY'+str(i+1)).style  = my_style
			ws.cell('AZ'+str(i+1)).style  = my_style
			ws.cell('BA'+str(i+1)).style  = my_style
			ws.cell('AH'+str(i+1)).style  = my_style
			ws.cell('AI'+str(i+1)).style  = my_style
			ws.cell('AJ'+str(i+1)).style  = my_style
			ws.cell('AK'+str(i+1)).style  = my_style
			ws.cell('AL'+str(i+1)).style  = my_style
			ws.cell('AM'+str(i+1)).style  = my_style
			ws.cell('BB'+str(i+1)).style  = my_style

			ws.cell('D'+str(i+1)).value   = g['cargo_grade_name']
			ws.cell('E'+str(i+1)).value   = g['loading_port']

			ws.cell('N'+str(i+1)).value   = g['no_of_day']
			ws.cell('O'+str(i+1)).value   = g['actual_to_maintain']

			try:
				load_date_etb   		    = str(g['etd_load_port'])[0:10]
				load_etb_format 		    = datetime.strptime(load_date_etb, "%Y-%m-%d").strftime('%d/%b/%Y')
				ws.cell('F'+str(i+1)).value = load_etb_format
			except:
				pass

	 		ws.cell('G'+str(i+1)).value = g['discharging_port']

	 		try:
	 			disch_date_eta 			    = str(g['etd_discharge_port'])[0:10]
	 			disch_date_format 		    = datetime.strptime(disch_date_eta, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('I'+str(i+1)).value = disch_date_format
	 		except:
	 			pass

	 		try:
	 			eta_disch_date 			    = str(g['eta_discharge_port'])[0:10]
	 			eta_disch_date_format 		= datetime.strptime(eta_disch_date, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('H'+str(i+1)).value = eta_disch_date_format
	 		except:
	 			pass

	 		qty = qty +g['quantity']
			ws.cell('J'+str(i+1)).value = g['quantity']

			if g['load_temp']==0:
				g['load_temp'] = ''
			else:
				g['load_temp'] = g['load_temp']
			ws.cell('K'+str(i+1)).value = g['load_temp']

			if g['trans_temp']==0:
				g['trans_temp'] = ''
			else:
				g['trans_temp'] = g['trans_temp']
			ws.cell('L'+str(i+1)).value = g['trans_temp']

			if g['discharge_temp']==0:
				g['discharge_temp'] = ''
			else:
				g['discharge_temp'] =  g['discharge_temp']
			
			ws.cell('M'+str(i+1)).value = g['discharge_temp']
			actual_tot = actual_tot + g['actual_total']
			ws.cell('P'+str(i+1)).value = g['actual_total']
			ws.cell('U'+str(i+1)).value = g['proj_projected']
			ws.cell('U'+str(i+1)).style = my_style
			v11+=g['actual_raise']
			v12+=g['projected_raise']
			v13+=g['bench_raisec']

			ws.cell('AJ'+str(i+1)).style = my_style

			tot_proj=tot_proj+g['proj_projected']
			tot_proj_tot=tot_proj_tot+g['proj_total']			
			bench_total+=bench_total+g['bench_total']

			ws.cell('V'+str(i+1)).value  = g['proj_total']
			tot_bench=tot_bench+g['bench_to_maintain']
			ws.cell('AA'+str(i+1)).value = g['bench_to_maintain']
			ws.cell('AB'+str(i+1)).value = g['bench_to_raise']			
			ws.cell('AC'+str(i+1)).value = g['bench_total']
			ws.cell('AH'+str(i+1)).value = g['mtday_actual']
			ws.cell('AI'+str(i+1)).value = g['mtday_proj']
			ws.cell('AJ'+str(i+1)).value = g['mtday_bench']

			ws.cell('AK'+str(i+1)).value  = g['actual_raise']
			ws.cell('AL'+str(i+1)).value  = g['projected_raise']
			ws.cell('AM'+str(i+1)).value  = g['bench_raisec']

			ws.cell('Y'+str(i+1)).style  = my_style
			ws.cell('Z'+str(i+1)).style  = my_style
			ws.cell('AA'+str(i+1)).style = my_style

			ws.cell('A'+str(i+1)).style  = my_style
			ws.cell('B'+str(i+1)).style  = my_style
			ws.cell('C'+str(i+1)).style  = my_style
			ws.cell('D'+str(i+1)).style  = my_style
			ws.cell('E'+str(i+1)).style  = my_style
			ws.cell('F'+str(i+1)).style  = my_style
			ws.cell('G'+str(i+1)).style  = my_style
			ws.cell('H'+str(i+1)).style  = my_style
			ws.cell('I'+str(i+1)).style  = my_style
			ws.cell('J'+str(i+1)).style  = my_style
			ws.cell('K'+str(i+1)).style  = my_style
			ws.cell('L'+str(i+1)).style  = my_style
			ws.cell('M'+str(i+1)).style  = my_style
			ws.cell('N'+str(i+1)).style  = my_style

			ws.cell('AK'+str(i+1)).style  = my_style
			ws.cell('AL'+str(i+1)).style  = my_style
			ws.cell('AM'+str(i+1)).style  = my_style
			ws.cell('AN'+str(i+1)).style  = my_style
			ws.cell('AO'+str(i+1)).style  = my_style

			ws.cell('Y'+str(i+1)).style   = my_style
			ws.cell('Z'+str(i+1)).style   = my_style
			ws.cell('AA'+str(i+1)).style  = my_style

			ws.cell('AK'+str(i+1)).number_format  = '0.00'
			ws.cell('AL'+str(i+1)).number_format  = '0.00'
			ws.cell('AM'+str(i+1)).number_format  = '0.00'

			
			raise_tot+=g['bench_to_raise']
			main_totx+=m['maintain_total']
			
			ws.cell('I'+str(i+1)).number_format = '0.0'
			ws.cell('T'+str(i+1)).number_format = '0.0'
			ws.cell('O'+str(i+1)).number_format = '0.00'
			ws.cell('J'+str(i+1)).number_format = '0.0'
			ws.cell('Q'+str(i+1)).number_format = '0.0'
			ws.cell('S'+str(i+1)).number_format = '0.0'
			ws.cell('U'+str(i+1)).number_format = '0.00'
			ws.cell('V'+str(i+1)).number_format = '0.00'
			ws.cell('W'+str(i+1)).number_format = '0.00'

			ws.cell('K'+str(i+1)).number_format  = '0.0'
			ws.cell('M'+str(i+1)).number_format  = '0.0'
			ws.cell('L'+str(i+1)).number_format  = '0.0'

			ws.cell('AA'+str(i+1)).number_format  = '0.0'
			ws.cell('AB'+str(i+1)).number_format  = '0.0'
			ws.cell('AC'+str(i+1)).number_format  = '0.0'



			i=i+1
		i=i+1
		ws.row_dimensions[(i)].height = 20
		j+=1
		mtx+=m['maintain_total']

	_row_count 		= ws.max_row
	_styles 		= Style(font=Font(name='Calibri', size=11, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_styles2 		= Style(font=Font(name='Arial', size=10, italic=True,bold=True,color=colors.RED),alignment=Alignment(horizontal='right'))
	_row_qty    	= 'J'+str((_row_count))
	_row_load_temp  = 'K'+str((_row_count))
	_row_trans_temp = 'L'+str((_row_count))
	_row_disch_temp = 'M'+str((_row_count))
	_row_amb_temp   = 'AN'+str((_row_count))
	_row_wind_temp  = 'AO'+str((_row_count))
	_row_deck_temp  = 'AP'+str((_row_count))
	_row_net_saving = 'AQ'+str((_row_count))
	#_row_total_pi   = 'AV'+str((_row_count))
	_row_dist 		= 'AU'+str((_row_count))
	_row_eeoi_ 		= 'AV'+str((_row_count))
	_s_fuel			= 'Q'+str((_row_count))
	_s_lsfo			= 'R'+str((_row_count))
	_s_gas			= 'S'+str((_row_count))
	_s_diesel		= 'T'+str((_row_count))

	_p_fuel			= 'W'+str((_row_count))
	_p_lsfo			= 'X'+str((_row_count))
	_p_gas			= 'Y'+str((_row_count))
	_p_diesel		= 'Z'+str((_row_count))

	_b_fuel			= 'AD'+str((_row_count))
	_b_lsfo			= 'AE'+str((_row_count))
	_b_gas			= 'AF'+str((_row_count))
	_b_diesel		= 'AG'+str((_row_count))

	try:
		_averge_actual_m_day = avg/rt
	except:
		_averge_actual_m_day = 0

	try:
		_avgerge_proj_m_day  = proj_avg/rt
	except:
		_avgerge_proj_m_day  = 0

	try:
		_avgerge_bench_m_day = bench_avg/rt
	except:
		_avgerge_bench_m_day = 0
	
	ws.cell('J'+str(_row_count+1)).value  			= qty
	ws.cell('A'+str(_row_count+1)).style  			= _styles
	ws.cell('B'+str(_row_count+1)).style  			= _styles
	ws.cell('C'+str(_row_count+1)).style  			= _styles
	ws.cell('D'+str(_row_count+1)).style  			= _styles
	ws.cell('E'+str(_row_count+1)).style  			= _styles
	ws.cell('F'+str(_row_count+1)).style  			= _styles
	ws.cell('G'+str(_row_count+1)).style  			= _styles
	ws.cell('H'+str(_row_count+1)).style  			= _styles
	ws.cell('I'+str(_row_count+1)).style 			= _styles
	ws.cell('O'+str(_row_count+1)).style  			= _styles

	ws.cell('O'+str(_row_count+1)).value  			= mtx
	ws.cell('O'+str(_row_count+1)).style  			= _styles
	ws.cell('O'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('K'+str(_row_count+1)).value  			= "=Average(K12:"+_row_load_temp+")"
	ws.cell('K'+str(_row_count+1)).style  			= _styles
	ws.cell('K'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('L'+str(_row_count+1)).value  			= "=Average(L12:"+_row_trans_temp+")"
	ws.cell('L'+str(_row_count+1)).style  			= _styles
	ws.cell('L'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('M'+str(_row_count+1)).value  			= "=Average(M12:"+_row_disch_temp+")"
	ws.cell('M'+str(_row_count+1)).style  			= _styles
	ws.cell('M'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('J'+str(_row_count+1)).style   			= _styles
	ws.cell('N'+str(_row_count+1)).style   			= _styles
	ws.cell('P'+str(_row_count+1)).value   			= actual_tot

	ws.cell('P'+str(_row_count+1)).style   			= _styles
	ws.cell('U'+str(_row_count+1)).style   			= _styles
	ws.cell('U'+str(_row_count+1)).value   			= tot_proj
	ws.cell('V'+str(_row_count+1)).style   			= _styles
	ws.cell('V'+str(_row_count+1)).value   			= tot_proj_tot
	ws.cell('AA'+str(_row_count+1)).style  			= _styles
	ws.cell('AA'+str(_row_count+1)).value  			= tot_bench
	ws.cell('AC'+str(_row_count+1)).style  			= _styles
	ws.cell('AC'+str(_row_count+1)).value  			= a
	ws.cell('AB'+str(_row_count+1)).style  			= _styles
	ws.cell('AB'+str(_row_count+1)).value  			= raise_tot
	ws.cell('R'+str(_row_count+1)).style   			= _styles
	ws.cell('AQ'+str(_row_count+1)).value  			= "=ROUND(SUM(AQ12:"+_row_net_saving+"),2)"
	ws.cell('AQ'+str(_row_count+1)).style  			= _styles
	ws.cell('AQ'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('Q'+str(_row_count+1)).value  			= "=ROUND(SUM(Q12:"+_s_fuel+"),2)"
	ws.cell('R'+str(_row_count+1)).value  			= "=ROUND(SUM(R12:"+_s_lsfo+"),2)"
	ws.cell('S'+str(_row_count+1)).value  			= "=ROUND(SUM(S12:"+_s_gas+"),2)"
	ws.cell('T'+str(_row_count+1)).value  			= "=ROUND(SUM(T12:"+_s_diesel+"),2)"

	ws.cell('W'+str(_row_count+1)).value  			= "=ROUND(SUM(W12:"+_p_fuel+"),2)"
	ws.cell('X'+str(_row_count+1)).value  			= "=ROUND(SUM(X12:"+_p_lsfo+"),2)"
	ws.cell('Y'+str(_row_count+1)).value  			= "=ROUND(SUM(Y12:"+_p_gas+"),2)"
	ws.cell('Z'+str(_row_count+1)).value  			= "=ROUND(SUM(Z12:"+_p_diesel+"),2)"

	ws.cell('AD'+str(_row_count+1)).value  			= "=ROUND(SUM(AD12:"+_b_fuel+"),2)"
	ws.cell('AE'+str(_row_count+1)).value  			= "=ROUND(SUM(AE12:"+_b_lsfo+"),2)"
	ws.cell('AF'+str(_row_count+1)).value  			= "=ROUND(SUM(AF12:"+_b_gas+"),2)"
	ws.cell('AG'+str(_row_count+1)).value  			= "=ROUND(SUM(AG12:"+_b_diesel+"),2)"

	ws.cell('Q'+str(_row_count+1)).style 			= _styles
	ws.cell('R'+str(_row_count+1)).style 			= _styles
	ws.cell('S'+str(_row_count+1)).style 			= _styles
	ws.cell('T'+str(_row_count+1)).style 			= _styles
	ws.cell('W'+str(_row_count+1)).style 			= _styles
	ws.cell('X'+str(_row_count+1)).style 			= _styles
	ws.cell('Y'+str(_row_count+1)).style 			= _styles
	ws.cell('Z'+str(_row_count+1)).style 			= _styles
	ws.cell('AD'+str(_row_count+1)).style 			= _styles
	ws.cell('AE'+str(_row_count+1)).style 			= _styles
	ws.cell('AF'+str(_row_count+1)).style 			= _styles
	ws.cell('AG'+str(_row_count+1)).style 			= _styles

	ws.cell('Q'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('R'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('S'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('T'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('W'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('X'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('Y'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('Z'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('AD'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('AE'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('AF'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('AG'+str(_row_count+1)).number_format	= '0.00'	

	ws.cell('AH'+str(_row_count+1)).value  			= _averge_actual_m_day
	ws.cell('AH'+str(_row_count+1)).style  			= _styles
	ws.cell('AH'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('AI'+str(_row_count+1)).value  			= _avgerge_proj_m_day
	ws.cell('AI'+str(_row_count+1)).style  			= _styles
	ws.cell('AI'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('AJ'+str(_row_count+1)).value  			= _avgerge_bench_m_day
	ws.cell('AJ'+str(_row_count+1)).style  			= _styles
	ws.cell('AJ'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('AN'+str(_row_count+1)).value 			= "=Average(AN12:"+_row_amb_temp+")"
	ws.cell('AN'+str(_row_count+1)).style 			= _styles
	ws.cell('AN'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('AO'+str(_row_count+1)).value 			= "=Average(AO12:"+_row_wind_temp+")"
	ws.cell('AO'+str(_row_count+1)).style 			= _styles
	ws.cell('AO'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('AP'+str(_row_count+1)).value 			= "=Average(AP12:"+_row_deck_temp+")"
	ws.cell('AP'+str(_row_count+1)).style 			= _styles
	ws.cell('AP'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('AU'+str(_row_count+1)).value 			= "=ROUND(SUM(AU12:"+_row_dist+"),2)"
	ws.cell('AU'+str(_row_count+1)).style 			= _styles
	ws.cell('AU'+str(_row_count+1)).number_format 	= '0.00'

	ws.cell('AV'+str(_row_count+1)).value 			= "=Average(AV12:"+_row_eeoi_+")"
	ws.cell('AV'+str(_row_count+1)).style 			= _styles
	ws.cell('AV'+str(_row_count+1)).number_format 	= '0.0000000'

	ws.cell('AB'+str(_row_count+1)).style 			= _styles
	ws.cell('AC'+str(_row_count+1)).style 			= _styles
	ws.cell('AD'+str(_row_count+1)).style 			= _styles
	ws.cell('AE'+str(_row_count+1)).style 			= _styles

	ws.cell('Y'+str(_row_count+1)).style  			= _styles
	ws.cell('Z'+str(_row_count+1)).style  			= _styles
	ws.cell('AA'+str(_row_count+1)).style 			= _styles
	ws.cell('AF'+str(_row_count+1)).style 			= _styles
	ws.cell('AG'+str(_row_count+1)).style 			= _styles

	ws.cell('AK'+str(_row_count+1)).style 			= _styles
	ws.cell('AL'+str(_row_count+1)).style 			= _styles
	ws.cell('AM'+str(_row_count+1)).style 			= _styles
	ws.cell('AN'+str(_row_count+1)).style 			= _styles
	ws.cell('AO'+str(_row_count+1)).style 			= _styles

	try:
		avg_of_actual_raise = v11/rt
	except:
		avg_of_actual_raise = 0.0

	try:
		avg_of_proj_raise   = v12/rt
	except:
		avg_of_proj_raise   = 0.0

	try:
		avg_of_bench_raise  = v13/rt
	except:
		avg_of_bench_raise = 0.0
	
	ws.cell('AK'+str(_row_count+1)).value 			= avg_of_actual_raise
	ws.cell('AL'+str(_row_count+1)).value 			= avg_of_proj_raise
	ws.cell('AM'+str(_row_count+1)).value 			= avg_of_bench_raise

	ws.cell('AK'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('AL'+str(_row_count+1)).number_format	= '0.00'
	ws.cell('AM'+str(_row_count+1)).number_format	= '0.00'


	ws.row_dimensions[(_row_count)].height = 20

	merge = ('AX'+str(_row_count+2)+':BA'+str(_row_count+2))
	ws.merge_cells(merge)
	ws.cell('AX'+str(_row_count+2)).value = "Generated By CHM"
	ws.cell('AX'+str(_row_count+2)).style = _styles2


	arr         = ['ATD','ATA','Actual','Projected','Benchmark','Deck Wetness','Low Sulphur Oil','Gas Oil','Fuel Oil','Diesel Oil','Late Nomination','Crude Oil Wash']
	define      = ['Actual Time of Depature','Actual Time of Arrival','Actual Consumption Reported by the Vessel','Estimated Consumption as per Plan','Estimated consumption derived from Benchmarking tables after having analyzed several cargo heating logs of various clients before inception of Blue Water Cargo Heating Management System','Rating to indicate wetness on Deck','Includes L.S.F.O, U.L.S.F.O and V.L.S.F.O','Includes MGO, L.S.M.G.O','Includes HSFO','Includes Diesel Oil','','']
	_border	    = Style(font=Font(name='Arial', size=9, italic=False,bold=True,color=colors.BLACK),alignment=Alignment(horizontal='left'))
	_font_style	= Style(font=Font(name='Arial', size=9, italic=False,bold=False,color=colors.BLACK),alignment=Alignment(horizontal='left'))

	_for_late	= Style(font=Font(name='Arial', size=9, bold=False),fill=PatternFill(patternType='solid', fgColor=Color(rgb='ffd966')))
	_for_cow 	= Style(font=Font(name='Arial', size=9, bold=False),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF0000')))
	for t in range(0,12):
		ws.cell('A'+str(_row_count+t+5)).value = t+1
		ws.cell('B'+str(_row_count+t+5)).value = arr[t]
		ws.cell('C'+str(_row_count+t+5)).value = define[t]
		ws.cell('B'+str(_row_count+5+t)).style = _border
		ws.cell('C'+str(_row_count+5+t)).style = _font_style

	#ws.cell('C64').style = _for_late
	#ws.cell('C65').style = _for_cow

	ws.cell('C'+str(_row_count+4+t)).style = _for_late
	ws.cell('C'+str(_row_count+5+t)).style = _for_cow


	wb.save(my_dir+'/Master_Report.xlsx')
	return 1

def write_additional_export(voyage_data,pv_start,pv_end,client,pool,quantity):
	i = 12
	j = 1
	select_dir  = os.path.dirname(__file__)
	srcfile     = select_dir+'/static/_Voyage_Summary.xlsx' #template
	dstroot     = select_dir+'/_Voyage_Summary.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	    = os.path.dirname(__file__)
	location    = (my_dir+'/_Voyage_Summary.xlsx')
	wb 	   	    = load_workbook(my_dir+'/_Voyage_Summary.xlsx')
	ws     	    = wb.get_sheet_by_name("EEOI")
	thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style    = Style(font=Font(name='Tahoma', size=9, bold=False),border=thin_border)
 	img 		= Image(select_dir+'/static/1/img/1.png')
 	ws.add_image(img, 'A1')
 	_averge_actual_m_day = 0
	###########################################################################################
	try:
		start_date 			= pv_start
		format_startdate  	= str(start_date)[0:10]
		format_start_date	= datetime.strptime(format_startdate, "%Y-%m-%d").strftime('%d/%b/%Y')

	except:
		pass
	###########################################################################################
	try:
		end_date 			= pv_end
		format_enddate  	= str(end_date)[0:10]
		format_end_date		= datetime.strptime(format_enddate, "%Y-%m-%d").strftime('%d/%b/%Y')

	except:
		pass

	try:
		styles22  = Style(font=Font(name='Tahoma', size=11, italic=False,bold=True,color="0057D9"),alignment=Alignment(horizontal='left'))
		styles23  = Style(font=Font(name='Tahoma', size=11, italic=False,bold=True),alignment=Alignment(horizontal='left'))
		ws.cell('B5').value = str(format_start_date)+' to '+str(format_end_date)
		ws.cell('B5').style = styles22
	except:
		pass
	###########################################################################################
	try:
		client_id 			 = client
		cl_nm  				 = models.Client.objects.filter(id=client_id)[0]
		client_name 		 = cl_nm.client_name
		ws.cell('L5').value  = client_name
		ws.cell('AI5').value = client_name
		ws.cell('L5').style  = styles23
	except:
		pass
	###########################################################################################
	pool_id 				= pool
	try:
		pool_nm 			= models.Pool.objects.filter(id=pool_id)[0]
		pool_name 			= pool_nm.pool_name
		ws.cell('F4').value = pool_name
	except:
		pass

	sums = 0

	thin_border  = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style     = Style(font=Font(name='Tahoma', size=9, bold=False),border=thin_border)
	_row_style   = Style(font=Font(name='Tahoma', size=9, bold=True),border=thin_border)
	_styles_rows = Style(font=Font(name='Tahoma', size=9, italic=False,bold=True),alignment=Alignment(horizontal='center'),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))

	qty   		 = 0
	actual_tot   = 0
	tot_proj     = 0
	tot_bench    = 0
	tot_proj_tot = 0
	bench_total  = 0
	raise_tot    = 0
	main_totx 	 = 0
	mtx 		 = 0
	###########################################################################################
	#print "======================================>",len(voyage_data)
	avg       	 = 0
	proj_avg  	 = 0
	bench_avg 	 = 0
	a   	  	 = 0
	rt  	  	 = 0
	v1 		  	 = 0
	v2 		  	 = 0
	v3 		  	 = 0

	# _styles44 	 = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
	# _styles55 	 = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
	# _styles66 	 = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))

	_styles44 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='ffd966')))
	_styles55 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF0000')))
	_styles66 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF6600')))


	for m in voyage_data:
		thin_border 	= Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
		my_style    	= Style(font=Font(name='Tahoma', size=9, bold=False),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		_row_style    	= Style(font=Font(name='Tahoma', size=9, bold=False),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		rowstyle    	= Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(left=Side(style='thin',color='ebe6e6'),right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		right_styles 	= Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(right=Side(style='thin',color='0e84b5'),left=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		left_stylesx 	= Style(font=Font(name='Tahoma', size=8, bold=True),border=Border(left=Side(style='thin',color='0e84b5'),right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		vrow_style    	= Style(font=Font(name='Calibri', size=9, bold=True),border=Border(left=Side(style='thin',color='ebe6e6'),right=Side(style='thin',color='0e84b5'),top=Side(style='thin',color='ebe6e6'), bottom=Side(style='thin',color='ebe6e6')),alignment=Alignment(vertical='top',wrap_text= True))


		sum_cc = len(m['grade_data'])
		ee = 0
		for c in range(0,int(sum_cc)):
			v = int(i+1)+int(c)
			ws.cell('Y'+str(i)).value  = "=SUM(Y"+str(i+1)+":Y"+str(v)+")"
			ws.cell('Z'+str(i)).value  = "=SUM(Z"+str(i+1)+":Z"+str(v)+")"
			ws.cell('AA'+str(i)).value = "=SUM(AA"+str(i+1)+":AA"+str(v)+")"
			mergw1 = ('AK'+str(i)+':AK'+str(i+ee+1))
			ws.merge_cells(mergw1)
			ee+=1
		
		
		if m['remark_for_pv']!="None":
			ws.cell('AK'+str(i)).value = m['remark_for_pv']
		else:
			ws.cell('AK'+str(i)).value = ""

		ws.cell('AK'+str(i)).style = vrow_style
		if m['late_icon']=='L':
			ws.cell('B'+str(i)).style = _styles44
		elif m['late_icon']=='C':
			ws.cell('B'+str(i)).style = _styles55
		elif m['late_icon']=='L&C':			
			ws['B'+str(i)].fill = GradientFill('linear', stop = ('ccff33','dedb21'))
		else:
			ws.cell('B'+str(i)).style = rowstyle		


		ws.cell('A'+str(i)).value = j		
		ws.cell('B'+str(i)).value = str(m['ship_name'])+'_'+str(m['voyage_no'])		
		try:
			ws.cell('C'+str(i)).value = m['heating_system'] #m['voyage_no']
		except:
			ws.cell('C'+str(i)).value = ""

		try:
			ws.cell('R'+str(i)).value = m['net_fuel']
		except:
			pass
		try:
			ws.cell('AH'+str(i)).value = m['total_pi']
		except:
			pass

		
		ws.cell('A'+str(i)).style  = left_stylesx
		ws.cell('B'+str(i)).style  = rowstyle
		ws.cell('C'+str(i)).style  = _styles_rows
		ws.cell('R'+str(i)).style  = _row_style
		ws.cell('AH'+str(i)).style = _row_style
		ws.cell('D'+str(i)).style  = _row_style
		ws.cell('E'+str(i)).style  = _row_style
		ws.cell('F'+str(i)).style  = _row_style
		ws.cell('G'+str(i)).style  = _row_style
		ws.cell('H'+str(i)).style  = _row_style
		ws.cell('I'+str(i)).style  = _row_style
		ws.cell('J'+str(i)).style  = _row_style
		ws.cell('K'+str(i)).style  = _row_style
		ws.cell('L'+str(i)).style  = _row_style
		ws.cell('M'+str(i)).style  = _row_style
		ws.cell('N'+str(i)).style  = _row_style
		ws.cell('AB'+str(i)).style = _row_style
		ws.cell('AC'+str(i)).style = _row_style
		ws.cell('AD'+str(i)).style = _row_style
		ws.cell('AE'+str(i)).style = _row_style
		ws.cell('AF'+str(i)).style = _row_style
		ws.cell('AG'+str(i)).style = _row_style
		############### SUM of Qty #######################
		try:
			ws.cell('J'+str(i)).value  = round(m['tot_quantity'],1)
		except:
			ws.cell('J'+str(i)).value  = 0.0

		ws.cell('J'+str(i)).style  = _row_style
		ws.cell('P'+str(i)).value  = m['tot_actual_total']
		ws.cell('P'+str(i)).style  = _row_style
		ws.cell('R'+str(i)).value  = m['tot_proj']
		ws.cell('R'+str(i)).style  = _row_style
		# ws.cell('Q'+str(i)).value = m['tot_bench']
		# ws.cell('Q'+str(i)).style = _row_style
		get_variance 				= ((m['tot_actual_total']-m['tot_proj'])/m['tot_actual_total'])
		ws.cell('AB'+str(i)).value  = get_variance*100


		try:
			ws.cell('N'+str(i)).value  = round(m['avg_of_day'],1)
			ws.cell('N'+str(i)).style  = _row_style
		except:
			ws.cell('N'+str(i)).value  = 0.0
			ws.cell('N'+str(i)).style  = _row_style

		try:
			ws.cell('O'+str(i)).value  = round(m['maintain_total'],1)
			ws.cell('O'+str(i)).style  = _row_style
		except:
			pass
		#print '==============',m['maintain_total']

		try:
			ws.cell('Q'+str(i)).value  = round(m['proj_maintain_total'],1)
			ws.cell('Q'+str(i)).style  = _row_style
		except:
			pass



		try:
			ws.cell('R'+str(i)).value  = round(m['total_proj_tot'],1)
			ws.cell('R'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('S'+str(i)).value  = round(m['total_tot_bnch'],1)
			ws.cell('S'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('U'+str(i)).value  = round(m['tot_bench'],1)
			ws.cell('U'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('T'+str(i)).value  = round(m['total_raises'],1)
			ws.cell('T'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('V'+str(i)).value  = round(m['tot_actual_per_day'],1)
			ws.cell('V'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('W'+str(i)).value  = round(m['tot_mtday_projx'],1)
			ws.cell('W'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('X'+str(i)).value  = round(m['tot_bench_dayx'],1)
			ws.cell('X'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('AC'+str(i)).value  = round(m['amb_temp'],1)
			ws.cell('AC'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('AD'+str(i)).value  = round(m['wind_temp'],1)
			ws.cell('AD'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('AE'+str(i)).value  = round(m['deck_wetness'],1)
			ws.cell('AE'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('AF'+str(i)).value  =round( m['net_fuel'],1)
			ws.cell('AF'+str(i)).style  = _row_style
		except:
			pass

		try:			
			ws.cell('AG'+str(i)).value  = round(m['fuel_factor'],1) #round(float(m['eeoi'])*3.11*1000000*7,1)
			ws.cell('AG'+str(i)).style  = _row_style
		except:
			ws.cell('AG'+str(i)).value  = ''
			ws.cell('AG'+str(i)).style  = _row_style

		try:
	  		ws.cell('AH'+str(i)).value  = round(m['lsfo_factor'],1)
			ws.cell('AH'+str(i)).style  = _row_style
		except:
			ws.cell('AH'+str(i)).value  = ''
			ws.cell('AH'+str(i)).style  = _row_style
			
		try:
			ws.cell('AI'+str(i)).value  = round(m['gas_factor'],1)#round(float(m['eeoi'])*0.057*1000000*500,1)
			ws.cell('AI'+str(i)).style  = _row_style
		except:
			ws.cell('AI'+str(i)).value  = ''
			ws.cell('AI'+str(i)).style  = _row_style


		try:
			ws.cell('AJ'+str(i)).value  = round(m['diesel_factor'],1)
			ws.cell('AJ'+str(i)).style  = _row_style
		except:
			ws.cell('AJ'+str(i)).value  = ''
			ws.cell('AJ'+str(i)).style  = _row_style

		avg+=m['tot_actual_per_day']
		proj_avg+=m['tot_mtday_projx']
		bench_avg+=m['tot_bench_dayx']
		if (m['ship_name']):
			rt+=1


		ws.cell('J'+str(i)).style 		  = rowstyle
		ws.cell('N'+str(i)).style 		  = rowstyle

		ws.cell('O'+str(i)).style         = rowstyle
 		ws.cell('P'+str(i)).style         = rowstyle
 		ws.cell('Q'+str(i)).style         = rowstyle
 		ws.cell('R'+str(i)).style         = rowstyle
 		ws.cell('S'+str(i)).style         = rowstyle
 		ws.cell('T'+str(i)).style         = rowstyle
 		ws.cell('U'+str(i)).style         = rowstyle
 		ws.cell('V'+str(i)).style         = rowstyle
 		ws.cell('W'+str(i)).style         = rowstyle
 		ws.cell('X'+str(i)).style         = rowstyle
 		ws.cell('Y'+str(i)).style         = rowstyle
 		ws.cell('N'+str(i)).style         = rowstyle

 		ws.cell('Z'+str(i)).style         = rowstyle
 		ws.cell('AA'+str(i)).style        = rowstyle
		ws.cell('AF'+str(i)).style        = rowstyle
		ws.cell('AG'+str(i)).style        = rowstyle
		ws.cell('AH'+str(i)).style        = rowstyle

		ws.cell('AB'+str(i)).style        = rowstyle
		ws.cell('AC'+str(i)).style        = rowstyle
		ws.cell('AD'+str(i)).style        = rowstyle
		ws.cell('AE'+str(i)).style        = rowstyle
		ws.cell('B'+str(i)).style         = rowstyle
		ws.cell('AI'+str(i)).style        = rowstyle
		ws.cell('AJ'+str(i)).style        = rowstyle
 		#ws.cell('AK'+str(i)).style        = right_styles #for right size border color

 		ws.cell('J'+str(i)).number_format = '#0.0'
 		ws.cell('O'+str(i)).number_format = '#0.0'
 		ws.cell('P'+str(i)).number_format = '#0.0'
 		ws.cell('Q'+str(i)).number_format = '#0.0'
 		ws.cell('R'+str(i)).number_format = '#0.0'
 		ws.cell('S'+str(i)).number_format = '#0.0'
 		ws.cell('T'+str(i)).number_format = '#0.0'
 		ws.cell('U'+str(i)).number_format = '#0.0'
 		ws.cell('V'+str(i)).number_format = '#0.0'
 		ws.cell('AB'+str(i)).number_format = '#0.0'

 		ws.cell('W'+str(i)).number_format  = '#0.0'
 		ws.cell('X'+str(i)).number_format  = '#0.0'
 		ws.cell('Y'+str(i)).number_format  = '#0.0'
 		ws.cell('Z'+str(i)).number_format  = '#0.0'
 		ws.cell('AA'+str(i)).number_format = '#0.0'
 		#ws.cell('AB'+str(i)).number_format = '#0'
		ws.cell('AC'+str(i)).number_format = '#0'
		ws.cell('AD'+str(i)).number_format = '#0'
 		ws.cell('N'+str(i)).number_format  = '#0.0'
 		#ws.row_dimensions[(i)].height = 20
		##################################################
		a=a+m['tot_bench'] # sirf bench mark total lega,agar gradewise benchmark zero hai toh (no of day ka * aur bench mark) ko multiply kar k mujhe total_benchmark milenga

	 	for g in m['grade_data']:
			ws.cell('D'+str(i+1)).value  = g['cargo_grade_name']
			ws.cell('E'+str(i+1)).value  = g['loading_port']

			ws.cell('N'+str(i+1)).value  = g['no_of_day']
			ws.cell('O'+str(i+1)).value  = g['actual_to_maintain']

			try:
				load_date_etb   		    = str(g['etd_load_port'])[0:10]
				load_etb_format 		    = datetime.strptime(load_date_etb, "%Y-%m-%d").strftime('%d/%b/%Y')
				ws.cell('F'+str(i+1)).value = load_etb_format
			except:
				pass

	 		ws.cell('G'+str(i+1)).value = g['discharging_port']
	 		ws.cell('B'+str(i+1)).style = _row_style
	 		ws.cell('G'+str(i+1)).style = _row_style
	 		ws.cell('C'+str(i+1)).style = _row_style
	 		ws.cell('D'+str(i+1)).style = _row_style
	 		ws.cell('E'+str(i+1)).style = _row_style
	 		ws.cell('F'+str(i+1)).style = _row_style
	 		ws.cell('H'+str(i+1)).style = _row_style
	 		ws.cell('I'+str(i+1)).style = _row_style
	 		ws.cell('J'+str(i+1)).style = _row_style
	 		ws.cell('G'+str(i+1)).style = _row_style

	 		ws.cell('AB'+str(i+1)).style = _row_style
	 		ws.cell('AC'+str(i+1)).style = _row_style
	 		ws.cell('AD'+str(i+1)).style = _row_style
	 		ws.cell('AE'+str(i+1)).style = _row_style
	 		ws.cell('AF'+str(i+1)).style = _row_style
	 		ws.cell('AG'+str(i+1)).style = _row_style

	 		ws.cell('AH'+str(i+1)).style = _row_style
	 		ws.cell('AI'+str(i+1)).style = _row_style
	 		ws.cell('AJ'+str(i+1)).style = _row_style
	 		

	 		ws.cell('K'+str(i+1)).style = _row_style
	 		ws.cell('L'+str(i+1)).style = _row_style
	 		ws.cell('M'+str(i+1)).style = _row_style
	 		ws.cell('N'+str(i+1)).style = _row_style

	 		ws.cell('O'+str(i+1)).style = _row_style
	 		ws.cell('P'+str(i+1)).style = _row_style
	 		ws.cell('Q'+str(i+1)).style = _row_style
	 		ws.cell('R'+str(i+1)).style = _row_style
	 		ws.cell('S'+str(i+1)).style = _row_style
	 		ws.cell('T'+str(i+1)).style = _row_style
	 		ws.cell('U'+str(i+1)).style = _row_style
	 		ws.cell('V'+str(i+1)).style = _row_style
	 		ws.cell('W'+str(i+1)).style = _row_style
	 		ws.cell('X'+str(i+1)).style = _row_style
	 		ws.cell('Y'+str(i+1)).style = _row_style
	 		ws.cell('N'+str(i+1)).style = _row_style
	 		ws.cell('AK'+str(i+1)).style = right_styles   # for right side border color
	 		ws.cell('J'+str(i+1)).number_format = '#0.0'
	 		ws.cell('O'+str(i+1)).number_format = '#,#0.0'
	 		ws.cell('P'+str(i+1)).number_format = '#,#0.0'
	 		ws.cell('Q'+str(i+1)).number_format = '#,#0.0'
	 		ws.cell('R'+str(i+1)).number_format = '#,#0.0'
	 		ws.cell('S'+str(i+1)).number_format = '#,#0.0'
	 		ws.cell('S'+str(i+1)).number_format = '#,#0.0'
	 		ws.cell('T'+str(i+1)).number_format = '#,#0.0'
	 		ws.cell('U'+str(i+1)).number_format = '#,#0.0'
	 		ws.cell('V'+str(i+1)).number_format = '#,#0.0'

	 		ws.cell('W'+str(i+1)).number_format  = '#,#0.0'
	 		ws.cell('X'+str(i+1)).number_format  = '#,#0.0'
	 		ws.cell('Y'+str(i+1)).number_format  = '#,#0.0'
	 		ws.cell('Z'+str(i+1)).number_format  = '#,#0.0'
	 		ws.cell('AA'+str(i+1)).number_format = '#,#0.0'
 			ws.cell('AB'+str(i+1)).number_format = '#,#0.0'
 			ws.cell('N'+str(i+1)).number_format  = '#0.0'
			#ws.row_dimensions[(i)].height = 20
			ws.cell('A'+str(i+1)).style  = left_stylesx

	 		try:
	 			disch_date_eta 			    = str(g['etd_discharge_port'])[0:10]
	 			disch_date_format 		    = datetime.strptime(disch_date_eta, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('I'+str(i+1)).value = disch_date_format
	 		except:
	 			pass

	 		try:
	 			eta_disch_date 			    = str(g['eta_discharge_port'])[0:10]
	 			eta_disch_date_format 		= datetime.strptime(eta_disch_date, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('H'+str(i+1)).value = eta_disch_date_format
	 		except:
	 			pass

	 		qty = qty +g['quantity']
			ws.cell('J'+str(i+1)).value = g['quantity']

			if g['load_temp']==0:
				g['load_temp'] = ''
			else:
				g['load_temp'] = round(g['load_temp'],1)

			try:
				ws.cell('K'+str(i+1)).value = g['load_temp']
			except:
				ws.cell('K'+str(i+1)).value = 0.0



			if g['trans_temp']==0:
				g['trans_temp'] = ''
			else:
				g['trans_temp'] = round(g['trans_temp'],1)

			try:
				ws.cell('L'+str(i+1)).value = round(g['trans_temp'],1)
			except:
				ws.cell('L'+str(i+1)).value = 0.0

			if  g['discharge_temp']==0:
				g['discharge_temp'] = ''
			else:
				g['discharge_temp'] =  round(g['discharge_temp'],1)

			try:
				ws.cell('M'+str(i+1)).value = round(g['discharge_temp'],1)
			except:
				ws.cell('M'+str(i+1)).value = 0.0

			actual_tot = actual_tot+ g['actual_total']
			ws.cell('P'+str(i+1)).value = g['actual_total']
			ws.cell('Q'+str(i+1)).value = g['proj_projected']
			ws.cell('Q'+str(i+1)).style = _row_style
			v1+=g['actual_raise']
			v2+=g['projected_raise']
			v3+=g['bench_raisec']

			ws.cell('Y'+str(i+1)).value  = g['actual_raise']
			ws.cell('AA'+str(i+1)).value  = g['projected_raise']
			ws.cell('AB'+str(i+1)).value = g['bench_raisec']

			ws.cell('Y'+str(i+1)).style  = my_style
			ws.cell('Z'+str(i+1)).style  = my_style
			ws.cell('AA'+str(i+1)).style = my_style


			ws.cell('AJ'+str(i+1)).style = _row_style

			tot_proj=tot_proj+g['proj_projected']
			tot_proj_tot=tot_proj_tot+g['proj_total']
			bench_total+=bench_total+g['bench_total']
			ws.cell('R'+str(i+1)).value = g['proj_total']
			tot_bench=tot_bench+g['bench_to_maintain']
			ws.cell('S'+str(i+1)).value = g['bench_to_maintain']
			ws.cell('U'+str(i+1)).value = g['bench_total']
			ws.cell('T'+str(i+1)).value = g['bench_to_raise']
			ws.cell('V'+str(i+1)).value = g['mtday_actual']
			ws.cell('W'+str(i+1)).value = g['mtday_proj']
			ws.cell('x'+str(i+1)).value = g['mtday_bench']

			raise_tot+=g['bench_to_raise']
			main_totx+=m['maintain_total']

			ws.cell('K'+str(i+1)).number_format = '#0.0'
			ws.cell('L'+str(i+1)).number_format = '#0.0'
			ws.cell('M'+str(i+1)).number_format = '#0.0'		
			ws.cell('I'+str(i+1)).number_format = '#0.0'
			ws.cell('T'+str(i+1)).number_format = '#0.0'
			ws.cell('O'+str(i+1)).number_format = '#0.0'
			ws.cell('P'+str(i+1)).number_format = '#0.0'
			ws.cell('J'+str(i+1)).number_format = '#0.0'
			ws.cell('Q'+str(i+1)).number_format = '#0.0'
			ws.cell('S'+str(i+1)).number_format = '#0.0'
			ws.cell('U'+str(i+1)).number_format = '#0.0'
			ws.cell('V'+str(i+1)).number_format = '#0.0'
			ws.cell('W'+str(i+1)).number_format = '#0.0'
			ws.cell('Y'+str(i+1)).number_format  = '#,#0.0'
			ws.cell('Z'+str(i+1)).number_format  = '#,#0.0'
			ws.cell('AA'+str(i+1)).number_format = '#,#0.0'
			

			i=i+1

		i=i+1
		j+=1

		mtx+=m['maintain_total']

	for v in range(12,int(ws.max_row)+2):
		ws.row_dimensions[(v)].height = 20


	_row_count 		= ws.max_row
	_styles_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin',color='FFFFFF'),top=Side(style='thin',color='4B77BE'),bottom=Side(style='thin',color='4B77BE')))
	_styles2 		= Style(font=Font(name='Tahoma', size=9, italic=True,bold=True,color=colors.WHITE),alignment=Alignment(horizontal='right'))
	_styles 		= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(top=Side(style='thin'),bottom=Side(style='thin')))
	_right_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_leftt_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	
	_lastx_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin',color='4B77BE'),top=Side(style='thin',color='4B77BE'),bottom=Side(style='thin',color='4B77BE')))

	ws.cell('AE'+str(_row_count+1)).style = _styles_border   # for right side border color

	_row_qty    	= 'J'+str((_row_count))
	_row_load_temp  = 'K'+str((_row_count))
	_row_trans_temp = 'L'+str((_row_count))
	_row_disch_temp = 'M'+str((_row_count))
	_row_amb_temp   = 'AB'+str((_row_count))
	_row_wind_temp  = 'AC'+str((_row_count))
	_row_deck_temp  = 'AD'+str((_row_count))
	_row_net_saving = 'AE'+str((_row_count))
	_row_total_pi   = 'AH'+str((_row_count))
	#_row_dist 		= 'AF'+str((_row_count))
	_row_eeoi_ 		= 'AG'+str((_row_count))

	_row_fuel_oil   = 'AF'+str((_row_count))
	_row_lsfo   	= 'AG'+str((_row_count))
	_row_gas_oil    = 'AH'+str((_row_count))
	_row_diesel     = 'AI'+str((_row_count))
	_row_calc       = 'AJ'+str((_row_count))


	ws.cell('AF'+str(_row_count+1)).value  = "=SUM(AF12:"+_row_fuel_oil+")"
	ws.cell('AF'+str(_row_count+1)).style  = _styles_border
	ws.cell('AF'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AG'+str(_row_count+1)).value  = "=SUM(AG12:"+_row_lsfo+")"
	ws.cell('AG'+str(_row_count+1)).style  = _styles_border
	ws.cell('AG'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AH'+str(_row_count+1)).value  = "=SUM(AH12:"+_row_gas_oil+")"
	ws.cell('AH'+str(_row_count+1)).style  = _styles_border
	ws.cell('AH'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AI'+str(_row_count+1)).value  = "=SUM(AI12:"+_row_diesel+")"
	ws.cell('AI'+str(_row_count+1)).style  = _styles_border
	ws.cell('AI'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AJ'+str(_row_count+1)).value  = "=SUM(AJ12:"+_row_calc+")"
	ws.cell('AJ'+str(_row_count+1)).style  = _styles_border
	ws.cell('AJ'+str(_row_count+1)).number_format = '#,#0.0'

	try:
		_averge_actual_m_day = avg/rt
	except:
		_averge_actual_m_day = 0

	try:
		_avgerge_proj_m_day  = proj_avg/rt
	except:
		_avgerge_proj_m_day  = 0

	try:
		_avgerge_bench_m_day = bench_avg/rt
	except:
		_avgerge_bench_m_day = 0

	ws.cell('J'+str(_row_count+1)).value  = qty
	# ws.cell('A'+str(_row_count+1)).style  = _styles
	# ws.cell('B'+str(_row_count+1)).style  = _styles
	# ws.cell('C'+str(_row_count+1)).style  = _styles
	# ws.cell('D'+str(_row_count+1)).style  = _styles
	# ws.cell('E'+str(_row_count+1)).style  = _styles
	# ws.cell('F'+str(_row_count+1)).style  = _styles
	# ws.cell('G'+str(_row_count+1)).style  = _styles
	# ws.cell('H'+str(_row_count+1)).style  = _styles
	# ws.cell('I'+str(_row_count+1)).style  = _styles
	# ws.cell('O'+str(_row_count+1)).style  = _styles

	ws.cell('O'+str(_row_count+1)).value  = mtx
	ws.cell('O'+str(_row_count+1)).style  = _styles
	ws.cell('O'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('K'+str(_row_count+1)).value  = "=Average(K12:"+_row_load_temp+")"
	ws.cell('K'+str(_row_count+1)).style  = _styles
	ws.cell('K'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('L'+str(_row_count+1)).value  = "=Average(L12:"+_row_trans_temp+")"
	ws.cell('L'+str(_row_count+1)).style  = _styles
	ws.cell('L'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('M'+str(_row_count+1)).value  = "=Average(M12:"+_row_disch_temp+")"
	ws.cell('M'+str(_row_count+1)).style  = _styles_border
	ws.cell('M'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('J'+str(_row_count+1)).style  = _styles_border
	ws.cell('K'+str(_row_count+1)).style  = _styles_border
	ws.cell('L'+str(_row_count+1)).style  = _styles_border
	ws.cell('O'+str(_row_count+1)).style  = _styles_border

	ws.cell('N'+str(_row_count+1)).style  = _styles_border
	ws.cell('P'+str(_row_count+1)).value  = actual_tot

	ws.cell('A'+str(_row_count+1)).style  = _styles_border
	ws.cell('B'+str(_row_count+1)).style  = _styles_border
	ws.cell('C'+str(_row_count+1)).style  = _styles_border
	ws.cell('D'+str(_row_count+1)).style  = _styles_border
	ws.cell('E'+str(_row_count+1)).style  = _styles_border
	ws.cell('F'+str(_row_count+1)).style  = _styles_border
	ws.cell('G'+str(_row_count+1)).style  = _styles_border
	ws.cell('H'+str(_row_count+1)).style  = _styles_border
	ws.cell('I'+str(_row_count+1)).style  = _styles_border

	ws.cell('P'+str(_row_count+1)).style  = _styles_border
	ws.cell('Q'+str(_row_count+1)).style  = _styles_border
	ws.cell('Q'+str(_row_count+1)).value  = tot_proj
	ws.cell('R'+str(_row_count+1)).style  = _styles_border
	ws.cell('R'+str(_row_count+1)).value  = tot_proj_tot
	ws.cell('S'+str(_row_count+1)).style  = _styles_border
	ws.cell('S'+str(_row_count+1)).value  = tot_bench
	ws.cell('U'+str(_row_count+1)).style  = _styles_border
	ws.cell('U'+str(_row_count+1)).value  = a
	ws.cell('T'+str(_row_count+1)).style  = _styles_border
	ws.cell('T'+str(_row_count+1)).value  = raise_tot
	ws.cell('R'+str(_row_count+1)).style  = _styles_border
	ws.cell('AE'+str(_row_count+1)).value = "=SUM(AE12:"+_row_net_saving+")"
	ws.cell('AI'+str(_row_count+1)).style = right_styles #_styles_border
	ws.cell('AE'+str(_row_count+1)).number_format = '#,#0.0'

	#ws.cell('AH'+str(_row_count+1)).value = "=Average(AH12:"+_row_total_pi+")"
	# ws.cell('AH'+str(_row_count+1)).style = _styles_border
	# ws.cell('AI'+str(_row_count+1)).style = _styles_border
	# ws.cell('AF'+str(_row_count+1)).style = _styles_border
	# ws.cell('AH'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('V'+str(_row_count+1)).value  = _averge_actual_m_day
	ws.cell('V'+str(_row_count+1)).style  = _styles_border
	ws.cell('V'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('W'+str(_row_count+1)).value  = _avgerge_proj_m_day
	ws.cell('W'+str(_row_count+1)).style  = _styles_border
	ws.cell('W'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('X'+str(_row_count+1)).value  = _avgerge_bench_m_day
	ws.cell('X'+str(_row_count+1)).style  = _styles_border
	ws.cell('X'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AB'+str(_row_count+1)).value = "=Average(AB12:"+_row_amb_temp+")"
	ws.cell('AB'+str(_row_count+1)).style = _styles_border
	ws.cell('AB'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AC'+str(_row_count+1)).value = "=Average(AC12:"+_row_wind_temp+")"
	ws.cell('AC'+str(_row_count+1)).style = _styles_border
	ws.cell('AC'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AD'+str(_row_count+1)).value = "=Average(AD12:"+_row_deck_temp+")"
	ws.cell('AD'+str(_row_count+1)).style = _styles_border
	ws.cell('AD'+str(_row_count+1)).number_format = '#,#0.0'

	# ws.cell('AE'+str(_row_count+1)).value = "=SUM(AE12:"+_row_dist+")"
	# ws.cell('AE'+str(_row_count+1)).style = _styles_border
	# ws.cell('AE'+str(_row_count+1)).number_format = '#,#0.0'


	# ws.cell('AG'+str(_row_count+1)).value = "=Average(AG12:"+_row_eeoi_+")"
	# ws.cell('AG'+str(_row_count+1)).style = _styles_border
	# ws.cell('AG'+str(_row_count+1)).number_format = '#,#0.0'

	# ws.cell('AB'+str(_row_count+1)).style = _right_border
	ws.cell('J'+str(_row_count+1)).style = _styles_border

	ws.cell('Y'+str(_row_count+1)).style  = _right_border
	ws.cell('Y'+str(_row_count+1)).style  = _styles_border

	ws.cell('Z'+str(_row_count+1)).style  = _right_border
	ws.cell('Z'+str(_row_count+1)).style  = _styles_border

	ws.cell('AA'+str(_row_count+1)).style  = _right_border
	ws.cell('AA'+str(_row_count+1)).style  = _styles_border

	ws.cell('AB'+str(_row_count+1)).style  = _right_border
	ws.cell('AB'+str(_row_count+1)).style  = _styles_border
	ws.cell('AI'+str(_row_count+1)).style  = _styles_border 
	ws.cell('AJ'+str(_row_count+1)).style  = _styles_border 
	ws.cell('AK'+str(_row_count+1)).style  = _lastx_border 

	#ws.cell('AC'+str(_row_count+1)).style = _styles
	#ws.cell('AD'+str(_row_count+1)).style = _styles
	#ws.cell('AE'+str(_row_count+1)).style = _styles
	ws.cell('J'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('K'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('L'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('M'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('N'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('O'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('P'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('J'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('Q'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('R'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('S'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('T'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('U'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('V'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('W'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('X'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('Y'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('Z'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('AA'+str(_row_count+1)).number_format = '#0.0'
	ws.cell('AB'+str(_row_count+1)).number_format = '#0.0'
	#ws.row_dimensions[(_row_count)].height = 20
	avg_of_actual_raise = v1/rt
	avg_of_proj_raise   = v2/rt
	avg_of_bench_raise  = v3/rt
	ws.cell('Y'+str(_row_count+1)).value 	= avg_of_actual_raise
	ws.cell('Z'+str(_row_count+1)).value 	= avg_of_proj_raise
	ws.cell('AA'+str(_row_count+1)).value 	= avg_of_bench_raise


	merge = ('AH'+str(_row_count+2)+':AJ'+str(_row_count+2))
	ws.merge_cells(merge)
	ws.cell('AH'+str(_row_count+2)).value = "Generated By CHAMP"
	ws.cell('AH'+str(_row_count+2)).style = _styles2

	merge1 = ('A'+str(_row_count+1)+':I'+str(_row_count+1))
	ws.merge_cells(merge1)



	#arr     		= ['ATD','ATA','Actual','Projected','Benchmark','Deck Wetness','Late Nomination','Crude Oil Wash']
	#define  		= ['Actual Time of Depature','Actual Time of Arrival','Actual Consumption Reported by the Vessel','Estimated Consumption as per Plan','Estimated consumption derived from Benchmarking tables after having analyzed several cargo heating logs of various clients before inception of Blue Water Cargo Heating Management System','Rating to indicate wetness on Deck','','']
	arr         = ['ATD','ATA','Actual','Projected','Benchmark','Deck Wetness','Low Sulphur Oil','Gas Oil','Fuel Oil','Diesel Oil','Late Nomination','Crude Oil Wash']
	define      = ['Actual Time of Depature','Actual Time of Arrival','Actual Consumption Reported by the Vessel','Estimated Consumption as per Plan','Estimated consumption derived from Benchmarking tables after having analyzed several cargo heating logs of various clients before inception of Blue Water Cargo Heating Management System','Rating to indicate wetness on Deck','Includes L.S.F.O, U.L.S.F.O and V.L.S.F.O','Includes MGO, L.S.M.G.O','Includes HSFO','Includes Diesel Oil','','']
	_border	    	= Style(font=Font(name='Arial', size=9, italic=False,bold=True,color=colors.BLACK),alignment=Alignment(horizontal='left'))
	_font_style		= Style(font=Font(name='Arial', size=9, italic=False,bold=False,color=colors.BLACK),alignment=Alignment(horizontal='left'))

	left_stylesborderw	  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(left=Side(style='thin',color='323296')))
	right_stylesborderw	  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(right=Side(style='thin',color='323296')))
	bottom_stylesborderw  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(bottom=Side(style='thin',color='323296')))
	top_stylesborderw     = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(top=Side(style='thin',color='323296')))

	_for_late	= Style(font=Font(name='Tahoma', size=9, bold=False),fill=PatternFill(patternType='solid', fgColor=Color(rgb='ffd966')))
	_for_cow 	= Style(font=Font(name='Tahoma', size=9, bold=False),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF0000')))

	for t in range(0,12):
		#ws.cell('C'+str(_row_count+t+5)).style = (t+1)
		ws.cell('C'+str(_row_count+t+5)).value = str(t+1)+' '+str(arr[t])
		#ws.cell('D'+str(_row_count+t+5)).value = arr[t]
		ws.cell('D'+str(_row_count+t+5)).value = define[t]
		ws.cell('T'+str(_row_count+5+t)).style = right_stylesborderw
		ws.cell('D'+str(_row_count+5+t)).style = _font_style
		ws.cell('C'+str(_row_count+5+t)).style = left_stylesborderw

	ws.cell('C'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('D'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('E'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('F'+str(_row_count+4)).style = bottom_stylesborderw
	
	ws.cell('G'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('H'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('I'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('J'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('K'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('L'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('M'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('N'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('O'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('P'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('T'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('S'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('Q'+str(_row_count+4)).style = bottom_stylesborderw
	ws.cell('R'+str(_row_count+4)).style = bottom_stylesborderw


	# ws.cell('C'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('D'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('E'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('F'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('G'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('H'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('I'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('J'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('K'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('L'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('M'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('N'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('O'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('P'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('T'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('S'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('Q'+str(_row_count+11)).style = top_stylesborderw
	# ws.cell('R'+str(_row_count+11)).style = top_stylesborderw

	ws.cell('C'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('D'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('E'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('F'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('G'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('H'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('I'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('J'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('K'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('L'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('M'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('N'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('O'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('P'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('T'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('S'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('Q'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('R'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('D'+str(_row_count+15)).style = _for_late
	ws.cell('D'+str(_row_count+16)).style = _for_cow
	

	wb.save(my_dir+'/'+str(client_name)+'_Voyage_Summary.xlsx')
	return 1

def write_other_export(voyage_data,pv_start,pv_end,client,pool,quantity):
	i = 12
	j = 1
	select_dir  = os.path.dirname(__file__)
	srcfile     = select_dir+'/static/__Voyage_Summary.xlsx'
	dstroot     = select_dir+'/__Voyage_Summary.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	    = os.path.dirname(__file__)
	location    = (my_dir+'/__Voyage_Summary.xlsx')
	wb 	   	    = load_workbook(my_dir+'/__Voyage_Summary.xlsx')
	ws     	    = wb.get_sheet_by_name("EEOI")
	thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style    = Style(font=Font(name='Tahoma', size=9, bold=False),border=thin_border)
 	img 		= Image(select_dir+'/static/1/img/1.png')
 	ws.add_image(img, 'A1')
 	_averge_actual_m_day = 0
	
	try:
		start_date 			= pv_start
		format_startdate  	= str(start_date)[0:10]
		format_start_date	= datetime.strptime(format_startdate, "%Y-%m-%d").strftime('%d/%b/%Y')

	except:
		pass
	
	try:
		end_date 			= pv_end
		format_enddate  	= str(end_date)[0:10]
		format_end_date		= datetime.strptime(format_enddate, "%Y-%m-%d").strftime('%d/%b/%Y')

	except:
		pass

	try:
		styles22  = Style(font=Font(name='Tahoma', size=11, italic=False,bold=True,color="0057D9"),alignment=Alignment(horizontal='left'))
		styles23  = Style(font=Font(name='Tahoma', size=11, italic=False,bold=True),alignment=Alignment(horizontal='left'))
		ws.cell('B5').value = str(format_start_date)+' to '+str(format_end_date)
		ws.cell('B5').style = styles22
	except:
		pass
	
	try:
		client_id 			 = client
		cl_nm  				 = models.Client.objects.filter(id=client_id)[0]
		client_name 		 = cl_nm.client_name
		ws.cell('L5').value  = client_name
		ws.cell('AI5').value = client_name
		ws.cell('L5').style  = styles23
	except:
		pass
	
	pool_id 				= pool
	try:
		pool_nm 			= models.Pool.objects.filter(id=pool_id)[0]
		pool_name 			= pool_nm.pool_name
		ws.cell('F4').value = pool_name
	except:
		pass

	sums = 0

	thin_border  = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style     = Style(font=Font(name='Tahoma', size=9, bold=False),border=thin_border)
	_row_style   = Style(font=Font(name='Tahoma', size=9, bold=True),border=thin_border)
	_styles_rows = Style(font=Font(name='Tahoma', size=9, italic=False,bold=True),alignment=Alignment(horizontal='center'),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))

	qty   		 = 0
	actual_tot   = 0
	tot_proj     = 0
	tot_bench    = 0
	tot_proj_tot = 0
	bench_total  = 0
	raise_tot    = 0
	main_totx 	 = 0
	mtx 		 = 0	
	avg       	 = 0
	proj_avg  	 = 0
	bench_avg 	 = 0
	a   	  	 = 0
	rt  	  	 = 0
	v1 		  	 = 0
	v2 		  	 = 0
	v3 		  	 = 0
	
	_styles44 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='ffd966')))
	_styles55 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF0000')))
	_styles66 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF6600')))
	sum_of_single_wise_calc = 0
	for m in voyage_data:
		thin_border 	= Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
		my_style    	= Style(font=Font(name='Tahoma', size=9, bold=False),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		_row_style    	= Style(font=Font(name='Tahoma', size=9, bold=False),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		rowstyle    	= Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(left=Side(style='thin',color='ebe6e6'),right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		right_styles 	= Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(right=Side(style='thin',color='0e84b5'),left=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		left_stylesx 	= Style(font=Font(name='Tahoma', size=8, bold=True),border=Border(left=Side(style='thin',color='0e84b5'),right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		vrow_style    	= Style(font=Font(name='Calibri', size=9, bold=True),border=Border(left=Side(style='thin',color='ebe6e6'),right=Side(style='thin',color='0e84b5'),top=Side(style='thin',color='ebe6e6'), bottom=Side(style='thin',color='ebe6e6')),alignment=Alignment(vertical='top',wrap_text= True))

		sum_cc = len(m['grade_data'])
		ee = 0
		for c in range(0,int(sum_cc)):
			v = int(i+1)+int(c)
			ws.cell('Y'+str(i)).value  = "=SUM(Y"+str(i+1)+":Y"+str(v)+")"
			ws.cell('Z'+str(i)).value  = "=SUM(Z"+str(i+1)+":Z"+str(v)+")"
			ws.cell('AB'+str(i)).value = "=SUM(AB"+str(i+1)+":AB"+str(v)+")"
			ws.cell('AA'+str(i)).value = "=SUM(AA"+str(i+1)+":AA"+str(v)+")"
			mergw1 = ('AM'+str(i)+':AM'+str(i+ee+1))
			ws.merge_cells(mergw1)
			ee+=1
		
		
		if m['remark_for_pv']!="None":
			ws.cell('AM'+str(i)).value = m['remark_for_pv']
		else:
			ws.cell('AM'+str(i)).value = ""

		ws.cell('AK'+str(i)).style = vrow_style
		if m['late_icon']=='L':
			ws.cell('B'+str(i)).style = _styles44
		elif m['late_icon']=='C':
			ws.cell('B'+str(i)).style = _styles55
		elif m['late_icon']=='L&C':			
			ws['B'+str(i)].fill = GradientFill('linear', stop = ('ccff33','dedb21'))
		else:
			ws.cell('B'+str(i)).style = rowstyle		


		ws.cell('A'+str(i)).value = j		
		ws.cell('B'+str(i)).value = str(m['ship_name'])+'_'+str(m['voyage_no'])		
		try:
			ws.cell('C'+str(i)).value = m['heating_system']
		except:
			ws.cell('C'+str(i)).value = ""

		try:
			ws.cell('R'+str(i)).value = m['net_fuel']
		except:
			pass
		try:
			ws.cell('AH'+str(i)).value = m['total_pi']
		except:
			pass

		
		ws.cell('A'+str(i)).style  = left_stylesx
		ws.cell('B'+str(i)).style  = rowstyle
		ws.cell('C'+str(i)).style  = _styles_rows
		ws.cell('R'+str(i)).style  = _row_style
		ws.cell('D'+str(i)).style  = _row_style
		ws.cell('E'+str(i)).style  = _row_style
		ws.cell('F'+str(i)).style  = _row_style
		ws.cell('G'+str(i)).style  = _row_style
		ws.cell('H'+str(i)).style  = _row_style
		ws.cell('I'+str(i)).style  = _row_style
		ws.cell('J'+str(i)).style  = _row_style
		ws.cell('K'+str(i)).style  = _row_style
		ws.cell('L'+str(i)).style  = _row_style
		ws.cell('M'+str(i)).style  = _row_style
		ws.cell('N'+str(i)).style  = _row_style
		ws.cell('AB'+str(i)).style = _row_style
		ws.cell('AC'+str(i)).style = _row_style
		ws.cell('AD'+str(i)).style = _row_style
		ws.cell('AE'+str(i)).style = _row_style
		ws.cell('AF'+str(i)).style = _row_style
		ws.cell('AG'+str(i)).style = _row_style
		ws.cell('AM'+str(i)).style = _row_style
		ws.cell('AH'+str(i)).style = _row_style
		
		try:
			ws.cell('J'+str(i)).value  = round(m['tot_quantity'],1)
		except:
			ws.cell('J'+str(i)).value  = 0.0

		ws.cell('J'+str(i)).style   = _row_style
		ws.cell('P'+str(i)).value   = m['tot_actual_total']
		ws.cell('P'+str(i)).style   = _row_style
		ws.cell('R'+str(i)).value   = m['tot_proj']
		ws.cell('R'+str(i)).style   = _row_style		
		get_variance 				= ((m['tot_actual_total']-m['tot_proj'])/m['tot_actual_total'])
		ws.cell('AC'+str(i)).value  = get_variance*100
		single_wise_calc			=  m['tot_actual_total']+( m['tot_actual_total']*37/100)

		try:
			ws.cell('V'+str(i)).value  = round(single_wise_calc,1)
			ws.cell('V'+str(i)).style  = _row_style
		except:
			ws.cell('V'+str(i)).value  = 0.0
			ws.cell('V'+str(i)).style  = _row_style



		try:
			ws.cell('N'+str(i)).value  = round(m['avg_of_day'],1)
			ws.cell('N'+str(i)).style  = _row_style
		except:
			ws.cell('N'+str(i)).value  = 0.0
			ws.cell('N'+str(i)).style  = _row_style

		try:
			ws.cell('O'+str(i)).value  = round(m['maintain_total'],1)
			ws.cell('O'+str(i)).style  = _row_style
		except:
			pass
		

		try:
			ws.cell('Q'+str(i)).value  = round(m['proj_maintain_total'],1)
			ws.cell('Q'+str(i)).style  = _row_style
		except:
			pass


		try:
			ws.cell('R'+str(i)).value  = round(m['total_proj_tot'],1)
			ws.cell('R'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('S'+str(i)).value  = round(m['total_tot_bnch'],1)
			ws.cell('S'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('U'+str(i)).value  = round(m['tot_bench'],1)
			ws.cell('U'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('T'+str(i)).value  = round(m['total_raises'],1)
			ws.cell('T'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('W'+str(i)).value  = round(m['tot_actual_per_day'],1)
			ws.cell('W'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('X'+str(i)).value  = round(m['tot_mtday_projx'],1)
			ws.cell('X'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('Y'+str(i)).value  = round(m['tot_bench_dayx'],1)
			ws.cell('Y'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('AD'+str(i)).value  = round(m['amb_temp'],1)
			ws.cell('AD'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('AE'+str(i)).value  = round(m['wind_temp'],1)
			ws.cell('AE'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('AF'+str(i)).value  = round(m['deck_wetness'],1)
			ws.cell('AF'+str(i)).style  = _row_style
		except:
			pass

		try:
			ws.cell('AG'+str(i)).value  =round( m['net_fuel'],1)
			ws.cell('AG'+str(i)).style  = _row_style
		except:
			pass

		try:			
			ws.cell('AI'+str(i)).value  = round(m['fuel_factor'],1)
			ws.cell('AI'+str(i)).style  = _row_style
		except:
			ws.cell('AI'+str(i)).value  = ''
			ws.cell('AI'+str(i)).style  = _row_style

		try:
	  		ws.cell('AJ'+str(i)).value  = round(m['lsfo_factor'],1)
			ws.cell('AJ'+str(i)).style  = _row_style
		except:
			ws.cell('AJ'+str(i)).value  = ''
			ws.cell('AJ'+str(i)).style  = _row_style
			
		try:
			ws.cell('AK'+str(i)).value  = round(m['gas_factor'],1)
			ws.cell('AK'+str(i)).style  = _row_style
		except:
			ws.cell('AK'+str(i)).value  = ''
			ws.cell('AK'+str(i)).style  = _row_style

		try:
			ws.cell('AL'+str(i)).value  = round(m['diesel_factor'],1)
			ws.cell('AL'+str(i)).style  = _row_style
		except:
			ws.cell('AL'+str(i)).value  = ''
			ws.cell('AL'+str(i)).style  = _row_style

		avg+=m['tot_actual_per_day']
		proj_avg+=m['tot_mtday_projx']
		bench_avg+=m['tot_bench_dayx']

		if (m['ship_name']):
			rt+=1


		ws.cell('J'+str(i)).style 		  = rowstyle
		ws.cell('N'+str(i)).style 		  = rowstyle
		ws.cell('O'+str(i)).style         = rowstyle
 		ws.cell('P'+str(i)).style         = rowstyle
 		ws.cell('Q'+str(i)).style         = rowstyle
 		ws.cell('R'+str(i)).style         = rowstyle
 		ws.cell('S'+str(i)).style         = rowstyle
 		ws.cell('T'+str(i)).style         = rowstyle
 		ws.cell('U'+str(i)).style         = rowstyle
 		ws.cell('V'+str(i)).style         = rowstyle
 		ws.cell('W'+str(i)).style         = rowstyle
 		ws.cell('X'+str(i)).style         = rowstyle
 		ws.cell('Y'+str(i)).style         = rowstyle
 		ws.cell('N'+str(i)).style         = rowstyle
 		ws.cell('Z'+str(i)).style         = rowstyle
 		ws.cell('AA'+str(i)).style        = rowstyle
		ws.cell('AF'+str(i)).style        = rowstyle
		ws.cell('AG'+str(i)).style        = rowstyle
		ws.cell('AH'+str(i)).style        = rowstyle
		ws.cell('AB'+str(i)).style        = rowstyle
		ws.cell('AC'+str(i)).style        = rowstyle
		ws.cell('AD'+str(i)).style        = rowstyle
		ws.cell('AE'+str(i)).style        = rowstyle
		ws.cell('AK'+str(i)).style        = rowstyle
		ws.cell('AM'+str(i)).style        = rowstyle
		ws.cell('B'+str(i)).style         = rowstyle
		ws.cell('AI'+str(i)).style        = rowstyle
		ws.cell('AJ'+str(i)).style        = rowstyle
		ws.cell('AM'+str(i)).style        = rowstyle
		ws.cell('AL'+str(i)).style        = rowstyle
		
 		ws.cell('J'+str(i)).number_format	= '#0.0'
 		ws.cell('O'+str(i)).number_format	= '#0.0'
 		ws.cell('P'+str(i)).number_format	= '#0.0'
 		ws.cell('Q'+str(i)).number_format 	= '#0.0'
 		ws.cell('R'+str(i)).number_format 	= '#0.0'
 		ws.cell('S'+str(i)).number_format 	= '#0.0'
 		ws.cell('T'+str(i)).number_format 	= '#0.0'
 		ws.cell('U'+str(i)).number_format 	= '#0.0'
 		ws.cell('V'+str(i)).number_format 	= '#0.0'
 		ws.cell('AB'+str(i)).number_format = '#0.0'
 		ws.cell('W'+str(i)).number_format  = '#0.0'
 		ws.cell('X'+str(i)).number_format  = '#0.0'
 		ws.cell('Y'+str(i)).number_format  = '#0.0'
 		ws.cell('Z'+str(i)).number_format  = '#0.0'
 		ws.cell('AA'+str(i)).number_format = '#0.0'
		ws.cell('AC'+str(i)).number_format = '#0'
		ws.cell('AD'+str(i)).number_format = '#0'
 		ws.cell('N'+str(i)).number_format  = '#0.0' 	
 		ws.cell('AB'+str(i)).number_format = '#,#0.0'	
		ws.cell('AL'+str(i)).number_format = '#,#0.0'		
		ws.cell('AK'+str(i)).number_format = '#,#0.0'	
		ws.cell('AI'+str(i)).number_format = '#,#0.0'	
		ws.cell('V'+str(i)).number_format = '#,#0.0'
		sum_of_single_wise_calc+=single_wise_calc	
	# 	##################################################
	 	a=a+m['tot_bench']

	 	for g in m['grade_data']:
			ws.cell('D'+str(i+1)).value  = g['cargo_grade_name']
			ws.cell('E'+str(i+1)).value  = g['loading_port']

			ws.cell('N'+str(i+1)).value  = g['no_of_day']
			ws.cell('O'+str(i+1)).value  = g['actual_to_maintain']

			try:
				load_date_etb   		    = str(g['etd_load_port'])[0:10]
				load_etb_format 		    = datetime.strptime(load_date_etb, "%Y-%m-%d").strftime('%d/%b/%Y')
				ws.cell('F'+str(i+1)).value = load_etb_format
			except:
				pass

			ws.cell('A'+str(i+1)).style  			= left_stylesx
	 		ws.cell('B'+str(i+1)).style 			= _row_style
	 		ws.cell('C'+str(i+1)).style 			= _row_style
	 		ws.cell('D'+str(i+1)).style 			= _row_style
	 		ws.cell('E'+str(i+1)).style 			= _row_style
	 		ws.cell('F'+str(i+1)).style 			= _row_style
	 		ws.cell('G'+str(i+1)).value 			= g['discharging_port']
	 		ws.cell('G'+str(i+1)).style 			= _row_style
	 		ws.cell('H'+str(i+1)).style 			= _row_style
	 		ws.cell('I'+str(i+1)).style 			= _row_style
	 		ws.cell('L'+str(i+1)).style 			= _row_style
	 		ws.cell('J'+str(i+1)).style 			= _row_style
	 		ws.cell('G'+str(i+1)).style 			= _row_style
	 		ws.cell('AB'+str(i+1)).style 			= _row_style
	 		ws.cell('AC'+str(i+1)).style 			= _row_style
	 		ws.cell('AD'+str(i+1)).style 			= _row_style
	 		ws.cell('AE'+str(i+1)).style 			= _row_style
	 		ws.cell('AF'+str(i+1)).style 			= _row_style
	 		ws.cell('AG'+str(i+1)).style 			= _row_style
	 		ws.cell('AH'+str(i+1)).style 			= _row_style
	 		ws.cell('AI'+str(i+1)).style 			= _row_style
	 		ws.cell('AJ'+str(i+1)).style 			= _row_style
	 		ws.cell('K'+str(i+1)).style 			= _row_style
	 		ws.cell('M'+str(i+1)).style 			= _row_style
	 		ws.cell('N'+str(i+1)).style 			= _row_style
	 		ws.cell('O'+str(i+1)).style 			= _row_style
	 		ws.cell('P'+str(i+1)).style 			= _row_style
	 		ws.cell('Q'+str(i+1)).style 			= _row_style
	 		ws.cell('R'+str(i+1)).style 			= _row_style
	 		ws.cell('S'+str(i+1)).style 			= _row_style
	 		ws.cell('T'+str(i+1)).style 			= _row_style
	 		ws.cell('U'+str(i+1)).style 			= _row_style
	 		ws.cell('V'+str(i+1)).style 			= _row_style
	 		ws.cell('W'+str(i+1)).style 			= _row_style
	 		ws.cell('X'+str(i+1)).style 			= _row_style
	 		ws.cell('Y'+str(i+1)).style 			= _row_style
	 		ws.cell('Z'+str(i+1)).style 			= _row_style
	 		ws.cell('AA'+str(i+1)).style 			= _row_style
	 		ws.cell('N'+str(i+1)).style 			= _row_style
	 		ws.cell('AK'+str(i+1)).style 			= _row_style
	 		ws.cell('AL'+str(i+1)).style 			= _row_style	 		
	 		ws.cell('AM'+str(i+1)).style 			= right_styles   # for right side border color
	 		ws.cell('J'+str(i+1)).number_format  	= '#0.0'
	 		ws.cell('O'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('P'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('Q'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('R'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('S'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('S'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('T'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('U'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('V'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('W'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('X'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('Y'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('Z'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('AA'+str(i+1)).number_format 	= '#,#0.0'
 			ws.cell('AB'+str(i+1)).number_format 	= '#,#0.0'
 			ws.cell('N'+str(i+1)).number_format  	= '#0.0'		
 			ws.cell('AB'+str(i+1)).number_format 	= '#,#0.0'	
			ws.cell('AL'+str(i+1)).number_format 	= '#,#0.0'		
			ws.cell('AK'+str(i+1)).number_format 	= '#,#0.0'	

	 		try:
	 			disch_date_eta 			    = str(g['etd_discharge_port'])[0:10]
	 			disch_date_format 		    = datetime.strptime(disch_date_eta, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('I'+str(i+1)).value = disch_date_format
	 		except:
	 			pass

	 		try:
	 			eta_disch_date 			    = str(g['eta_discharge_port'])[0:10]
	 			eta_disch_date_format 		= datetime.strptime(eta_disch_date, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('H'+str(i+1)).value = eta_disch_date_format
	 		except:
	 			pass

	 		qty = qty +g['quantity']
			ws.cell('J'+str(i+1)).value = g['quantity']

			if g['load_temp']==0:
				g['load_temp'] = ''
			else:
				g['load_temp'] = round(g['load_temp'],1)

			try:
				ws.cell('K'+str(i+1)).value = g['load_temp']
			except:
				ws.cell('K'+str(i+1)).value = 0.0



			if g['trans_temp']==0:
				g['trans_temp'] = ''
			else:
				g['trans_temp'] = round(g['trans_temp'],1)

			try:
				ws.cell('L'+str(i+1)).value = round(g['trans_temp'],1)
			except:
				ws.cell('L'+str(i+1)).value = 0.0

			if  g['discharge_temp']==0:
				g['discharge_temp'] = ''
			else:
				g['discharge_temp'] =  round(g['discharge_temp'],1)

			try:
				ws.cell('M'+str(i+1)).value = round(g['discharge_temp'],1)
			except:
				ws.cell('M'+str(i+1)).value = 0.0

			actual_tot = actual_tot+ g['actual_total']
			ws.cell('P'+str(i+1)).value = g['actual_total']
			ws.cell('Q'+str(i+1)).value = g['proj_projected']
			ws.cell('Q'+str(i+1)).style = _row_style
			v1+=g['actual_raise']
			v2+=g['projected_raise']
			v3+=g['bench_raisec']

			grade_wise_calc 			 = g['actual_total']+(g['actual_total']*37/100)
			ws.cell('V'+str(i+1)).value  = grade_wise_calc
			ws.cell('Z'+str(i+1)).value  = g['actual_raise']
			ws.cell('AA'+str(i+1)).value = g['projected_raise']
			ws.cell('AB'+str(i+1)).value = g['bench_raisec']
			ws.cell('Y'+str(i+1)).style  = my_style
			ws.cell('AA'+str(i+1)).style = my_style
			ws.cell('AB'+str(i+1)).style = my_style
			ws.cell('V'+str(i+1)).style = my_style
			ws.cell('AJ'+str(i+1)).style = _row_style
			tot_proj=tot_proj+g['proj_projected']
			tot_proj_tot=tot_proj_tot+g['proj_total']
			bench_total+=bench_total+g['bench_total']
			ws.cell('R'+str(i+1)).value = g['proj_total']
			tot_bench=tot_bench+g['bench_to_maintain']
			ws.cell('S'+str(i+1)).value = g['bench_to_maintain']
			ws.cell('U'+str(i+1)).value = g['bench_total']
			ws.cell('T'+str(i+1)).value = g['bench_to_raise']
			ws.cell('W'+str(i+1)).value = g['mtday_actual']
			ws.cell('X'+str(i+1)).value = g['mtday_proj']
			ws.cell('Y'+str(i+1)).value = g['mtday_bench']

			raise_tot+=g['bench_to_raise']
			main_totx+=m['maintain_total']			

			ws.cell('K'+str(i+1)).number_format  = '#0.0'
			ws.cell('L'+str(i+1)).number_format  = '#0.0'
			ws.cell('M'+str(i+1)).number_format  = '#0.0'			
			ws.cell('I'+str(i+1)).number_format  = '#0.0'
			ws.cell('T'+str(i+1)).number_format  = '#0.0'
			ws.cell('O'+str(i+1)).number_format  = '#0.0'
			ws.cell('P'+str(i+1)).number_format  = '#0.0'
			ws.cell('J'+str(i+1)).number_format  = '#0.0'
			ws.cell('Q'+str(i+1)).number_format  = '#0.0'
			ws.cell('S'+str(i+1)).number_format  = '#0.0'
			ws.cell('U'+str(i+1)).number_format  = '#0.0'
			ws.cell('V'+str(i+1)).number_format  = '#0.0'
			ws.cell('W'+str(i+1)).number_format  = '#0.0'
			ws.cell('Y'+str(i+1)).number_format  = '#,#0.0'
			ws.cell('Z'+str(i+1)).number_format  = '#,#0.0'
			ws.cell('AA'+str(i+1)).number_format = '#,#0.0'		
			ws.cell('AB'+str(i+1)).number_format = '#,#0.0'	
			ws.cell('AL'+str(i+1)).number_format = '#,#0.0'		
			ws.cell('AK'+str(i+1)).number_format = '#,#0.0'

			i=i+1

		i=i+1
		j+=1

		mtx+=m['maintain_total']

	for v in range(12,int(ws.max_row)+2):
		ws.row_dimensions[(v)].height = 20


	_row_count 		= ws.max_row
	_styles_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin',color='FFFFFF'),top=Side(style='thin',color='4B77BE'),bottom=Side(style='thin',color='4B77BE')))
	_styles2 		= Style(font=Font(name='Tahoma', size=9, italic=True,bold=True,color=colors.WHITE),alignment=Alignment(horizontal='right'))
	_styles 		= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(top=Side(style='thin'),bottom=Side(style='thin')))
	_right_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_leftt_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	
	_lastx_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin',color='4B77BE'),top=Side(style='thin',color='4B77BE'),bottom=Side(style='thin',color='4B77BE')))

	ws.cell('AE'+str(_row_count+1)).style = _styles_border   # for right side border color

	_row_qty    	= 'J'+str((_row_count))
	_row_load_temp  = 'K'+str((_row_count))
	_row_trans_temp = 'L'+str((_row_count))
	_row_disch_temp = 'M'+str((_row_count))
	_row_amb_temp   = 'AD'+str((_row_count))
	_row_wind_temp  = 'AE'+str((_row_count))
	_row_deck_temp  = 'AF'+str((_row_count))
	_row_net_saving = 'AE'+str((_row_count))
	_row_total_pi   = 'AH'+str((_row_count))	
	_row_eeoi_ 		= 'AG'+str((_row_count))
	

	_row_fuel_oil   = 'AI'+str((_row_count))
	_row_lsfo   	= 'AJ'+str((_row_count))	
	_row_gas_oil   	= 'AK'+str((_row_count))
	_row_diesel     = 'AL'+str((_row_count))
	_row_net_d   	= 'AG'+str((_row_count))
	_row_net_a   	= 'AH'+str((_row_count))
	_row_variance   = 'AC'+str((_row_count))
	
	

	ws.cell('AI'+str(_row_count+1)).value  = "=SUM(AI12:"+_row_fuel_oil+")"
	ws.cell('AI'+str(_row_count+1)).style  = _styles_border
	ws.cell('AI'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AJ'+str(_row_count+1)).value  = "=SUM(AJ12:"+_row_lsfo+")"
	ws.cell('AJ'+str(_row_count+1)).style  = _styles_border
	ws.cell('AJ'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AK'+str(_row_count+1)).value  = "=SUM(AK12:"+_row_gas_oil+")"
	ws.cell('AK'+str(_row_count+1)).style  = _styles_border
	ws.cell('AK'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AL'+str(_row_count+1)).value  = "=SUM(AL12:"+_row_diesel+")"
	ws.cell('AL'+str(_row_count+1)).style  = _styles_border
	ws.cell('AL'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AG'+str(_row_count+1)).value  = "=SUM(AG12:"+_row_net_d+")"
	ws.cell('AG'+str(_row_count+1)).style  = _styles_border
	ws.cell('AG'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AH'+str(_row_count+1)).value  = "=SUM(AH12:"+_row_net_a+")"
	ws.cell('AH'+str(_row_count+1)).style  = _styles_border
	ws.cell('AH'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('AC'+str(_row_count+1)).value  = "=Average(AC12:"+_row_variance+")"
	ws.cell('AC'+str(_row_count+1)).style  = _styles_border
	ws.cell('AC'+str(_row_count+1)).number_format = '#,#0.0'

	ws.cell('V'+str(_row_count+1)).value  = round(sum_of_single_wise_calc,1)
	ws.cell('V'+str(_row_count+1)).style  = _styles_border
	ws.cell('V'+str(_row_count+1)).number_format = '#,#0.0'

	try:
		_averge_actual_m_day = avg/rt
	except:
		_averge_actual_m_day = 0

	try:
		_avgerge_proj_m_day  = proj_avg/rt
	except:
		_avgerge_proj_m_day  = 0

	try:
		_avgerge_bench_m_day = bench_avg/rt
	except:
		_avgerge_bench_m_day = 0

	ws.cell('J'+str(_row_count+1)).value  			= qty
	ws.cell('O'+str(_row_count+1)).value  			= mtx
	ws.cell('O'+str(_row_count+1)).style  			= _styles
	ws.cell('O'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('K'+str(_row_count+1)).value  			= "=Average(K12:"+_row_load_temp+")"
	ws.cell('K'+str(_row_count+1)).style  			= _styles
	ws.cell('K'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('L'+str(_row_count+1)).value  			= "=Average(L12:"+_row_trans_temp+")"
	ws.cell('L'+str(_row_count+1)).style  			= _styles
	ws.cell('L'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('M'+str(_row_count+1)).value  			= "=Average(M12:"+_row_disch_temp+")"
	ws.cell('M'+str(_row_count+1)).style  			= _styles_border
	ws.cell('M'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('J'+str(_row_count+1)).style  			= _styles_border
	ws.cell('K'+str(_row_count+1)).style  			= _styles_border
	ws.cell('L'+str(_row_count+1)).style  			= _styles_border
	ws.cell('O'+str(_row_count+1)).style  			= _styles_border
	ws.cell('N'+str(_row_count+1)).style  			= _styles_border
	ws.cell('P'+str(_row_count+1)).value  			= actual_tot
	ws.cell('A'+str(_row_count+1)).style  			= _styles_border
	ws.cell('B'+str(_row_count+1)).style  			= _styles_border
	ws.cell('C'+str(_row_count+1)).style  			= _styles_border
	ws.cell('D'+str(_row_count+1)).style  			= _styles_border
	ws.cell('E'+str(_row_count+1)).style  			= _styles_border
	ws.cell('F'+str(_row_count+1)).style  			= _styles_border
	ws.cell('G'+str(_row_count+1)).style  			= _styles_border
	ws.cell('H'+str(_row_count+1)).style  			= _styles_border
	ws.cell('I'+str(_row_count+1)).style  			= _styles_border
	ws.cell('P'+str(_row_count+1)).style  			= _styles_border
	ws.cell('Q'+str(_row_count+1)).style  			= _styles_border
	ws.cell('Q'+str(_row_count+1)).value  			= tot_proj
	ws.cell('R'+str(_row_count+1)).style  			= _styles_border
	ws.cell('R'+str(_row_count+1)).value  			= tot_proj_tot
	ws.cell('S'+str(_row_count+1)).style  			= _styles_border
	ws.cell('S'+str(_row_count+1)).value  			= tot_bench
	ws.cell('U'+str(_row_count+1)).style  			= _styles_border
	ws.cell('U'+str(_row_count+1)).value  			= a
	ws.cell('T'+str(_row_count+1)).style  			= _styles_border
	ws.cell('T'+str(_row_count+1)).value  			= raise_tot
	ws.cell('R'+str(_row_count+1)).style  			= _styles_border
	ws.cell('AE'+str(_row_count+1)).value 			= "=SUM(AE12:"+_row_net_saving+")"
	ws.cell('AI'+str(_row_count+1)).style 			= right_styles
	ws.cell('AE'+str(_row_count+1)).number_format 	= '#,#0.0'	
	ws.cell('W'+str(_row_count+1)).value  			= _averge_actual_m_day
	ws.cell('W'+str(_row_count+1)).style  			= _styles_border
	ws.cell('W'+str(_row_count+1)).number_format 	= '#,#0.0'	
	ws.cell('X'+str(_row_count+1)).value  			= _avgerge_proj_m_day
	ws.cell('X'+str(_row_count+1)).style  			= _styles_border
	ws.cell('X'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('Y'+str(_row_count+1)).value  			= _avgerge_bench_m_day
	ws.cell('Y'+str(_row_count+1)).style  			= _styles_border
	ws.cell('Y'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('AD'+str(_row_count+1)).value 			= "=Average(AD12:"+_row_amb_temp+")"
	ws.cell('AD'+str(_row_count+1)).style 			= _styles_border
	ws.cell('AD'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('AE'+str(_row_count+1)).value 			= "=Average(AE12:"+_row_wind_temp+")"
	ws.cell('AE'+str(_row_count+1)).style 			= _styles_border
	ws.cell('AE'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('AF'+str(_row_count+1)).value 			= "=Average(AF12:"+_row_deck_temp+")"
	ws.cell('AF'+str(_row_count+1)).style 			= _styles_border
	ws.cell('AF'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('J'+str(_row_count+1)).style 			= _styles_border
	ws.cell('Y'+str(_row_count+1)).style  			= _right_border
	ws.cell('Y'+str(_row_count+1)).style  			= _styles_border
	ws.cell('Z'+str(_row_count+1)).style  			= _right_border
	ws.cell('Z'+str(_row_count+1)).style  			= _styles_border
	ws.cell('AA'+str(_row_count+1)).style  			= _right_border
	ws.cell('AA'+str(_row_count+1)).style  			= _styles_border
	ws.cell('AB'+str(_row_count+1)).style  			= _right_border
	ws.cell('AB'+str(_row_count+1)).style  			= _styles_border
	ws.cell('AI'+str(_row_count+1)).style  			= _styles_border 
	ws.cell('AJ'+str(_row_count+1)).style  			= _styles_border 
	ws.cell('AK'+str(_row_count+1)).style  			= _lastx_border 
	ws.cell('J'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('K'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('L'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('M'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('N'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('O'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('P'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('J'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('Q'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('R'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('S'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('T'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('U'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('V'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('W'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('X'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('Y'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('Z'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('AA'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('AB'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('V'+str(_row_count+1)).number_format  	= '#,#0.0'
	ws.cell('V'+str(_row_count+1)).style  			= _styles_border
	avg_of_actual_raise = v1/rt
	avg_of_proj_raise   = v2/rt
	avg_of_bench_raise  = v3/rt
	ws.cell('Z'+str(_row_count+1)).value 	= avg_of_actual_raise
	ws.cell('AA'+str(_row_count+1)).value 	= avg_of_proj_raise
	ws.cell('AB'+str(_row_count+1)).value 	= avg_of_bench_raise


	merge = ('AH'+str(_row_count+2)+':AJ'+str(_row_count+2))
	ws.merge_cells(merge)
	ws.cell('AH'+str(_row_count+2)).value = "Generated By CHAMP"
	ws.cell('AH'+str(_row_count+2)).style = _styles2

	merge1 = ('A'+str(_row_count+1)+':I'+str(_row_count+1))
	ws.merge_cells(merge1)

	arr         	= ['ATD','ATA','Actual','Projected','Benchmark','Deck Wetness','Low Sulphur Oil','Gas Oil','Fuel Oil','Diesel Oil','Late Nomination','Crude Oil Wash']
	define      	= ['Actual Time of Depature','Actual Time of Arrival','Actual Consumption Reported by the Vessel','Estimated Consumption as per Plan','Estimated consumption derived from Benchmarking tables after having analyzed several cargo heating logs of various clients before inception of Blue Water Cargo Heating Management System','Rating to indicate wetness on Deck','Includes L.S.F.O, U.L.S.F.O and V.L.S.F.O','Includes MGO, L.S.M.G.O','Includes HSFO','Includes Diesel Oil','','']
	_border	    	= Style(font=Font(name='Arial', size=9, italic=False,bold=True,color=colors.BLACK),alignment=Alignment(horizontal='left'))
	_font_style		= Style(font=Font(name='Arial', size=9, italic=False,bold=False,color=colors.BLACK),alignment=Alignment(horizontal='left'))

	left_stylesborderw	  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(left=Side(style='thin',color='323296')))
	right_stylesborderw	  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(right=Side(style='thin',color='323296')))
	bottom_stylesborderw  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(bottom=Side(style='thin',color='323296')))
	top_stylesborderw     = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(top=Side(style='thin',color='323296')))

	_for_late	= Style(font=Font(name='Tahoma', size=9, bold=False),fill=PatternFill(patternType='solid', fgColor=Color(rgb='ffd966')))
	_for_cow 	= Style(font=Font(name='Tahoma', size=9, bold=False),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF0000')))

	for t in range(0,12):		
		ws.cell('C'+str(_row_count+t+5)).value = str(t+1)+' '+str(arr[t])		
		ws.cell('D'+str(_row_count+t+5)).value = define[t]
		ws.cell('T'+str(_row_count+5+t)).style = right_stylesborderw
		ws.cell('D'+str(_row_count+5+t)).style = _font_style
		ws.cell('C'+str(_row_count+5+t)).style = left_stylesborderw

	ws.cell('C'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('D'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('E'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('F'+str(_row_count+4)).style  = bottom_stylesborderw	
	ws.cell('G'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('H'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('I'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('J'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('K'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('L'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('M'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('N'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('O'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('P'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('T'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('S'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('Q'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('R'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('C'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('D'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('E'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('F'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('G'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('H'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('I'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('J'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('K'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('L'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('M'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('N'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('O'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('P'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('T'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('S'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('Q'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('R'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('D'+str(_row_count+15)).style = _for_late
	ws.cell('D'+str(_row_count+16)).style = _for_cow
	wb.save(my_dir+'/'+str(client_name)+'__Voyage_Summary.xlsx')
	return 1


def write_extra_other_export(voyage_data,pv_start,pv_end,client,pool,quantity):
	i = 13
	j = 1
	select_dir  = os.path.dirname(__file__)
	srcfile     = select_dir+'/static/_Heating_Performance.xlsx'
	dstroot     = select_dir+'/_Heating_Performance.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	    = os.path.dirname(__file__)
	location    = (my_dir+'/_Heating_Performance.xlsx')
	wb 	   	    = load_workbook(my_dir+'/_Heating_Performance.xlsx')
	ws     	    = wb.get_sheet_by_name("EEOI")
	thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style    = Style(font=Font(name='Tahoma', size=9, bold=False),border=thin_border)
 	img 		= Image(select_dir+'/static/1/img/1.png')
 	ws.add_image(img, 'A1')
 	_averge_actual_m_day = 0
	
	try:
		start_date 			= pv_start
		format_startdate  	= str(start_date)[0:10]
		format_start_date	= datetime.strptime(format_startdate, "%Y-%m-%d").strftime('%d/%b/%Y')

	except:
		pass
	
	try:
		end_date 			= pv_end
		format_enddate  	= str(end_date)[0:10]
		format_end_date		= datetime.strptime(format_enddate, "%Y-%m-%d").strftime('%d/%b/%Y')

	except:
		pass

	try:
		styles22  = Style(font=Font(name='Tahoma', size=11, italic=False,bold=True,color="0057D9"),alignment=Alignment(horizontal='left'))
		styles23  = Style(font=Font(name='Tahoma', size=11, italic=False,bold=True),alignment=Alignment(horizontal='left'))
		ws.cell('B5').value = str(format_start_date)+' to '+str(format_end_date)
		ws.cell('B5').style = styles22
	except:
		pass
	
	try:
		client_id 			 = client
		cl_nm  				 = models.Client.objects.filter(id=client_id)[0]
		client_name 		 = cl_nm.client_name
		ws.cell('L5').value  = client_name
		ws.cell('AI5').value = client_name
		ws.cell('L5').style  = styles23
	except:
		pass
	
	pool_id 				= pool
	try:
		pool_nm 			= models.Pool.objects.filter(id=pool_id)[0]
		pool_name 			= pool_nm.pool_name
		ws.cell('F4').value = pool_name
	except:
		pass

	sums = 0

	thin_border  = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style     = Style(font=Font(name='Tahoma', size=9, bold=False),border=thin_border)
	_row_style   = Style(font=Font(name='Tahoma', size=9, bold=True),border=thin_border)
	_styles_rows = Style(font=Font(name='Tahoma', size=9, italic=False,bold=True),alignment=Alignment(horizontal='center'),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))

	qty   		 = 0
	actual_tot   = 0
	tot_proj     = 0
	tot_bench    = 0
	tot_proj_tot = 0
	bench_total  = 0
	raise_tot    = 0
	main_totx 	 = 0
	mtx 		 = 0	
	avg       	 = 0
	proj_avg  	 = 0
	bench_avg 	 = 0
	a   	  	 = 0
	rt  	  	 = 0
	v1 		  	 = 0
	v2 		  	 = 0
	v3 		  	 = 0
	
	_styles44 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='ffd966')))
	_styles55 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF0000')))
	_styles66 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF6600')))
	#sum_of_single_wise_calc = 0
	for m in voyage_data:
		thin_border 	= Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
		my_style    	= Style(font=Font(name='Tahoma', size=9, bold=False),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		_row_style    	= Style(font=Font(name='Tahoma', size=9, bold=False),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		rowstyle    	= Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(left=Side(style='thin',color='ebe6e6'),right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		right_styles 	= Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(right=Side(style='thin',color='0e84b5'),left=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		left_stylesx 	= Style(font=Font(name='Tahoma', size=8, bold=True),border=Border(left=Side(style='thin',color='0e84b5'),right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
		vrow_style    	= Style(font=Font(name='Calibri', size=9, bold=True),border=Border(left=Side(style='thin',color='ebe6e6'),right=Side(style='thin',color='0e84b5'),top=Side(style='thin',color='ebe6e6'), bottom=Side(style='thin',color='ebe6e6')),alignment=Alignment(vertical='top',wrap_text= True))

		sum_cc = len(m['grade_data'])
		ee = 0
		for c in range(0,int(sum_cc)):
			#v = int(i+1)+int(c)
			#ws.cell('Y'+str(i)).value  = "=SUM(Y"+str(i+1)+":Y"+str(v)+")"
			#ws.cell('Z'+str(i)).value  = "=SUM(Z"+str(i+1)+":Z"+str(v)+")"
			#ws.cell('AB'+str(i)).value = "=SUM(AB"+str(i+1)+":AB"+str(v)+")"
			#ws.cell('AA'+str(i)).value = "=SUM(AA"+str(i+1)+":AA"+str(v)+")"
			mergw1 = ('AJ'+str(i)+':AJ'+str(i+ee+1))
			ws.merge_cells(mergw1)
			ee+=1
		
		
		if m['remark_for_pv']!="None":
			ws.cell('AJ'+str(i)).value = m['remark_for_pv']
		else:
			ws.cell('AJ'+str(i)).value = ""

		ws.cell('AK'+str(i)).style = vrow_style
		if m['late_icon']=='L':
			ws.cell('B'+str(i)).style = _styles44
		elif m['late_icon']=='C':
			ws.cell('B'+str(i)).style = _styles55
		elif m['late_icon']=='L&C':			
			ws['B'+str(i)].fill = GradientFill('linear', stop = ('ccff33','dedb21'))
		else:
			ws.cell('B'+str(i)).style = rowstyle		


		ws.cell('A'+str(i)).value = j		
		ws.cell('B'+str(i)).value = str(m['ship_name'])+'_'+str(m['voyage_no'])		
		try:
			ws.cell('C'+str(i)).value = m['heating_system']
		except:
			ws.cell('C'+str(i)).value = ""

		try:
			ws.cell('R'+str(i)).value = m['net_fuel']
		except:
			pass
		# try:
		# 	ws.cell('AH'+str(i)).value = m['total_pi']
		# except:
		# 	pass

		
		ws.cell('A'+str(i)).style  = left_stylesx
		ws.cell('B'+str(i)).style  = rowstyle
		ws.cell('C'+str(i)).style  = _styles_rows
		ws.cell('R'+str(i)).style  = _row_style
		ws.cell('D'+str(i)).style  = _row_style
		ws.cell('E'+str(i)).style  = _row_style
		ws.cell('F'+str(i)).style  = _row_style
		ws.cell('G'+str(i)).style  = _row_style
		ws.cell('H'+str(i)).style  = _row_style
		ws.cell('I'+str(i)).style  = _row_style
		ws.cell('J'+str(i)).style  = _row_style
		ws.cell('K'+str(i)).style  = _row_style
		ws.cell('L'+str(i)).style  = _row_style
		ws.cell('M'+str(i)).style  = _row_style
		ws.cell('N'+str(i)).style  = _row_style
		ws.cell('AB'+str(i)).style = _row_style
		ws.cell('AC'+str(i)).style = _row_style
		ws.cell('AD'+str(i)).style = _row_style
		ws.cell('AE'+str(i)).style = _row_style
		ws.cell('AF'+str(i)).style = _row_style
		ws.cell('AG'+str(i)).style = _row_style
		ws.cell('AM'+str(i)).style = _row_style
		ws.cell('AH'+str(i)).style = _row_style
		
		try:
			ws.cell('J'+str(i)).value  = round(m['tot_quantity'],1)
		except:
			ws.cell('J'+str(i)).value  = 0.0

		ws.cell('J'+str(i)).style   = _row_style
		ws.cell('P'+str(i)).value   = m['tot_actual_total']
		ws.cell('P'+str(i)).style   = _row_style
		ws.cell('R'+str(i)).value   = m['tot_proj']
		ws.cell('R'+str(i)).style   = _row_style		
		get_variance 				= ((m['tot_actual_total']-m['tot_proj'])/m['tot_actual_total'])
		ws.cell('AI'+str(i)).value  = get_variance*100
		single_wise_calc			=  m['tot_actual_total']+( m['tot_actual_total']*37/100)

		# try:
		# 	ws.cell('V'+str(i)).value  = round(single_wise_calc,1)
		# 	ws.cell('V'+str(i)).style  = _row_style
		# except:
		# 	ws.cell('V'+str(i)).value  = 0.0
		# 	ws.cell('V'+str(i)).style  = _row_style



		try:
			ws.cell('N'+str(i)).value  = round(m['avg_of_day'],1)
			ws.cell('N'+str(i)).style  = _row_style
		except:
			ws.cell('N'+str(i)).value  = 0.0
			ws.cell('N'+str(i)).style  = _row_style

		try:
			ws.cell('O'+str(i)).value  = round(m['maintain_total'],1)
			ws.cell('O'+str(i)).style  = _row_style
		except:
			pass
		

		try:
			ws.cell('Q'+str(i)).value  = round(m['proj_maintain_total'],1)
			ws.cell('Q'+str(i)).style  = _row_style
		except:
			pass


		try:
			ws.cell('R'+str(i)).value  = round(m['total_proj_tot'],1)
			ws.cell('R'+str(i)).style  = _row_style
		except:
			pass

		# try:
		# 	ws.cell('S'+str(i)).value  = round(m['total_tot_bnch'],1)
		# 	ws.cell('S'+str(i)).style  = _row_style
		# except:
		# 	pass

		# try:
		# 	ws.cell('U'+str(i)).value  = round(m['tot_bench'],1)
		# 	ws.cell('U'+str(i)).style  = _row_style
		# except:
		# 	pass

		# try:
		# 	ws.cell('T'+str(i)).value  = round(m['total_raises'],1)
		# 	ws.cell('T'+str(i)).style  = _row_style
		# except:
		# 	pass

		# try:
		# 	ws.cell('W'+str(i)).value  = round(m['tot_actual_per_day'],1)
		# 	ws.cell('W'+str(i)).style  = _row_style
		# except:
		# 	pass

		# try:
		# 	ws.cell('X'+str(i)).value  = round(m['tot_mtday_projx'],1)
		# 	ws.cell('X'+str(i)).style  = _row_style
		# except:
		# 	pass

		# try:
		# 	ws.cell('Y'+str(i)).value  = round(m['tot_bench_dayx'],1)
		# 	ws.cell('Y'+str(i)).style  = _row_style
		# except:
		# 	pass

		# try:
		# 	ws.cell('AD'+str(i)).value  = round(m['amb_temp'],1)
		# 	ws.cell('AD'+str(i)).style  = _row_style
		# except:
		# 	pass

		# try:
		# 	ws.cell('AE'+str(i)).value  = round(m['wind_temp'],1)
		# 	ws.cell('AE'+str(i)).style  = _row_style
		# except:
		# 	pass

		# try:
		# 	ws.cell('AF'+str(i)).value  = round(m['deck_wetness'],1)
		# 	ws.cell('AF'+str(i)).style  = _row_style
		# except:
		# 	pass

		# try:
		# 	ws.cell('AG'+str(i)).value  =round( m['net_fuel'],1)
		# 	ws.cell('AG'+str(i)).style  = _row_style
		# except:
		# 	pass

		# try:			
		# 	ws.cell('AI'+str(i)).value  = round(m['fuel_factor'],1)
		# 	ws.cell('AI'+str(i)).style  = _row_style
		# except:
		# 	ws.cell('AI'+str(i)).value  = ''
		# 	ws.cell('AI'+str(i)).style  = _row_style

		# try:
	 #  		ws.cell('AJ'+str(i)).value  = round(m['lsfo_factor'],1)
		# 	ws.cell('AJ'+str(i)).style  = _row_style
		# except:
		# 	ws.cell('AJ'+str(i)).value  = ''
		# 	ws.cell('AJ'+str(i)).style  = _row_style
			
		# try:
		# 	ws.cell('AK'+str(i)).value  = round(m['gas_factor'],1)
		# 	ws.cell('AK'+str(i)).style  = _row_style
		# except:
		# 	ws.cell('AK'+str(i)).value  = ''
		# 	ws.cell('AK'+str(i)).style  = _row_style

		# try:
		# 	ws.cell('AL'+str(i)).value  = round(m['diesel_factor'],1)
		# 	ws.cell('AL'+str(i)).style  = _row_style
		# except:
		# 	ws.cell('AL'+str(i)).value  = ''
		# 	ws.cell('AL'+str(i)).style  = _row_style

		avg+=m['tot_actual_per_day']
		proj_avg+=m['tot_mtday_projx']
		bench_avg+=m['tot_bench_dayx']

		if (m['ship_name']):
			rt+=1


		ws.cell('J'+str(i)).style 		  = rowstyle
		ws.cell('N'+str(i)).style 		  = rowstyle
		ws.cell('O'+str(i)).style         = rowstyle
 		ws.cell('P'+str(i)).style         = rowstyle
 		ws.cell('Q'+str(i)).style         = rowstyle
 		ws.cell('R'+str(i)).style         = rowstyle
 		ws.cell('S'+str(i)).style         = rowstyle
 		ws.cell('T'+str(i)).style         = rowstyle
 		ws.cell('U'+str(i)).style         = rowstyle
 		ws.cell('V'+str(i)).style         = rowstyle
 		ws.cell('W'+str(i)).style         = rowstyle
 		ws.cell('X'+str(i)).style         = rowstyle
 		ws.cell('Y'+str(i)).style         = rowstyle
 		ws.cell('N'+str(i)).style         = rowstyle
 		ws.cell('Z'+str(i)).style         = rowstyle
 		ws.cell('AA'+str(i)).style        = rowstyle
		ws.cell('AF'+str(i)).style        = rowstyle
		ws.cell('AG'+str(i)).style        = rowstyle
		ws.cell('AH'+str(i)).style        = rowstyle
		ws.cell('AB'+str(i)).style        = rowstyle
		ws.cell('AC'+str(i)).style        = rowstyle
		ws.cell('AD'+str(i)).style        = rowstyle
		ws.cell('AE'+str(i)).style        = rowstyle
		ws.cell('AK'+str(i)).style        = rowstyle
		ws.cell('AM'+str(i)).style        = rowstyle
		ws.cell('B'+str(i)).style         = rowstyle
		ws.cell('AI'+str(i)).style        = rowstyle
		ws.cell('AJ'+str(i)).style        = rowstyle
		ws.cell('AM'+str(i)).style        = rowstyle
		ws.cell('AL'+str(i)).style        = rowstyle
		
 		ws.cell('J'+str(i)).number_format	= '#0.0'
 		ws.cell('O'+str(i)).number_format	= '#0.0'
 		ws.cell('P'+str(i)).number_format	= '#0.0'
 		ws.cell('Q'+str(i)).number_format 	= '#0.0'
 		ws.cell('R'+str(i)).number_format 	= '#0.0'
 		ws.cell('S'+str(i)).number_format 	= '#0.0'
 		ws.cell('T'+str(i)).number_format 	= '#0.0'
 		ws.cell('U'+str(i)).number_format 	= '#0.0'
 		ws.cell('V'+str(i)).number_format 	= '#0.0'
 		ws.cell('AB'+str(i)).number_format = '#0.0'
 		ws.cell('W'+str(i)).number_format  = '#0.0'
 		ws.cell('X'+str(i)).number_format  = '#0.0'
 		#ws.cell('Y'+str(i)).number_format  = '#0.0'
 		ws.cell('Z'+str(i)).number_format  = '#0.0'
 		ws.cell('AA'+str(i)).number_format = '#0.0'
		ws.cell('AC'+str(i)).number_format = '#0'
		ws.cell('AD'+str(i)).number_format = '#0'
 		ws.cell('N'+str(i)).number_format  = '#0.0' 	
 		ws.cell('AB'+str(i)).number_format = '#,#0.0'	
		ws.cell('AL'+str(i)).number_format = '#,#0.0'		
		ws.cell('AK'+str(i)).number_format = '#,#0.0'	
		ws.cell('AI'+str(i)).number_format = '#,#0.0'	
		ws.cell('V'+str(i)).number_format = '#,#0.0'
		#sum_of_single_wise_calc+=single_wise_calc	
	# 	##################################################
	 	a=a+m['tot_bench']

	 	for g in m['grade_data']:
			ws.cell('D'+str(i+1)).value  = g['cargo_grade_name']
			ws.cell('E'+str(i+1)).value  = g['loading_port']

			ws.cell('N'+str(i+1)).value  = g['no_of_day']
			ws.cell('O'+str(i+1)).value  = g['actual_to_maintain']

			try:
				load_date_etb   		    = str(g['etd_load_port'])[0:10]
				load_etb_format 		    = datetime.strptime(load_date_etb, "%Y-%m-%d").strftime('%d/%b/%Y')
				ws.cell('F'+str(i+1)).value = load_etb_format
			except:
				pass

			ws.cell('A'+str(i+1)).style  			= left_stylesx
	 		ws.cell('B'+str(i+1)).style 			= _row_style
	 		ws.cell('C'+str(i+1)).style 			= _row_style
	 		ws.cell('D'+str(i+1)).style 			= _row_style
	 		ws.cell('E'+str(i+1)).style 			= _row_style
	 		ws.cell('F'+str(i+1)).style 			= _row_style
	 		ws.cell('G'+str(i+1)).value 			= g['discharging_port']
	 		ws.cell('G'+str(i+1)).style 			= _row_style
	 		ws.cell('H'+str(i+1)).style 			= _row_style
	 		ws.cell('I'+str(i+1)).style 			= _row_style
	 		ws.cell('L'+str(i+1)).style 			= _row_style
	 		ws.cell('J'+str(i+1)).style 			= _row_style
	 		ws.cell('G'+str(i+1)).style 			= _row_style
	 		ws.cell('AB'+str(i+1)).style 			= _row_style
	 		ws.cell('AC'+str(i+1)).style 			= _row_style
	 		ws.cell('AD'+str(i+1)).style 			= _row_style
	 		ws.cell('AE'+str(i+1)).style 			= _row_style
	 		ws.cell('AF'+str(i+1)).style 			= _row_style
	 		ws.cell('AG'+str(i+1)).style 			= _row_style
	 		ws.cell('AH'+str(i+1)).style 			= _row_style
	 		ws.cell('AI'+str(i+1)).style 			= _row_style
	 		ws.cell('AJ'+str(i+1)).style 			= _row_style
	 		ws.cell('K'+str(i+1)).style 			= _row_style
	 		ws.cell('M'+str(i+1)).style 			= _row_style
	 		ws.cell('N'+str(i+1)).style 			= _row_style
	 		ws.cell('O'+str(i+1)).style 			= _row_style
	 		ws.cell('P'+str(i+1)).style 			= _row_style
	 		ws.cell('Q'+str(i+1)).style 			= _row_style
	 		ws.cell('R'+str(i+1)).style 			= _row_style
	 		ws.cell('S'+str(i+1)).style 			= _row_style
	 		ws.cell('T'+str(i+1)).style 			= _row_style
	 		ws.cell('U'+str(i+1)).style 			= _row_style
	 		ws.cell('V'+str(i+1)).style 			= _row_style
	 		ws.cell('W'+str(i+1)).style 			= _row_style
	 		ws.cell('X'+str(i+1)).style 			= _row_style
	 		ws.cell('Y'+str(i+1)).style 			= _row_style
	 		ws.cell('Z'+str(i+1)).style 			= _row_style
	 		ws.cell('AA'+str(i+1)).style 			= _row_style
	 		ws.cell('N'+str(i+1)).style 			= _row_style
	 		ws.cell('AK'+str(i+1)).style 			= _row_style
	 		ws.cell('AL'+str(i+1)).style 			= _row_style	 		
	 		ws.cell('AM'+str(i+1)).style 			= right_styles   # for right side border color
	 		ws.cell('J'+str(i+1)).number_format  	= '#0.0'
	 		ws.cell('O'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('P'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('Q'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('R'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('S'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('S'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('T'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('U'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('V'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('W'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('X'+str(i+1)).number_format  	= '#,#0.0'
	 		#ws.cell('Y'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('Z'+str(i+1)).number_format  	= '#,#0.0'
	 		ws.cell('AA'+str(i+1)).number_format 	= '#,#0.0'
 			ws.cell('AB'+str(i+1)).number_format 	= '#,#0.0'
 			ws.cell('N'+str(i+1)).number_format  	= '#0.0'		
 			ws.cell('AB'+str(i+1)).number_format 	= '#,#0.0'	
			ws.cell('AL'+str(i+1)).number_format 	= '#,#0.0'		
			ws.cell('AK'+str(i+1)).number_format 	= '#,#0.0'	

	 		try:
	 			disch_date_eta 			    = str(g['etd_discharge_port'])[0:10]
	 			disch_date_format 		    = datetime.strptime(disch_date_eta, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('I'+str(i+1)).value = disch_date_format
	 		except:
	 			pass

	 		try:
	 			eta_disch_date 			    = str(g['eta_discharge_port'])[0:10]
	 			eta_disch_date_format 		= datetime.strptime(eta_disch_date, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('H'+str(i+1)).value = eta_disch_date_format
	 		except:
	 			pass

	 		qty = qty +g['quantity']
			ws.cell('J'+str(i+1)).value = g['quantity']

			if g['load_temp']==0:
				g['load_temp'] = ''
			else:
				g['load_temp'] = round(g['load_temp'],1)

			try:
				ws.cell('K'+str(i+1)).value = g['load_temp']
			except:
				ws.cell('K'+str(i+1)).value = 0.0



			if g['trans_temp']==0:
				g['trans_temp'] = ''
			else:
				g['trans_temp'] = round(g['trans_temp'],1)

			try:
				ws.cell('L'+str(i+1)).value = round(g['trans_temp'],1)
			except:
				ws.cell('L'+str(i+1)).value = 0.0

			if  g['discharge_temp']==0:
				g['discharge_temp'] = ''
			else:
				g['discharge_temp'] =  round(g['discharge_temp'],1)

			try:
				ws.cell('M'+str(i+1)).value = round(g['discharge_temp'],1)
			except:
				ws.cell('M'+str(i+1)).value = 0.0

			actual_tot = actual_tot+ g['actual_total']
			ws.cell('P'+str(i+1)).value = g['actual_total']
			ws.cell('Q'+str(i+1)).value = g['proj_projected']
			ws.cell('Q'+str(i+1)).style = _row_style
			v1+=g['actual_raise']
			v2+=g['projected_raise']
			v3+=g['bench_raisec']

			#grade_wise_calc 			 = g['actual_total']+(g['actual_total']*37/100)
			#ws.cell('V'+str(i+1)).value  = grade_wise_calc
			#ws.cell('Z'+str(i+1)).value  = g['actual_raise']
			#ws.cell('AA'+str(i+1)).value = g['projected_raise']
			#ws.cell('AB'+str(i+1)).value = g['bench_raisec']
			ws.cell('Y'+str(i+1)).style  = my_style
			ws.cell('AA'+str(i+1)).style = my_style
			ws.cell('AB'+str(i+1)).style = my_style
			ws.cell('V'+str(i+1)).style = my_style
			ws.cell('AJ'+str(i+1)).style = _row_style
			tot_proj=tot_proj+g['proj_projected']
			tot_proj_tot=tot_proj_tot+g['proj_total']
			bench_total+=bench_total+g['bench_total']
			ws.cell('R'+str(i+1)).value = g['proj_total']
			tot_bench=tot_bench+g['bench_to_maintain']
			#ws.cell('S'+str(i+1)).value = g['bench_to_maintain']
			#ws.cell('U'+str(i+1)).value = g['bench_total']
			#ws.cell('T'+str(i+1)).value = g['bench_to_raise']
			#ws.cell('W'+str(i+1)).value = g['mtday_actual']
			#ws.cell('X'+str(i+1)).value = g['mtday_proj']
			#ws.cell('Y'+str(i+1)).value = g['mtday_bench']

			raise_tot+=g['bench_to_raise']
			main_totx+=m['maintain_total']			

			ws.cell('K'+str(i+1)).number_format  = '#0.0'
			ws.cell('L'+str(i+1)).number_format  = '#0.0'
			ws.cell('M'+str(i+1)).number_format  = '#0.0'			
			ws.cell('I'+str(i+1)).number_format  = '#0.0'
			ws.cell('T'+str(i+1)).number_format  = '#0.0'
			ws.cell('O'+str(i+1)).number_format  = '#0.0'
			ws.cell('P'+str(i+1)).number_format  = '#0.0'
			ws.cell('J'+str(i+1)).number_format  = '#0.0'
			ws.cell('Q'+str(i+1)).number_format  = '#0.0'
			ws.cell('S'+str(i+1)).number_format  = '#0.0'
			ws.cell('U'+str(i+1)).number_format  = '#0.0'
			ws.cell('V'+str(i+1)).number_format  = '#0.0'
			ws.cell('W'+str(i+1)).number_format  = '#0.0'
			#ws.cell('Y'+str(i+1)).number_format  = '#,#0.0'
			ws.cell('Z'+str(i+1)).number_format  = '#,#0.0'
			ws.cell('AA'+str(i+1)).number_format = '#,#0.0'		
			ws.cell('AB'+str(i+1)).number_format = '#,#0.0'	
			ws.cell('AL'+str(i+1)).number_format = '#,#0.0'		
			ws.cell('AK'+str(i+1)).number_format = '#,#0.0'
			ws.cell('AI'+str(i+1)).number_format = '#,#0.0'

			i=i+1

		i=i+1
		j+=1

		mtx+=m['maintain_total']

	for v in range(12,int(ws.max_row)+2):
		ws.row_dimensions[(v)].height = 20


	_row_count 		= ws.max_row
	_styles_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin',color='FFFFFF'),top=Side(style='thin',color='4B77BE'),bottom=Side(style='thin',color='4B77BE')))
	_styles2 		= Style(font=Font(name='Tahoma', size=9, italic=True,bold=True,color=colors.WHITE),alignment=Alignment(horizontal='right'))
	_styles 		= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(top=Side(style='thin'),bottom=Side(style='thin')))
	_right_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_leftt_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	
	_lastx_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin',color='4B77BE'),top=Side(style='thin',color='4B77BE'),bottom=Side(style='thin',color='4B77BE')))

	ws.cell('AE'+str(_row_count+1)).style = _styles_border   # for right side border color

	_row_qty    	= 'J'+str((_row_count))
	_row_load_temp  = 'K'+str((_row_count))
	_row_trans_temp = 'L'+str((_row_count))
	_row_disch_temp = 'M'+str((_row_count))
	_row_amb_temp   = 'AD'+str((_row_count))
	_row_wind_temp  = 'AE'+str((_row_count))
	_row_deck_temp  = 'AF'+str((_row_count))
	_row_net_saving = 'AE'+str((_row_count))
	_row_total_pi   = 'AH'+str((_row_count))	
	_row_eeoi_ 		= 'AG'+str((_row_count))
	

	_row_fuel_oil   = 'AI'+str((_row_count))
	_row_lsfo   	= 'AJ'+str((_row_count))	
	_row_gas_oil   	= 'AK'+str((_row_count))
	_row_diesel     = 'AL'+str((_row_count))
	_row_net_d   	= 'AG'+str((_row_count))
	_row_net_a   	= 'AH'+str((_row_count))
	_row_variance   = 'AC'+str((_row_count))
	
	

	#ws.cell('AI'+str(_row_count+1)).value  = "=SUM(AI12:"+_row_fuel_oil+")"
	ws.cell('AI'+str(_row_count+1)).style  = _styles_border
	ws.cell('AI'+str(_row_count+1)).number_format = '#,#0.0'

	#ws.cell('AJ'+str(_row_count+1)).value  = "=SUM(AJ12:"+_row_lsfo+")"
	ws.cell('AJ'+str(_row_count+1)).style  = _styles_border
	ws.cell('AJ'+str(_row_count+1)).number_format = '#,#0.0'

	#ws.cell('AK'+str(_row_count+1)).value  = "=SUM(AK12:"+_row_gas_oil+")"
	ws.cell('AK'+str(_row_count+1)).style  = _styles_border
	ws.cell('AK'+str(_row_count+1)).number_format = '#,#0.0'

	#ws.cell('AL'+str(_row_count+1)).value  = "=SUM(AL12:"+_row_diesel+")"
	ws.cell('AL'+str(_row_count+1)).style  = _styles_border
	ws.cell('AL'+str(_row_count+1)).number_format = '#,#0.0'

	#ws.cell('AG'+str(_row_count+1)).value  = "=SUM(AG12:"+_row_net_d+")"
	ws.cell('AG'+str(_row_count+1)).style  = _styles_border
	ws.cell('AG'+str(_row_count+1)).number_format = '#,#0.0'

	#ws.cell('AH'+str(_row_count+1)).value  = "=SUM(AH12:"+_row_net_a+")"
	ws.cell('AH'+str(_row_count+1)).style  = _styles_border
	ws.cell('AH'+str(_row_count+1)).number_format = '#,#0.0'

	#ws.cell('AC'+str(_row_count+1)).value  = "=Average(AC12:"+_row_variance+")"
	ws.cell('AC'+str(_row_count+1)).style  = _styles_border
	ws.cell('AC'+str(_row_count+1)).number_format = '#,#0.0'

	#ws.cell('V'+str(_row_count+1)).value  = round(sum_of_single_wise_calc,1)
	ws.cell('V'+str(_row_count+1)).style  = _styles_border
	ws.cell('V'+str(_row_count+1)).number_format = '#,#0.0'

	try:
		_averge_actual_m_day = avg/rt
	except:
		_averge_actual_m_day = 0

	try:
		_avgerge_proj_m_day  = proj_avg/rt
	except:
		_avgerge_proj_m_day  = 0

	try:
		_avgerge_bench_m_day = bench_avg/rt
	except:
		_avgerge_bench_m_day = 0

	ws.cell('J'+str(_row_count+1)).value  			= qty
	ws.cell('O'+str(_row_count+1)).value  			= mtx
	ws.cell('O'+str(_row_count+1)).style  			= _styles
	ws.cell('O'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('K'+str(_row_count+1)).value  			= "=Average(K13:"+_row_load_temp+")"
	ws.cell('K'+str(_row_count+1)).style  			= _styles
	ws.cell('K'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('L'+str(_row_count+1)).value  			= "=Average(L13:"+_row_trans_temp+")"
	ws.cell('L'+str(_row_count+1)).style  			= _styles
	ws.cell('L'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('M'+str(_row_count+1)).value  			= "=Average(M13:"+_row_disch_temp+")"
	ws.cell('M'+str(_row_count+1)).style  			= _styles_border
	ws.cell('M'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('J'+str(_row_count+1)).style  			= _styles_border
	ws.cell('K'+str(_row_count+1)).style  			= _styles_border
	ws.cell('L'+str(_row_count+1)).style  			= _styles_border
	ws.cell('O'+str(_row_count+1)).style  			= _styles_border
	ws.cell('N'+str(_row_count+1)).style  			= _styles_border
	ws.cell('P'+str(_row_count+1)).value  			= actual_tot
	ws.cell('A'+str(_row_count+1)).style  			= _styles_border
	ws.cell('B'+str(_row_count+1)).style  			= _styles_border
	ws.cell('C'+str(_row_count+1)).style  			= _styles_border
	ws.cell('D'+str(_row_count+1)).style  			= _styles_border
	ws.cell('E'+str(_row_count+1)).style  			= _styles_border
	ws.cell('F'+str(_row_count+1)).style  			= _styles_border
	ws.cell('G'+str(_row_count+1)).style  			= _styles_border
	ws.cell('H'+str(_row_count+1)).style  			= _styles_border
	ws.cell('I'+str(_row_count+1)).style  			= _styles_border
	ws.cell('P'+str(_row_count+1)).style  			= _styles_border
	ws.cell('Q'+str(_row_count+1)).style  			= _styles_border
	ws.cell('Q'+str(_row_count+1)).value  			= tot_proj
	ws.cell('R'+str(_row_count+1)).style  			= _styles_border
	ws.cell('R'+str(_row_count+1)).value  			= tot_proj_tot
	ws.cell('S'+str(_row_count+1)).style  			= _styles_border
	#ws.cell('S'+str(_row_count+1)).value  			= tot_bench
	ws.cell('U'+str(_row_count+1)).style  			= _styles_border
	#ws.cell('U'+str(_row_count+1)).value  			= a
	ws.cell('T'+str(_row_count+1)).style  			= _styles_border
	#ws.cell('T'+str(_row_count+1)).value  			= raise_tot
	ws.cell('R'+str(_row_count+1)).style  			= _styles_border
	#ws.cell('AE'+str(_row_count+1)).value 			= "=SUM(AE12:"+_row_net_saving+")"
	ws.cell('AI'+str(_row_count+1)).style 			= right_styles
	ws.cell('AE'+str(_row_count+1)).number_format 	= '#,#0.0'	
	#ws.cell('W'+str(_row_count+1)).value  			= _averge_actual_m_day
	ws.cell('W'+str(_row_count+1)).style  			= _styles_border
	ws.cell('W'+str(_row_count+1)).number_format 	= '#,#0.0'	
	#ws.cell('X'+str(_row_count+1)).value  			= _avgerge_proj_m_day
	ws.cell('X'+str(_row_count+1)).style  			= _styles_border
	ws.cell('X'+str(_row_count+1)).number_format 	= '#,#0.0'
	#ws.cell('Y'+str(_row_count+1)).value  			= _avgerge_bench_m_day
	ws.cell('Y'+str(_row_count+1)).style  			= _styles_border
	ws.cell('Y'+str(_row_count+1)).number_format 	= '#,#0.0'
	#ws.cell('AD'+str(_row_count+1)).value 			= "=Average(AD12:"+_row_amb_temp+")"
	ws.cell('AD'+str(_row_count+1)).style 			= _styles_border
	ws.cell('AD'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('AI'+str(_row_count+1)).number_format 	= '#,#0.0'
	#ws.cell('AE'+str(_row_count+1)).value 			= "=Average(AE12:"+_row_wind_temp+")"
	ws.cell('AE'+str(_row_count+1)).style 			= _styles_border
	ws.cell('AE'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('AI'+str(_row_count+1)).value 			= "=Average(AI13:"+_row_deck_temp+")"
	ws.cell('AF'+str(_row_count+1)).style 			= _styles_border
	ws.cell('AF'+str(_row_count+1)).number_format 	= '#,#0.0'
	ws.cell('J'+str(_row_count+1)).style 			= _styles_border
	ws.cell('Y'+str(_row_count+1)).style  			= _right_border
	ws.cell('Y'+str(_row_count+1)).style  			= _styles_border
	ws.cell('Z'+str(_row_count+1)).style  			= _right_border
	ws.cell('Z'+str(_row_count+1)).style  			= _styles_border
	ws.cell('AA'+str(_row_count+1)).style  			= _right_border
	ws.cell('AA'+str(_row_count+1)).style  			= _styles_border
	ws.cell('AB'+str(_row_count+1)).style  			= _right_border
	ws.cell('AB'+str(_row_count+1)).style  			= _styles_border
	ws.cell('AI'+str(_row_count+1)).style  			= _styles_border 
	ws.cell('AJ'+str(_row_count+1)).style  			= _styles_border 
	ws.cell('AK'+str(_row_count+1)).style  			= _lastx_border 
	ws.cell('J'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('K'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('L'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('M'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('N'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('O'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('P'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('J'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('Q'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('R'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('S'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('T'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('U'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('V'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('W'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('X'+str(_row_count+1)).number_format 	= '#0.0'
	#ws.cell('Y'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('Z'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('AA'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('AB'+str(_row_count+1)).number_format 	= '#0.0'
	ws.cell('V'+str(_row_count+1)).number_format  	= '#,#0.0'
	ws.cell('V'+str(_row_count+1)).style  			= _styles_border
	avg_of_actual_raise = v1/rt
	avg_of_proj_raise   = v2/rt
	avg_of_bench_raise  = v3/rt
	#ws.cell('Z'+str(_row_count+1)).value 	= avg_of_actual_raise
	#ws.cell('AA'+str(_row_count+1)).value 	= avg_of_proj_raise
	#ws.cell('AB'+str(_row_count+1)).value 	= avg_of_bench_raise


	merge = ('AH'+str(_row_count+2)+':AJ'+str(_row_count+2))
	ws.merge_cells(merge)
	ws.cell('AH'+str(_row_count+2)).value = "Generated By CHAMP"
	ws.cell('AH'+str(_row_count+2)).style = _styles2

	merge1 = ('A'+str(_row_count+1)+':I'+str(_row_count+1))
	ws.merge_cells(merge1)

	arr         	= ['ATD','ATA','Actual','Projected','Benchmark','Deck Wetness','Low Sulphur Oil','Gas Oil','Fuel Oil','Diesel Oil','Late Nomination','Crude Oil Wash']
	define      	= ['Actual Time of Depature','Actual Time of Arrival','Actual Consumption Reported by the Vessel','Estimated Consumption as per Plan','Estimated consumption derived from Benchmarking tables after having analyzed several cargo heating logs of various clients before inception of Blue Water Cargo Heating Management System','Rating to indicate wetness on Deck','Includes L.S.F.O, U.L.S.F.O and V.L.S.F.O','Includes MGO, L.S.M.G.O','Includes HSFO','Includes Diesel Oil','','']
	_border	    	= Style(font=Font(name='Arial', size=9, italic=False,bold=True,color=colors.BLACK),alignment=Alignment(horizontal='left'))
	_font_style		= Style(font=Font(name='Arial', size=9, italic=False,bold=False,color=colors.BLACK),alignment=Alignment(horizontal='left'))

	left_stylesborderw	  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(left=Side(style='thin',color='323296')))
	right_stylesborderw	  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(right=Side(style='thin',color='323296')))
	bottom_stylesborderw  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(bottom=Side(style='thin',color='323296')))
	top_stylesborderw     = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(top=Side(style='thin',color='323296')))

	_for_late	= Style(font=Font(name='Tahoma', size=9, bold=False),fill=PatternFill(patternType='solid', fgColor=Color(rgb='ffd966')))
	_for_cow 	= Style(font=Font(name='Tahoma', size=9, bold=False),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF0000')))

	for t in range(0,12):		
		ws.cell('C'+str(_row_count+t+5)).value = str(t+1)+' '+str(arr[t])		
		ws.cell('D'+str(_row_count+t+5)).value = define[t]
		ws.cell('T'+str(_row_count+5+t)).style = right_stylesborderw
		ws.cell('D'+str(_row_count+5+t)).style = _font_style
		ws.cell('C'+str(_row_count+5+t)).style = left_stylesborderw

	ws.cell('C'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('D'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('E'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('F'+str(_row_count+4)).style  = bottom_stylesborderw	
	ws.cell('G'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('H'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('I'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('J'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('K'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('L'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('M'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('N'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('O'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('P'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('T'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('S'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('Q'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('R'+str(_row_count+4)).style  = bottom_stylesborderw
	ws.cell('C'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('D'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('E'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('F'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('G'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('H'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('I'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('J'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('K'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('L'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('M'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('N'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('O'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('P'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('T'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('S'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('Q'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('R'+str(_row_count+17)).style = top_stylesborderw
	ws.cell('D'+str(_row_count+15)).style = _for_late
	ws.cell('D'+str(_row_count+16)).style = _for_cow
	wb.save(my_dir+'/'+str(client_name)+'_Heating_Performance.xlsx')
	return 1

def master_report_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= (my_dir+'/Master_Report.xlsx')
	filename 	   					= my_dir+'/Master_Report.xlsx'
	download_name  					= "Master_Report.xlsx"
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response


def additional_report_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client_D 						= models.Client.objects.filter(id=request.GET['clientID']).first()
	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= (my_dir+'/'+str(client_D.client_name)+'_Voyage_Summary.xlsx')
	filename 	   					= my_dir+'/'+str(client_D.client_name)+'_Voyage_Summary.xlsx'
	download_name  					= str(client_D.client_name)+"_Voyage_Summary.xlsx"
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response


def extra_report_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client_D 						= models.Client.objects.filter(id=request.GET['clientID']).first()
	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= (my_dir+'/'+str(client_D.client_name)+'__Voyage_Summary.xlsx')
	filename 	   					= my_dir+'/'+str(client_D.client_name)+'__Voyage_Summary.xlsx'
	download_name  					= str(client_D.client_name)+"__Voyage_Summary.xlsx"
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name	
	return response

def extra_philips_report_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client_D 						= models.Client.objects.filter(id=request.GET['clientID']).first()
	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= (my_dir+'/'+str(client_D.client_name)+'_Heating_Performance.xlsx')
	filename 	   					= my_dir+'/'+str(client_D.client_name)+'_Heating_Performance.xlsx'	
	download_name  					= str(client_D.client_name)+"_Heating_Performance.xlsx"
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name	
	return response



def writeintoxl_figures(voyage_data,pv_start,pv_end,client,pool,quantity):
	start_date   		= str(pv_start)[0:10]
	selected_from_date  = datetime.strptime(start_date, "%Y-%m-%d").strftime('%m')
	end_date   			= str(pv_end)[0:10]
	selected_to_date    = datetime.strptime(end_date, "%Y-%m-%d").strftime('%m')
	year 				= datetime.strptime(start_date, "%Y-%m-%d").strftime('%Y')
	client 				= client
	i  = 2
	j  = 1
	bb = 3

	select_dir  = os.path.dirname(__file__)
	srcfile     = select_dir+'/static/master_figure.xlsx'
	dstroot     = select_dir+'/master_figure.xlsx'
	copyfile(srcfile,dstroot)
	my_dir 	    =  os.path.dirname(__file__)
	location    = (my_dir+'/master_figure.xlsx')
	wb 	   	    = load_workbook(my_dir+'/master_figure.xlsx')
	ws     	    = wb.get_sheet_by_name("Raise_maintain")
	ms     	    = wb.get_sheet_by_name("Monthly_summary")
	for x in range(int(selected_from_date),int(selected_to_date)+1):
		monthDict   = {1:'Jan', 2:'Feb', 3:'Mar', 4:'Apr', 5:'May', 6:'Jun', 7:'Jul', 8:'Aug', 9:'Sep', 10:'Oct', 11:'Nov', 12:'Dec'}
		monthIndex  = x
		month 		= monthDict[monthIndex]
		month_year  = month+'/'+year
		ws.cell('A'+str(i+1)).value = month_year
		ms.cell('B'+str(bb+1)).value = month_year

		ms.cell('K'+str(bb+1)).value = month_year

		i=i+1
		bb+=1
	j+=1

	###########################################################
	#  First Sheet Monthly_summary
	a=3
	b=0
	for n in range(int(selected_from_date),int(selected_to_date)+1):
		cursor 	 = connection.cursor()
		if pool!=0:
			QryCt	 = "SELECT sum(ir.quantity),count(ee.total_pi),sum(ee.actual_total),sum(ee.proj_total) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(n)+"' and month(vg.pv_complete_date)<='"+str(n)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'  group by ee.voyage_id"
		else:
			QryCt	 = "SELECT sum(ir.quantity),count(ee.total_pi),sum(ee.actual_total),sum(ee.proj_total) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(n)+"' and month(vg.pv_complete_date)<='"+str(n)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"' group by ee.voyage_id"
			print '_____',QryCt
		cursor.execute(QryCt)
		counter	 = cursor.fetchall()
		qty=0
		total_ship=0
		act=0
		proj=0
		for v in counter:
			qty+=v[0]
			act+=v[2]
			proj+=v[3]
			if v[1]>0:
				sh=v[1]
				total_ship+=1
				#print '_______',total_ship
		no_of_voyages = total_ship
		ms.cell('A'+str(a+1)).value = qty
		ms.cell('C'+str(a+1)).value = no_of_voyages
		ms.cell('D'+str(a+1)).value = act
		ms.cell('E'+str(a+1)).value = proj

		ms.cell('L'+str(a+1)).value = no_of_voyages
		ms.cell('M'+str(a+1)).value = act
		ms.cell('N'+str(a+1)).value = proj
		######################################################
		# Calculation for Variance
		if act:
			ms.cell('P'+str(a+1)).value = ((act-proj)/(act))
		a+=1
	b+=1

	###########################################################
	#  Second Sheet Raise_Maintain
	k=2
	l=0
	for c in range(int(selected_from_date),int(selected_to_date)+1):
		cursor 	 = connection.cursor()
		if pool!=0:
			Qry	   	 = "SELECT AVG(ir.trans_temp),AVG(ir.load_temp),AVG(ir.discharge_temp) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(c)+"' and month(vg.pv_complete_date)<='"+str(c)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"' and ir.trans_temp<>'' and ir.discharge_temp<>'' and ir.load_temp<>''"
		else:
			Qry	   	 = "SELECT AVG(ir.trans_temp),AVG(ir.load_temp),AVG(ir.discharge_temp) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(c)+"' and month(vg.pv_complete_date)<='"+str(c)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"' and ir.trans_temp<>'' and ir.discharge_temp<>'' and ir.load_temp<>''"
		cursor.execute(Qry)
		tt   	 = cursor.fetchall()
		ws.cell('B'+str(k+1)).value = tt[0][1]
		ws.cell('C'+str(k+1)).value = tt[0][0]
		ws.cell('D'+str(k+1)).value = tt[0][2]
		k+=1
	l+=1

	t=2
	s=0
	bg=3
	#for calculating Maintain Temp
	for d in range(int(selected_from_date),int(selected_to_date)+1):
		cursor 	 = connection.cursor()
		if pool!=0:
			QryCt	 = "SELECT sum((ee.no_of_day))/count(ee.no_of_day),(sum(ee.no_of_day))/count(ee.no_of_day)*(vg.total_bench),(sum(ee.bench_to_maintain)),vg.avg_maintain,(sum(ee.bench_to_raise)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(d)+"' and month(vg.pv_complete_date)<='"+str(d)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'and ee.no_of_day<>'0'and ee.no_of_day is not null group by ee.voyage_id"
		else:
			QryCt	 = "SELECT sum((ee.no_of_day))/count(ee.no_of_day),(sum(ee.no_of_day))/count(ee.no_of_day)*(vg.total_bench),(sum(ee.bench_to_maintain)),vg.avg_maintain,(sum(ee.bench_to_raise)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(d)+"' and month(vg.pv_complete_date)<='"+str(d)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"' and ee.no_of_day<>'0'and ee.no_of_day is not null group by ee.voyage_id"
		cursor.execute(QryCt)
		counter	 = cursor.fetchall()
		sum_of_day = 0
		maintain1 = 0
		maintain  = 0

		main1=0
		main2=0
		z1=0
		zz=0
		for xz in counter:
			sum_of_day+=xz[0]
			if xz[3]=='MUL':
				maintain1+=xz[2]
				main1=xz[2]
				#print '_____ML',main1
				ac = main1+xz[4]
				z1+=ac
			if xz[3]=='AVG':
				maintain+=xz[1]
				main2=xz[1]
				#print '_____AV',main2
				ac1 = main2+xz[4]
				zz+=ac1


		bench_total_cons = zz+z1
		if sum_of_day:
			avg_bench = (maintain+maintain1)/sum_of_day
			ws.cell('G'+str(t+1)).value = avg_bench
		#print '_________',avg_bench
		ms.cell('F'+str(bg+1)).value = bench_total_cons
		ms.cell('O'+str(bg+1)).value = bench_total_cons


		cursor 	 = connection.cursor()
		if pool!=0:
			Qry1	 = "SELECT (SUM(ee.actual_to_maintain)),(sum(ee.proj_projected)),(SUM(ee.bench_to_maintain)),(SUM(vg.total_bench)),(SUM(ee.bench_to_raise)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(d)+"' and month(vg.pv_complete_date)<='"+str(d)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"'"
		else:
			Qry1	 = "SELECT (SUM(ee.actual_to_maintain)),(sum(ee.proj_projected)),(SUM(ee.bench_to_maintain)),(SUM(vg.total_bench)),(SUM(ee.bench_to_raise)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(d)+"' and month(vg.pv_complete_date)<='"+str(d)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"'"
		cursor.execute(Qry1)
		tt2   	 = cursor.fetchall()
		if sum_of_day:
			ws.cell('E'+str(t+1)).value = tt2[0][0]/sum_of_day
			ws.cell('F'+str(t+1)).value = tt2[0][1]/sum_of_day
		ws.cell('H'+str(t+1)).value = tt2[0][4]
		t+=1
		bg+=1
	s+=1

	#for calculating maintaing temp in the field of Benchmark
	xt=2
	xs=0
	for xd in range(int(selected_from_date),int(selected_to_date)+1):
		cursor 	 = connection.cursor()
		if pool!=0:
			QryCt	 = "SELECT sum((ee.no_of_day))/count(ee.no_of_day) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(d)+"' and month(vg.pv_complete_date)<='"+str(d)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"' and ee.no_of_day<>'0'and ee.no_of_day is not null group by ee.voyage_id"
		else:
			QryCt	 = "SELECT sum((ee.no_of_day))/count(ee.no_of_day) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(d)+"' and month(vg.pv_complete_date)<='"+str(d)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"' and ee.no_of_day<>'0'and ee.no_of_day is not null group by ee.voyage_id"
		cursor.execute(QryCt)
		counterx = cursor.fetchall()
		sumofday = 0
		for xxz in counterx:
			sumofday+=xxz[0]
		counter_for_calc = sumofday

		cursor 	 = connection.cursor()
		if pool!=0:
			Qr1 	 = "SELECT (sum(ee.amb_temp)),(sum(ee.wind_temp)),(sum(ee.deck_wetness)),(sum(ee.total_pi)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(xd)+"' and month(vg.pv_complete_date)<='"+str(xd)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"' and pl.id='"+str(pool)+"' and (ee.amb_temp is not null or ee.wind_temp is not null or ee.deck_wetness is not null) group by ee.voyage_id "
		else:
			Qr1 	 = "SELECT (sum(ee.amb_temp)),(sum(ee.wind_temp)),(sum(ee.deck_wetness)),(sum(ee.total_pi)) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where month(vg.pv_complete_date)>='"+str(xd)+"' and month(vg.pv_complete_date)<='"+str(xd)+"' and year(vg.pv_complete_date)='"+str(year)+"' and cl.id='"+str(client)+"' and (ee.amb_temp is not null or ee.wind_temp is not null or ee.deck_wetness is not null) group by ee.voyage_id "
		cursor.execute(Qr1)
		ty   	 = cursor.fetchall()
		indx = 0
		amb  = 0
		wind = 0
		deck = 0
		ca   = 0
		cw   = 0
		cd   = 0
		pi   = 0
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
			ws.cell('I'+str(xt+1)).value = amb/counter_for_amb
		if counter_for_wind:
			ws.cell('J'+str(xt+1)).value = wind/counter_for_wind
		if counter_for_deck:
			ws.cell('K'+str(xt+1)).value = deck/counter_for_deck
		if counter_for_pi:
			ws.cell('L'+str(xt+1)).value = indx/counter_for_pi
		xt+=1
	xs+=1
	wb.save(my_dir+'/master_figure.xlsx')
	return


def master_report_download_figure(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= (my_dir+'/master_figure.xlsx')
	filename 	   					= my_dir+'/master_figure.xlsx' # Select your file here.
	download_name  					= "master_figure.xlsx"
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response

def update_pv(request):
	if check_user_type.check_valid(request.user):
		voyage 	 			= request.GET['voyage']
		cargo_no 			= request.GET['id']
		pv 					= request.GET['pv']
		ir 					= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=cargo_no)[0]
		ir.actual_benchmark = pv
		ir.save()
		return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def update_bench(request):
	if check_user_type.check_valid(request.user):
		voyage 					= request.POST['voyage']
		ben 					= request.POST['total_bench']
		date 					= request.POST['pv_date']
		maintain 				= request.POST['maintain']
		# remark				= request.GET['remark']
		remark_for_pv 			= request.POST['remark_for_pv']
		write_up 				= request.POST['write_up']
		act 					= models.Voyage.objects.filter(id=voyage)[0]
		act.total_bench			= ben
		act.pv_complete_date 	= date
		act.avg_maintain		= maintain
		act.remark_for_pv 		= remark_for_pv
		act.column_for_pv 		= write_up
		act.save()
		return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_actual_bench(request):
	if check_user_type.check_valid(request.user):
		voyage 					= request.GET['voyage']
		ben1 					= request.GET['edit_total']
		act1 					= models.Voyage.objects.filter(id=voyage)[0]
		act1.total_bench		= ben1
		act1.save()
		return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def voyage_selecthandler(request):
	if check_user_type.check_valid(request.user):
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
	else:
		return HttpResponseRedirect('/hb/user_login')

def pool_selecthandler_ir(request):
	if check_user_type.check_valid(request.user):
		id_client=request.GET['id']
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
	else:
		return HttpResponseRedirect('/hb/user_login')

def call_grade_filter(request):

	grd 	= (request.GET['gradeID'])
	grade_list = models.Cargo_Grade.objects.all()
	grade_f = []
	grade = []
	for gl in grade_list:
		if gl not in grade_f:
			grade.append({
				'grade_name' : gl.cargo_grade_name,
				'grade_id'   : gl.id,
				})
	return HttpResponse(json.dumps(grade))


def master_report(request):
	if check_user_type.check_valid(request.user):
		client = models.Client.objects.values_list('client_name', 'id').all().order_by('client_name')
		return render_to_response('data_display/master_report.html', {'client' : client })
	else:
		return HttpResponseRedirect('/hb/user_login')

def curr_voyages(request):
	if check_user_type.check_valid(request.user):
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
	else:
		return HttpResponseRedirect('/hb/user_login')

def alert_duplicate_list(request):
	voyage_d 	= json.loads(request.GET['voy_id'])[0]
	book_name 	= json.loads(request.GET['book_name'])
	

	chk 		= models.Voyage.objects.filter(referencess=book_name).count()
	if chk>=1:
		alerts = "Already exits"
	else:
		alerts  = ""
	

	#print '----',alerts,'----',chk,'----',book_name

	return HttpResponse(json.dumps(alerts))


def view_edit_ir(request):
	if check_user_type.check_valid(request.user):
		if 'voy_id' in request.GET:
			ship_list=models.Ship.objects.all()
			voyage = models.Voyage.objects.filter(id =  request.GET['voy_id'])[0]
			try:
				vm_id = voyage.voyage_manager_id
				vm = models.Voyage_Manager.objects.filter(id=vm_id)[0]
			except:
				pass
			if voyage.cancel_voyage==1:
				close = 'Cancel Voyage'
			else:
				close = ''

			try:
				if voyage.master:
					voyage_master=voyage.master.master_name
				else:
					voyage_master=''
			except:
				pass

			try:
				heating_instruction = voyage.heating_instruction
			except:
				heating_instruction = ''

			if voyage.no_of_day!=None:
				no_day = voyage.no_of_day
			else:
				no_day = 0

			if voyage.max_temp!=None:
				max_tmp = voyage.max_temp
			else:
				max_tmp = 0.0

			if voyage.bp_formula==1:
				bp_tag = 'checked="checked"'
			elif voyage.bp_formula==0:
				bp_tag = ''
			else:
				bp_tag = ''

			if voyage.late_nomination==1:
				late_tag = 'checked'
				img = '/static/img/tag.jpg'
			else:
				late_tag = ''
				img = '/static/img/white.png'

			if voyage.crude_oil_wash==1:
				oil_tag = 'checked'
			else:
				oil_tag = ''

			try:
				if int(voyage.pv_status)==1:

					tag_pv_status = 'checked'
				else:
					tag_pv_status = ''
			except:
				tag_pv_status = ''

			try:
				vm = vm.vm_name
			except:
				vm = ''

			if voyage.bunker_observed==0:
				i_none = 'none'
			else:
				i_none = ""

			try:
				referencesx = voyage.referencess
			except:
				referencesx = ""

			try:
				nominated_date = voyage.nomination_date
			except:
				nominated_date = None

			try:
				crude_fuel = voyage.crude_fuel_list
			except:
				crude_fuel = ''

			try:
				edit_reason = voyage.edit_reason
			except:
				edit_reason = None

			if voyage.invoice_status==1:
				tag_invoice_status = 'checked'
			else:
				tag_invoice_status = 'unchecked'

			try:
				operation_remarks = voyage.operation_remarks
			except:
				operation_remarks = ""



			voyage_header_data = {
				'ship_name' 	 		: voyage.ship.ship_name,
				'ship_id' 	     		: voyage.ship.id,
				'pool'  		 		: voyage.ship.pool.pool_name,
				'pool_id'  		 		: voyage.ship.pool.id,
				'client'  				: voyage.ship.pool.client.client_name,
				'voyage_no' 	 		: voyage.voyage_no,
				'heating_system' 		: voyage.heating_system,
				'total_grades'   		: voyage.total_grades,
				'detail_plan'    		: voyage.detail_plan,
				'vm' 			 		: vm, #vm.vm_name,
				'voyage_master'	 		: voyage_master,
				'close' 		 		: close,
				'id'			 		: voyage.id,
				'raise_factor'	 		: voyage.raise_factor,# added by ankit
				'vef_factor'	 		: voyage.vef_factor,# added by ankit
				'no_of_day'      		: no_day,
				'max_temp' 		 		: max_tmp,
				'heating_instruction' 	: heating_instruction,
				'bp_tag'			  	: bp_tag,
				'late_nomination'	    : late_tag,
				'label'				    : img,
				'rob_observed'			: voyage.bunker_observed,
				'i_none' 			    : i_none,
				'oil_tag'				: oil_tag,
				'bunker_remarks'		: voyage.bunker_remarks,
				'references'			: referencesx,
				'nominated_date'		: str(nominated_date),
				'crude_fuel'  			: crude_fuel,
				'tag_pv_status'			: tag_pv_status,
				'edit_reason' 			: edit_reason,
				'tag_invoice_status'    : tag_invoice_status,
				'operation_remarks'     : operation_remarks,
			}

			ship_li=[]
			for sh in ship_list:
				ship_li.append({
				# 	'ship_name' : sh.ship_name,
				 	'id'		: sh.id,
				    'ship_name' : sh.ship_name,
				    'pool_name' : sh.pool.pool_name
				})
			pool = models.Pool.objects.all()
			pool_list = []
			for p in pool:
				pool_list.append({
					'id':p.id,
					'pool_name':p.pool_name
					})
			# all_grades = models.
			#all_grades 		= models.Cargo_Grade.objects.values_list('cargo_grade_name', 'id', 'specific_gravity', 'pour_point', 'cloud_point').all()
			all_grades 		= models.Cargo_Grade.objects.values_list('cargo_grade_name', 'id', 'specific_gravity', 'pour_point', 'cloud_point','api','flash_point','melting_point').all()
			all_load_port   = models.Port.objects.values_list('port_name','id').all().order_by('port_name')
			all_disch_port  = models.Port.objects.values_list('port_name','id').all().order_by('port_name')
			ir 				= models.InitialReport.objects.filter(voyage=request.GET['voy_id']).order_by('-etd_discharge_port').first()
			if ir:
				check_date 	= models.Discharge_date.objects.filter(voyage_id=request.GET['voy_id']).count()
				if check_date>0:
					old_date_hai = models.Discharge_date.objects.filter(voyage_id=request.GET['voy_id']).first()
					max_discharge_date 			   = ir.etd_discharge_port
					old_date_hai.voyage_id  	   = request.GET['voy_id']
					old_date_hai.max_etd_discharge = max_discharge_date
					old_date_hai.save()

					voyage_update = models.Voyage.objects.filter(id=request.GET['voy_id']).first()
					voyage_update.max_etd_discharge = max_discharge_date
					voyage_update.save()
				else:
					naya_date_hai 					= models.Discharge_date()
					max_discharge_date 				= ir.etd_discharge_port
					naya_date_hai.voyage_id 		= request.GET['voy_id']
					naya_date_hai.max_etd_discharge = max_discharge_date
					naya_date_hai.save()

					voyage_update 	= models.Voyage.objects.filter(id=request.GET['voy_id']).first()
					voyage_update.max_etd_discharge = max_discharge_date
					voyage_update.save()


			grades_IR = []

			IR = models.InitialReport.objects.filter(voyage = voyage).order_by('cargo_grade_no')
			arr = []
			for ir in IR:
				if ir.cargo_grade:
					grades_IR.append({
						'id'					  : ir.id,
						'cargo_grade_id' 		  : ir.cargo_grade.id,
						'cargo_grade_no' 		  : ir.cargo_grade_no,
						'cargo_grade_name'		  : ir.cargo_grade.cargo_grade_name,
						'pour_point' 			  : find_cargo_props(ir.cargo_grade)['pour_point'],
						'cloud_point' 			  : find_cargo_props(ir.cargo_grade)['cloud_point'],
						'specific_gravity' 		  : find_cargo_props(ir.cargo_grade)['specific_gravity'],
						'etb_load_port' 		  : ir.etb_load_port,
						'etd_load_port' 		  : ir.etd_load_port,
						'eta_discharge_port' 	  : ir.eta_discharge_port,
						'etd_discharge_port'  	  : ir.etd_discharge_port,
						'load_port' 		 	  : find_port(ir.load_port, ''),
						'discharge_port' 	 	  : find_port(ir.discharge_port, ''),
						'quantity' 			 	  : ir.quantity,
						'load_temp' 		 	  : find_load_discharge_temp(ir)['load_temp'],
						'discharge_temp' 	 	  : find_load_discharge_temp(ir)['discharge_temp'],
						'transit_temp_lb' 	 	  : ir.transit_temp_lb,
						'transit_temp_ub' 	 	  : ir.transit_temp_ub,
						'cargo_grade_no' 	 	  : ir.cargo_grade_no,
						'load_temp_txt' 	 	  : ir.load_temp_txt,
						'discharge_temp_txt'  	  : ir.discharge_temp_txt,
						'trans_temp' 		 	  : ir.trans_temp,
						'quantity_txt' 		 	  : ir.quantity_txt,
						'blue_date' 		 	  : ir.blue_date,
						'laden_leg_distance'  	  : ir.laden_leg_distance,
						'loading_port'		 	  : ir.loading_port,
						'discharging_port' 	 	  : ir.discharging_port,
						'blue_date'			 	  : ir.blue_date,
						'discharge_temp_pv'	 	  : ir.discharge_temp_pv,
						'discharge_port_id'	 	  : ir.discharge_port_id,
						'load_port_id'		 	  : ir.load_port_id,
						'percent_factor'		  : ir.percent_factor,
						'load_temp_for_maintain'  : ir.load_temp_for_maintain,
						'trans_temp_for_maintain' : ir.trans_temp_for_maintain,
						'disch_temp_for_maintain' : ir.disch_temp_for_maintain,
						'default_etd_load_port'   : ir.default_etd_load_port,
						'ir_trans_temp_lb' 		  : ir.ir_transit_temp_lb,
						'ir_trans_temp_ub' 		  : ir.ir_transit_temp_ub,
						'api' 					  : ir.api,
						'specific_gravity'        : ir.specific_gravity,
						'cloud_point' 			  : ir.cloud_point,
						'pour_point' 			  : ir.pour_point,
						'flash_point' 			  : ir.flash_point,
						#'specific_heat' 		  : ir.specific_heat,
						'melting_point' 		  : ir.melting_point,
						'disch_temp' 			  : ir.discharge_temp,
						#'kv_temp' 				  : ir.kv_temp,
						#'kv' 					  : ir.kv,
						#'qo_date' 				  : ir.qo_date,
						#'lab_source' 			  : ir.lab_source,
					})

			auto_manual_optimum = models.set_auto_manual.objects.filter(voyage_id=voyage_header_data['id'])
			if len(auto_manual_optimum) > 0:
				auto_manual_optimum = auto_manual_optimum.first().plan_type
			else:
				auto_manual_optimum = "auto"

			context = {
				'voyage_header_data' : voyage_header_data,
				'grades_IR'			 : grades_IR,
				'all_grades'		 : all_grades,
				'all_load_port'		 : all_load_port,
				'all_disch_port'	 : all_disch_port,
				'all_grades_json'	 : json.dumps(list(all_grades)),
				'all_load_json'		 : json.dumps(list(all_load_port)),
				'all_disch_json'	 : json.dumps(list(all_disch_port)),
				'ship_list'			 : ship_li,
				'ship_list_details'	 : ship_li,
				'blank'				 : 1,
				'pool_list' 		 : pool_list,
				'voyage_id'				: voyage_header_data['id'],
				'auto_manual_optimum': auto_manual_optimum,
			}

			return render_to_response('data_display/view_edit_ir.html', context)
		else:
			ship_list=models.Ship.objects.all()
			ship_li=[]
			for sh in ship_list:
				ship_li.append({
				#'ship_name'	: sh.ship_name,
				'ship_name' : sh.ship_name,
				'id'		: sh.id,
				'pool_name' : sh.pool.pool_name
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
				'voyage_id'   			: 0,
				'grades_IR' 			: 0,
				'all_grades' 			: 0,
				'all_grades_json' 		: 0,
				'all_load_port'			: 0,
				'all_disch_port'		: 0,
				'all_load_json'			: 0,
				'all_disch_json'		: 0,
				'blank'					: 0,
				'ship_list'				: ship_li,
				'ship_list_details'		: ship_li,
				'pool_list' 			: pool_list,
			}
			return render_to_response('data_display/view_edit_ir.html', context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def set_optimum_plan(request):
	voy_id = request.GET['voy_id']
	voyage = models.Voyage.objects.filter(id=voy_id).first()
	plan_type = request.GET['plan_type']

	auto_manual_ob = models.set_auto_manual.objects.filter(voyage=voyage)
	if len(auto_manual_ob) == 0:
		auto_manual_ob = models.set_auto_manual()
		auto_manual_ob.voyage = voyage
	else:
		auto_manual_ob = auto_manual_ob.first()

	auto_manual_ob.plan_type = plan_type
	auto_manual_ob.save()

	return HttpResponse(json.dumps("done"))

def show_hide_detail_plan(request):
	voy_id = request.GET['voy_id']
	voyage = models.Voyage.objects.filter(id=voy_id).first()
	show_hide = request.GET['show_hide']
	if show_hide == "show":
		voyage.detail_plan = 1
	else:
		voyage.detail_plan = 0
	voyage.save()
	return HttpResponse(json.dumps("done"))

def update_voyage(request):
	voy_id = int(request.GET['voy_id'])
	voy_ob = models.Voyage.objects.filter(id=voy_id).first()
	if voy_ob.parent_voyage != 0 and voy_ob.parent_voyage != None:
		return HttpResponse(json.dumps("Can't make sub voyage of a sub voyage"))

	sub_voy = models.Voyage.objects.filter(parent_voyage=voy_id)

	if len(sub_voy) == 0:
		#Assigns Primary Key automatically
		voy_ob.pk = None
	else:
		#Assigning Pre Existing Primary Key
		voy_ob.pk = sub_voy.first().id
	voy_ob.parent_voyage = voy_id
	voy_ob.voyage_no = voy_ob.voyage_no + " - SV"
	voy_ob.save()

	voy_ir = models.InitialReport.objects.filter(voyage_id = voy_id).order_by('cargo_grade_no')
	sub_voy_ir = models.InitialReport.objects.filter(voyage_id = voy_ob.id).order_by('cargo_grade_no')
	if len(sub_voy_ir)>0:
		models.DHT_tank_wise.objects.filter(cargo=sub_voy_ir).delete()
		sub_voy_ir.delete()

	ir_clone_dict = {}
	for v in voy_ir:
		parent_ir_id = v.id
		v.pk = None
		v.voyage_id = voy_ob.id
		v.save()
		ir_clone_dict[parent_ir_id] = v.id

	print "parent Ir Dic t = ",ir_clone_dict


	disch_date = models.Discharge_date.objects.filter(voyage_id=voy_id).first()
	sub_disch_date = models.Discharge_date.objects.filter(voyage_id=voy_ob.id)
	if len(sub_disch_date) > 0:
		sub_disch_date.delete()
	disch_date.pk = None
	disch_date.voyage_id = voy_ob.id
	disch_date.save()


	dht_head = models.DHT_head.objects.filter(voyage_id=voy_id).order_by('-id').first()
	#Below is original DHT Head ID
	if dht_head is not None:
		dht_head_id = dht_head.id
	else:
		return HttpResponse(json.dumps("Done"))
	dht_tank_wise = models.DHT_tank_wise.objects.filter(dht_head=dht_head_id)
	dht_grade_wise = models.DHT_grade_wise.objects.filter(dht_head=dht_head_id).first()
	dht_robs = models.DHT_ROBS.objects.filter(dht=dht_head_id).first()
	route = models.route.objects.filter(dht=dht_head_id)

	sub_dht_head = models.DHT_head.objects.filter(voyage_id=voy_ob.id).order_by('-id')
	if len(sub_dht_head) > 0 :
		sub_dht_head_id = sub_dht_head.first().id
	else:
		sub_dht_head_id = None
	sub_dht_tank_wise = models.DHT_tank_wise.objects.filter(dht_head=sub_dht_head_id)
	sub_dht_grade_wise = models.DHT_grade_wise.objects.filter(dht_head=sub_dht_head_id)
	sub_dht_robs = models.DHT_ROBS.objects.filter(dht=sub_dht_head_id)
	sub_route = models.route.objects.filter(dht=sub_dht_head_id)

	if len(sub_dht_head) == 0:
		dht_head.pk       = None
	else:
		dht_head.pk = sub_dht_head_id
	dht_head.voyage_id = voy_ob.id
	dht_head.save()

	if len(sub_dht_tank_wise) > 0:
		sub_dht_tank_wise.delete()
	if dht_tank_wise:
		print "Lengthhhh = ",len(dht_tank_wise)
		for d in dht_tank_wise:
			d.pk = None
			d.dht_head_id  = dht_head.id
			d.cargo_id = ir_clone_dict[d.cargo_id]
			d.save()
		print "DHT Tank Saved"
	if len(sub_dht_grade_wise) > 0:
		sub_dht_grade_wise.delete()
	if dht_grade_wise:
		dht_grade_wise.pk       = None
		dht_grade_wise.dht_head_id = dht_head.id
		dht_grade_wise.save()
		print "dht_grade_wise Saved"
	if len(sub_dht_robs) > 0:
		sub_dht_robs.delete()
	if dht_robs:
		dht_robs.pk       = None
		dht_robs.dht_id       = dht_head.id
		dht_robs.save()
		print "dht_robs Saved"
	if len(sub_route) > 0:
		sub_route.delete()
	if route:
		print "Route Length = ",len(route)
		for r in route:
			r.pk       = None
			r.dht_id          = dht_head.id
			r.voyage_id       = voy_ob.id
			r.save()
		print "route Saved",r.id

	print "Voy Ob = ",voy_ob.id
	print "Original DHT ID = ",dht_head_id
	print "Sub DHT Id  = ",dht_head.id
	return HttpResponse(json.dumps("Done"))

def get_vmaster(request):
	if check_user_type.check_valid(request.user):
		voy_id=request.GET['voy_id']
		voyage=models.Voyage.objects.filter(id=voy_id).first()
		client=voyage.ship.pool.client.id
		master=models.Master.objects.filter(client_id=client)
		master_list=[]
		for m in master:
			master_list.append({
				'id'	: 	m.id,
				'name'	:	m.master_name
				})
		return HttpResponse(json.dumps(master_list))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_voyage_manager(request):
	if check_user_type.check_valid(request.user):
		voy_id  = request.GET['voy_id']
		voyage  = models.Voyage.objects.filter(id=voy_id).first()
		client  = voyage.ship.pool.client.id
		vm 	    = models.Voyage_Manager.objects.filter(client_id=client)
		vm_list = []
		for v in vm:
			vm_list.append({
				'id'	: v.id,
				'name'	: v.vm_name,
				})
		return HttpResponse(json.dumps(vm_list))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_pool_details(request):
	if check_user_type.check_valid(request.user):
		voy_id  	= request.GET['voy_id']
		voyage  	= models.Voyage.objects.filter(id=voy_id).first()
		client  	= voyage.ship.pool.client.id
		pl 	    	= models.Ship.objects.filter(ship_name=voyage.ship.ship_name,pool__client__id=client)
		pool_list 	= []
		for v in pl:
			pool_list.append({
				'id'	: v.id,
				'name'	: v.pool.pool_name,
				})
		return HttpResponse(json.dumps(pool_list))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_update_vm(request):
	if check_user_type.check_valid(request.user):
		voy_id  = request.GET['voy_id']
		vm 		= request.GET['vm']
		if vm!=0:
			voyage=models.Voyage.objects.filter(id=voy_id).first()
			voyage.voyage_manager_id=vm
			voyage.save()
			return HttpResponse(json.dumps("done"))
		else:
			return HttpResponse(json.dumps("Error!!!"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_update_pool(request):
	if check_user_type.check_valid(request.user):
		voy_id  = request.GET['voy_id']
		pl 		= request.GET['pool']
		if pl!=0:
			voyage 		 = models.Voyage.objects.filter(id=voy_id).first()
			voyage.ship_id = pl
			voyage.save()
			return HttpResponse(json.dumps("done"))
		else:
			return HttpResponse(json.dumps("Error!!!"))
	else:
		return HttpResponseRedirect('/hb/user_login')



def get_update_vmaster(request):
	if check_user_type.check_valid(request.user):
		voy_id=request.GET['voy_id']
		master=request.GET['master']
		if master!=0:
			voyage=models.Voyage.objects.filter(id=voy_id).first()
			voyage.master_id=master
			voyage.save()
			return HttpResponse(json.dumps("done"))
		else:
			return HttpResponse(json.dumps("Error!!!"))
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
		temp['discharge_temp'] = ir.discharge_temp

	return temp

def find_cargo_grade(cargo):
	try:
		return cargo.cargo_grade.cargo_grade_name, cargo.cargo_grade_no
	except:
		return None, None

def view_dr(request):
	if check_user_type.check_valid(request.user):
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
				'pool_id'                   : voyage.ship.pool.id,
				'ship_id'                   : voyage.ship.id,
				'voyage_id'                 : voyage.id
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
	else:
		return HttpResponseRedirect('/hb/user_login')


def welcome(request):
	if check_user_type.check_valid(request.user):
		current_user = request.user
		return render_to_response('data_display/welcome.html',{'current_user' : current_user })
	else:
		return HttpResponseRedirect('/hb/user_login')

def fo_lsfo_mgo(request):
	if check_user_type.check_valid(request.user):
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
	else:
		return HttpResponseRedirect('/hb/user_login')

def del_voyage(request):
	if check_user_type.check_valid(request.user):
		date   	   = request.GET['date']
		voyage 	   = request.GET['v_id']
		idl_delete = request.GET['idl_delete']
		if idl_delete!='1':
			date=datetime.strptime(date+" 00:00:00", "%Y-%m-%d %H:%M:%S")
			DHT = models.DHT_head.objects.filter(date=date,voyage_id=voyage)
			for dh in DHT:
				dh_tank = models.DHT_tank_wise.objects.filter(dht_head=dh)
				dh_tank.delete()
			DHT.delete()
		else:
			date=datetime.strptime(date+" 00:00:00", "%Y-%m-%d %H:%M:%S")
			DHT = models.DHT_head.objects.filter(date=date,voyage_id=voyage,idl=1)
			for dh in DHT:
				dh_tank = models.DHT_tank_wise.objects.filter(dht_head=dh)
				dh_tank.delete()
			DHT.delete()

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def view_base_dim(request):
	if check_user_type.check_valid(request.user):
		ship_list=models.Ship.objects.all()
		return render_to_response("data_display/view_dimension.html",{'ship_list':ship_list})
	else:
		return HttpResponseRedirect('/hb/user_login')

def find_dim(request):
	if check_user_type.check_valid(request.user):
		#ship_id = int(request.GET['v_id'])
		ship_id = json.loads(request.GET['v_id'])[0]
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
	else:
		return HttpResponseRedirect('/hb/user_login')


def del_chp_voyage(request):
	if check_user_type.check_valid(request.user):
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
	else:
		return HttpResponseRedirect('/hb/user_login')

# def del_gradewise_ir(request):
# 	if check_user_type.check_valid(request.user):
# 		ir_id 		 = request.GET['grade_id']
# 		ir_detail    = models.InitialReport.objects.filter(id=ir_id).first()
# 		voyages      = ir_detail.voyage_id
# 		cargo_id     = ir_detail.id
# 		dht_detail   = models.DHT_head.objects.filter(voyage_id=voyages)
# 		chk_dht_tank = models.DHT_tank_wise.objects.filter(dht_head_id=dht_detail,cargo_id=cargo_id)
# 		chk_dht_tank.delete()
# 		chp_del 	 = models.CargoHeatingPlan.objects.filter(voyage_id=voyages,cargo_id=cargo_id)
# 		chp_del.delete()
# 		ir_detail.delete()
# 		chk_total_grade = models.Voyage.objects.filter(id=voyages).first()
# 		chk_total_grade.total_grades = (chk_total_grade.total_grades-1)
# 		chk_total_grade.save()
# 		return HttpResponse(json.dumps("ok"));
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

def del_gradewise_ir(request):
	if check_user_type.check_valid(request.user):
		ir_id 		 = request.GET['grade_id']
		ir_detail    = models.InitialReport.objects.filter(id=ir_id).first()
		voyages      = ir_detail.voyage_id
		cargo_id     = ir_detail.id
		dht_detail   = models.DHT_head.objects.filter(voyage_id=voyages)
		chk_dht_tank = models.DHT_tank_wise.objects.filter(dht_head_id=dht_detail,cargo_id=cargo_id)
		chk_dht_tank.delete()
		##
		del_tank_wise_appo = models.DHT_tank_wise_appo.objects.filter(cargo_id=cargo_id)
		del_tank_wise_appo.delete()
		##
		del_etherm_chp = models.etherm_chp_export_gradewise.objects.filter(cargo_grade=cargo_id)
		del_etherm_chp.delete()
		#
		del_api_chp = models.api_chp.objects.filter(cargo_id=cargo_id)
		del_api_chp.delete()
		##

		chp_del 	 = models.CargoHeatingPlan.objects.filter(voyage_id=voyages,cargo_id=cargo_id)
		chp_del.delete()
		ir_detail.delete()
		chk_total_grade = models.Voyage.objects.filter(id=voyages).first()
		chk_total_grade.total_grades = (chk_total_grade.total_grades-1)
		chk_total_grade.save()

		return HttpResponse(json.dumps("ok"));
	else:
		return HttpResponseRedirect('/hb/user_login')

def filter(request):
	if check_user_type.check_valid(request.user):
		query   		= "SELECT sh.ship_name,cl.id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.etd_discharge_port,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,vm.vm_name,vg.total_bench,ir.laden_leg_distance,ir.voyage_id from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id order by ir.id"
		cursor 			= connection.cursor()
		cursor.execute(query)
		filters			= cursor.fetchall()
		filter_complete = []
		s_no = 1
		for v in filters:
			filter_complete.append({
				'ship_name' : v[0],
				'voy_no'    : v[4],
				'grade_name': v[5],
				'load_port' : v[6],
				'disch_date': v[10],
				'disch_port': v[8],
				'load_temp' : v[12],
				'trans_temp': v[13],
				'disch_temp': v[14],
				'vm'		: v[17],
				'url'		: "/hb/view_hla/?voy_id="+ str(v[20]),
				's_no'		: s_no,
				'client_nm' : v[2],
				})
			s_no+=1
		context={
			'filter_complete' : filter_complete,
		}

		return render_to_response('data_display/filter.html', context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def chp_start_end_date(request):
	if check_user_type.check_valid(request.user):
		ir_detail 		= models.InitialReport.objects.filter(voyage_id=request.GET['voy_id']).order_by('cargo_grade_no')
		ir_date_detail  = []
		for ir in ir_detail:
			ir_date_detail.append({
				'start'  : str(ir.chp_start_date)[0:10],
				'end'	 : str(ir.chp_end_date)[0:10],
				'cargo'  : ir.cargo_grade.cargo_grade_name,
				'ir_id'  : ir.id,
				})

		return HttpResponse(json.dumps(ir_date_detail))
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def update_chp_start_end_date(request):
	voyID = request.POST['voy_id']
	data  = json.loads(request.POST['data'])
	for x in data:
		st = x['start']
		et = x['end']
		#print '=======',x['start'],'=====',	x['end'],'====',x['ir_id']

		ir_details = models.InitialReport.objects.filter(voyage_id=voyID,id=x['ir_id'])
		for i in ir_details:
			#print '-------',i.cargo_grade_id
			try:
				i.chp_start_date = str(st)+' 00:00:00'
				i.chp_end_date  = str(et)+' 00:00:00'
				i.save()
			except:
				pass

	return HttpResponse(json.dumps('done'))

def port_name(request):
	if check_user_type.check_valid(request.user):
		return render_to_response("port.html",{})
	else:
		return HttpResponseRedirect('/hb/user_login')

def port_distinct_name(request):
	if check_user_type.check_valid(request.user):
		return render_to_response("port2.html",{})
	else:
		return HttpResponseRedirect('/hb/user_login')

def search_port_name(request):
	if check_user_type.check_valid(request.user):
		port_name=request.GET['port_name']
		port_list=models.InitialReport.objects.filter(loading_port__contains=port_name)
		i=0
		port_name_list=[]
		for p in port_list:
			port_name_list.append({
				'port_name'		:	p.loading_port,
				'voyage_id'		:	p.voyage_id,
				'voyage_no'		:	p.voyage.voyage_no,
				'pool_name'		:	p.voyage.ship.pool.pool_name,
				'ship_name'		:	p.voyage.ship.ship_name
				})
			i+=1
		return HttpResponse(json.dumps(port_name_list))
	else:
		return HttpResponseRedirect('/hb/user_login')


def search_distinct_port_name(request):
	if check_user_type.check_valid(request.user):
		port_name=request.GET['port_name']
		port_list=models.Port.objects.all().order_by('port_name')
		i=0
		port_name_list=[]
		for p in port_list:
			port_name_list.append({
				'port_name'		:	p.port_name,
				'voyage_id'		:	p.id,
				'voyage_no'		:	p.lon,
				'pool_name'		:	p.source,
				'ship_name'		:	0
				})
			i+=1
		return HttpResponse(json.dumps(port_name_list))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_port_name(request):
	if check_user_type.check_valid(request.user):
		port_name=request.GET['port_name']
		update_portname=request.GET['update_port']
		port_list=models.InitialReport.objects.filter(loading_port__contains=port_name)
		i=0
		port_name_list=[]
		for p in port_list:
			port=models.InitialReport.objects.filter(id=p.id).first()
			port.loading_port=update_portname
			port.save()
			i+=1
		return HttpResponse(json.dumps(str(i)+" Port Name updated"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def daily_heating(request):
	if check_user_type.check_valid(request.user):
		voyage_id=request.GET['voyage_id']
		dht=models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
		dht_cons_list=[]
		for d in dht:
			try:
				steaming_hours = d.heating_hours
			except:
				steaming_hours = 0.0
			dht_cons_list.append({
			    'vessel_name': d.voyage.ship.ship_name.strip(),
			    'voyage_no'  : d.voyage.voyage_no,
				'id'		 : d.id,
				'date'		 : str(d.date),
				'fo'		 : d.ch_FO,
				'lsfo'	     : d.ch_LSFO,
				'vlsfo'		 : d.ch_vlsfo,
				'ulsfo'      : d.ch_ulsfo,
				'mgo'		 : d.ch_MGO,
				'lsmgo'	     : d.ch_LSMGO,
				'mdo'		 : d.ch_MDO,

				'fo_pck'     : d.power_FO,
				'lsfo_pck'   : d.power_LSFO,
				'vlsfo_pck'  : d.power_vlsfo,
				'ulsfo_pck'  : d.power_ulsfo,
				'mgo_pck'    : d.power_MGO,
				'lsmgo_pck'  : d.power_LSMGO,
				'mdo_pck'    : d.power_LSMDO,
				'total'	     : d.boiler_cargo_heating_foc,
				'air_temp'   : d.air_temp,
				'sea_temp'   : d.sea_temp,
				'heating_hrs': steaming_hours,
				})
		return render_to_response("daily_heating.html",{'dht_cons_list':json.dumps(dht_cons_list)})
	else:
		return HttpResponseRedirect('/hb/user_login')

# @csrf_exempt
# def update_cons(request):
# 	if check_user_type.check_valid(request.user):
# 		cons_data=json.loads(request.POST['cons_data'])
# 		for c in cons_data:
# 			update_dht=models.DHT_head.objects.filter(id=c['id']).first()
# 			update_dht.ch_FO=c['fo']
# 			update_dht.ch_MDO=c['mdo']
# 			update_dht.ch_MGO=c['mgo']
# 			update_dht.ch_LSFO=c['lsfo']
# 			update_dht.ch_LSMGO=c['lsmgo']
# 			update_dht.boiler_cargo_heating_foc=float(c['fo'])+float(c['mdo'])+float(c['mgo'])+float(c['lsfo'])+float(c['lsmgo'])
# 			if c['air_temp']:
# 				update_dht.air_temp=c['air_temp']
# 			if c['sea_temp']:
# 				update_dht.sea_temp=c['sea_temp']
# 			update_dht.save()

# 			cf = models.DHT_ROBS.objects.filter(dht_id=c['id']).first()
# 			try:
# 				cf.cargo_hsfo=c['fo']
# 				cf.cargo_mdo=c['mdo']
# 				cf.cargo_mgo=c['mgo']
# 				cf.cargo_lsfo=c['lsfo']
# 				cf.cargo_lsmgo=c['lsmgo']
# 				cf.save()
# 			except:
# 				pass


# 		return HttpResponse(json.dumps("done"))
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def update_cons(request):
	if check_user_type.check_valid(request.user):
		cons_data=json.loads(request.POST['cons_data'])
		for c in cons_data:
			update_dht 							= models.DHT_head.objects.filter(id=c['id']).first()
			update_dht.ch_FO 					= c['fo']
			update_dht.ch_MDO 					= c['mdo']
			update_dht.ch_MGO 					= c['mgo']
			update_dht.ch_LSFO 					= c['lsfo']
			update_dht.ch_LSMGO 				= c['lsmgo']
			update_dht.ch_vlsfo 				= c['vlsfo']
			update_dht.ch_ulsfo 				= c['ulsfo']


			update_dht.power_FO 				= c['fo_pck']
			update_dht.power_LSFO 				= c['lsfo_pck']
			update_dht.power_vlsfo 				= c['vlsfo_pck']
			update_dht.power_ulsfo 				= c['ulsfo_pck']
			update_dht.power_MGO 				= c['mgo_pck']
			update_dht.power_LSMGO 				= c['lsmgo_pck']
			update_dht.power_LSMDO  			= c['mdo_pck']
			update_dht.heating_hours 			= c['heating_hrs']
			sum_of_power 						= float(c['fo_pck'])+float(c['mdo_pck'])+float(c['mgo_pck'])+float(c['lsfo_pck'])+float(c['lsmgo_pck'])+float(c['ulsfo_pck'])+float(c['vlsfo_pck'])
			sum_of_boiler 						= float(c['fo'])+float(c['mdo'])+float(c['mgo'])+float(c['lsfo'])+float(c['lsmgo'])+float(c['ulsfo'])+float(c['vlsfo'])
			update_dht.ch_total_consumption     = float(sum_of_boiler)
			update_dht.power_total_consumption  = float(sum_of_power)

			#print '=========',c['fo_pck'],'====',c['lsfo_pck'],'===',c['vlsfo_pck'],'====',c['ulsfo_pck'],'====',c['mgo_pck'],'====',c['lsmgo_pck'],'====',c['mdo_pck']

			update_dht.boiler_cargo_heating_foc = float(c['fo'])+float(c['mdo'])+float(c['mgo'])+float(c['lsfo'])+float(c['lsmgo'])+float(c['ulsfo'])+float(c['vlsfo'])+float(c['fo_pck'])+float(c['mdo_pck'])+float(c['mgo_pck'])+float(c['lsfo_pck'])+float(c['lsmgo_pck'])+float(c['ulsfo_pck'])+float(c['vlsfo_pck'])
			if c['air_temp']:
				update_dht.air_temp=c['air_temp']
			if c['sea_temp']:
				update_dht.sea_temp=c['sea_temp']
			update_dht.save()

			cf = models.DHT_ROBS.objects.filter(dht_id=c['id']).first()
			try:
				cf.cargo_hsfo  = c['fo']
				cf.cargo_mdo   = c['mdo']
				cf.cargo_mgo   = c['mgo']
				cf.cargo_lsfo  = c['lsfo']
				cf.cargo_lsmgo = c['lsmgo']
				cf.cargo_vlsfo = c['vlsfo']
				cf.cargo_ulsfo = c['ulsfo']				
				cf.power_hsfo  = c['fo_pck']
				cf.power_lsfo  = c['lsfo_pck']
				cf.power_vlsfo = c['vlsfo_pck']
				cf.power_ulsfo = c['ulsfo_pck']
				cf.power_mgo   = c['mgo_pck']
				cf.power_lsmgo = c['lsmgo_pck']
				cf.power_mdo   = c['mdo_pck']
				cf.save()
			except:
				pass

		return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def delete_apportionment_details(request):
    delete_apportionment = json.loads(request.GET['voyage_id'])
    #check_ir_details 	 = models.InitialReport.objects.filter(voyage_id=delete_apportionment)
    #for ir in check_ir_details:
    dht_head = models.DHT_head.objects.filter(voyage_id=delete_apportionment)
    for dt in dht_head:
        apportion = models.apportionment_export.objects.filter(dht_head_id=dt.id).delete()
    return HttpResponse(json.dumps('done'))

def get_follow_remarks(request):
	dht_id 	  	= request.GET['dht_id']
	remarks 	= request.GET['remarks']
	df 			= dht_id.split(',')
	dhtID 		= df[0]
	update_dht  = models.DHT_head.objects.filter(id=dhtID).first()
	update_dht.follow_remark = remarks
	update_dht.save()
	return HttpResponse(json.dumps('Done'))

	