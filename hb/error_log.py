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

from openpyxl.styles.borders import Border, Side, BORDER_THIN
from hb import validate_foc as vf

def error_logs(request):
	if check_user_type.check_valid(request.user):

		return render_to_response('error_log/error_log.html')
	else:
		return HttpResponseRedirect('/hb/user_login')


def vessel_error_log(request):
	error_l    = []
	vg_details = models.Voyage.objects.filter(pv_complete_date=None,cancel_voyage=None,pv_status=None)
	s_no       = 0
	curr_date  = datetime.now().date()
	prev_date  = curr_date - timedelta(days=1)
	bgcolor    = 'white'
	hide 	   = ''
	for c in vg_details:
		# Qry 		= "select max(date) from hb_dht_head where voyage_id='"+str(c.id)+"' and idl is not null group by date;"
		# cursor 	 	= connection.cursor()
		# cursor.execute(Qry)
		# shrt_det 	= cursor.fetchall()
		# for t in shrt_det:
		# 	ddate = t[0].date()
		# 	print '----------',ddate


		#latest_dht_data = models.DHT_head.objects.filter(voyage_id=c.id,date=ddate)
		latest_dht_data = models.DHT_head.objects.filter(voyage_id=c.id).exclude(idl=None).order_by('date')
		for v in latest_dht_data:	
			#print '--------------',v.voyage_id,'-------',v.id,'-----',v.date
			try:
				lsdate       = models.DHT_head.objects.filter(voyage_id=c.id).exclude(idl=None).order_by('-date')
				last_dates   = lsdate[0].date.date()
				sdate        = models.DHT_head.objects.filter(voyage_id=c.id).exclude(idl=None).order_by('date')
				start_dates  = sdate[0].date.date()
			except:
				last_dates   = ''
				start_dates  = ''
			# if v.steam_pressure_dm!=0.0 or v.steam_pressure_dm!=None:
			steam_pressure_dm = v.steam_pressure_dm
			# else:
			# 	steam_pressure_dm = ""

			# if v.condensate_temp_dm!=0.0 or v.condensate_temp_dm!=None:
			condensate_temp_dm = v.condensate_temp_dm
			# else:
			# 	deck_condensate_temp = ""
			
			# if v.steam_temp_dm!=0.0 or v.steam_temp_dm!=None:
			deck_steam_temp = v.steam_temp_dm
			# else:
			# 	deck_steam_temp = ""

			# if v.heating_hours!=0.0 or v.heating_hours!=None:
			heating_hours = v.heating_hours
			# else:
			# 	heating_hours = ""

			# if v.boiler_cargo_heating_foc!=0.0 or v.boiler_cargo_heating_foc!=None:
			#CHK_DB 	= models.DHT_head.objects.filter(voyage_id=c.id).exclude(boiler_cargo_heating_foc=None).count()
			#print '--------',CHK_DB
			#if CHK_DB>1:			
			heating_consumption = v.boiler_cargo_heating_foc
			#else:
			#	heating_consumption = 0.0
			#else:
			#	heating_consumption = 0
			
			
			
			if v.eta_next_port!=None:
				eta_disch_port = v.eta_next_port.date()
			else:
				eta_disch_port = ""
			# else:
			# 	heating_consumption = ""

			pic = v.voyage.voyage_manager.vm_name
			try:				
				if v.voyage.ship.pool.client.client_name=='Litasco_Dubai':
					book_nme = v.voyage.referencess
				elif v.voyage.ship.pool.client.client_name=='Ultranav':
					book_nme = v.voyage.ship.account.account_tab
				elif v.voyage.ship.pool.client.client_name=='Phillips 66': 
					book_nme = v.voyage.crude_fuel_list
				else:
					book_nme = ""
			except:
				book_nme = ""

			if last_dates>=prev_date:				
				#if v.date.date()>=prev_date:
				if v.steam_pressure_dm==0 and v.condensate_temp_dm==0 and v.steam_temp_dm==0 and v.heating_hours==0 and v.boiler_cargo_heating_foc==0: 
					bgcolor = 'white'
					hiden   = 'hide'
				elif v.steam_pressure_dm!=0 and v.condensate_temp_dm!=0 and v.steam_temp_dm==0 and v.heating_hours==0 and v.boiler_cargo_heating_foc==0: 
					bgcolor = '#f26d6b'					
				elif v.steam_pressure_dm!=0 and v.condensate_temp_dm==0 and v.steam_temp_dm==0 and v.heating_hours==0 and v.boiler_cargo_heating_foc==0: 
					bgcolor = '#f26d6b'
				elif v.steam_pressure_dm==0 and v.condensate_temp_dm!=0 and v.steam_temp_dm==0 and v.heating_hours==0 and v.boiler_cargo_heating_foc==0: 
					bgcolor = '#f26d6b'
				elif v.steam_pressure_dm==0 and v.condensate_temp_dm==0 and v.steam_temp_dm==0 and v.heating_hours==0 and v.boiler_cargo_heating_foc!=0: 
					bgcolor = '#f26d6b'
				elif v.steam_pressure_dm==0 and v.condensate_temp_dm==0 and v.steam_temp_dm==0 and v.heating_hours!=0 and v.boiler_cargo_heating_foc!=0: 
					bgcolor = '#f26d6b'
				elif v.steam_pressure_dm==0 and v.condensate_temp_dm!=0 and v.steam_temp_dm==0 and v.heating_hours!=0 and v.boiler_cargo_heating_foc!=0: 
					bgcolor = '#f26d6b'
				elif v.steam_pressure_dm!=0 and v.condensate_temp_dm!=0 and v.steam_temp_dm==0 and v.heating_hours==0 and v.boiler_cargo_heating_foc==0: 
					bgcolor = '#f26d6b'
				elif v.steam_pressure_dm!=0 and v.condensate_temp_dm!=0 and v.steam_temp_dm!=0 and v.heating_hours==0 and v.boiler_cargo_heating_foc==0: 
					bgcolor = '#f26d6b'
				elif v.steam_pressure_dm!=0 and v.condensate_temp_dm==0 and v.steam_temp_dm==0 and v.heating_hours!=0 and v.boiler_cargo_heating_foc!=0: 
					bgcolor = '#f26d6b'

				elif v.steam_pressure_dm!=0 and v.condensate_temp_dm!=0 and v.steam_temp_dm!=0 and v.heating_hours==0 and v.boiler_cargo_heating_foc!=0: 
					bgcolor = '#f26d6b'
				elif v.steam_pressure_dm!=0 and v.condensate_temp_dm!=0 and v.steam_temp_dm==0 and v.heating_hours!=0 and v.boiler_cargo_heating_foc!=0: 
					bgcolor = '#f26d6b'
				elif v.steam_pressure_dm!=0 and v.condensate_temp_dm!=0 and v.steam_temp_dm!=0 and v.heating_hours!=0 and v.boiler_cargo_heating_foc==0: 
					bgcolor = '#f26d6b'
				elif v.steam_pressure_dm!=0 and v.condensate_temp_dm!=0 and v.steam_temp_dm==0 and v.heating_hours!=0 and v.boiler_cargo_heating_foc!=0: 
					bgcolor = '#f26d6b'

				elif v.steam_pressure_dm!=0 and v.condensate_temp_dm!=0 and v.steam_temp_dm!=0 and v.heating_hours==0 and v.boiler_cargo_heating_foc==0: 
					bgcolor = '#f26d6b'
				else:
					bgcolor = 'white'
					hiden   = 'hide'
			else:
				bgcolor = 'white'
				hiden   = 'hide'	
		
		
		error_l.append({
			'sno'					: c.id,#s_no+1,
			'bgcolor'				: bgcolor,
			'voyage_no' 			: c.voyage_no,
			'heating_hours' 		: heating_hours,
			'deck_steam_temp' 		: deck_steam_temp,
			'ship_name' 			: c.ship.ship_name,
			'steam_pressure_dm' 	: steam_pressure_dm,
			'heating_consumption'   : heating_consumption,
			'pool_name'				: c.ship.pool.pool_name,
			'condensate_temp_dm'    : condensate_temp_dm,
			'client_name' 			: c.ship.pool.client.client_name,
			'last_dht'				: str(last_dates),
			'start_dht' 			: str(start_dates),
			#'hidden' 				: hide,
			'eta_disch_port' 		: str(eta_disch_port),
			'pic'					: pic,
			'book_name'				: book_nme,	
			'voyID'					: c.id,		
			})
		s_no+=1

	context={
		'error_l' : error_l,
	}

	return HttpResponse(json.dumps(context))

