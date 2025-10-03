from django.shortcuts import render,render_to_response,HttpResponse
from etherm import models
from django.template import RequestContext
import json
from hb import models
from etherm import getWeather as gw
from etherm.ethermAI_v2.commons import helper
from etherm.ethermAI_v2.commons import simulate_hlfw as hlfw
from django.views.decorators.csrf import csrf_exempt
import pprint
import etherm.ethermAI_v2.Temp_Drop.Training.train  as rgt
import datetime
from collections import OrderedDict
from etherm.ethermAI_v2.Temp_Drop import simulate
from etherm.ethermAI_v2.FOC import simulate as simul_foc
import time

from collections import OrderedDict

from django.shortcuts import render
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
import decimal
from django.template import RequestContext
import json
from datetime import timedelta,datetime
from django.db import connection
import warnings
from django.db.models import Sum
from datetime import date
import xlsxwriter
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.compat import range
from openpyxl.cell import get_column_letter
import os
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
from openpyxl.drawing.image import Image
from openpyxl.styles import colors
from openpyxl.styles import Font, Color
from openpyxl.styles import colors
from openpyxl import Workbook
from openpyxl.chart import LineChart, Series, Reference
from hb import check_user_type
from openpyxl.drawing.image import Image
from openpyxl.styles import colors
from openpyxl.styles import Font, Color
from openpyxl.styles import colors
from openpyxl import Workbook
from openpyxl.chart import LineChart, Series, Reference
from openpyxl.chart.axis import DateAxis
from openpyxl.chart import BarChart, Series, Reference
import math
from openpyxl.chart.layout import Layout, ManualLayout
import matplotlib.pyplot as plt
from openpyxl.styles import Font, Color

from openpyxl import *
from openpyxl.styles import Style, Font
from openpyxl.styles import PatternFill
from openpyxl.chart import ScatterChart, Reference, Series
from openpyxl.chart.text import RichText

from openpyxl.styles import colors
from openpyxl.styles import Font, Color

from openpyxl.drawing.text import CharacterProperties

# from etherm import getWeathernew as sec
sim=simulate.Simulate()
def manual_etherm(request):
	if check_user_type.check_valid(request.user):
		voyage_id 				= request.GET['voyage_id']
		#context 				= {}
		#context['voyage_id'] 	= voyage_id
		view_log = models.ullage_log.objects.filter(voyage_id=voyage_id)
		check_log = models.ullage_log.objects.filter(voyage_id=voyage_id).count()
		if check_log>=1:
			status = ''
		else:
			status = 'none'

		log = []
		for x in view_log:
			log.append({
				'diff_value'  : x.power_pack,
				'tank_name'   : x.tank,
				'vessel_name' : x.voyage.ship.ship_name,
				'voyage_no'   : x.voyage.voyage_no,
				})
		context={
		'log' 		: log,
		'voyage_id' : voyage_id,
		'status'    : status,
		}

		return render_to_response("Comparator/manual_etherm.html", context)
	else:
		return HttpResponseRedirect('/etherm/user_login')

