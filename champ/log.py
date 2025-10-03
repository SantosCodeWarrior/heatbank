from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime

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
from champ import validate_foc as vf
from champ import daily_benchmark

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
from champ import validate_foc as vf
from champ import daily_benchmark

from openpyxl.drawing.image import Image
from openpyxl.styles import colors
from openpyxl.styles import Font, Color
from openpyxl.styles import colors
from django.db.models import Sum

def tank_name(x):
	s = str(int((x+1)/2))
	if x%2==0:
		s+='S'
	else:
		s+='P'
	return s

def log_details(request):
	if request.user.is_authenticated():
		user       = models.Users.objects.filter(user=request.user)[0]
		user_type  = user.user_type
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		if cl_id==1:
			return render_to_response('champ/data_display/view_overall/log_details.html',{})
		else:
			return HttpResponseRedirect('/champ/user_login')
	else:
		return HttpResponseRedirect('/champ/user_login')

def get_log_details(request):
	if request.user.is_authenticated():
		user 	   = models.Users.objects.filter(user=request.user)[0]
		user_type  = user.user_type
		user_type  = user.user_type
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		voyage_id  = json.loads(request.GET['voyage_id'])[0]
		voyage_det = models.Voyage.objects.filter(id=voyage_id).first()
		client 	   = voyage_det.voyage_manager.client.client_name
		cID 	   = voyage_det.voyage_manager.client.id
		if cID==1:

			ship_name  = voyage_det.ship.ship_name
			voyage_no  = voyage_det.voyage_no
			max_tanks  = 0
			no_of_days = 0
			data       = []
			dates      = []
			x 	       = []

# 			get_max_date = models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('-etd_discharge_port').first()
# 			get_min_date = models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('etd_load_port').first()
# 			end_date 	 = get_max_date.etd_discharge_port
# 			start_date   = get_min_date.etd_load_port
# 			total_days   = (end_date-start_date).days+1

			#for i in xrange(0,total_days):
				#dht_date = start_date + timedelta(days=i)
			dht_heads  = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
			for dh in dht_heads:
				date = str(dh.date)[0:10]
				sea_temp = dh.sea_temp
				air_temp = dh.air_temp
				try:
					dht_date 		 = dh.date
					format_startdate = str(dht_date)[0:10]
					format_dht_date	 = datetime.strptime(format_startdate, "%Y-%m-%d").strftime('%d/%b/%Y')
				except:
					pass
				cons = dh.boiler_cargo_heating_foc
				if cons:
					cons = cons
				else:
					cons = '0'
				dates.append(date)
				dates.append(dh.boiler_cargo_heating_foc)
				dht_tanks_appo = models.DHT_tank_wise_appo.objects.filter(dht_head_id = dh.id).order_by('id')
				no_of_tanks = 1
				data_temp={}
				data_temp['date']=format_dht_date
				data_temp['cons']=cons
				data_temp['air_temp']=air_temp
				data_temp['sea_temp']=sea_temp
				for dt in dht_tanks_appo:
					if dt.tank.tank_name not in x:
						x.append(dt.tank.tank_name)

					if dt.avg_temp:
						data_temp[dt.tank.tank_name]=round((dt.avg_temp),1)
					else:
						data_temp[dt.tank.tank_name] = '-'
					no_of_tanks+=1
					max_tanks=max((no_of_tanks-1),max_tanks)

					no_of_days+=1
				data.append(data_temp)
			export(data,client,ship_name,voyage_no)
			return HttpResponse(json.dumps(data))
		else:
			return HttpResponseRedirect('/champ/user_login')
	else:
		return HttpResponseRedirect('/champ/user_login')