@csrf_exempt
def export_error_log(request):
	error_log_details 	  	= json.loads(request.POST['error_log_details'])	
	select_dir    			= os.path.dirname(__file__)
	srcfile       			= select_dir+'/static/Error_Log.xlsx'
	dstroot       			= select_dir+'/Error_Log.xlsx'	 
	copyfile(srcfile,dstroot)
	my_dir 	      			= os.path.dirname(__file__)		
	location      			= (my_dir+'/Error_Log.xlsx')
	wb 	   	      			= load_workbook(my_dir+'/Error_Log.xlsx')
	ws_usd        			= wb.get_sheet_by_name("Sheet1")

	
	thin_border = Border(
	left=Side(border_style=BORDER_THIN, color='c1bdbd'),
	right=Side(border_style=BORDER_THIN, color='c1bdbd'),
	top=Side(border_style=BORDER_THIN, color='c1bdbd'),
	bottom=Side(border_style=BORDER_THIN, color='c1bdbd'))	
	_row_style    	= Style(font=Font(name='Calibri', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
	_row_alignment 	= Style(font=Font(name='Calibri', size=8, bold=False),alignment=Alignment(horizontal='right'))
	_bold_alignment = Style(font=Font(name='Calibri', size=8, bold=True),border=thin_border,alignment=Alignment(horizontal='center'))

	ii   		  = 2
	jj 	 		  = 1
	
	for c in error_log_details:	
		format_date 		= c['start_dht']
		st_dhate 			= datetime.strptime(format_date, "%Y-%m-%d").strftime('%d-%b-%Y')
		format_dates 		= c['last_dht']		
		last_dht 			= datetime.strptime(format_dates, "%Y-%m-%d").strftime('%d-%b-%Y')
		
		try:
			dht_details 		= models.DHT_head.objects.filter(voyage_id=c['sno']).exclude(idl=None).order_by('-date').first()
			dht		    		= models.DHT_head.objects.filter(voyage_id=c['sno']).order_by('-date').first()
			prev_date 			= dht_details.date - timedelta(days=1)
			prev_rob_details 	= models.DHT_head.objects.filter(voyage_id=c['sno'],date=prev_date).exclude(idl=None).first()
			
		
			cpt = vf.validate_foc(prev_rob_details.id,dht_details.id,dht_details.voyage_id)
			if cpt['final_valid']==0:
				bunker_check = models.bunker_details.objects.filter(voyage_id=c['sno'],date=prev_date).count()
				if bunker_check!=0:
					ws_usd.cell('O'+str(ii)).value = ""
				else:
					ws_usd.cell('O'+str(ii)).value 	= "B"	
		except:
			pass



		
		
		# if cpt['final_valid']==0:
		# 	bunker_check = models.bunker_details.objects.filter(voyage_id=voyage,date=prev_date).count()
		# if bunker_check!=0:
		# 	bunker_diff = '/static/img/blank.png'
		# else:
		#     bunker_diff     = '/static/img/red.gif'

		ws_usd.cell('A'+str(ii)).value 	= jj
		ws_usd.cell('B'+str(ii)).value 	= c['ship_name']
		ws_usd.cell('C'+str(ii)).value 	= c['voyage_no']
		ws_usd.cell('D'+str(ii)).value 	= c['pool_name']
		ws_usd.cell('E'+str(ii)).value 	= c['pic']
		ws_usd.cell('F'+str(ii)).value 	= c['client_name']
		ws_usd.cell('G'+str(ii)).value 	= c['book_name']
		ws_usd.cell('H'+str(ii)).value 	= c['heating_consumption']
		ws_usd.cell('I'+str(ii)).value 	= c['heating_hours']
		ws_usd.cell('J'+str(ii)).value 	= c['steam_pressure_dm']
		ws_usd.cell('K'+str(ii)).value 	= c['deck_steam_temp']
		ws_usd.cell('L'+str(ii)).value 	= c['condensate_temp_dm']		
		ws_usd.cell('N'+str(ii)).value 	= st_dhate
		ws_usd.cell('M'+str(ii)).value 	= last_dht

				

		ws_usd.cell('A'+str(ii)).style = _row_style
		ws_usd.cell('B'+str(ii)).style = _row_style
		ws_usd.cell('C'+str(ii)).style = _row_style
		ws_usd.cell('D'+str(ii)).style = _row_style
		ws_usd.cell('E'+str(ii)).style = _row_style
		ws_usd.cell('F'+str(ii)).style = _row_style
		ws_usd.cell('G'+str(ii)).style = _row_style
		ws_usd.cell('H'+str(ii)).style = _row_style
		ws_usd.cell('I'+str(ii)).style = _row_style
		ws_usd.cell('J'+str(ii)).style = _row_style
		ws_usd.cell('K'+str(ii)).style = _row_style
		ws_usd.cell('L'+str(ii)).style = _row_style
		ws_usd.cell('M'+str(ii)).style = _row_style
		ws_usd.cell('N'+str(ii)).style = _row_style	
		ws_usd.cell('O'+str(ii)).style = _row_style	
		ws_usd.cell('P'+str(ii)).style = _row_style	
		#ws_usd.cell('R'+str(ii)).style = _bold_alignment

		ws_usd.cell('H'+str(ii)).number_format  = '0.0'
		ws_usd.cell('I'+str(ii)).number_format  = '0.0'
		ws_usd.cell('J'+str(ii)).number_format  = '0.0'
		ws_usd.cell('K'+str(ii)).number_format  = '0.0'
		ws_usd.cell('L'+str(ii)).number_format  = '0.0'	
		ii+=1
		jj+=1

	curr_date = datetime.now().date()
	wb.save(my_dir+'/Error_Log.xlsx')
	return HttpResponse(json.dumps('done'))


def export_error_log_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes	
	my_dir 	 	   					= os.path.dirname(__file__)	
	location 	   					= (my_dir+'/Error_Log.xlsx')
	filename 	   					= my_dir+'/Error_Log.xlsx'
	download_name  					= 'Error_Log.xlsx'	
	wrapper        					= FileWrapper(open(filename))	
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name	
	return response