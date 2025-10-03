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

from django.conf import settings
# from etherm import getWeathernew as sec
sim=simulate.Simulate()
def manual_etherm(request):
	if check_user_type.check_valid(request.user):
		voyage_id 				= request.GET['voyage_id']
		context 				= {}
		context['voyage_id'] 	= voyage_id
		return render_to_response("Comparator/manual_etherm.html", context)
	else:
		return HttpResponseRedirect('/etherm/user_login')

@csrf_exempt
def simulate_plan(request):
	dht_handson   = json.loads(request.GET['dht_handson'])
	sim_row       = json.loads(request.GET['sim_row'])
	full_table 	  = json.loads(request.GET['full_table'])
	id_index   	  = json.loads(request.GET['id_index'])
	voyage        = models.Voyage.objects.filter(id = request.GET['voyage_id']).first()
	sim_row_index = int(request.GET['sim_row_index'])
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
					# inc-=1
					# for k in f['temp'].keys():
					# 	if 'm' in f['temp'][k]:
					# 		f['temp'][k]=str(f['temp'][k])[:-1]
					# 	manual_alter[k.encode('UTF8')]=f['temp'][k]
					# break
		inc+=1
		# else:
		# 	break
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

	import pickle
	filename = 'Data/TempDropTraining/neigh_model.sav'
	neigh = pickle.load(open(filename, 'rb'))
	f = open('Data/TempDropTraining/train_split.json')
	training_data = json.loads(f.read())
	f.close()
	print " Isss ddsds"
# 	if 'neigh_model' in request.session and 'training_data' in request.session:
# 		print "Neigh Model Value ",request.session['neigh_model']
# 		neigh         = request.session['neigh_model']
# 		training_data = request.session['training_data']
# 	else:
# 		print "Assigning Model Value"
# 		request.session['neigh_model'] = 1
# 		filename = settings.PYTH_DIR+'/Data/TempDropTraining/neigh_model.sav'
# 		neigh = pickle.load(open(filename, 'rb'))
# 		f = open(settings.PYTH_DIR+'/Data/TempDropTraining/train_split.json')
# 		training_data = json.loads(f.read())
# 		f.close()
# 		request.session['neigh_model'] = neigh
# 		request.session['training_data'] = training_data

	rows = None

	cargo_grade_wise_rows = {}
	for i, dht_tank in enumerate(dht_tanks):
		temp_drop,rows = simulate_temp_drop(dht_tank=dht_tank, dht_tanks=dht_tanks,neigh=neigh,training_data=training_data)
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
		if dht_tank.cargo:
			cargo_grade_wise_rows[dht_tank.cargo.cargo_grade.cargo_grade_name] = rows

	# print "\n\n\n\n\n\n\n Cargo Grade Wise Rows  = ",(cargo_grade_wise_rows),"\n\n\n\n\n\n"

	gwd = helper.get_grade_wise_details(dht_tanks)
	full_table[sim_row_index+1]['temp']={}

	for ir in sim_row['temp']:
		full_table[sim_row_index+1]['temp'][ir] = round(gwd[int(ir)]['avg_temp'],1)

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
		'full_table'  : full_table,
		'cargo_grade_wise_rows' : cargo_grade_wise_rows
	}

	return HttpResponse(json.dumps(context))

@csrf_exempt
def get_foc(request):
	simul_full_table=json.loads(request.POST['simul_full_table'])
	dhts_list=json.loads(request.POST['dhts_list'])
	print len(dhts_list),len(simul_full_table)
	print dhts_list[0]
	for j in xrange(0,len(dhts_list)):
		for key,value in simul_full_table[j]['temp'].items():
			for dht in dhts_list[j]:
				if str(dht['grade_id'])==key:
					dht['avg_temp']=value
		print "============",simul_full_table[j],"---",dhts_list[j]

	voyage_id=request.POST['voyage_id']
	voyage=models.Voyage.objects.filter(id=voyage_id).first()
	# for d in dhts_list:
	# 	print d
	# 	break
	for i in xrange(0,len(simul_full_table)):
		if i!=0:
			# print '-------------------',i,type(simul_full_table[i]['heating_hours'])
			if float(simul_full_table[i]['heating_hours'])!=0.0:
				print "i--------------------------",i
				foc_sim=simul_foc.Simulate()
				dht1 = make_dht_tanks(dhts_list[i-1],voyage,simul_full_table[i]['date'],simul_full_table[i]['sea_temp'],simul_full_table[i]['air_temp'])
				dht2 = make_dht_tanks(dhts_list[i],voyage,simul_full_table[i-1]['date'],simul_full_table[i-1]['sea_temp'],simul_full_table[i-1]['air_temp'])
				# print dht1,dht2
				foc=foc_sim.simulate_foc(dht1,dht2,simul_full_table[i]['heating_hours'])
				foc=foc[0]
				print "============",foc
				if foc:
					simul_full_table[i]['foc']=round(foc,2)
				else:
					simul_full_table[i]['foc']=0.0
	return HttpResponse(json.dumps(simul_full_table))



