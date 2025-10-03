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
from django.db.models import Avg
from django.views.decorators.csrf import csrf_exempt
from hb import validate_foc as vf
from hb import daily_benchmark
from openpyxl.drawing.image import Image
from hb import check_user_type
from hb import prorate_engine
from collections import Counter
from itertools import groupby
import base64
from hb import json_serializer
import numpy as np
#####################################################################################
warnings.filterwarnings("ignore")

def encode_data(request):


	return render_to_response("data_display/encode_data.html")

@csrf_exempt
def get_mail_uid(request):
	if request.method == "POST":
		encoded_data = request.POST["encoded_data"]
	try:
		decoded_data = json.loads(base64.b64decode(encoded_data))
		try:
			ship_name    = decoded_data['dh_vname']
			voyage_nox   = decoded_data['dh_voy_num']
		except:
			ship_name    = decoded_data['vessel_name']
			voyage_nox   = decoded_data['voyage_no']

		cargo_list   = models.Cargo_Grade.objects.all().order_by('cargo_grade_name')
		cargo_arr    = []
		load_array   = []
		#voyage_details = models.Voyage.objects.filter(ship__ship_name=ship_name,voyage_no=voyage_nox).order_by('-id').first()
		#print '------------',voyage_details
		for c in cargo_list:
			cargo_arr.append({
				'value' : str(c.id),
				'name'  : c.cargo_grade_name.strip(),
				})

		loading_details  = models.Port.objects.all().order_by('port_name')
		l_list = []
		for lp in loading_details:
			try:
				port_namel = lp.port_name.split('/')
				split_port = port_namel[0]
				port_name  = split_port.split(',')
				if port_name[0]	not in l_list:
					l_list.append(port_name[0])
			except:
				xport_name = ''
		for p in l_list:
			load_array.append({
				'port_name' : p.strip()
				})


		return prepare_handson_data(decoded_data,encoded_data,cargo_arr,load_array)
	except Exception, e:
		res= {"decoded_status":False,"error_msg":str(e)}
		return HttpResponse(json.dumps(res), content_type="Application/JSON")



def prepare_handson_data(decoded_data,encoded_data,cargo_arr,load_array,email_message=None):
 	colHeaders  = {}
	columns     = {}
	context     = {"decoded_data":decoded_data,"colHeaders":colHeaders,"columns":columns,"cargo_list" : json.dumps(cargo_arr),"load_array" : json.dumps(load_array)}
 	dht_tanker  = [{"tank":"Tank"},{"cargo_qty":"Cargo Qty"},{"cargo_id":"Cargo ID"},{"grade_name":"Grade"},{"remote_top":"Remote Top"},{"remote_mid":"Remote Mid"},{"remote_bottom":"Remote Bottom"},{"manual_top":"Manual Top"},{"manual_mid":"Manual Mid"},{"manual_bottom":"Manual Bottom"}]
 	header_key  = "dht"

 	#print '==========',load_array

	# loading_details  = models.Port.objects.all().order_by('port_name')
	# l_list = []
	# for lp in loading_details:
	# 	try:
	# 		port_namel = lp.port_name.split('/')
	# 		split_port = port_namel[0]
	# 		port_name  = split_port.split(',')
	# 		if port_name[0]	not in l_list:
	# 			l_list.append(port_name[0])
	# 	except:
	# 		xport_name = ''
	# for p in l_list:
	# 	load_array.append({
	# 		'port_name' : p.strip()
	# 		})
	#print '------------------r',decoded_data["dh_vname"]

 	try:
	 	vessel_name = decoded_data["dh_vname"]
	 	voyage_no   = decoded_data["dh_voy_num"]
	 	tank_array  = decoded_data['tank_list']
	except:
		vessel_name = decoded_data["vessel_name"]
		voyage_no   = decoded_data["voyage_no"]
		tank_array  = ''

 	header_mapping   = {
		"dht":
		{
			'tank_array'  : tank_array,
		},
	}
	#print("dht = ",header_mapping["dht"]["tank_array"])
	for key,value in header_mapping[header_key].items():
		all_columns=[]
		all_header =[]

		for i in header_mapping[header_key][key]:
		 	for k,v in i.items():
		  			all_columns.append({
		  				"data":k
		  				})
		  			all_header.append(v)
		  			#print '--------',all_header

		colHeaders[key] = all_header
		columns[key] 	= all_columns

 	return HttpResponse(json.dumps(context,default = json_serializer.json_serial))