@csrf_exempt
def simulate_plan(request):
	if check_user_type.check_valid(request.user):
		dht_handson   = json.loads(request.POST['dht_handson'])
		sim_row       = json.loads(request.POST['sim_row'])
		full_table 	  = json.loads(request.POST['full_table'])
		id_index   	  = json.loads(request.POST['id_index'])
		voyage        = models.Voyage.objects.filter(id = request.POST['voyage_id']).first()
		sim_row_index = int(request.POST['sim_row_index'])
		dht_date      = str(sim_row['date'])[0:10]

		if sim_row['air_temp']:
			air_temp = sim_row['air_temp']
		else:
			air_temp=27.0
		if sim_row['sea_temp']:
			sea_temp = sim_row['sea_temp']
		else:
			sea_temp=30.0

		inc = 0
		manual_alter = {}
		altered_rows = {}
		for f in full_table:
			if 'temp' in f:
				for key in f['temp'].keys():
					if f['temp'][key]==0 or 'm' in str(f['temp'][key]):
						altered_rows[inc]=f['temp']						
			inc+=1
			
		if sim_row_index in altered_rows:
			grade_temps = altered_rows[sim_row_index]
			for dhth in dht_handson:
				if str(dhth['grade_id']) in grade_temps:
					if grade_temps[ str(dhth['grade_id']) ] != 0:
						raw_temp = grade_temps[ str(dhth['grade_id']) ]
						if 'm' in str(raw_temp):
							temp=float(str(raw_temp)[:-1])
							full_table[sim_row_index]['temp'][str(dhth['grade_id'])]=temp
						else:
							temp=float(raw_temp)
						dhth['avg_temp'] = temp

		dht_date  = datetime.strptime(dht_date, "%Y-%m-%d")
		dht_tanks = make_dht_tanks(dht_handson, voyage, dht_date,sea_temp,air_temp)
		for i, dht_tank in enumerate(dht_tanks):
			temp_drop,constant = simulate_temp_drop(dht_tank, dht_tanks)
			if temp_drop:
				if sim_row_index+1 in altered_rows:
					grade_temps = altered_rows[sim_row_index+1]
					if str(dht_tank.cargo.id) in grade_temps:
						if grade_temps[str(dht_tank.cargo.id)]==0:
							dht_tank.avg_temp-=temp_drop
						else:
							raw_temp=str(grade_temps[str(dht_tank.cargo.id)])
							if 'm' in raw_temp:
								temp=raw_temp[:-1]
							else:
								temp=raw_temp
							dht_tank.avg_temp=float(temp)
				else:
					dht_tank.avg_temp-= temp_drop
				dht_handson[i]['avg_temp'] = round(float(dht_tank.avg_temp),1)

		gwd = helper.get_grade_wise_details(dht_tanks)
		full_table[sim_row_index+1]['temp']={}
		full_table[sim_row_index+1]['grade_foc']={}
		for ir in sim_row['temp']:
			full_table[sim_row_index+1]['temp'][ir] = round(gwd[int(ir)]['avg_temp'],1)
			full_table[sim_row_index+1]['grade_foc'][ir] = 0.0
		sim_row['id']   = id_index
		sim_row['date'] = str(dht_date+ timedelta(days=1))[0:10]
		date_weather    = models.route_weather.objects.filter(date=sim_row['date'],voyage=voyage).first()
		if date_weather:
			sim_row['air_temp'] = round(date_weather.air_temp,1)
			sim_row['sea_temp'] = round(date_weather.sea_temp,1)
		else:
			sim_row['air_temp'] = 25.0
			sim_row['sea_temp'] = 25.0
		context = {
			'dht_handson' : dht_handson,
			'sim_row' 	  : sim_row,
			'full_table'  : full_table
		}

		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/etherm/user_login')

@csrf_exempt
def get_foc(request):
	if check_user_type.check_valid(request.user):
		simul_full_table = json.loads(request.POST['simul_full_table'])
		dhts_list        = json.loads(request.POST['dhts_list'])
		for j in xrange(0,len(dhts_list)):
			for key,value in simul_full_table[j]['temp'].items():
				for dht in dhts_list[j]:
					if str(dht['grade_id'])==key:
						dht['avg_temp']=value


		voyage_id=request.POST['voyage_id']
		voyage=models.Voyage.objects.filter(id=voyage_id).first()

		#print(simul_full_table)
		for i in xrange(0,len(simul_full_table)):
			if i!=0:
				if float(simul_full_table[i]['heating_hours'])!=0.0:
					foc_sim=simul_foc.Simulate()
					dht1 = make_dht_tanks(dhts_list[i-1],voyage,simul_full_table[i]['date'],simul_full_table[i]['sea_temp'],simul_full_table[i]['air_temp'])
					dht2 = make_dht_tanks(dhts_list[i],voyage,simul_full_table[i-1]['date'],simul_full_table[i-1]['sea_temp'],simul_full_table[i-1]['air_temp'])
					foc  = foc_sim.simulate_foc(dht1,dht2,simul_full_table[i]['heating_hours'])
					x=1
					foc_details = foc[1]
					#print foc_details
					for key,value in foc_details.items():
						if value:
							print key,value['foc']
							simul_full_table[i]['grade_foc'][str(key)]=round(value['foc'],2)
					foc=foc[0]
					if foc:
						simul_full_table[i]['foc']=round(foc,2)
					else:
						simul_full_table[i]['foc']=0.0
		#print simul_full_table
		return HttpResponse(json.dumps(simul_full_table))
	else:
		return HttpResponseRedirect('/etherm/user_login')



