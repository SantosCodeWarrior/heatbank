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
from django.views.decorators.csrf import csrf_exempt
################################################
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from hb.forms import DocumentForm
################################################
from hb import check_user_type

from openpyxl.drawing.image import Image
from openpyxl.styles import colors
from openpyxl.styles import Font, Color
from openpyxl.styles import colors
from django.db.models import Sum

def data_entry_ship(request):
	if check_user_type.check_valid(request.user):
		ship_list   = models.Ship.objects.all().order_by('ship_name')
		client_list = models.Client.objects.all().order_by('client_name')
		pool_list   = models.Pool.objects.all().order_by('pool_name')
		acc_array   = []
		account_details = models.account_tab_entry.objects.all()

		for i in account_details:
			if i.account_tab not in acc_array:
				acc_array.append(i.account_tab)

		acc_list = []
		for a in acc_array:
			account_deta = models.account_tab_entry.objects.filter(account_tab=a).first()
			acc_list.append({
				'accID' 	   : account_deta.id,
				'account_name' : a,
				})

		#ship_list   = models.Account.objects.all().order_by('ship_name')

		# ship_array   = models.Ship.objects.all().order_by('ship_name')
		# sh_arr = []
		# for s in ship_array:
		# 	sh_arr.append({
		# 		'id': s.id,
		# 		'ship_name' : s.ship_name,

		# 		})
		try:
			ship_count = models.Ship.objects.all().exclude(ship_name=None).count()
		except:
			ship_count = ''


		context={
		'ship_list'   		: ship_list,
		'client_list' 		: client_list,
		'pool_list'   		: pool_list,
		'account_details' 	: acc_list,
		'ship_count' 		: ship_count


		}
		return render_to_response("data_display/data_entry_ship.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')


def ship_details(request):
	try:
		shipID 	   	= request.GET['shipID']
		ship_db	   	= models.Ship.objects.filter(id=shipID).first()
		ship_array 	= []
		try:
			if ship_db.pool.client.client_name=='Shell' or ship_db.pool.client.client_name=='Navig8' or ship_db.pool.client.client_name=='Shell NWE':
				account_name = ship_db.account.account_tab
				display      = ""
			else:
				account_name  = "0"
				display       = "yes"
		except:
			account_name = "0"
			display 	 = "yes"

		ship_array.append({
			'ship_id'					: ship_db.id,
			'ship_name'  				: ship_db.ship_name,
			'client_id'  				: ship_db.pool.client.id,
			'pool_id'    				: ship_db.pool.id,
			'length'	 				: ship_db.loa,
			'width'		 				: ship_db.width,
			'depth'		 				: ship_db.depth,
			'dead_weight' 				: ship_db.dead_weight,
			'num_of_tanks' 				: ship_db.num_of_tanks,
			'imo_number' 				: ship_db.imo_number,
			'mmsi' 						: ship_db.mmsi,
			'account_id' 				: ship_db.account_id,
			'hot_water' 				: ship_db.hot_water,
			'medium_of_heating'			: ship_db.medium_of_heating,
			'deck_mounted_flag'			: ship_db.deck_mounted_flag,
			'heating_coil_flag'			: ship_db.heating_coil_flag,
			'account_name'				: account_name,
			'display' 					: display,
			'no_auxillary_boiler' 		: ship_db.no_auxillary_boiler,
			'steam_generation_capacity'	: ship_db.steam_generation_capacity,
			'optimum_boiler_load' 		: ship_db.optimum_boiler_load,
			'designed_heating_capacity' : ship_db.designed_heating_capacity,
			'aux_engine_consumption' 	: ship_db.aux_engine_consumption,
			'boiler_maintenance_date' 	: str(ship_db.boiler_maintenance_date),
			'full_capacity_deck_heater' : ship_db.full_capacity_deck_heater,
			'pump_capacity_deck_heater' : ship_db.pump_capacity_deck_heater,
			'at_sea'					: ship_db.at_sea,
			'in_port'					: ship_db.in_port,
			'capacity_auxillary_engine' : ship_db.capacity_auxillary_engine,
			'no_auxillary_engines'      : ship_db.no_auxillary_engines,
			'designed_capacity_txt' 	: ship_db.designed_capacity_txt,
			'vessel_pool' 				: ship_db.vessel_pool,
			'electrical_parts' 			: ship_db.no_electrical_parts,
			'power_packs' 				: ship_db.no_power_packs,
		})

		return HttpResponse(json.dumps(ship_array))
	except:
		ship_array.append({
			'ship_id'			: 0,
			'ship_name'  		: '',
			'client_id'  		: 0,
			'pool_id'    		: 0,
			'length'	 		: '',
			'width'		 		: '',
			'depth'		 		: '',
			'dead_weight' 		: '',
			'num_of_tanks' 		: '',
			'imo_number' 		: '',
			'mmsi' 				: '',
			'account_id' 		: 0,
			'hot_water' 		: '',
			'medium_of_heating'	: '',
			'deck_mounted_flag'	: '',
			'heating_coil_flag'	: '',
			'account_name'		: 0,
			'display' 			: '',

			})
		return HttpResponse(json.dumps(ship_array))

def update_ship_details(request):
	client_id       			= request.GET['client_id']
	vess_name       			= request.GET['vess_name']
	pool_id         			= request.GET['pool_name']
	length          			= request.GET['lengthx']
	width           			= request.GET['width']
	depth           			= request.GET['depth']
	dwdt            			= request.GET['dwdt']
	num_tank        			= request.GET['num_tank']
	num_imo         			= request.GET['num_imo']
	num_mmsi        			= request.GET['num_mmsi']
	acc_name        			= request.GET['acc_name']
	medium_heating  			= request.GET['medium_heating']
	ch_coil						= request.GET['ch_coil']
	deck						= request.GET['deck']
	ch_water					= request.GET['ch_water']
	shipID 						= request.GET['shipID']

	no_auxillary_boiler   		= request.GET['no_auxillary_boiler']
	steam_generation_capacity   = request.GET['steam_generation_capacity']
	optimum_boiler_load   		= request.GET['optimum_boiler_load']
	designed_heating_capacity   = request.GET['designed_heating_capacity']
	aux_engine_consumption   	= request.GET['aux_engine_consumption']
	boiler_maintenance_date   	= request.GET['boiler_maintenance_date']
	full_capacity_deck_heater   = request.GET['full_capacity_deck_heater']
	pump_capacity_deck_heater   = request.GET['pump_capacity_deck_heater']
	in_port_s 					= request.GET['in_port_s']
	at_sea_s 					= request.GET['at_sea_s']
	capacity_auxillary_engine_p = request.GET['capacity_auxillary_engine_p']
	no_auxillary_engines_p      = request.GET['no_auxillary_engines_p']
	capacity_text 				= request.GET['capacity_text']
	vessel_pool_s 				= request.GET['vessel_pool_s']
	get_electrical_parts 		= request.GET['get_electrical_parts']
	get_power_packs 			= request.GET['get_power_packs']

	try:
		acc_details     = models.account_tab_entry.objects.filter(id=acc_name).first()
	except:
		pass


	update_ship     				= models.Ship.objects.filter(id=shipID,pool__client_id=client_id,pool_id=pool_id).first()
	#print '===========',shipID,'----',client_id,'====',pool_id
	update_ship.ship_name 					= vess_name
	update_ship.loa    						= length
	update_ship.width    					= width
	update_ship.depth    					= depth
	update_ship.dead_weight    				= dwdt
	update_ship.num_of_tanks    			= num_tank
	update_ship.imo_number    				= num_imo
	update_ship.mmsi    					= num_mmsi
	update_ship.medium_of_heating 			= medium_heating
	update_ship.heating_coil_flag 			= int(ch_coil)
	try:
		update_ship.account_id    			= acc_details.id
	except:
		update_ship.account_id    			= None

	update_ship.hot_water 		   			= int(ch_water)
	update_ship.deck_mounted_flag  			= int(deck)

	update_ship.no_auxillary_boiler  		= no_auxillary_boiler
	update_ship.steam_generation_capacity  	= steam_generation_capacity
	update_ship.optimum_boiler_load  		= optimum_boiler_load
	update_ship.designed_heating_capacity  	= designed_heating_capacity
	update_ship.aux_engine_consumption  	= aux_engine_consumption
	#print '----------',boiler_maintenance_date
	if boiler_maintenance_date!='':
		boiler_date = boiler_maintenance_date
	else:
		boiler_date = None

	update_ship.boiler_maintenance_date  	= boiler_date
	update_ship.full_capacity_deck_heater  	= full_capacity_deck_heater
	update_ship.pump_capacity_deck_heater  	= pump_capacity_deck_heater
	update_ship.in_port 					= in_port_s	
	update_ship.at_sea 						= at_sea_s
	update_ship.capacity_auxillary_engine 	= capacity_auxillary_engine_p
	update_ship.no_auxillary_engines 		= no_auxillary_engines_p
	update_ship.designed_capacity_txt 		= capacity_text
	update_ship.vessel_pool 				= vessel_pool_s
	update_ship.no_electrical_parts 		= get_electrical_parts
	update_ship.no_power_packs 				= get_power_packs
	update_ship.save()

	return HttpResponse(json.dumps('done'))


def submit_ship_details(request):
	client_id       				= request.GET['client_id']
	vess_name       				= request.GET['vess_name']
	pool_id         				= request.GET['pool_name']
	length          				= request.GET['lengthx']
	width           				= request.GET['width']
	depth           				= request.GET['depth']
	dwdt            				= request.GET['dwdt']
	num_tank        				= request.GET['num_tank']
	num_imo         				= request.GET['num_imo']
	num_mmsi        				= request.GET['num_mmsi']
	acc_name        				= request.GET['acc_name']
	medium_heating  				= request.GET['medium_heating']
	ch_coil							= request.GET['ch_coil']
	deck							= request.GET['deck']
	ch_water						= request.GET['ch_water']
	acc_name 						= request.GET['acc_name']

	no_auxillary_boiler_s      		= request.GET['no_auxillary_boiler_s']
	steam_generation_capacity_s    	= request.GET['steam_generation_capacity_s']
	optimum_boiler_load_s      		= request.GET['optimum_boiler_load_s']
	designed_heating_capacity_s    	= request.GET['designed_heating_capacity_s']
	aux_engine_consumption_s      	= request.GET['aux_engine_consumption_s']
	boiler_maintenance_date_s     	= request.GET['boiler_maintenance_date_s']
	full_capacity_deck_heater_s   	= request.GET['full_capacity_deck_heater_s']
	pump_capacity_deck_heater_S   	= request.GET['pump_capacity_deck_heater_S']

	in_port_s 						= request.GET['in_port_s']
	at_sea_s 						= request.GET['at_sea_s']
	capacity_auxillary_engine_s 	= request.GET['capacity_auxillary_engine_s']
	no_auxillary_engines_s 			= request.GET['no_auxillary_engines_s']
	capacity_txt 					= request.GET['capacity_txt']
	vessel_pool 					= request.GET['vessel_pool']
	g_electricals 					= request.GET['g_electricals']
	g_power_packs 					= request.GET['g_power_packs']

	
	check_ship      = models.Ship.objects.filter(ship_name=vess_name,pool__client_id=client_id,pool_id=pool_id).count()
	if check_ship>1:
		shipDB      = models.Ship.objects.filter(ship_name=vess_name,pool__client_id=client_id,pool_id=pool_id).first()
	else:
		shipDB      = models.Ship()

	try:
		acc_details     = models.account_tab_entry.objects.filter(account_tab=acc_name).first()
	except:
		pass

	shipDB.ship_name 					= vess_name
	shipDB.loa    						= length
	shipDB.width    					= width
	shipDB.depth    					= depth
	shipDB.dead_weight    				= dwdt
	shipDB.num_of_tanks    	    		= num_tank
	shipDB.imo_number    				= num_imo
	shipDB.mmsi    			    		= num_mmsi
	shipDB.medium_of_heating 			= medium_heating
	shipDB.heating_coil_flag 			= int(ch_coil)
	try:
		shipDB.account_id    			= acc_details.id
	except:
		shipDB.account_id    			= None
	
	shipDB.hot_water 		   			= int(ch_water)
	shipDB.deck_mounted_flag  			= int(deck)
	shipDB.pool_id 						= pool_id

	shipDB.no_auxillary_boiler     		= no_auxillary_boiler_s      	
	shipDB.steam_generation_capacity    = steam_generation_capacity_s 
	shipDB.optimum_boiler_load     		= optimum_boiler_load_s      	
	shipDB.designed_heating_capacity    = designed_heating_capacity_s 
	shipDB.aux_engine_consumption     	= aux_engine_consumption_s    
	shipDB.boiler_maintenance_date     	= boiler_maintenance_date_s   
	shipDB.full_capacity_deck_heater    = full_capacity_deck_heater_s 
	shipDB.pump_capacity_deck_heater    = pump_capacity_deck_heater_S
	shipDB.in_port 						= in_port_s
	shipDB.at_sea  						= at_sea_s
	shipDB.capacity_auxillary_engine    = capacity_auxillary_engine_s
	shipDB.no_auxillary_engines    		= no_auxillary_engines_s
	shipDB.designed_capacity_txt 		= capacity_txt
	try:
		shipDB.vessel_pool 				= vessel_pool
	except:
		shipDB.vessel_pool 				= 0
	shipDB.no_electrical_parts 			= g_electricals
	shipDB.no_power_packs 				= g_power_packs
	shipDB.save()
	
	try:
		ship_db_list = models.Ship.objects.filter(id=str(shipDB)).first()
		for x in range(1,ship_db_list.num_of_tanks+1):
			ch_tk 	   = models.Tank_Dimension.objects.filter(tank_id=x,ship_id=shipDB).count()
			h_tk 	   = models.Tank_Dimension.objects.filter(tank_id=x,ship__ship_name=vess_name).first()
			if ch_tk>1:
				tk = models.Tank_Dimension.objects.filter(tank_id=x,ship_id=shipDB).first()
			else:
				tk = models.Tank_Dimension()
			tk.ship_id = str(shipDB)
			tk.tank_id = str(x)
			tk.length  = h_tk.length
			tk.breadth = h_tk.breadth
			tk.height  = h_tk.height
			tk.volume  = h_tk.volume
			tk.save()
	except:
		pass
	#print '---------',acc_details.id
	return HttpResponse(json.dumps('done'))

def export_ship_details(request):
	i 				= 2
	j 				= 1
	select_dir  = os.path.dirname(__file__)
	srcfile     = select_dir+'/static/ship.xlsx' #template
	dstroot     = select_dir+'/ship.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	    = os.path.dirname(__file__)
	location    = (my_dir+'/ship.xlsx')
	wb 	   	    = load_workbook(my_dir+'/ship.xlsx')
	ws     	    = wb.get_sheet_by_name("ship")
	ship_list = models.Ship.objects.all().order_by('ship_name')
	
	for sh in ship_list:
		sh_id						= sh.id
		ship_name 					= sh.ship_name
		length 						= sh.loa
		width						= sh.width
		tanks 						= sh.num_of_tanks
		depth 						= sh.depth
		dwdt 						= sh.dead_weight
		coils       				= sh.heating_coil_flag
		decks 						= sh.deck_mounted_flag
		water   					= sh.hot_water
		heating 					= sh.medium_of_heating
		imo_num     				= sh.imo_number
		mmsi 						= sh.mmsi

		no_auxillary_boiler 		= sh.no_auxillary_boiler
		steam_generation_capacity 	= sh.steam_generation_capacity
		optimum_boiler_load 		= sh.optimum_boiler_load
		designed_heating_capacity 	= sh.designed_heating_capacity
		aux_engine_consumption 		= sh.aux_engine_consumption
		try:
			boiler_date = datetime.strptime(str(sh.boiler_maintenance_date), "%Y-%m-%d").strftime('%d/%b/%Y')
		except:
			boiler_date = ''
		boiler_maintenance_date 	= boiler_date
		full_capacity_deck_heater 	= sh.full_capacity_deck_heater
		pump_capacity_deck_heater 	= sh.pump_capacity_deck_heater


		try:
			account_name = sh.account.account_tab
		except:
			account_name = ''

		try:
			pool_name	= sh.pool.pool_name
		except:
			pool_name	= ''

		if imo_num!=0:
			imo = imo_num
		else:
			imo = ''
		if mmsi!=0:
			mmsix = mmsi
		else:
			mmsix = ''

		if heating!='None':
			medium_heating = heating
		else:
			medium_heating = ''

		if sh.ship_name!=None:
			if coils == 1:
				coil_flag = 'Yes'
			else:
				coil_flag = ''

			if decks == 1:
				deck_flag = 'Yes'
			else:
				deck_flag = ''

			if water==1:
				water_flag = 'Yes'
			else:
				water_flag = ''

			

			merge_ship = str(ship_name)+' - '+str(pool_name)
			
			thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
			my_style    = Style(font=Font(name='Calibri', size=9, bold=False),border=thin_border)
			_border	    = Style(font=Font(name='Arial', size=9, italic=False,bold=True,color=colors.BLACK),alignment=Alignment(horizontal='left'))
			_font_style	= Style(font=Font(name='Arial', size=9, italic=False,bold=False,color=colors.BLACK),alignment=Alignment(horizontal='left'))
			ws.cell('A'+str(i)).value = sh_id
			ws.cell('B'+str(i)).value = merge_ship
			ws.cell('C'+str(i)).value = length
			ws.cell('D'+str(i)).value = width
			ws.cell('E'+str(i)).value = depth
			ws.cell('F'+str(i)).value = dwdt
			ws.cell('G'+str(i)).value = tanks
			ws.cell('H'+str(i)).value = coil_flag
			ws.cell('I'+str(i)).value = deck_flag
			ws.cell('J'+str(i)).value = water_flag
			ws.cell('K'+str(i)).value = medium_heating
			ws.cell('L'+str(i)).value = imo
			ws.cell('M'+str(i)).value = mmsix

			ws.cell('N'+str(i)).value = no_auxillary_boiler
			ws.cell('O'+str(i)).value = steam_generation_capacity
			ws.cell('P'+str(i)).value = optimum_boiler_load
			ws.cell('Q'+str(i)).value = designed_heating_capacity
			ws.cell('R'+str(i)).value = aux_engine_consumption
			ws.cell('S'+str(i)).value = boiler_maintenance_date
			ws.cell('T'+str(i)).value = full_capacity_deck_heater
			ws.cell('U'+str(i)).value = pump_capacity_deck_heater
			ws.cell('V'+str(i)).value = account_name
			ws.cell('W'+str(i)).value = pool_name
			


			ws.cell('C'+str(i)).number_format = '0.0'
			ws.cell('D'+str(i)).number_format = '0.0'
			ws.cell('E'+str(i)).number_format = '0.0'
			ws.cell('F'+str(i)).number_format = '0.0'

			ws.cell('N'+str(i)).number_format = '0.0'
			ws.cell('O'+str(i)).number_format = '0.0'
			ws.cell('P'+str(i)).number_format = '0.0'
			ws.cell('Q'+str(i)).number_format = '0.0'			
			ws.cell('T'+str(i)).number_format = '0.0'
			ws.cell('U'+str(i)).number_format = '0.0'
			ws.cell('V'+str(i)).number_format = '0.0'
			ws.cell('W'+str(i)).number_format = '0.0'
			

			ws.cell('A'+str(i)).style = my_style
			ws.cell('B'+str(i)).style = my_style
			ws.cell('C'+str(i)).style = my_style
			ws.cell('D'+str(i)).style = my_style
			ws.cell('E'+str(i)).style = my_style
			ws.cell('F'+str(i)).style = my_style
			ws.cell('G'+str(i)).style = my_style
			ws.cell('H'+str(i)).style = my_style
			ws.cell('I'+str(i)).style = my_style
			ws.cell('J'+str(i)).style = my_style
			ws.cell('K'+str(i)).style = my_style
			ws.cell('L'+str(i)).style = my_style
			ws.cell('M'+str(i)).style = my_style
			ws.cell('N'+str(i)).style = my_style
			ws.cell('O'+str(i)).style = my_style
			ws.cell('P'+str(i)).style = my_style
			ws.cell('Q'+str(i)).style = my_style
			ws.cell('R'+str(i)).style = my_style
			ws.cell('S'+str(i)).style = my_style
			ws.cell('T'+str(i)).style = my_style
			ws.cell('U'+str(i)).style = my_style
			ws.cell('V'+str(i)).style = my_style
			ws.cell('W'+str(i)).style = my_style

			i=i+1
		j+=1
	wb.save(my_dir+'/ship.xlsx')
	return HttpResponse(json.dumps('done'))


def ship_details_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes

	file_name 						= "ship.xlsx"
	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= (my_dir+'/'+file_name)
	filename 	   					= (my_dir+'/'+file_name)
	download_name  					= file_name
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response