@csrf_exempt
def mirror_submit_ir(request):
	ship_name 			= request.POST['ship_name']
	voy_no 				= request.POST['voyage_no']
	heating_coils 		= request.POST['heating_coils']
	deck_details 		= request.POST['deck_details']
	max_cargo_temp 		= request.POST['max_cargo_temp']
	max_period 			= request.POST['max_period']
	remarks_for_ir 		= request.POST['remarks_for_ir']
	str_cargo_heating 	= request.POST['str_cargo_heating']
	grades_data 		= json.loads(request.POST['grades_data'])
	total_grade 		= request.POST['total_grade']
	#print '=======',grades_data
	tag 				= ''
	Qry  				= "SELECT id FROM hb_ship WHERE ship_name='"+str(ship_name)+"' group by ship_name"
	cursor  			= connection.cursor()
	cursor.execute(Qry)
	get_ship_details  	= cursor.fetchone()[0]
	voyage 				= models.Voyage.objects.filter(ship__ship_name=ship_name,voyage_no=voy_no).order_by('id').count()

	if voyage==0:
		tag 					 = 'done'
		voyage 					 = models.Voyage()
		voyage.ship_id 			 = get_ship_details
		voyage.voyage_manager_id = ''
		voyage.master_id 		 = ''
		voyage.voyage_no         = voy_no
		try:
			voyage.heating_instruction = ''
		except:
			voyage.heating_instruction = None
		voyage.cost_clause 		= None
		voyage.total_grades 	= len(grades_data['grade_name'])
		voyage.heating_system 	= models.Ship.objects.filter( id = get_ship_details)[0].medium_of_heating
		voyage.bp_formula 		= 0
		voyage.save()

		for i in xrange(0, len(grades_data['grade_name'])):
			ir 						= models.InitialReport()
			ir.voyage 				= voyage
		 	cargo_details 			= models.Cargo_Grade.objects.filter(cargo_grade_name=grades_data['grade_name'][i]).first()
		 	ir.cargo_grade_id 		= cargo_details.id
		 	voyage_id 	    		= voyage.id

			try:
				update_voyage 			= models.Voyage.objects.filter(id=voyage_id).first()
				update_voyage.no_of_day = max_period
				update_voyage.max_temp 	= max_cargo_temp
				update_voyage.save()
			except:
				pass

			#======================================================================================================================
			loading_details 	 = models.Port.objects.filter(port_name=grades_data['loading_port'][i]).first()
			disch_port_details 	 = models.Port.objects.filter(port_name=grades_data['para_discharge_name'][i]).first()

			ir.load_port_id   	 = loading_details.id
			try:
				ir.discharge_port_id = disch_port_details.id
			except:
				ir.discharge_port_id = None

			try:
				eta_load_arr 	 = datetime.strptime(str(grades_data['eta_load_port'][i]),"%m/%d/%Y").strftime('%Y-%m-%d')
				eta_load_time 	 = str(eta_load_arr)+' '+str(grades_data['etd_load_times'][i])
				ir.etb_load_port = eta_load_time
			except:
				ir.etb_load_port = None

			try:
				etd_load_arr 	 		 = datetime.strptime(str(grades_data['date_etd_load_port'][i]),"%m/%d/%Y").strftime('%Y-%m-%d')
				etd_load_time 	 		 = str(etd_load_arr)+' '+str(grades_data['etd_load_times'][i])
				ir.etd_load_port 		 = etd_load_time
				ir.default_etd_load_port = etd_load_time
			except:
				ir.etd_load_port 		 = None
				ir.default_etd_load_port = None

			try:
				eta_disch_arr 	 		= datetime.strptime(str(grades_data['date_ir_eta_disch_port'][i]),"%m/%d/%Y").strftime('%Y-%m-%d')
				eta_disch_time 	 		= str(eta_disch_arr)+' '+str(grades_data['eta_disch_times'][i])
				ir.eta_discharge_port 	= eta_disch_time
			except:
				ir.eta_discharge_port   = None

			try:
				etd_disch_arr 	 		= datetime.strptime(str(grades_data['date_ir_etd_disch_port'][i]),"%m/%d/%Y").strftime('%Y-%m-%d')
				etd_disch_time 	 		= str(etd_disch_arr)+' '+str(grades_data['etd_disch_times'][i])
				ir.etd_discharge_port 	= etd_disch_time
			except:
				ir.etd_discharge_port   = None

			load_port_name = models.Port.objects.filter(id=loading_details.id)#grades_data['loading_port'][i]
			for v in load_port_name:
			 	ir.loading_port = v.port_name

			discharge_port_name = models.Port.objects.filter(id=disch_port_details.id)#grades_data['loading_port'][i]
			for c in discharge_port_name:
			 	ir.discharging_port = c.port_name

			if grades_data['param_qty'][i] != '':
				ir.quantity 				= grades_data['param_qty'][i]
				ir.quantity_txt 			= grades_data['param_qty'][i]
			if grades_data['param_load_temp'][i] != '':
				ir.load_temp 				= grades_data['param_load_temp'][i]
				ir.load_temp_txt 			= grades_data['param_load_temp'][i]
				ir.load_temp_for_maintain 	= grades_data['param_disch_temp'][i]
			if grades_data['param_disch_temp'][i] != '':
				ir.discharge_temp 			= grades_data['param_disch_temp'][i]
				ir.discharge_temp_txt 		= grades_data['param_disch_temp'][i]
				ir.discharge_temp_pv  		= grades_data['param_disch_temp'][i]
				ir.disch_temp_for_maintain 	= grades_data['param_disch_temp'][i]
			if grades_data['param_trans_temp'][i] != '':
			 	ir.trans_temp 				= grades_data['param_trans_temp'][i]
			 	ir.trans_temp_for_maintain 	= grades_data['param_trans_temp'][i]
			ir.cargo_grade_no = (i+1)
			if grades_data['param_distance'][i] != '':
				ir.laden_leg_distance = grades_data['param_distance'][i]

			if grades_data['param_cloud'][i] != '':
				ir.cloud_point 		= grades_data['param_cloud'][i]
			if grades_data['param_api'][i] != '':
				ir.api 				= grades_data['param_api'][i]
			if grades_data['param_sg'][i] != '':
				ir.specific_gravity = grades_data['param_sg'][i]
			if grades_data['param_flash'][i] != '':
				ir.flash_point 		= grades_data['param_flash'][i]
			if grades_data['param_pour'][i] != '':
				ir.pour_point 		= grades_data['param_pour'][i]
			if grades_data['param_melting'][i] != '':
				ir.melting_point 	= grades_data['param_melting'][i]
			ir.save()

		ir = models.InitialReport.objects.filter(voyage=voyage_id).order_by('-etd_discharge_port').first()
		if ir:
			check_date = models.Discharge_date.objects.filter(voyage_id=voyage_id).count()
			if check_date>0:
				naya_date_hai 					= models.Discharge_date.objects.filter(voyage_id=voyage_id).first()
				max_discharge_date 				= ir.etd_discharge_port
				naya_date_hai.voyage_id 		= voyage_id
				naya_date_hai.max_etd_discharge = max_discharge_date
				naya_date_hai.save()
			else:
				naya_date_hai 					= models.Discharge_date()
				max_discharge_date 				= ir.etd_discharge_port
				naya_date_hai.voyage_id 		= voyage_id
				naya_date_hai.max_etd_discharge = max_discharge_date
				naya_date_hai.save()

			max_voyage 					 = models.Voyage.objects.filter(id=voyage_id).first()
			max_voyage.max_etd_discharge = max_discharge_date
			max_voyage.save()
	else:
		tag = 'already'

	update_voyage = models.Voyage.objects.filter(ship__ship_name=ship_name,voyage_no=voy_no,total_grades=total_grade).order_by('-id').first()
	x = 1
	for t in xrange(0, len(grades_data['grade_name'])):
		loading_details 				= models.Port.objects.filter(port_name=grades_data['loading_port'][t]).first()
		disch_port_details 				= models.Port.objects.filter(port_name=grades_data['para_discharge_name'][t]).first()
		ir_details 						= models.InitialReport.objects.filter(voyage_id=update_voyage,cargo_grade_no=x).first()
		try:
			ir_details.discharge_port_id 	= disch_port_details.id
		except:
			pass

		try:
			ir_details.load_port_id   		= loading_details.id
		except:
			pass

		try:
			try:
				eta_load_arr 	 		 	= datetime.strptime(str(grades_data['eta_load_port'][t]),"%m/%d/%Y").strftime('%Y-%m-%d')
				eta_load_time 	 		 	= str(eta_load_arr)+' '+str(grades_data['etd_load_times'][t])
				ir_details.etb_load_port 	= eta_load_time
			except:
				ir_details.etb_load_port 	= None
		except:
			pass


		try:
			try:
				etd_load_arr 	 				 = datetime.strptime(str(grades_data['date_etd_load_port'][t]),"%m/%d/%Y").strftime('%Y-%m-%d')
				etd_load_time 	 				 = str(etd_load_arr)+' '+str(grades_data['etd_load_times'][t])
				ir_details.etd_load_port 		 = etd_load_time
				ir_details.default_etd_load_port = etd_load_time
			except:
				ir_details.etd_load_port 		 = None
				ir_details.default_etd_load_port = None
		except:
			pass

		try:
			try:
				eta_disch_arr 	 				= datetime.strptime(str(grades_data['date_ir_eta_disch_port'][t]),"%m/%d/%Y").strftime('%Y-%m-%d')
				eta_disch_time 	 				= str(eta_disch_arr)+' '+str(grades_data['eta_disch_times'][t])
				ir_details.eta_discharge_port 	= eta_disch_time
			except:
				ir_details.eta_discharge_port   = None
		except:
			pass

		try:
			try:
				etd_disch_arr 	 				= datetime.strptime(str(grades_data['date_ir_etd_disch_port'][t]),"%m/%d/%Y").strftime('%Y-%m-%d')
				etd_disch_time 	 				= str(etd_disch_arr)+' '+str(grades_data['etd_disch_times'][t])
				ir_details.etd_discharge_port 	= etd_disch_time
			except:
				ir_details.etd_discharge_port   = None
		except:
			pass


		try:
			load_port_name = models.Port.objects.filter(id=loading_details.id)#grades_data['loading_port'][i]
			for v in load_port_name:
				ir_details.loading_port = v.port_name
		except:
			pass

		try:
			discharge_port_name = models.Port.objects.filter(id=disch_port_details.id)#grades_data['loading_port'][i]
			for c in discharge_port_name:
				ir_details.discharging_port = c.port_name
		except:
			pass

		try:
			if grades_data['param_qty'][t] != '':
				ir_details.quantity 				= grades_data['param_qty'][t]
				ir_details.quantity_txt 			= grades_data['param_qty'][t]
			if grades_data['param_load_temp'][t] != '':
				ir_details.load_temp 				= grades_data['param_load_temp'][t]
				ir_details.load_temp_txt 			= grades_data['param_load_temp'][t]
				ir_details.load_temp_for_maintain 	= grades_data['param_disch_temp'][t]
			if grades_data['param_disch_temp'][t] != '':
				ir_details.discharge_temp 			= grades_data['param_disch_temp'][t]
				ir_details.discharge_temp_txt 		= grades_data['param_disch_temp'][t]
				ir_details.discharge_temp_pv  		= grades_data['param_disch_temp'][t]
				ir_details.disch_temp_for_maintain 	= grades_data['param_disch_temp'][t]
			if grades_data['param_trans_temp'][t] != '':
			 	ir_details.trans_temp 				= grades_data['param_trans_temp'][t]
			 	ir_details.trans_temp_for_maintain 	= grades_data['param_trans_temp'][t]
			ir_details.cargo_grade_no = (t+1)
			if grades_data['param_distance'][t] != '':
				ir_details.laden_leg_distance = grades_data['param_distance'][t]

			if grades_data['param_cloud'][t] != '':
				ir_details.cloud_point 		= grades_data['param_cloud'][t]
			if grades_data['param_api'][t] != '':
				ir_details.api 				= grades_data['param_api'][t]
			if grades_data['param_sg'][t] != '':
				ir_details.specific_gravity = grades_data['param_sg'][t]
			if grades_data['param_flash'][t] != '':
				ir_details.flash_point 		= grades_data['param_flash'][t]
			if grades_data['param_pour'][t] != '':
				ir_details.pour_point 		= grades_data['param_pour'][t]
			if grades_data['param_melting'][t] != '':
				ir_details.melting_point 	= grades_data['param_melting'][t]
			ir_details.save()
		except:
			pass
		x+=1


	get_voyage_number = models.Voyage.objects.filter(ship__ship_name=ship_name,voyage_no=voy_no).order_by('-id').first()
	extra_grade       = request.POST['total_grade']
	if extra_grade!=get_voyage_number.total_grades:
		for a in xrange(0, len(grades_data['grade_name'])):
			extra_ir = ''
			check_ir_details = models.InitialReport.objects.filter(cargo_grade_no=str(a+1),voyage_id=get_voyage_number).count()
	 		if check_ir_details==0:
	 			extra_ir   = models.InitialReport()

			 	cargo_details 					= models.Cargo_Grade.objects.filter(cargo_grade_name=grades_data['grade_name'][a]).first()
			 	extra_ir.cargo_grade_id 		= cargo_details.id

				extra_ir.voyage_id 				= str(get_voyage_number)
				loading_details 				= models.Port.objects.filter(port_name=grades_data['loading_port'][a]).first()
				disch_port_details 				= models.Port.objects.filter(port_name=grades_data['para_discharge_name'][a]).first()
				extra_ir.discharge_port_id 		= disch_port_details.id
				extra_ir.load_port_id   		= loading_details.id
				try:
					eta_load_arr 	 		 	= datetime.strptime(str(grades_data['eta_load_port'][a]),"%m/%d/%Y").strftime('%Y-%m-%d')
					eta_load_time 	 		 	= str(eta_load_arr)+' '+str(grades_data['etd_load_times'][a])
					extra_ir.etb_load_port 		= eta_load_time
				except:
					extra_ir.etb_load_port 	= None

				try:
					etd_load_arr 	 				 = datetime.strptime(str(grades_data['date_etd_load_port'][a]),"%m/%d/%Y").strftime('%Y-%m-%d')
					etd_load_time 	 				 = str(etd_load_arr)+' '+str(grades_data['etd_load_times'][a])
					extra_ir.etd_load_port 		 	 = etd_load_time
					extra_ir.default_etd_load_port 	 = etd_load_time
				except:
					extra_ir.etd_load_port 		 	= None
					extra_ir.default_etd_load_port  = None

				try:
					eta_disch_arr 	 				= datetime.strptime(str(grades_data['date_ir_eta_disch_port'][a]),"%m/%d/%Y").strftime('%Y-%m-%d')
					eta_disch_time 	 				= str(eta_disch_arr)+' '+str(grades_data['eta_disch_times'][a])
					extra_ir.eta_discharge_port 	= eta_disch_time
				except:
					extra_ir.eta_discharge_port     = None

				try:
					etd_disch_arr 	 				= datetime.strptime(str(grades_data['date_ir_etd_disch_port'][a]),"%m/%d/%Y").strftime('%Y-%m-%d')
					etd_disch_time 	 				= str(etd_disch_arr)+' '+str(grades_data['etd_disch_times'][a])
					extra_ir.etd_discharge_port 	= etd_disch_time
				except:
					extra_ir.etd_discharge_port     = None

				load_port_name = models.Port.objects.filter(id=loading_details.id)#grades_data['loading_port'][i]
				for v in load_port_name:
					extra_ir.loading_port = v.port_name

				discharge_port_name = models.Port.objects.filter(id=disch_port_details.id)#grades_data['loading_port'][i]
				for c in discharge_port_name:
					extra_ir.discharging_port = c.port_name

				if grades_data['param_qty'][a] != '':
					extra_ir.quantity 				= grades_data['param_qty'][a]
					extra_ir.quantity_txt 			= grades_data['param_qty'][a]
				if grades_data['param_load_temp'][a] != '':
					extra_ir.load_temp 				= grades_data['param_load_temp'][a]
					extra_ir.load_temp_txt 			= grades_data['param_load_temp'][a]
					extra_ir.load_temp_for_maintain 	= grades_data['param_disch_temp'][a]
				if grades_data['param_disch_temp'][a] != '':
					extra_ir.discharge_temp 			= grades_data['param_disch_temp'][a]
					extra_ir.discharge_temp_txt 		= grades_data['param_disch_temp'][a]
					extra_ir.discharge_temp_pv  		= grades_data['param_disch_temp'][a]
					extra_ir.disch_temp_for_maintain 	= grades_data['param_disch_temp'][a]
				if grades_data['param_trans_temp'][a] != '':
				 	extra_ir.trans_temp 				= grades_data['param_trans_temp'][a]
				 	extra_ir.trans_temp_for_maintain 	= grades_data['param_trans_temp'][a]
				extra_ir.cargo_grade_no = (a+1)
				if grades_data['param_distance'][a] != '':
					extra_ir.laden_leg_distance = grades_data['param_distance'][a]

				if grades_data['param_cloud'][a] != '':
					extra_ir.cloud_point 		= grades_data['param_cloud'][a]
				if grades_data['param_api'][a] != '':
					extra_ir.api 				= grades_data['param_api'][a]
				if grades_data['param_sg'][a] != '':
					extra_ir.specific_gravity = grades_data['param_sg'][a]
				if grades_data['param_flash'][a] != '':
					extra_ir.flash_point 		= grades_data['param_flash'][a]
				if grades_data['param_pour'][a] != '':
					extra_ir.pour_point 		= grades_data['param_pour'][a]
				if grades_data['param_melting'][a] != '':
					extra_ir.melting_point 	= grades_data['param_melting'][a]
				extra_ir.save()
	voyage_grades				= models.Voyage.objects.filter(ship__ship_name=ship_name,voyage_no=voy_no).order_by('-id').first()
	voyage_grades.total_grades  = extra_grade
	voyage_grades.save()
	return HttpResponse(json.dumps(tag))