def simulate_temp_drop(dht_tank, dht_tanks, man_constant = 1.0):
	start_time = time.time()
	if not(dht_tank.quantity > 0):
		return None,None
	hl = hlfw.find_empirical_heatloss(dht_tank, dht_tanks)
	# print("--- %s hlfw chal chuka h ---" % (time.time() - start_time))
	#print "hllll",hl
	if not hl:
		return  None,None
	hl = hl[0]
	air_temp = dht_tank.dht_head.air_temp
	sea_temp = dht_tank.dht_head.sea_temp
	ambient = (air_temp + sea_temp) / 2.0
	if not dht_tank.cargo.cargo_grade.specific_gravity:
		dht_tank.cargo.cargo_grade.specific_gravity=0.9

	veg_grades=[59,60,61,67,68,69,73,81,92,166,190,191,193,202,203,204,205,206,207,208,232,242,269,270,329,345,348,349,358]
	if dht_tank.cargo.cargo_grade.id in veg_grades:
		grade_type="veg"
	else:
		grade_type="non_veg"
	# print("--- %s constant nikalana chalu hua ---" % (time.time() - start_time))
	constant= sim.get_constant(dht_tank.avg_temp-ambient,dht_tank.quantity,grade_type)
	# print("--- %s constant nikal chuka h ---" % (time.time() - start_time))
	# features = [dht_tank.avg_temp, dht_tank.quantity, ambient,dht_tank.tank.row,dht_tank.cargo.cargo_grade.specific_gravity]
	# constant = rgt.get_constant(features) * man_constant
	# constant=0.319


	#print "---",air_temp,'---',sea_temp,'---',ambient
	
	# print "Constant", constant
	# print "************************************************************"
	empirical_heat_loss = constant * hl * man_constant
	sg = helper.find_specific_gravity(dht_tank)
	sh = helper.find_specific_heat_from_sg(sg, dht_tank.avg_temp)
	# sh=2.0
	# print sh,"specific heat",sg,"specific gravity"
	if sh == None:
		sh = 2.0

	temp_drop = empirical_heat_loss / dht_tank.quantity / sh
	# print("--- %s sb khtm ---" % (time.time() - start_time))
	#print '----',temp_drop,'----',constant,'----',empirical_heat_loss,'---',constant,'==',hl,'---',man_constant
	
	return temp_drop,constant



def make_dht_tanks(dht_handson, voyage, dht_date,manual_sea_temp,manual_air_temp):
	dht_head 		  = models.DHT_head()
	dht_head.voyage   = voyage
	dht_head.date 	  = dht_date
	date_weather 	  = models.route_weather.objects.filter(date=dht_date,voyage=voyage).first()
	air_temp 		  = float(manual_air_temp)
	sea_temp 		  = float(manual_sea_temp)
	dht_head.air_temp = air_temp
	dht_head.sea_temp = sea_temp
	dht_tanks 		  = []

	for dth in dht_handson:
		dht_tank = models.DHT_tank_wise()
		dht_tank.dht_head = dht_head
		ir 	= models.InitialReport.objects.filter(cargo_grade_no = dth['grade_no'], voyage = voyage).first()
		tk 	= models.Tank.objects.filter(tank_name = dth['tank']).first()
		dht_tank.cargo = ir
		if dth['quantity'] != '':
			dht_tank.quantity = float(dth['quantity'])
		if dth['avg_temp'] != '':
			dht_tank.avg_temp = round(float(dth['avg_temp']),1)
		dht_tank.tank = tk
		dht_tank.length=dth['len']
		dht_tank.breadth=dth['width']
		dht_tank.height=dth['high']
		dht_tanks.append(dht_tank)
	return dht_tanks