def tank_details(request):
	if request.user.is_authenticated():
		user 	   = models.Users.objects.filter(user=request.user)[0]
		user_type  = user.user_type
		user_type  = user.user_type
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		voyID 		   = json.loads(request.GET['voyage_id'])[0]
		tank_details   = models.Voyage.objects.filter(id=voyID).first()
		number_of_tank = tank_details.ship.num_of_tanks
		ship_name 	   = tank_details.ship.ship_name
		voyage_no 	   = tank_details.voyage_no
		client 		   = tank_details.voyage_manager.client.client_name
		types 		   = tank_details.voyage_manager.client.id

		if types==1:
			context={
			'ship_name' : 'Vessel Name  : ' +str(ship_name),
			'voyage_no' : 'Voyage No : '  +str(voyage_no),
			'log' 		: client,

			}
			return HttpResponse(json.dumps(context))
		else:
			return HttpResponseRedirect('/champ/user_login')
	else:
		return HttpResponseRedirect('/champ/user_login')


def export(data,client,ship_name,voyage_no):
	select_dir     = os.path.dirname(__file__)
	srcfile        = select_dir+'/static/template/_heating_log.xlsx'
	dstroot        = select_dir+'/_heating_log.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	       = os.path.dirname(__file__)
	location       = (my_dir+'/_heating_log.xlsx')
	wb 	   	       = load_workbook(my_dir+'/_heating_log.xlsx')
	ws     	       = wb.get_sheet_by_name("Page1")
	wz     	       = wb.get_sheet_by_name("Page2")
	thin_border    = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style       = Style(font=Font(name='Arial', size=9, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
	align_style    = Style(font=Font(name='Arial', size=9, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
 	#img 		   = Image('hb/static/img/bw.png')
	#ws.add_image(img, 'A1')
	file_name     = client+'_heating_log.xlsx'
	ws.cell('B3').value = ship_name
	ws.cell('P3').value = voyage_no
	x = 7
	y = 1
	z = 1

	i = 7
	j = 1
	c = 1
	total_act_total  = 0
	total_proj_total = 0
	act_total  		 = 0
	proj_total 		 = 0
	excel_mapping={
		'1P'		:	'F',
		'1S'		:	'G',
		'2P'		:	'H',
		'2S'		:	'I',
		'3P'		:	'J',
		'3S'		:	'K',
		'4P'		:	'L',
		'4S'		:	'M',
		'5P'		:	'N',
		'5S'		:	'O',
		'6P'		:	'P',
		'6S'		:	'Q',
		'7P'		:	'R',
		'7S'		:	'S',
		'date'		:	'A',
		'air_temp'	:	'C',
		'sea_temp'	:	'D',
		'cons'		:	'E'
	}
	page_no = 1
	for ft in data:
		# i=(i%60)+7
		# page_no=(i/60)+1
		# page_no=1
		# i= (i%60)+7
		if i % 62 == 0:
			i = 7
			page_no += 1
		print i,page_no
		# if i>(i*page_no):
		# 	print i
		for key, value in ft.iteritems():
			# if i<60:
			wb.get_sheet_by_name("Page"+str(page_no)).cell('B'+str(i)).value = "12:00"
			wb.get_sheet_by_name("Page"+str(page_no)).cell(excel_mapping[key]+str(i)).value=value
			wb.get_sheet_by_name("Page"+str(page_no)).cell('W'+str(i)).value = "=ROUND(AVERAGE(F"+str(i)+":S"+str(i)+"),1)"
			wb.get_sheet_by_name("Page"+str(page_no)).cell(excel_mapping[key]+str(i)).number_format = '0.0'
			# print '________limit'
			# else:

			# 	wz.cell(excel_mapping[key]+str(x)).value=value
			# 	wz.cell('W'+str(x)).value = "=ROUND(AVERAGE(F"+str(x)+":S"+str(x)+"),1)"
			# 	thin_border    = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
			# 	my_style       = Style(font=Font(name='Arial', size=9, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
			# 	align_style    = Style(font=Font(name='Arial', size=9, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
			# 	print '_______big'
			# 	print '_______',wz.cell(excel_mapping[key]+str(x)).value
		x+=1
		y+=1
		i+=1
		c+=1
	j+=1


	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return

def log_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client    						= request.GET['client']
	file_name 						= client+"_heating_log.xlsx"
	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= (my_dir+'/View_Over_ALL/'+file_name)
	filename 	   					= (my_dir+'/View_Over_ALL/'+file_name)
	download_name  					= file_name
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response