def simulate_temp_drop(dht_tank, dht_tanks, neigh,training_data,man_constant = 1.0):
	start_time = time.time()
	if not(dht_tank.quantity > 0):
		return None,None
	hl = hlfw.find_empirical_heatloss(dht_tank, dht_tanks)
	# print("--- %s hlfw chal chuka h ---" % (time.time() - start_time))
	print "hllll",hl
	if not hl:
		return  None,None
	hl = hl[0]
	air_temp = dht_tank.dht_head.air_temp
	sea_temp = dht_tank.dht_head.sea_temp
	ambient = (air_temp + sea_temp) / 2.0
	# if not dht_tank.cargo.cargo_grade.specific_gravity:
	# 	dht_tank.cargo.cargo_grade.specific_gravity=0.9

	# veg_grades=[59,60,61,67,68,69,73,81,92,166,190,191,193,202,203,204,205,206,207,208,232,242,269,270,329,345,348,349,358]
	# if dht_tank.cargo.cargo_grade.id in veg_grades:
	# 	grade_type="veg"
	# else:
	# 	grade_type="non_veg"
	# # print("--- %s constant nikalana chalu hua ---" % (time.time() - start_time))
	# constant=sim.get_constant(dht_tank.avg_temp-ambient,dht_tank.quantity,grade_type)
	# # print("--- %s constant nikal chuka h ---" % (time.time() - start_time))
	# # features = [dht_tank.avg_temp, dht_tank.quantity, ambient,dht_tank.tank.row,dht_tank.cargo.cargo_grade.specific_gravity]
	# # constant = rgt.get_constant(features) * man_constant
	# # constant=0.319


	# # print "------------------------------------------------------------"
	# # print "Tank", dht_tank.tank.tank_name
	# # print "Constant", constant
	# # print "************************************************************"
	# empirical_heat_loss = constant * hl * man_constant
	# sg = helper.find_specific_gravity(dht_tank)
	# sh = helper.find_specific_heat_from_sg(sg, dht_tank.avg_temp)
	# # sh=2.0
	# # print sh,"specific heat",sg,"specific gravity"
	# if sh == None:
	# 	sh = 2.0

	# temp_drop = empirical_heat_loss / dht_tank.quantity / sh
	# print("--- %s sb khtm ---" % (time.time() - start_time))
	sub_features = ['avg_temp', 'air_temp', 'sea_temp', 'quantity', 'tank_volume', 'empirical_loss']
	tank_volume = dht_tank.height * dht_tank.breadth * dht_tank.length

	predict_data = [[dht_tank.avg_temp,air_temp,sea_temp,dht_tank.quantity,tank_volume,hl]]

	temp_drop,rows  = nearestNeighbour.predict_neigh(predict_data,training_data,neigh)
	# print "Mein Chal Gaya",rows
	constant = None
	# print temp_drop,rows
	return temp_drop,rows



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
	col_headers   = ['id','date','Air Temp','Sea Temp']
	columns=[
	 {'data' : 'id'},
	 {'data' : 'date'},
	 {'data' : 'air_temp'},
	 {'data' : 'sea_temp'},
	]
	sim_main_arr = []
	cargo_det    = {}
	for i in xrange(0,total_days):
		sim_row = {}
		sim_row['id']=i+1
		if i==0:
			sim_row['date']=str(MAX_DHT_ID.date)[0:11]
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
			cargo_detail_list = []
			OrderedDict(sorted(cargo_details.items(), key=lambda t: t[0]))
			for key in sorted(cargo_details):
				columns.append({
					'data':'temp.'+str(key)
					})
				col_headers.append(cargo_details[key]['cargo_name'])
				sim_row['temp'][key]=round(cargo_details[key]['avg_temp'],1)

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
	 	{'data':'heating_hours'},
	 	{'data':'foc'},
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