def get_simulation_format(request):
	if check_user_type.check_valid(request.user):
		voyage_id 	  = request.GET['voyage_id']
		ir_detail 	  = models.InitialReport.objects.filter(voyage=voyage_id).order_by('cargo_grade_no')
		etd_last_port = models.InitialReport.objects.filter(voyage=voyage_id).order_by('-etd_discharge_port').first()
		if etd_last_port.etd_discharge_port:
			etd_last_port = etd_last_port.etd_discharge_port
		voyage_route  = models.route.objects.filter(voyage_id=voyage_id).first()
		MAX_DHT_ID    = models.DHT_head.objects.filter(id=voyage_route.dht_id).first()
		total_days    = (etd_last_port-MAX_DHT_ID.date).days+1
		DHT_tank_wise = models.DHT_tank_wise.objects.filter(dht_head_id=MAX_DHT_ID).order_by('cargo__cargo_grade_no')
		cargo_details = helper.get_grade_wise_details(DHT_tank_wise)
		col_headers   = ['ID','Date','Air Temp','Sea Temp']
		columns=[
		 {'data' : 'id'},
		 {'data' : 'date'},
		 {'data' : 'air_temp'},
		 {'data' : 'sea_temp'},
		]
		sim_main_arr = []
		cargo_det    = {}
		for i in xrange(0,total_days):
			sim_row  = {}
			sim_row['id']=i+1
			if i==0:
				sim_row['date']=str(MAX_DHT_ID.date)[0:11].strip()
				if MAX_DHT_ID.air_temp:
					sim_row['air_temp']=round(MAX_DHT_ID.air_temp,1)
				else:
					sim_row['air_temp']=27.0
				if MAX_DHT_ID.sea_temp:
					sim_row['sea_temp']=round(MAX_DHT_ID.sea_temp,1)
				else:
					sim_row['sea_temp']=30.0
				sim_row['heating_hours']=0.0
				sim_row['foc']=0.0
				sim_row['temp']   = {}
				sim_row['grade_foc']   = {}
				cargo_detail_list = []
				OrderedDict(sorted(cargo_details.items(), key=lambda t: t[0]))
				for key in sorted(cargo_details):
					columns.append({
						'data':'temp.'+str(key)
						})
					col_headers.append(cargo_details[key]['cargo_name'])
					sim_row['temp'][key]=round(cargo_details[key]['avg_temp'],1)
				c=1
				for k in sorted(cargo_details):
					# ir_detailz = models.InitialReport.objects.filter(voyage_id=voyage_id,id=k).first()
					columns.append({
						'data':'grade_foc.'+str(k)
						})
					c+=1
					col_headers.append(cargo_details[k]['cargo_name']+" FOC") #########
					sim_row['grade_foc'][k]=0.0

			else:
				sim_row['date'] = str(MAX_DHT_ID.date+timedelta(days=i))[0:10]
				weather_date    = models.route_weather.objects.filter(voyage_id=voyage_id,date=sim_row['date'])
				weather_all     = models.route_weather.objects.filter(voyage_id=voyage_id)
				sim_row['heating_hours']=0.0
				sim_row['foc']=0.0
				if weather_date:
					sim_row['air_temp'] 	= round(weather_date.first().air_temp,1)
					sim_row['sea_temp'] 	= round(weather_date.first().sea_temp,1)
					sim_row['weather_type'] = 'O'

					if weather_date.first().seca_eca==1:
						sim_row['seca'] = 1
					else:
						sim_row['seca'] = 0


					if weather_date.first().wind_force:
						wind_force = int(round( weather_date.first().wind_force))
					else:
						wind_force =  weather_date.first().wind_force
					if weather_date.first().wind_dir:
						wind_dir = int(round( weather_date.first().wind_dir))
					else:
						wind_dir = weather_date.first().wind_dir
					sim_row['wind_force'] = wind_force
					sim_row['wind_dir']   = wind_dir
				else:
					sim_row['air_temp'] = weather_all[len(weather_all)-1].air_temp
					sim_row['sea_temp'] = weather_all[len(weather_all)-1].sea_temp
					sim_row['weather_type']='C'
					if weather_all[len(weather_all)-1].wind_force:
						wind_force = int(round( weather_all[len(weather_all)-1].wind_force))
					else:
						wind_force = weather_all[len(weather_all)-1].wind_force
					if weather_all[len(weather_all)-1].wind_dir:
						wind_dir = int(round( weather_all[len(weather_all)-1].wind_dir))
					else:
						wind_dir = weather_all[len(weather_all)-1].wind_dir
					sim_row['wind_force'] = wind_force
					sim_row['wind_dir']   = wind_dir
			sim_main_arr.append(sim_row)

		columns.extend([
			{'data' : 'wind_force'},
		 	{'data' : 'wind_dir'},
		 	{'data' : 'heating_hours'},
		 	{'data' : 'foc'},
		 	{'data' : 'weather_type'},
		 	{'data' : 'seca'}
		])

		col_headers.extend([
			'BFT','Dir.','Heating Hours','FOC','Weather type','SECA'
		])

		context={
		'sim_data'    : sim_main_arr,
		'col_headers' : col_headers,
		'columns'     : columns
		}

		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/etherm/user_login')

@csrf_exempt
def save_chp_details(request):
	if check_user_type.check_valid(request.user):
		import datetime
		from datetime import timedelta,datetime
		#voyage_id  = request.POST['voyage_id']
		voyage_id  = json.loads(request.POST['voyage_id'])
		models.etherm_chp_export_head.objects.filter(voyage_id=voyage_id).delete()
		models.etherm_chp_export_gradewise.objects.filter(voyage_id=voyage_id).delete()
		sim_data   = json.loads(request.POST['simulation'])


		for f in sim_data:
			head = models.etherm_chp_export_head()
			# wind_force = f['wind_force']
			# wind_dir   = f['wind_dir']
			# air_temp 	= f['air_temp']
			# sea_temp 	= f['sea_temp']
			#date     	= f['date']
			#seca        = f['seca']
			#foc     	= f['foc']
			#hr      	= f['heating_hours']

			head.voyage_id 	    = voyage_id
			head.sea_temp  	    = f['sea_temp']
			head.air_temp  	    = f['air_temp']
			try:
				head.wind_force = f['wind_force']
			except:
				pass

			try:
				head.wind_dir   = f['wind_dir']
			except:
				pass

			head.date 	   	    = f['date']
			try:
				head.seca       = f['seca']
			except:
				pass

			head.foc 	  		= f['foc']
			head.heating_hours  = f['heating_hours']
			head.save()