@csrf_exempt
def mirror_submit_dht(request):
	hsfo_rob    		= 0.0
	lsfo_rob    		= 0.0
	lsmgo_rob   		= 0.0
	mgo_rob    			= 0.0
	lsmdo_rob    		= 0.0
	vlsfo_rob    		= 0.0
	ulsfo_rob    		= 0.0
	hsfo_me    			= 0.0
	lsfo_me    			= 0.0
	lsmgo_me    		= 0.0
	mgo_me    			= 0.0
	lsmdo_me    		= 0.0
	vlsfo_me    		= 0.0
	ulsfo_me    		= 0.0
	hsfo_ae    			= 0.0
	lsfo_ae    			= 0.0
	lsmgo_ae    		= 0.0
	mgo_ae    			= 0.0
	lsmdo_ae    		= 0.0
	vlsfo_ae    		= 0.0
	ulsfo_ae    		= 0.0
	hsfo_others   		= 0.0
	lsfo_others    		= 0.0
	lsmgo_others    	= 0.0
	mgo_others    		= 0.0
	lsmdo_others    	= 0.0
	vlsfo_others    	= 0.0
	ulsfo_others    	= 0.0
	boiler_other_hsfo   = 0.0
	boiler_other_lsfo   = 0.0
	boiler_other_lsmgo  = 0.0
	boiler_other_mgo    = 0.0
	boiler_other_lsmdo  = 0.0
	boiler_other_vlsfo  = 0.0
	boiler_other_ulsfo  = 0.0
	power_hsfo    		= 0.0
	power_lsfo    		= 0.0
	power_lsmgo    		= 0.0
	power_mgo    		= 0.0
	power_lsmdo    		= 0.0
	power_vlsfo    		= 0.0
	power_ulsfo    		= 0.0

	dhte_date 	   		= request.POST['dh_date']
	vess_name      		= request.POST['vessel_namex']
	voy_no 		   		= request.POST['voyage_nox']
	boil_non_cargo      = request.POST['boil_non_cargo']
	me_ae_cons       	= request.POST['me_ae_cons']
	carg_heat       	= request.POST['carg_heat']
	dht_sea_temp       	= request.POST['dht_sea_temp']
	dht_air_temp       	= request.POST['dht_air_temp']
	#dht_douglas       	= request.POST['dht_douglas']
	dht_wind_dir       	= request.POST['dht_wind_dir']
	dht_wind_force      = request.POST['dht_wind_force']
	dht_wind_dir       	= request.POST['dht_wind_dir']
	deck_wet       		= request.POST['deck_wet']
	fo_rob       		= request.POST['fo_rob']
	deck_cond       	= request.POST['deck_cond']
	deck_steam       	= request.POST['deck_steam']
	dht_lon       		= request.POST['dht_lat']
	dht_lat       		= request.POST['dht_lon']
	avg_vess_speed      = request.POST['avg_vess_speed']
	deck_steam_press    = request.POST['deck_steam_press']
	dht_next_port       = request.POST['dht_next_port']
	dht_port_eta_date   = request.POST['dht_port_eta_date']
	dht_port_etd_date   = request.POST['dht_port_etd_date']
	dht_remarks       	= request.POST['dht_remarks']

	hsfo_rob       		= request.POST['hsfo_rob']
	lsfo_rob  			= request.POST['lsfo_rob']
	vlsfo_rob  			= request.POST['vlsfo_rob']
	ulsfo_rob  			= request.POST['ulsfo_rob']
	mgo_rob  			= request.POST['mgo_rob']
	lsmgo_rob  			= request.POST['lsmgo_rob']
	lsmdo_rob  			= request.POST['rob_lsmdo']

	hsfo_ae  			= request.POST['hsfo_ae']
	lsfo_ae  			= request.POST['lsfo_ae']
	vlsfo_ae  			= request.POST['vlsfo_ae']
	ulsfo_ae  			= request.POST['ulsfo_ae']
	mgo_ae  			= request.POST['mgo_ae']
	lsmgo_ae  			= request.POST['lsmgo_ae']
	lsmdo_ae  			= request.POST['ae_lsmdo']

	hsfo_me  			= request.POST['hsfo_me']
	lsfo_me  			= request.POST['lsfo_me']
	vlsfo_me  			= request.POST['vlsfo_me']
	ulsfo_me  			= request.POST['ulsfo_me']
	mgo_me  			= request.POST['mgo_me']
	lsmgo_me  			= request.POST['lsmgo_me']
	lsmdo_me  			= request.POST['me_lsmdo']

	hsfo_others  		= request.POST['hsfo_others']
	lsfo_others  		= request.POST['lsfo_others']
	vlsfo_others  		= request.POST['vlsfo_others']
	ulsfo_others  		= request.POST['ulsfo_others']
	mgo_others  		= request.POST['mgo_others']
	lsmgo_others  		= request.POST['lsmgo_others']
	lsmdo_others  		= request.POST['others_lsmdo']

	boiler_other_hsfo   = request.POST['boiler_other_hsfo']
	boiler_other_lsfo   = request.POST['boiler_other_lsfo']
	boiler_other_vlsfo  = request.POST['boiler_other_vlsfo']
	boiler_other_ulsfo  = request.POST['boiler_other_ulsfo']
	boiler_other_mgo    = request.POST['boiler_other_mgo']
	boiler_other_lsmgo  = request.POST['boiler_other_lsmgo']
	boiler_other_lsmdo  = request.POST['boiler_other_lsmdo']

	power_hsfo   		= request.POST['power_hsfo']
	power_lsfo   		= request.POST['power_lsfo']
	power_vlsfo   		= request.POST['power_vlsfo']
	power_ulsfo   		= request.POST['power_ulsfo']
	power_mgo   		= request.POST['power_mgo']
	power_lsmgo   		= request.POST['power_lsmgo']
	power_lsmdo   		= request.POST['power_lsmdo']

	cargo_hsfo  = request.POST['cargo_hsfo']
	cargo_lsfo  = request.POST['cargo_lsfo']
	cargo_mgo   = request.POST['cargo_mgo']
	cargo_lsmgo = request.POST['cargo_lsmgo']
	cargo_vlsfo = request.POST['cargo_vlsfo']
	cargo_ulsfo = request.POST['cargo_ulsfo']


	try:
		fo_cons = float(cargo_hsfo) + float(cargo_lsfo) + float(cargo_mgo) + float(cargo_lsmgo) + float(cargo_vlsfo) + float(cargo_ulsfo)
	except:
		fo_cons = 0.0

	dht_date       		= datetime.strptime(str(dhte_date),"%m/%d/%Y").strftime('%Y-%m-%d')

	voyage      		= models.Voyage.objects.filter(ship__ship_name=vess_name,voyage_no=voy_no).first()
	dht_temp_list  		= json.loads(request.POST['dht_temp_details'])
	voyage_id 			= voyage
	tot_gradex 			= max(dht_temp_list['cargo_id'])

	dht_ID 	= models.DHT_head.objects.filter(voyage_id=voyage_id,date=dht_date).first()
	if dht_ID==None:
		dht_ID  = models.DHT_head()
		msg = 'ok'
	else:
		dht_ID = models.DHT_head.objects.filter(voyage_id=voyage_id,date=dht_date).first()
		msg = 'already'

	plan 	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).count()
	if plan>0:
		voyage_id 	= voyage_id
		#ship 		= voyage.ship.id
		#voyage 	= models.Voyage.objects.filter(id = voyage_id).first()
		CHK_Date	= models.DHT_head.objects.filter(voyage_id= voyage_id,date=dht_date).count()
		Tanks       = models.DHT_tank_wise.objects.filter(dht_head_id=dht_ID).count()
	else:
		if dht_date =='':
			return HttpResponse(json.dumps("Please Select DHT Date!!!... Kripya Date daalne ke poorva hi button dabaye..."))

		voyage_id 	= voyage
		#ship 		= voyage.ship.id
		CHK_Date	= models.DHT_head.objects.filter(voyage_id= voyage_id,date=dht_date).count()
		Tanks       = models.DHT_tank_wise.objects.filter(dht_head_id=dht_ID).count()
		if CHK_Date>0:
			dht_ID = models.DHT_head.objects.filter(voyage_id= voyage_id,date=dht_date).first()
			msg = 'already'
		else:
			dht_ID = models.DHT_head()
			msg = 'done'


	try:
		dht_eta_date 	 = datetime.strptime(str(dht_port_eta_date),"%m/%d/%Y").strftime('%Y-%m-%d')
		dht_port_dates 	 = str(dht_eta_date)
	except:
		dht_eta_date     = None
		dht_port_dates   = None


	get_voyage_id      					= models.Voyage.objects.filter(ship__ship_name=vess_name,voyage_no=voy_no).first()
	dht_ID.voyage_id 					= int(get_voyage_id.id)
	dht_ID.date 						= str(dht_date)
	dht_ID.boiler_cargo_heating_foc 	= fo_cons
	dht_ID.boiler_non_cargo_heating_foc = boil_non_cargo
	dht_ID.foc_me_aux 					= me_ae_cons
	dht_ID.fo_rob 						= fo_rob
	dht_ID.steam_pressure_dm 			= deck_steam_press
	dht_ID.condensate_temp_dm 			= deck_cond
	dht_ID.steam_temp_dm 				= deck_steam
	dht_ID.port_next 					= dht_next_port
	dht_ID.next_port_txt				= dht_next_port
	#dht_ID.eta_next_port 				= str(dht_port_dates)
	dht_ID.heating_hours 				= carg_heat
	dht_ID.air_temp 					= dht_air_temp
	dht_ID.sea_temp 					= dht_sea_temp
	dht_ID.wind_force 					= dht_wind_force
	try:
		dht_ID.deck_wetness 			= deck_wet
	except:
		dht_ID.deck_wetness 			= 0

	dht_ID.wind_direction 				= dht_wind_dir
	dht_ID.lat 							= dht_lon
	dht_ID.lon 							= dht_lat
	dht_ID.vessel_speed 				= avg_vess_speed
	dht_ID.ch_FO 						= request.POST['cargo_hsfo']  #hsfo_rob
	dht_ID.ch_LSFO 						= request.POST['cargo_lsfo']  #lsfo_rob
	dht_ID.ch_MGO 						= request.POST['cargo_mgo']  #mgo_rob
	dht_ID.ch_LSMGO 					= request.POST['cargo_lsmgo']  #lsmgo_rob
	dht_ID.ch_vlsfo 					= request.POST['cargo_vlsfo']  #vlsfo_rob
	dht_ID.ch_ulsfo 					= request.POST['cargo_ulsfo'] #ulsfo_rob
	dht_ID.ch_total_consumption 		= fo_cons
	#dht_ID.eta_next_port_txt 			= str(dht_port_dates)
	dht_ID.remark 						= str(dht_remarks)
	dht_ID.power_FO 					= power_hsfo
	dht_ID.power_MGO 					= power_mgo
	dht_ID.power_LSMGO 					= power_lsmgo
	dht_ID.power_LSMDO 					= power_lsmdo
	dht_ID.power_LSFO 					= power_lsfo
	dht_ID.power_vlsfo 					= power_vlsfo
	dht_ID.power_ulsfo 					= power_ulsfo
	dht_ID.idl 							= 0
	dht_ID.blank_dht 					= None


	try:
		power_total_consumption  = float(power_hsfo) + float(power_mgo) + float(power_lsmgo) + float(power_lsmdo) + float(power_lsfo) + float(power_vlsfo) + float(power_ulsfo)
	except:
		power_total_consumption  = 0.0
	dht_ID.power_total_consumption 	 = power_total_consumption
	dht_ID.save()


	tot_tank 	= get_voyage_id.ship.num_of_tanks
	tank_qty 	= dht_temp_list['qtyz']
	tank_nm 	= dht_temp_list['tank_name']
	cargoID  	= dht_temp_list['cargo_id']
	rem_topc 	= dht_temp_list['rem_top']
	rem_midc  	= dht_temp_list['rem_mid']
	rem_botc  	= dht_temp_list['rem_bot']
	mn_topc    	= dht_temp_list['man_top']
	mn_middlec 	= dht_temp_list['man_mid']
	mn_bottomc 	= dht_temp_list['man_bot']
	cond_tempc 	= dht_temp_list['cond_temp']
	grade_name  = dht_temp_list['grade_name']


	for x in range(0,tot_tank):
	 	try:
	 		tak 			= models.Tank.objects.filter(tank_name=tank_nm[x]).first()
			check_tank_wise = models.DHT_tank_wise.objects.filter(dht_head_id=dht_ID,tank_id=tak.id).count()
			if check_tank_wise>0:
				t = models.DHT_tank_wise.objects.filter(dht_head_id=dht_ID,tank_id=tak.id).first()
			else:
				t = models.DHT_tank_wise()

			rt1 = rem_topc[x]
			rt2 = rem_midc[x]
			rt3 = rem_botc[x]
			mt1 = mn_topc[x]
			mt2 = mn_middlec[x]
			mt3 = mn_bottomc[x]
			sum_of_temp = float(rt1)+float(rt2)+float(rt3)+float(mt1)+float(mt2)+float(mt3)
			a 			= [float(rt1),float(rt2),float(rt3),float(mt1),float(mt2),float(mt3)]
			avg_length	= [i for i in a if i !=0]
			avg 		= len(avg_length)
			avg_temp 	= float(sum_of_temp)/int(avg)
			car_id     	= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=cargoID[x]).first()

			t.tank_id   	  = tak.id
			t.quantity  	  = tank_qty[x]
			t.cargo_id 		  = car_id.id
			#print '--------------------------',car_id
			t.rt_top    	  = float(rem_topc[x])
			t.rt_middle 	  = float(rem_midc[x])
			t.rt_bottom 	  = float(rem_botc[x])
			t.mn_top    	  = float(mn_topc[x])
			t.mn_middle 	  = float(mn_middlec[x])
			t.mn_bottom 	  = float(mn_bottomc[x])
			t.condensate_temp = float(cond_tempc[x])
			t.dht_head_id     = int(dht_ID.id)
			t.apportionment   = 1
			t.raise_temp 	  = None
			t.remote 		  = 0
			t.manual 		  = 0
			t.avg_temp 		  = avg_temp
			t.save()
		except:
			t.quantity  	  = 0.0
			t.rt_top    	  = 0.0
			#t.dht_head_id     = 0.0 #int(dht_ID.id)
			t.quantity  	  = 0.0
			#t.avg_temp 	  = 0.0

		check_dht_rob = models.DHT_ROBS.objects.filter(dht_id=dht_ID.id).count()
		if check_dht_rob>0:
			dht_rob = models.DHT_ROBS.objects.filter(dht_id=dht_ID.id).first()
		else:
			dht_rob = models.DHT_ROBS()

		dht_rob.rob_hsfo 	 			= hsfo_rob
		dht_rob.rob_lsfo 	 			= lsfo_rob
		dht_rob.rob_lsmgo 	 			= lsmgo_rob
		dht_rob.rob_mgo 	 			= mgo_rob
		dht_rob.rob_mdo 	 			= lsmdo_rob
		dht_rob.rob_vlsfo 	 			= vlsfo_rob
		dht_rob.rob_ulsfo 	 			= ulsfo_rob

		dht_rob.me_hsfo   	 			= hsfo_me
		dht_rob.me_lsfo		 			= lsfo_me
		dht_rob.me_lsmgo	 			= lsmgo_me
		dht_rob.me_mgo		 			= mgo_me
		dht_rob.me_mdo		 			= lsmdo_me
		dht_rob.me_vlsfo	 			= vlsfo_me
		dht_rob.me_ulsfo	 			= ulsfo_me

		dht_rob.ae_hsfo 	 			= hsfo_ae
		dht_rob.ae_lsfo 	 			= lsfo_ae
		dht_rob.ae_lsmgo 	 			= lsmgo_ae
		dht_rob.ae_mgo 		 			= mgo_ae
		dht_rob.ae_mdo 		 			= lsmdo_ae
		dht_rob.ae_vlsfo 	 			= vlsfo_ae
		dht_rob.ae_ulsfo 	 			= ulsfo_ae

		dht_rob.other_hsfo    			= hsfo_others
		dht_rob.other_lsfo    			= lsfo_others
		dht_rob.other_lsmgo   			= lsmgo_others
		dht_rob.other_mgo     			= mgo_others
		dht_rob.other_mdo     			= lsmdo_others
		dht_rob.other_vlsfo   			= vlsfo_others
		dht_rob.other_ulsfo   			= ulsfo_others

		dht_rob.tank_hsfo 	  			= 0.0#hsfo_tank
		dht_rob.tank_lsfo 	  			= 0.0#lsfo_tank
		dht_rob.tank_lsmgo 	  			= 0.0#lsmgo_tank
		dht_rob.tank_mgo 	  			= 0.0#mgo_tank
		dht_rob.tank_mdo 	  			= 0.0#lsmdo_tank
		dht_rob.tank_vlsfo 	  			= 0.0#vlsfo_tank
		dht_rob.tank_ulsfo 	  			= 0.0#ulsfo_tank

		dht_rob.blst_hsfo  	  			= 0.0 #hsfo_blst
		dht_rob.blst_lsfo  	  			= 0.0 #lsfo_blst
		dht_rob.blst_lsmgo    			= 0.0 #lsmgo_blst
		dht_rob.blst_mgo  	  			= 0.0 #mgo_blst
		dht_rob.blst_mdo  	  			= 0.0 #lsmdo_blst
		dht_rob.blst_vlsfo    			= 0.0 #vlsfo_blst
		dht_rob.blst_ulsfo    			= 0.0 #ulsfo_blst

		# dht_rob.cargo_hsfo    			= hsfo_me #hsfo_cargo
		# dht_rob.cargo_lsfo    			= lsfo_me #lsfo_cargo
		# dht_rob.cargo_lsmgo   			= lsmgo_me #lsmgo_cargo
		# dht_rob.cargo_mgo     			= mgo_me #mgo_cargo
		# dht_rob.cargo_mdo     			= lsmdo_me #lsmdo_cargo
		# dht_rob.cargo_vlsfo   			= vlsfo_me #vlsfo_cargo
		# dht_rob.cargo_ulsfo   			= ulsfo_me #ulsfo_cargo

		dht_rob.cargo_hsfo    			= request.POST['cargo_hsfo']
		dht_rob.cargo_lsfo 				= request.POST['cargo_lsfo']
		dht_rob.cargo_vlsfo 			= request.POST['cargo_vlsfo']
		dht_rob.cargo_ulsfo 			= request.POST['cargo_ulsfo']
		dht_rob.cargo_mgo 				= request.POST['cargo_mgo']
		dht_rob.cargo_lsmgo 			= request.POST['cargo_lsmgo']
		dht_rob.cargo_lsmdo 			= 0.0#request.POST['cargo_lsmdo']

		dht_rob.boiler_other_hsfo 	 	= boiler_other_hsfo
		dht_rob.boiler_other_lsfo 	 	= boiler_other_lsfo
		dht_rob.boiler_other_lsmgo 	 	= boiler_other_lsmgo
		dht_rob.boiler_other_mgo 	 	= boiler_other_mgo
		dht_rob.boiler_other_mdo 	 	= boiler_other_lsmdo
		dht_rob.boiler_other_vlsfo 	 	= boiler_other_vlsfo
		dht_rob.boiler_other_ulsfo 	 	= boiler_other_ulsfo

		dht_rob.power_hsfo			 	= power_hsfo
		dht_rob.power_lsfo			 	= power_lsfo
		dht_rob.power_lsmgo			 	= power_lsmgo
		dht_rob.power_mgo			 	= power_mgo
		dht_rob.power_mdo			 	= power_lsmdo
		dht_rob.power_vlsfo			 	= power_vlsfo
		dht_rob.power_ulsfo			 	= power_ulsfo
		dht_rob.dht_id 				 	= dht_ID.id
		dht_rob.save()

		try:
			query   	= "SELECT SUM(boiler_cargo_heating_foc),voyage_id FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"'"
			cursor 		= connection.cursor()
			cursor.execute(query)
			rw 	       	= cursor.fetchall()
			voyage_id  	= rw[0][1]
			foc_db	   	= models.Voyage.objects.filter(id=voyage_id)[0]
			if rw[0]:
				foc_db.foc_total_actual = round(rw[0][0],2)
			else:
				foc_db.foc_total_actual = 0
			foc_db.save()
		except:
			pass

		try:
			voyage_id 	= voyage.id
			query 		= "SELECT ID,date from hb_dht_head where voyage_id='"+str(voyage_id)+"' and DATE='"+str(dht_date)+"' and lat is not null"
			cursor 		= connection.cursor()
			cursor.execute(query)
			rows 		= cursor.fetchall()
			dhtdate 	= rows[0][1]
			dht_tank 	= models.DHT_tank_wise.objects.filter(dht_head_id = rows[0])
			voyage 		= models.Voyage.objects.filter(id=voyage_id)[0]
			grade 		= find_grade_temp(dht_tank,voyage.total_grades)
			for g in grade:
				if g['avg_temp']!=0:
					ir 					   	= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=g['cargo_grade_no'])[0]
					ir.current_temp_actual  = round(g['avg_temp'],2)
					ir.save()
		except:
			pass

		try:
			QryDate    			= "SELECT MAX(date) as date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and update_date=(SELECT MAX(update_date) FROM hb_cargoheatingplan where voyage_id= '"+str(voyage_id)+"')"
			cursor 	   			= connection.cursor()
			cursor.execute(QryDate)
			compDate   			= cursor.fetchall()
			cte   				= models.Voyage.objects.filter(id=voyage_id)[0]
			cte.chp_update_date = compDate[0][0]
			cte.dht_update_date = dht_date
			cte.save()
		except:
			pass



	return HttpResponse(json.dumps(msg))


def find_grade_temp(dht_tw, total_grades ):
	grade_temp = []
	for i in xrange(0, total_grades):
		temp = 0.0
		qty = 0.0
		name =''
		min_temp = 500
		grade_no=0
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

					if(min_temp > rec.rt_top and rec.rt_top > 0):
						if rec.rt_top > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_top

					if(min_temp > rec.rt_middle and rec.rt_middle > 0):
					  	if rec.rt_middle > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_middle

					if(min_temp > rec.rt_bottom and rec.rt_bottom > 0):
					  	if rec.rt_bottom > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_bottom

					if(min_temp > rec.mn_top and rec.mn_top > 0):
					  	if rec.mn_top > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_top

					if(min_temp > rec.mn_middle and rec.mn_middle > 0):
					  	if rec.mn_middle > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_middle

					if(min_temp > rec.mn_bottom and rec.mn_bottom > 0):
					  	if rec.mn_bottom > 0:
							convert =  ((rec.avg_temp))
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
			'cargo_grade_no' : i+1
			})

	return grade_temp