def save_chp_details(request):
	import datetime
	from datetime import timedelta,datetime
	voyage_id  = request.GET['voyage_id']
	models.etherm_chp_export_head.objects.filter(voyage_id=voyage_id).delete()
	models.etherm_chp_export_gradewise.objects.filter(voyage_id=voyage_id).delete()
	sim_data   = json.loads(request.GET['simulation'])
	for f in sim_data:
		try:
			wind_force = f['wind_force']
			wind_dir   = f['wind_dir']
			air_temp 	= f['air_temp']
			sea_temp 	= f['sea_temp']
			date     	= f['date']
			seca        = f['seca']
			foc     	= f['foc']
			hr      	= f['heating_hours']
			head = models.etherm_chp_export_head()
			head.voyage_id 	    = voyage_id
			head.sea_temp  	    = sea_temp
			head.air_temp  	    = air_temp
			head.wind_force     = wind_force
			head.wind_dir       = wind_dir
			head.date 	   	    = date[0:10]
			head.seca           = seca
			head.foc 			= foc
			head.heating_hours  = hr
			head.save()
			if 'temp' in f:
				for key in f['temp'].keys():
					temp 	= f['temp'][key]
					grade 	= models.etherm_chp_export_gradewise()
					grade.chp_head 		 = head
					grade.cargo_grade_id = key
					grade.voyage_id 	 = voyage_id
					grade.temperature    = temp
					grade.save()
		except:
			wind_force = None
			wind_dir   = None
			air_temp   = None
			sea_temp   = None
			date 	   = None

	return HttpResponse(json.dumps('done'))