# 			if 'temp' in f:
# 				for key in f['temp'].keys():
# 					temp 	= f['temp'][key]
# 					grade 	= models.etherm_chp_export_gradewise()
# 					grade.chp_head 		 = head
# 					grade.cargo_grade_id = key
# 					grade.voyage_id 	 = voyage_id
# 					grade.temperature    = temp
# 					grade.save()
			try:
				if 'temp' in f:
					for key in f['temp'].keys():
						temp 	= f['temp'][key]
						grade 	= models.etherm_chp_export_gradewise()
						grade.chp_head 		 = head
						grade.cargo_grade_id = key
						grade.voyage_id 	 = voyage_id
						if temp=='':
							tm = 0
						else:
							tm = temp
						grade.temperature    = tm
						grade.foc = f['grade_foc'][key]
						#print '=====',temp
						grade.save()
			except:
				pass

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/etherm/user_login')

@csrf_exempt
def export_chp_details(request):
	if check_user_type.check_valid(request.user):
		from openpyxl.chart import (
			ScatterChart,
			Reference,
			Series,
		)
		voy_id  =  request.POST['voyage_id']
		types 	=  json.loads(request.POST['type'])
		chp_type = json.loads(request.POST['chp_type'])
		i = 6
		j = 1
		voyage 		= models.Voyage.objects.filter(id=voy_id).first()
		select_dir  = os.path.dirname(__file__)
		check_veg 	= models.InitialReport.objects.filter(voyage_id=voy_id).first()
		if types=='VEG':
			srcfile = select_dir+'/CHP_Deck.xlsx'
		if types=='Crude':
			srcfile = select_dir+'/CHP_Crude.xlsx'

		date2 = datetime.now().date()
		chp_date2 = date2.strftime('%d %b')

		if chp_type=="0":
			ch = '(Update_'+str(chp_date2)+')_eTherm'
			file_name = str(voyage.ship.ship_name)+"_"+str(voyage.voyage_no)+""+str(ch)+".xlsx"
		else:
			file_name 	= voyage.ship.ship_name+"_"+voyage.voyage_no+".xlsx"


		#file_name 	= voyage.ship.ship_name+"_"+voyage.voyage_no+".xlsx"
		dstroot     = select_dir+'/CHP_Header/'+file_name
		copyfile(srcfile, dstroot)
		my_dir 	    = os.path.dirname(__file__)
		wb 	   	    = load_workbook(my_dir+'/CHP_Header/'+file_name)
		if types=='VEG':
			ws     	    = wb.get_sheet_by_name("Deck")
		if types=='Crude':
			ws     	    = wb.get_sheet_by_name("Heating Coils")
		ir_details  = models.InitialReport.objects.filter(voyage_id=voy_id)
		ws.cell('C2').value = voyage.ship.ship_name

		date = datetime.now().date()
		chp_date = date.strftime('%d %b')
		if chp_type!="0":
			ws.cell('A1').value = 'PRACTICAL CARGO HEATING PLAN'+'( Update '+ str(chp_date) + ')'
		else:
			ws.cell('A1').value = 'PRACTICAL CARGO HEATING PLAN'

		if types=='VEG':
			ws.cell('V2').value = voyage.voyage_no
		if types=='Crude':
			ws.cell('AA2').value = voyage.voyage_no
		for ir in ir_details:
			ws.cell('A'+str(i)).value = 'Grade'+str(j)
			ws.cell('C'+str(i)).value = ir.cargo_grade.cargo_grade_name
			ws.cell('E'+str(i)).value = ir.quantity
			if types=='Crude':
				ws.cell('I'+str(i)).value = ir.load_temp
				ws.cell('K'+str(i)).value = ir.trans_temp
				ws.cell('M'+str(i)).value = ir.discharge_temp
				ws.cell('O'+str(i)).value = ir.loading_port
			if types=='VEG':
				ws.cell('G'+str(i)).value = ir.load_temp
				ws.cell('H'+str(i)).value = ir.trans_temp
				ws.cell('I'+str(i)).value = ir.discharge_temp
				ws.cell('J'+str(i)).value = ir.loading_port
			try:
				#load_date_etb   		    = str(ir.etb_load_port)[0:10]
				#load_etb_format 		    = datetime.strptime(load_date_etb, "%Y-%m-%d").strftime('%d-%b-%Y')
				load_etb_format 		    = ir.etb_load_port.strftime("%d/%b/%y %H:%M")
				if types=='Crude':
					ws.cell('R'+str(i)).value   = load_etb_format
				if types=='VEG':
					ws.cell('M'+str(i)).value   = load_etb_format
			except:
				pass

			try:
			#load_date_etd   		    = str(ir.etd_load_port)[0:10]
				#load_etd_format 		    = datetime.strptime(load_date_etd, "%Y-%m-%d").strftime('%d-%b-%Y')
				load_etd_format 		    = ir.etd_load_port.strftime("%d/%b/%y %H:%M")
				if types=='Crude':
					ws.cell('T'+str(i)).value   = load_etd_format
				if types=='VEG':
					ws.cell('O'+str(i)).value   = load_etd_format
			except:
				pass


			if types=='VEG':
				ws.cell('F'+str(i)).value 	= ir.melting_point
			if types=='Crude':
				ws.cell('G'+str(i)).value 	= ir.pour_point

			if types=='VEG':
				ws.cell('Q'+str(i)).value 		= ir.discharging_port
			if types=='Crude':
				ws.cell('V'+str(i)).value 		= ir.discharging_port
			try:
				#disch_date_etd 			    = str(ir.etd_discharge_port)[0:10]
				#etd_disch_date_format 		= datetime.strptime(disch_date_etd, "%Y-%m-%d").strftime('%d-%b-%Y')
				etd_disch_date_format 		    = ir.etd_discharge_port.strftime("%d/%b/%y %H:%M")
				if types=='VEG':
					ws.cell('V'+str(i)).value   = etd_disch_date_format
				if types=='Crude':
					ws.cell('AA'+str(i)).value   = etd_disch_date_format
			except:
				pass

			try:
				#disch_date_eta 			    = str(ir.eta_discharge_port)[0:10]
				#eta_disch_date_format 		= datetime.strptime(disch_date_eta, "%Y-%m-%d").strftime('%d-%b-%Y')
				eta_disch_date_format 		= ir.eta_discharge_port.strftime("%d/%b/%y %H:%M")
				if types=='VEG':
					ws.cell('T'+str(i)).value   = eta_disch_date_format
				if types=='Crude':
					ws.cell('Y'+str(i)).value   = eta_disch_date_format
			except:
				pass
			i=i+1
			j+=1


		if types=='Crude':
			x 	   = 25 #ambient
			w 	   = 31 #grade
			z 	   = 55
			zz 	   = 56
			gr_hr  = 49
			gr_foc = 55
			dt_col = 26
		if types=='VEG':
			x      = 25 #ambient
			w      = 31 #grade
			z      = 54
			zz     = 74
			gr_hr  = 49
			gr_foc = 55

		y  = 1
		bb = 1
		sum_of_qty = 0
		gradewise  = models.etherm_chp_export_head.objects.filter(voyage_id=voy_id).first()
		counter    = models.etherm_chp_export_head.objects.filter(voyage_id=voy_id).count()

		max_temp   = models.etherm_chp_export_gradewise.objects.filter(voyage_id=voy_id).order_by('-temperature').first()
		min_temp   = models.etherm_chp_export_gradewise.objects.filter(voyage_id=voy_id).order_by('temperature').first()

		# max_hr   = models.etherm_chp_export_head.objects.filter(voyage_id=voy_id).order_by('-heating_hours').first()
		# min_hr   = models.etherm_chp_export_head.objects.filter(voyage_id=voy_id).order_by('heating_hours').first()

		total_loop = 68+counter-1

		#pinkfill = PatternFill(fill_type=None,start_color='F2DCDB',end_color='F2DCDB')

		for gr in range(68,total_loop+1):
			date 		= gradewise.date+timedelta(days=y-1)
			date 		= str(date)[0:10]
			chg_date 	= datetime.strptime(date, "%Y-%m-%d").strftime('%d-%b')

			ws.cell(column=y+3, row=x, value=chg_date)
			ambient  	= models.etherm_chp_export_head.objects.filter(voyage_id=voy_id,date=date)
			voyage 		= models.Voyage.objects.filter(id = voy_id).first()
			ir_sum_qty	= models.InitialReport.objects.filter(voyage = voy_id).aggregate(Sum('quantity'))
			sum_of_qty  = ir_sum_qty['quantity__sum']
			for a in ambient:
				if a.air_temp:
					air_temp = round(a.air_temp,0)
				else:
					air_temp = ''

				if a.sea_temp:
					sea_temp = round(a.sea_temp,0)
				else:
					sea_temp = ''

				if a.wind_force:
					wind_force = round(a.wind_force,0)
				else:
					wind_force = ''

				if a.wind_dir:
					wind_dir = round(a.wind_dir,0)
				else:
					wind_dir = ''

				if a.foc:
					focx = round(a.foc,1)
				else:
					focx = ''

				if a.heating_hours:
					hr = round(a.heating_hours,1)
				else:
					hr = ''

				whiteFill = PatternFill(fgColor='F2F2F2', bgColor='F2F2F2', fill_type='solid')

				ws.cell(column=y+3, row=x+1, value=air_temp)
				ws.cell(column=y+3, row=x+2, value=sea_temp)
				ws.cell(column=y+3, row=x+3, value=wind_force)
				ws.cell(column=y+3, row=x+4, value=wind_dir)
				ws.cell(column=y+3, row=x+5, value=sum_of_qty)

				if hr!='':
					ws.cell(column=y+3, row=z+0).fill = whiteFill
					#ws.cell(column=y+3, row=x).fill   = whiteFill
					ws.cell(column=y+3, row=x+1).fill = whiteFill
					ws.cell(column=y+3, row=x+2).fill = whiteFill
					ws.cell(column=y+3, row=x+3).fill = whiteFill
					ws.cell(column=y+3, row=x+4).fill = whiteFill
					ws.cell(column=y+3, row=x+5).fill = whiteFill
					ws.cell(column=y+3, row=zz).fill  = whiteFill


				ws.cell(column=y+3, row=z+0, value=hr)
				ws.cell(column=y+3, row=zz+0, value=focx)
				voy_details = models.Voyage.objects.filter(id=voy_id).first()
				t = 0

				for i in range(0,voy_details.total_grades):
					chp_details  = models.etherm_chp_export_gradewise.objects.filter(voyage_id=voy_id,chp_head_id=a.id).order_by('cargo_grade_id')
					try:
						if hr!='':
							ws.cell(column=y+3, row=w+i).fill      = whiteFill
							ws.cell(column=y+3, row=gr_hr+i).fill  = whiteFill
							ws.cell(column=y+3, row=gr_foc+i).fill = whiteFill
							ws.cell(column=y+3, row=dt_col+i).fill = whiteFill


						ws.cell(column=y+3, row=w+i, value=chp_details[i].temperature)
						ws.cell(column=y+3, row=gr_foc+i, value=chp_details[i].foc)
					except:
						#ws.cell(column=y+3, row=w+i, value='')
						ws.cell(column=y+3, row=w+i, value=chp_details[i].temperature)
						ws.cell(column=y+3, row=gr_foc+i, value=chp_details[i].foc)
					t+=1
				y+=1



		# VEG   = Melting Point
		# Crude = Pour Point


		######### Create Chart #####################################################################
		from openpyxl import Workbook
		from openpyxl.chart import Reference, Series, LineChart, BarChart
		from openpyxl.chart.text import RichText
		from openpyxl.drawing.text import Paragraph, ParagraphProperties, CharacterProperties, Font


		#ft = Font(name='Calibri',bold = True,italic = False,vertAlign = None,underline = 'none',strike = False,color = 'FF000000')

		chart  				= LineChart()
		chart.type 			= "line"
		chart.name 			= "Arial"
		chart.top 			= 0.72
		chart.left  		= 28.25
		chart.width 		= 32.34
		chart.height 		= 8.06
		chart.title 		= "Cargo Temperature Curve"
		chart.y_axis.title 	= 'Temperature oC'

# 		font_test           = Font(typeface='Arial')
# 		cp = CharacterProperties(latin=font_test,b=True)
# 		chart.y_axis.textProperties = RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=cp), endParaRPr=cp)])
# 		chart.x_axis.textProperties = RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=cp), endParaRPr=cp)])

		try:
			chart.y_axis.scaling.min = int(min_temp.temperature)
		except:
			chart.y_axis.scaling.max = int(max_temp.temperature)



		chart1  			= BarChart()
		chart1.type 		= "col"
		chart1.name 		= "Arial"
		chart1.top 			= 0.72
		chart1.left  		= 28.25
		chart1.width 		= 32.34
		chart1.height 		= 8.06
		chart1.legend 		= None
		chart1.title 		= "FO Consumption Chart"
		chart1.y_axis.title = 'FO Consumption (MT)'

		chart1.y_axis.scaling.min = 0
		chart1.y_axis.scaling.max = 18

# 		font_test = Font(typeface='Arial')
# 		cp = CharacterProperties(latin=font_test,b=True)
# 		chart1.y_axis.textProperties = RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=cp), endParaRPr=cp)])
# 		chart1.x_axis.textProperties = RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=cp), endParaRPr=cp)])

		for q in range(0,i+1):
			data  = Reference(ws, min_col = 3, min_row = 31+q, max_col = counter+3, max_row = 31+q)
			data1 = Reference(ws, min_col = 4, min_row = 25, max_col = counter+3, max_row = 25)
			chart.series.append(Series(data,title_from_data=True))
			chart.set_categories(data1)

			s1 = chart.series[q]
			s1.marker.symbol = "triangle"
			s1.marker.graphicalProperties.solidFill = "FF0000" # Marker filling
			s1.marker.graphicalProperties.line.solidFill = "FF0000" # Marker outline


			##################### FO Consumptions
			if types=='VEG':
				data2 = Reference(ws, min_col = 3, min_row = 55+q, max_col = counter+3, max_row = 55+q)
			if types=='Crude':
				data2 = Reference(ws, min_col = 4, min_row = 56+q, max_col = counter+3, max_row = 56+q)

			data3 = Reference(ws, min_col = 4, min_row = 25, max_col = counter+3, max_row = 25)
			chart1.series.append(Series(data2, title_from_data=False))
			#chart1.add_data(data2)
			chart1.set_categories(data3)

			##################### Heating hours
			chart2  				  = BarChart()
			chart2.type 			  = "col"
			chart2.name 			  = "Arial"
			chart2.top 				  = 0.72
			chart2.left  			  = 28.25
			chart2.width 			  = 32.34
			chart2.height 			  = 8.06
			chart2.legend 			  = None
			chart2.title 			  = "Heating Hours Chart"
			chart2.y_axis.title 	  = 'Heating Hours'

			chart2.y_axis.scaling.min = 0
			chart2.y_axis.scaling.max = 24

			chart2.y_axis.minorUnit = 6
			chart2.y_axis.majorUnit = 6