def export_chp_details(request):
	voy_id  = request.GET['voyage_id']
	i = 6
	j = 1
	voyage 		= models.Voyage.objects.filter(id=voy_id).first()
	select_dir  = os.path.dirname(__file__)
	check_veg 	= models.InitialReport.objects.filter(voyage_id=voy_id).first()
	if check_veg.cargo_grade.tick==1:
		srcfile = select_dir+'/CHP_Deck.xlsx'
	elif check_veg.cargo_grade.tick==None or check_veg.cargo_grade.tick==0:
		srcfile = select_dir+'/CHP_Crude.xlsx'

	file_name 	= voyage.ship.ship_name+"_"+voyage.voyage_no+".xlsx"
	dstroot     = select_dir+'/CHP_Header/'+file_name
	copyfile(srcfile, dstroot)
	my_dir 	    = os.path.dirname(__file__)
	wb 	   	    = load_workbook(my_dir+'/CHP_Header/'+file_name)
	ws     	    = wb.get_sheet_by_name("Sheet5")
	ir_details  = models.InitialReport.objects.filter(voyage_id=voy_id)
	ws.cell('C2').value = voyage.ship.ship_name
	ws.cell('V2').value = voyage.voyage_no
	for ir in ir_details:
		ws.cell('A'+str(i)).value = 'Grade'+str(j)
		ws.cell('C'+str(i)).value = ir.cargo_grade.cargo_grade_name
		ws.cell('E'+str(i)).value = ir.quantity
		ws.cell('G'+str(i)).value = ir.load_temp
		ws.cell('H'+str(i)).value = ir.trans_temp
		ws.cell('I'+str(i)).value = ir.discharge_temp
		ws.cell('J'+str(i)).value = ir.loading_port
		try:
			load_date_etb   		    = str(ir.etb_load_port)[0:10]
 			load_etb_format 		    = datetime.strptime(load_date_etb, "%Y-%m-%d").strftime('%d-%b-%Y')
 			ws.cell('M'+str(i)).value   = load_etb_format
 		except:
 			pass

 		try:
			load_date_etd   		    = str(ir.etd_load_port)[0:10]
 			load_etd_format 		    = datetime.strptime(load_date_etd, "%Y-%m-%d").strftime('%d-%b-%Y')
 			ws.cell('O'+str(i)).value   = load_etd_format
 		except:
 			pass

 		chk = ir.cargo_grade.tick
 		if chk==1:
 			#ws.cell('F4').value 	    = 'Melting Point'
 			ws.cell('F'+str(i)).value 	= ir.melting_point
 		elif chk==None or chk==0:
 			ws.cell('F'+str(i)).value 	= ir.pour_point
 			#ws.cell('F4').value 	    = 'Pour Point'


 		ws.cell('Q'+str(i)).value 		= ir.discharging_port

 		try:
 			disch_date_etd 			    = str(ir.etd_discharge_port)[0:10]
 			etd_disch_date_format 		= datetime.strptime(disch_date_etd, "%Y-%m-%d").strftime('%d-%b-%Y')
 			ws.cell('V'+str(i)).value   = etd_disch_date_format
 		except:
 			pass

 		try:
 			disch_date_eta 			    = str(ir.eta_discharge_port)[0:10]
 			eta_disch_date_format 		= datetime.strptime(disch_date_eta, "%Y-%m-%d").strftime('%d-%b-%Y')
 			ws.cell('T'+str(i)).value   = eta_disch_date_format
 		except:
 			pass
		i=i+1
		j+=1

	x = 19 #ambient
	w = 25 #grade
	z = 42
	zz = 55
	y = 1
	sum_of_qty = 0
	gradewise  = models.etherm_chp_export_head.objects.filter(voyage_id=voy_id).first()
	counter    = models.etherm_chp_export_head.objects.filter(voyage_id=voy_id).count()
	total_loop = 68+counter-1
	for gr in range(68,total_loop+1):
		date 		= gradewise.date+timedelta(days=y-1)
		date 		= str(date)[0:10]
 	 	chg_date 	= datetime.strptime(date, "%Y-%m-%d").strftime('%d/%b')
		ws.cell(unichr(gr)+str(x)).value = chg_date
		ambient  	= models.etherm_chp_export_head.objects.filter(voyage_id=voy_id,date=date)
		voyage 		= models.Voyage.objects.filter(id = voy_id).first()
		ir_sum_qty	= models.InitialReport.objects.filter(voyage = voy_id).aggregate(Sum('quantity'))
		sum_of_qty  = ir_sum_qty['quantity__sum']
		for a in ambient:
			if a.air_temp:
				air_temp = round(a.air_temp,1)
			else:
				air_temp = ''

			if a.sea_temp:
				sea_temp = round(a.sea_temp,1)
			else:
				sea_temp = ''

			if a.wind_force:
				wind_force = round(a.wind_force,1)
			else:
				wind_force = ''

			if a.wind_dir:
				wind_dir = round(a.wind_dir,1)
			else:
				wind_dir = ''

			if a.foc:
				foc = round(a.foc,1)
			else:
				foc = ''

			if a.heating_hours:
				hr = round(a.heating_hours,1)
			else:
				hr = ''

			ws.cell(unichr(gr)+str(x+1)).value  = air_temp
			ws.cell(unichr(gr)+str(x+2)).value  = sea_temp
			ws.cell(unichr(gr)+str(x+3)).value  = wind_force
			ws.cell(unichr(gr)+str(x+4)).value  = wind_dir
			ws.cell(unichr(gr)+str(x+5)).value  = sum_of_qty

			ws.cell(unichr(gr)+str(z+0)).value  = hr
			ws.cell(unichr(gr)+str(zz+0)).value  = foc

			ir_details = models.InitialReport.objects.filter(voyage_id=voy_id)
			t = 0
			for ir in ir_details:
				query 	 = "SELECT temperature FROM heatbank.hb_etherm_chp_export_gradewise WHERE voyage_id='"+str(voy_id)+"' AND chp_head_id='"+str(a.id)+"' GROUP BY cargo_grade_id='"+str(ir.id)+"'"
				cursor   = connection.cursor()
				cursor.execute(query)
				temp_det = cursor.fetchall()
				for i in temp_det:
					ws.cell(unichr(gr)+str(w+t)).value = i[0]
				t+=1
			y+=1

	# VEG   = Melting Point
	# Crude = Pour Point
	######### Create Chart #####################################################################
	# chart  			 = LineChart()
	# chart.type 		 = "col"
	# chart.name 		 = "Arial"
	# chart.top 		 = 0.72
	# chart.left  		 = 28.25
	# chart.width  		 = 39.34
	# chart.height 	 	 = 8.06
	# chart.legend 		 = None
	# chart.title 		 = "Cargo Temperature Curve"
	# chart.y_axis.title = 'Temperature oC'
	# for v in range(25,28):
	# 	data 				= Reference(ws, min_col=4, min_row=v, max_row=v)
		#print '_____________',data
	#chart.add_data(data)
	#chart.set_categories(data)
	#ws.add_chart(chart,"A70")

	####################### Header #########################
	tg 		  = voyage.total_grades
	total_row = 6+tg
	end_row   = 18
	for x in range(total_row, end_row):
		ws.row_dimensions[x].hidden = True
	####################### Grade #########################
	# tg 		  = voyage.total_grades
	# total_row = 25+tg
	# end_row   = 37
	# for x in range(total_row, end_row):
	# 	ws.row_dimensions[x].hidden = True


	obj_array = []
	voyage 	  = models.Voyage.objects.filter(id=voy_id).first()
	ship_name = voyage.ship.ship_name
	voyage_no = voyage.voyage_no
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

def download_export(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	voy_id 	  = request.GET['voy_id']
	voyage 	  = models.Voyage.objects.filter(id=voy_id).first()
	ship_name = voyage.ship.ship_name
	voyage_no = voyage.voyage_no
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