# 			font_test = Font(typeface='Arial')
# 			cp = CharacterProperties(latin=font_test,b=True)
# 			chart2.y_axis.textProperties = RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=cp), endParaRPr=cp)])
# 			chart2.x_axis.textProperties = RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=cp), endParaRPr=cp)])


			if types=='VEG':
				data4 = Reference(ws, min_col = 3, min_row = 54, max_col = counter+3, max_row = 54)
			if types=='Crude':
				data4 = Reference(ws, min_col = 3, min_row = 55, max_col = counter+3, max_row = 55)
			data5 = Reference(ws, min_col = 4, min_row = 25, max_col = counter+3, max_row = 25)
			chart2.series.append(Series(data4, title_from_data=True))
			#chart2.add_data(data4)
			chart2.set_categories(data5)
		ws.add_chart(chart,"A101")
		ws.add_chart(chart1,"A120")
		ws.add_chart(chart2,"A140")


		####################### Header #########################
		tg 		  = voyage.total_grades
		total_row = 9+tg
		end_row   = 24
		for x in range(total_row, end_row):
			ws.row_dimensions[x].hidden = True
		####################### Grade #########################
		tg 		  = voyage.total_grades
		total_row = 33+tg
		end_row   = 49
		for x in range(total_row, end_row):
			ws.row_dimensions[x].hidden = True

		tg 		  = voyage.total_grades
		total_row = 58+tg
		end_row   = 74
		for x in range(total_row, end_row):
			ws.row_dimensions[x].hidden = True

		tg 		  = voyage.total_grades
		total_row = 79+tg
		end_row   = 95
		for x in range(total_row, end_row):
			ws.row_dimensions[x].hidden = True


		obj_array = []
		voyage 	  = models.Voyage.objects.filter(id=voy_id).first()
		ship_name = voyage.ship.ship_name
		voyage_no = voyage.voyage_no

		if chp_type!="0":
			date1 = datetime.now().date()
			chp_date1 = date1.strftime('%d %b')
			ch = '(Update '+str(chp_date1)+')_eTherm'
			file_name = str(voyage.ship.ship_name)+"_"+str(voyage.voyage_no)+""+str(ch)+".xlsx"
		else:
			file_name = voyage.ship.ship_name+"_"+voyage.voyage_no+".xlsx"


		my_dir 	 	   = os.path.dirname(__file__)
		location 	   = (my_dir+'/CHP_Header/'+file_name)
		filename 	   = (my_dir+'/CHP_Header/'+file_name)
		download_name  = file_name
		obj_array.append({
			'location'  : location,
			'file_name' : file_name,
			})
		wb.save(my_dir+'/CHP_Header/'+file_name)
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/etherm/user_login')

def download_export(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	voy_id 	  = request.GET['voy_id']
	chp_type  = json.loads(request.GET['chp_type'])

	voyage 	  = models.Voyage.objects.filter(id=voy_id).first()
	ship_name = voyage.ship.ship_name
	voyage_no = voyage.voyage_no

	if chp_type!="0":
		date1 = datetime.now().date()
		chp_date1 = date1.strftime('%d %b')
		ch = '(Update '+str(chp_date1)+')_eTherm'
		file_name = str(voyage.ship.ship_name)+"_"+str(voyage.voyage_no)+""+str(ch)+".xlsx"
	else:
		file_name = voyage.ship.ship_name+"_"+voyage.voyage_no+".xlsx"

	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= (my_dir+'/CHP_Header/'+file_name)
	filename 	   					= (my_dir+'/CHP_Header/'+file_name)
	download_name  					= file_name
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response