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
#####################################################################################

def export_fleet_performance(request):
	fleet_details = json.loads(request.GET['fleet'])
	select_dir    = os.path.dirname(__file__)[:19]
	srcfile       = select_dir+'hb/static/champ_static/template/fleet_performance.xlsx'
	dstroot       = select_dir+'/fleet_performance.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	      = os.path.dirname(__file__)
	location      = (my_dir+'/fleet_performance.xlsx')
	wb 	   	      = load_workbook(my_dir+'/fleet_performance.xlsx')
	ws     	      = wb.get_sheet_by_name("Carbon Footprint")
	thin_border   = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style      = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='right'))
	align_style   = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
 	img_path	  = select_dir+'hb/static/champ_static/img/bw.png'
 	img 		  = Image(img_path)
 	ws.add_image(img, 'A1')
	client_name   = request.GET['client']
	file_name     = client_name+'_fleet_performance.xlsx'
	#tag 		  = 'Carbon Footprint : '+client_name+' V/Ls managed by Blue Water'
	tag 		  = 'Carbon Footprint : '+client_name
	sec_tag 	  = 'V/Ls managed by Blue Water'
	ws.cell('G2').value = client_name
	ws.cell('A2').value = tag
	ws.cell('A3').value = sec_tag
	i = 10
	j = 1
	for ft in fleet_details:
		ship_name     = ft['Ship Name']
		total_voyages = ft['Total Voyages']
		nox 		  = ft['NOx']
		cox 		  = ft['COx']
		sox 		  = ft['SOx']
		net_save      = ft['Net Saving (MT)']
		s_no   		  = j
		ws.cell('A'+str(i)).value = j
		ws.cell('B'+str(i)).value = ship_name
		ws.cell('C'+str(i)).value = total_voyages
		ws.cell('D'+str(i)).value = float(net_save)
		ws.cell('E'+str(i)).value = float(cox)
		ws.cell('F'+str(i)).value = float(nox)
		ws.cell('G'+str(i)).value = float(sox)

		ws.cell('A'+str(i)).style = align_style
		ws.cell('B'+str(i)).style = align_style
		ws.cell('c'+str(i)).style = align_style
		ws.cell('D'+str(i)).style = align_style
		ws.cell('E'+str(i)).style = align_style
		ws.cell('F'+str(i)).style = align_style
		ws.cell('G'+str(i)).style = align_style

		i+=1
		j+=1
	j+=1

	row_count 		= ws.max_row
	_styles 		= Style(font=Font(name='Arial', size=11, bold=True),alignment=Alignment(horizontal='center'),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_net_save_total = 'D'+str(row_count)
	_cox_total 		= 'E'+str(row_count)
	_nox_total    	= 'F'+str(row_count)
	_sox_total    	= 'G'+str(row_count)

	ws.cell('D'+str(row_count+1)).value = "=Sum(D10:"+str(_net_save_total)+")"
	ws.cell('E'+str(row_count+1)).value = "=Sum(E10:"+str(_cox_total)+")"
	ws.cell('F'+str(row_count+1)).value = "=Sum(F10:"+str(_nox_total)+")"
	ws.cell('G'+str(row_count+1)).value = "=Sum(G10:"+str(_sox_total)+")"
	ws.cell('D'+str(row_count+1)).number_format = '0.0'
	ws.cell('E'+str(row_count+1)).number_format = '0.0'
	ws.cell('F'+str(row_count+1)).number_format = '0.0'
	ws.cell('G'+str(row_count+1)).number_format = '0.0'

	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles
	ws.cell('G'+str(row_count+1)).style = _styles
	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))

@csrf_exempt
def export_vessel_performance(request):
	vess_details  = json.loads(request.POST['perf'])
	select_dir    = os.path.dirname(__file__)[:19]
	srcfile       = select_dir+'hb/static/champ_static/template/vessel_performance.xlsx' #template
	dstroot       = select_dir+'/vessel_performance.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	      = os.path.dirname(__file__)
	location      = (my_dir+'/vessel_performance.xlsx')
	wb 	   	      = load_workbook(my_dir+'/vessel_performance.xlsx')
	ws     	      = wb.get_sheet_by_name("Vessel Performance")
	thin_border   = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style      = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='right'))
	align_style   = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
 	img_path	  = select_dir+'hb/static/champ_static/img/bw.png'
 	img 		  = Image(img_path)
 	ws.add_image(img, 'A1')
	client_name   = request.POST['client']
	file_name     = client_name+'_vessel_performance.xlsx'
	ws.cell('E4').value = client_name
	i = 10
	j = 1
	for ft in vess_details:
		ship_name     = ft['Ship Name']
		total_voyages = ft['Total Voyages']
		act_total 	  = ft['Act.FO (MT)']
		proj_total    = ft['Proj.FO (MT)']
		avg_pi        = ft['AVG PI']
		s_no   		  = j
		ws.cell('A'+str(i)).value = j
		ws.cell('B'+str(i)).value = ship_name
		ws.cell('C'+str(i)).value = total_voyages
		ws.cell('D'+str(i)).value = float(act_total)
		ws.cell('E'+str(i)).value = float(proj_total)
		ws.cell('F'+str(i)).value = abs(float(avg_pi))

		ws.cell('A'+str(i)).style = align_style
		ws.cell('B'+str(i)).style = align_style
		ws.cell('c'+str(i)).style = align_style
		ws.cell('D'+str(i)).style = align_style
		ws.cell('E'+str(i)).style = align_style
		ws.cell('F'+str(i)).style = align_style
		j+=1
		i+=1
	j+=1
	row_count 	= ws.max_row
	_styles 		= Style(font=Font(name='Arial', size=11, bold=True),alignment=Alignment(horizontal='center'),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_sum_actual_total  = 'D'+str(row_count)
	_sum_proj_total    = 'E'+str(row_count)
	_avg_pi            = 'F'+str(row_count)+","+str('">0"')
	ws.cell('D'+str(row_count+1)).value = "=Sum(D10:"+str(_sum_actual_total)+")"
	ws.cell('E'+str(row_count+1)).value = "=Sum(E10:"+str(_sum_proj_total)+")"
	ws.cell('F'+str(row_count+1)).value = "=ROUND(AVERAGEIF(F10:"+str(_avg_pi)+"),1)"
	ws.cell('D'+str(row_count+1)).number_format = '0.0'
	ws.cell('E'+str(row_count+1)).number_format = '0.0'
	ws.cell('F'+str(row_count+1)).number_format = '0.0'

	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles

	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))

def fleet_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client    = request.GET['client']
	file_name = client+"_fleet_performance.xlsx"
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

def perf_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client    = request.GET['client']
	file_name = client+"_vessel_performance.xlsx"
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

def export_voyage_manager_performance(request):
	vm_details    = json.loads(request.GET['vm_perf'])
	select_dir    = os.path.dirname(__file__)[:19]
	srcfile       = select_dir+'hb/static/champ_static/template/voyage_performance.xlsx'
	dstroot       = select_dir+'/voyage_performance.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	      = os.path.dirname(__file__)
	location      = (my_dir+'/voyage_performance.xlsx')
	wb 	   	      = load_workbook(my_dir+'/voyage_performance.xlsx')
	ws     	      = wb.get_sheet_by_name("Voyage Performance")
	thin_border   = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style      = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border)
	align_style   = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
 	img_path	  = select_dir+'hb/static/champ_static/img/bw.png'
 	img 		  = Image(img_path)
 	ws.add_image(img, 'A1')
	client_name   = request.GET['client']
	file_name     = client_name+'_voyage_performance.xlsx'
	ws.cell('G2').value = client_name

	i = 10
	j = 1
	c = 1
	for ft in vm_details:
		if ft['Total Act.FOC']:
			vm_name       = ft['Voyage Manager']
			total_voyages = ft['Total Voyages']
			act_total	  = ft['Total Act.FOC']
			proj_total	  = ft['Total Proj.FOC']
			variance	  = ft['Variance (%)']
			s_no   		  = j

			ws.cell('A'+str(i)).value = c
			ws.cell('B'+str(i)).value = vm_name
			ws.cell('C'+str(i)).value = total_voyages
			ws.cell('D'+str(i)).value = float(act_total)
			ws.cell('E'+str(i)).value = float(proj_total)
			ws.cell('F'+str(i)).value = abs(float(variance))

			ws.cell('A'+str(i)).style = align_style
			ws.cell('B'+str(i)).style = my_style
			ws.cell('c'+str(i)).style = align_style
			ws.cell('D'+str(i)).style = align_style
			ws.cell('E'+str(i)).style = align_style
			ws.cell('F'+str(i)).style = align_style

			i+=1
			c+=1
		j+=1

	row_count 	= ws.max_row
	_styles 	= Style(font=Font(name='Arial', size=11, bold=True),alignment=Alignment(horizontal='center'),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_sum_actual_total  = 'D'+str(row_count)
	_sum_proj_total    = 'E'+str(row_count)
	_avg_variance      = 'F'+str(row_count)+","+str('">0"')
	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).value = "=Sum(D10:"+str(_sum_actual_total)+")"
	ws.cell('E'+str(row_count+1)).value = "=Sum(E10:"+str(_sum_proj_total)+")"
	ws.cell('F'+str(row_count+1)).value = "=AVERAGEIF(F10:"+str(_avg_variance)+")"
	ws.cell('D'+str(row_count+1)).number_format = '0.0'
	ws.cell('E'+str(row_count+1)).number_format = '0.0'
	ws.cell('F'+str(row_count+1)).number_format = '0.0'
	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))

def voyage_manager_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client    = request.GET['client']
	file_name = client+"_voyage_performance.xlsx"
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

@csrf_exempt
def export_variance_report(request):
	vari_details  = json.loads(request.POST['variance_perf'])
	start_date    = request.POST['start_date']
	end_date 	  = request.POST['end_date']
	date11 	  	  = datetime.now() - timedelta(days=365)
	date1  	  	  = date11.strftime('%Y-%m-%d')
	current_date  = datetime.now().date()
	if start_date=='NaN-NaN-NaN' and end_date=='NaN-NaN-NaN':
		start_date = date1
		end_date   = current_date
	else:
		start_date = start_date
		end_date   = end_date

	select_dir    = os.path.dirname(__file__)[:19]
	srcfile       = select_dir+'hb/static/champ_static/template/variance_performance.xlsx'
	dstroot       = select_dir+'/variance_performance.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	      = os.path.dirname(__file__)
	location      = (select_dir+'/variance_performance.xlsx')
	wb 	   	      = load_workbook(my_dir+'/variance_performance.xlsx')
	ws     	      = wb.get_sheet_by_name("Variance Performance")
	thin_border   = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style      = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border)
	align_style   = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
 	img_path	  = select_dir+'hb/static/champ_static/img/bw.png'
 	img 		  = Image(img_path)
 	ws.add_image(img, 'A1')
	client_name   = request.POST['client']
	file_name     = client_name+'_variance_performance.xlsx'
	ws.cell('E4').value = client_name
	try:
		format_startdate  	= (start_date)
		format_start_date	= datetime.strptime(str(format_startdate), "%Y-%m-%d").strftime('%d/%b/%Y')
		format_enddate  	= end_date
		format_end_date		= datetime.strptime(str(format_enddate), "%Y-%m-%d").strftime('%d/%b/%Y')
		ws.cell('A4').value = str(format_start_date)+' to '+str(format_end_date)
	except:
		pass

	i = 10
	j = 1
	c = 1
	total_act_total  = 0
	total_proj_total = 0
	act_total  = 0
	proj_total = 0
	for ft in vari_details:
		if ft['Act.Cons(MT)']:
			vm_name       = ft['Vessel']
			total_voyages = ft['Total Voyages']
			act_total	  = ft['Act.Cons(MT)']
			proj_total	  = ft['Proj.Cons(MT)']
			variance	  = ft['Variance (%)']
			s_no   		  = j

			ws.cell('A'+str(i)).value = c
			ws.cell('B'+str(i)).value = vm_name
			ws.cell('C'+str(i)).value = total_voyages
			ws.cell('D'+str(i)).value = float(act_total)
			ws.cell('E'+str(i)).value = float(proj_total)
			ws.cell('F'+str(i)).value = abs(float(variance))




			ws.cell('A'+str(i)).style = align_style
			ws.cell('B'+str(i)).style = align_style
			ws.cell('c'+str(i)).style = align_style
			ws.cell('D'+str(i)).style = align_style
			ws.cell('E'+str(i)).style = align_style
			ws.cell('F'+str(i)).style = align_style
			i+=1
			c+=1
		j+=1

	row_count 		   = ws.max_row
	_styles 		   = Style(font=Font(name='Arial', size=11, bold=True),alignment=Alignment(horizontal='center'),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_sum_actual_total  = 'D'+str(row_count)
	_sum_proj_total    = 'E'+str(row_count)
	#_avg_variance      = 'F'+str(row_count)+","+str('">0"')
	_avg_variance      = 'F'+str(row_count)

	ws.cell('D'+str(row_count+1)).value = "=Sum(D10:"+str(_sum_actual_total)+")"
	ws.cell('E'+str(row_count+1)).value = "=Sum(E10:"+str(_sum_proj_total)+")"
	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).value = "=ROUND(AVERAGE(F10:"+str(_avg_variance)+"),1)"
	ws.cell('F'+str(row_count+1)).number_format = '0.0'

	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))

def variance_report_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client    = request.GET['client']
	file_name = client+"_variance_performance.xlsx"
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


@csrf_exempt
def export_filter_report(request):
	filter_details = json.loads(request.POST['filter_details'])
	client         = request.POST['client']
	select_dir     = os.path.dirname(__file__)[:19]
	srcfile        = select_dir+'hb/static/champ_static/template/master_filter.xlsx'
	dstroot        = select_dir+'/master_filter.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	       = os.path.dirname(__file__)
	location       = (my_dir+'/master_filter.xlsx')
	wb 	   	       = load_workbook(my_dir+'/master_filter.xlsx')
	ws     	       = wb.get_sheet_by_name("Master Filter")
	thin_border    = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style       = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
	align_style    = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='right'))
 	img_path	   = select_dir+'hb/static/champ_static/img/bw.png'
 	img 		   = Image(img_path)
 	ws.add_image(img, 'A1')
	file_name     = client+'_master_filter.xlsx'
	ws.cell('K4').value = client

	i = 10
	j = 1
	c = 1
	for f in filter_details:
		vessel_name = f['Vessel Name']
		voyage_no   = f['Voy No']
		vm_name     = f['Voyage Manager']
		grade_name  = f['Grade Name']
		load_port   = f['Load Port']
		etd_load    = f['ATD Load Date']
		disch_port  = f['Disch Port']
		disch_date  = f['Disch Date']
		load_temp   = f['Load Temp oC']
		disch_temp  = f['Disch Temp oC']
		trans_temp  = f['Trans Temp oC']

		try:
			if load_temp:
				lt = float(load_temp)
			else:
				lt = 0

			if trans_temp:
				tt = float(trans_temp)
			else:
				tt = 0

			if disch_temp:
				dt = float(disch_temp)
			else:
				dt = 0


			ws.cell('A'+str(i)).value = c
			ws.cell('B'+str(i)).value = vessel_name
			ws.cell('C'+str(i)).value = voyage_no
			ws.cell('D'+str(i)).value = vm_name
			ws.cell('E'+str(i)).value = grade_name
			ws.cell('F'+str(i)).value = load_port
			ws.cell('G'+str(i)).value = etd_load
			ws.cell('H'+str(i)).value = disch_port
			ws.cell('I'+str(i)).value = disch_date

			ws.cell('J'+str(i)).value = lt
			ws.cell('K'+str(i)).value = tt
			ws.cell('L'+str(i)).value = dt
		except:
			pass

		ws.cell('A'+str(i)).style = my_style
		ws.cell('B'+str(i)).style = my_style
		ws.cell('c'+str(i)).style = my_style
		ws.cell('D'+str(i)).style = my_style
		ws.cell('E'+str(i)).style = my_style
		ws.cell('F'+str(i)).style = my_style
		ws.cell('G'+str(i)).style = my_style
		ws.cell('H'+str(i)).style = my_style
		ws.cell('I'+str(i)).style = my_style
		ws.cell('J'+str(i)).style = align_style
		ws.cell('K'+str(i)).style = align_style
		ws.cell('L'+str(i)).style = align_style

		ws.cell('J'+str(i)).number_format = '0.0'
		ws.cell('K'+str(i)).number_format = '0.0'
		ws.cell('L'+str(i)).number_format = '0.0'

		i+=1
		c+=1
	j+=1

	row_count 		   = ws.max_row
	_styles 		   = Style(font=Font(name='Arial', size=11, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_sum_actual_total  = 'D'+str(row_count)
	_sum_proj_total    = 'E'+str(row_count)
	_avg_load_temp     = 'J'+str(row_count)+","+str('">0"')
	_avg_trans_temp    = 'K'+str(row_count)+","+str('">0"')
	_avg_disch_temp    = 'L'+str(row_count)+","+str('">0"')

	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles
	ws.cell('G'+str(row_count+1)).style = _styles
	ws.cell('H'+str(row_count+1)).style = _styles
	ws.cell('I'+str(row_count+1)).style = _styles

	ws.cell('J'+str(row_count+1)).value = "=ROUND(AVERAGEIF(J10:"+str(_avg_load_temp)+"),1)"
	ws.cell('K'+str(row_count+1)).value = "=ROUND(AVERAGEIF(K10:"+str(_avg_trans_temp)+"),1)"
	ws.cell('L'+str(row_count+1)).value = "=ROUND(AVERAGEIF(L10:"+str(_avg_disch_temp)+"),1)"
	ws.cell('J'+str(row_count+1)).number_format = '0.0'
	ws.cell('K'+str(row_count+1)).number_format = '0.0'
	ws.cell('L'+str(row_count+1)).number_format = '0.0'

	ws.cell('J'+str(row_count+1)).style = _styles
	ws.cell('K'+str(row_count+1)).style = _styles
	ws.cell('L'+str(row_count+1)).style = _styles

	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))

def filter_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client    						= request.GET['client']
	file_name 						= client+"_master_filter.xlsx"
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

def export_vm_performance(request):
	vm_details     = json.loads(request.GET['vm_table'])
	client         = request.GET['client']
	select_dir     = os.path.dirname(__file__)[:19]
	srcfile        = select_dir+'hb/static/champ_static/template/vm_performance.xlsx'
	dstroot        = select_dir+'/vm_performance.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	       = os.path.dirname(__file__)
	location       = (my_dir+'/vm_performance.xlsx')
	wb 	   	       = load_workbook(my_dir+'/vm_performance.xlsx')
	ws     	       = wb.get_sheet_by_name("Voyage Manager Performance")
	thin_border    = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style       = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
	align_style    = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='right'))
 	img_path	   = select_dir+'hb/static/champ_static/img/bw.png'
 	img 		   = Image(img_path)
 	ws.add_image(img, 'A1')
	file_name     = client+'_vm_performance.xlsx'
	ws.cell('E4').value = client
	i = 10
	j = 1
	c = 1
	total_act_total  = 0
	total_proj_total = 0
	act_total  = 0
	proj_total = 0
	for ft in vm_details:
		if ft['Act.FO (MT)']:
			vessel_name   = ft['Vessel Name']
			voyages_no    = ft['Voyage No']
			act_total	  = ft['Act.FO (MT)']
			proj_total	  = ft['Proj.FO (MT)']
			variance	  = ft['Variance (%)']

			ws.cell('A'+str(i)).value = c
			ws.cell('B'+str(i)).value = vessel_name
			ws.cell('C'+str(i)).value = voyages_no
			ws.cell('D'+str(i)).value = float(act_total)
			ws.cell('E'+str(i)).value = float(proj_total)
			ws.cell('F'+str(i)).value = abs(float(variance))

			ws.cell('A'+str(i)).style = my_style
			ws.cell('B'+str(i)).style = my_style
			ws.cell('c'+str(i)).style = my_style
			ws.cell('D'+str(i)).style = my_style
			ws.cell('E'+str(i)).style = my_style
			ws.cell('F'+str(i)).style = my_style
			i+=1
			c+=1
		j+=1

	row_count 		   = ws.max_row
	_styles 		   = Style(font=Font(name='Arial', size=11, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_sum_actual_total  = 'D'+str(row_count)
	_sum_proj_total    = 'E'+str(row_count)
	_avg_variance      = 'F'+str(row_count)+","+str('">0"')

	ws.cell('D'+str(row_count+1)).value = "=Sum(D10:"+str(_sum_actual_total)+")"
	ws.cell('E'+str(row_count+1)).value = "=Sum(E10:"+str(_sum_proj_total)+")"
	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).value = "=AVERAGEIF(F10:"+str(_avg_variance)+")"
	ws.cell('F'+str(row_count+1)).number_format = '0.0'

	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))

def vm_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client    						= request.GET['client']
	file_name 						= client+"_vm_performance.xlsx"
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

@csrf_exempt
def export_actual_details(request):
	ir_details 	   = json.loads(request.POST['ir_table'])
	client         = request.POST['client']
	select_dir     = os.path.dirname(__file__)[:19]
	srcfile        = select_dir+'hb/static/champ_static/template/actual_performance.xlsx'
	dstroot        = select_dir+'/actual_performance.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	       = os.path.dirname(__file__)
	location       = (my_dir+'/actual_performance.xlsx')
	wb 	   	       = load_workbook(my_dir+'/actual_performance.xlsx')
	ws     	       = wb.get_sheet_by_name("Actual Performance")
	thin_border    = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style       = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
	align_style    = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='right'))
 	img_path		= select_dir+'hb/static/champ_static/img/bw.png'
 	img 		   = Image(img_path)
 	ws.add_image(img, 'A1')
	file_name     = client+'_actual_performance.xlsx'
	ws.cell('E4').value = client
	i = 10
	j = 1
	c = 1
	total_act_total  = 0
	total_proj_total = 0
	act_total  = 0
	proj_total = 0
	for ft in ir_details:
		if ft['Total Act.FO Cons.(MT)']:
			vessel_name   = ft['Ship Name']
			voyages_no    = ft['Voyage No.']
			act_total	  = ft['Total Act.FO Cons.(MT)']
			vm_name 	  = ft['Voyage Manager']

			ws.cell('A'+str(i)).value = c
			ws.cell('B'+str(i)).value = vessel_name
			ws.cell('C'+str(i)).value = vm_name
			ws.cell('D'+str(i)).value = voyages_no
			ws.cell('E'+str(i)).value = float(act_total)

			ws.cell('A'+str(i)).style = my_style
			ws.cell('B'+str(i)).style = my_style
			ws.cell('c'+str(i)).style = my_style
			ws.cell('D'+str(i)).style = my_style
			ws.cell('E'+str(i)).style = my_style

			i+=1
			c+=1
		j+=1

	row_count 		   = ws.max_row
	_styles 		   = Style(font=Font(name='Arial', size=11, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_sum_actual_total  = 'E'+str(row_count)
	ws.cell('E'+str(row_count+1)).value = "=Sum(E10:"+str(_sum_actual_total)+")"
	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('A'+str(row_count+1)).number_format = '0.0'

	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))

def actual_details_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client    						= request.GET['client']
	file_name 						= client+"_actual_performance.xlsx"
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


@csrf_exempt
def export_proj_details(request):
	ir_details 	   = json.loads(request.POST['ir_proj_table'])
	client         = request.POST['client']
	select_dir     = os.path.dirname(__file__)[:19]
	srcfile        = select_dir+'hb/static/champ_static/template/proj_performance.xlsx'
	dstroot        = select_dir+'/proj_performance.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	       = os.path.dirname(__file__)
	location       = (my_dir+'/proj_performance.xlsx')
	wb 	   	       = load_workbook(my_dir+'/proj_performance.xlsx')
	ws     	       = wb.get_sheet_by_name("Proj Performance")
	thin_border    = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style       = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
	align_style    = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='right'))
 	img_path	   = select_dir+'hb/static/champ_static/img/bw.png'
 	img 		   = Image(img_path)
 	ws.add_image(img, 'A1')
	file_name     = client+'_proj_performance.xlsx'
	ws.cell('E4').value = client
	i = 10
	j = 1
	c = 1
	total_act_total  = 0
	total_proj_total = 0
	act_total  = 0
	proj_total = 0
	for ft in ir_details:
		if ft['Total Proj.FO Cons.(MT)']:
			vessel_name   = ft['Ship Name']
			voyages_no    = ft['Voyage No.']
			proj_total	  = ft['Total Proj.FO Cons.(MT)']
			vm_name 	  = ft['Voyage Manager']

			ws.cell('A'+str(i)).value = c
			ws.cell('B'+str(i)).value = vessel_name
			ws.cell('C'+str(i)).value = vm_name
			ws.cell('D'+str(i)).value = voyages_no
			ws.cell('E'+str(i)).value = float(proj_total)

			ws.cell('A'+str(i)).style = my_style
			ws.cell('B'+str(i)).style = my_style
			ws.cell('c'+str(i)).style = my_style
			ws.cell('D'+str(i)).style = my_style
			ws.cell('E'+str(i)).style = my_style

			i+=1
			c+=1
		j+=1

	row_count 		   = ws.max_row
	_styles 		   = Style(font=Font(name='Arial', size=11, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_sum_actual_total  = 'E'+str(row_count)
	ws.cell('E'+str(row_count+1)).value = "=Sum(E10:"+str(_sum_actual_total)+")"
	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('A'+str(row_count+1)).number_format = '0.0'

	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))


@csrf_exempt
def proj_details_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client    						= request.GET['client']

	file_name 						= client+"_proj_performance.xlsx"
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

@csrf_exempt
def export_variance_details(request):
	vari_details   = json.loads(request.POST['variance_table'])
	print '>>>>>',vari_details
	client         = request.POST['client']
	select_dir     = os.path.dirname(__file__)[:19]
	srcfile        = select_dir+'hb/static/champ_static/template/variance_details.xlsx'
	dstroot        = select_dir+'/variance_details.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	       = os.path.dirname(__file__)
	location       = (my_dir+'/variance_details.xlsx')
	wb 	   	       = load_workbook(my_dir+'/variance_details.xlsx')
	ws     	       = wb.get_sheet_by_name("Variance Performance")
	thin_border    = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style       = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
	align_style    = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='right'))
 	img_path	   = select_dir+'hb/static/champ_static/img/bw.png'
 	img 		   = Image(img_path)
 	ws.add_image(img, 'A1')
	file_name     = client+'_variance_details.xlsx'
	ws.cell('F4').value = client
	i = 10
	j = 1
	c = 1
	total_act_total  = 0
	total_proj_total = 0
	act_total  = 0
	proj_total = 0
	for ft in vari_details:
		if ft['Total Act.FO Cons.(MT)']:
			vessel_name   = ft['Ship Name']
			voyages_no    = ft['Voyage No.']
			act_total	  = ft['Total Act.FO Cons.(MT)']
			proj_total	  = ft['Total Proj.FO Cons.(MT)']
			variance	  = ft['Variance (%)']
			vm_name 	  = ft['Voyage Manager']
			ws.cell('A'+str(i)).value = c
			ws.cell('B'+str(i)).value = vessel_name
			ws.cell('C'+str(i)).value = vm_name
			ws.cell('D'+str(i)).value = voyages_no
			ws.cell('E'+str(i)).value = float(act_total)
			ws.cell('F'+str(i)).value = float(proj_total)
			ws.cell('G'+str(i)).value = abs(float(variance))
			ws.cell('A'+str(i)).style = my_style
			ws.cell('B'+str(i)).style = my_style
			ws.cell('c'+str(i)).style = my_style
			ws.cell('D'+str(i)).style = my_style
			ws.cell('E'+str(i)).style = my_style
			ws.cell('F'+str(i)).style = my_style
			ws.cell('G'+str(i)).style = my_style
			i+=1
			c+=1
		j+=1

	row_count 		   = ws.max_row
	_styles 		   = Style(font=Font(name='Arial', size=11, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_sum_actual_total  = 'E'+str(row_count)
	_sum_proj_total    = 'F'+str(row_count)
	_avg_variance      = 'G'+str(row_count)+","+str('">0"')
	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles
	ws.cell('G'+str(row_count+1)).style = _styles
	ws.cell('A'+str(row_count+1)).number_format = '0.0'

	ws.cell('G'+str(row_count+1)).value = "=ROUND(AVERAGEIF(G10:"+str(_avg_variance)+"),1)"
	ws.cell('E'+str(row_count+1)).value = "=Sum(E10:"+str(_sum_actual_total)+")"
	ws.cell('F'+str(row_count+1)).value = "=Sum(F10:"+str(_sum_proj_total)+")"
	ws.cell('A'+str(row_count+1)).number_format = '0.0'
	ws.cell('E'+str(row_count+1)).number_format = '0.0'
	ws.cell('F'+str(row_count+1)).number_format = '0.0'

	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))

def proj_variance_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client    						= request.GET['client']
	file_name 						= client+"_variance_details.xlsx"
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

@csrf_exempt
def export_completed_voyages_details(request):
	completed_details   = json.loads(request.POST['completed_voyages'])
	client         = request.POST['client']
	select_dir     = os.path.dirname(__file__)[:19]
	srcfile        = select_dir+'hb/static/champ_static/template/completed_voyage.xlsx'
	dstroot        = select_dir+'/completed_voyage.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	       = os.path.dirname(__file__)
	location       = (my_dir+'/completed_voyage.xlsx')
	wb 	   	       = load_workbook(my_dir+'/completed_voyage.xlsx')
	ws     	       = wb.get_sheet_by_name("Completed Voyages")
	thin_border    = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style       = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
	align_style    = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='right'))
 	img_path	   = select_dir+'hb/static/champ_static/img/bw.png'
 	img 		   = Image(img_path)
 	ws.add_image(img, 'A1')
	file_name     = client+'_completed_voyage.xlsx'
	ws.cell('F4').value = client
	i = 10
	j = 1
	c = 1
	total_act_total  = 0
	total_proj_total = 0
	act_total  = 0
	proj_total = 0
	for ft in completed_details:
		if ft['Total Act.FO Cons.(MT)']:
			vessel_name   = ft['Ship Name']
			voyages_no    = ft['Voyage No.']
			act_total	  = ft['Total Act.FO Cons.(MT)']
			proj_total	  = ft['Total Proj.FO Cons.(MT)']
			variance	  = ft['Variance (%)']
			vm_name 	  = ft['Voyage Manager']
			ws.cell('A'+str(i)).value = c
			ws.cell('B'+str(i)).value = vessel_name
			ws.cell('C'+str(i)).value = vm_name
			ws.cell('D'+str(i)).value = voyages_no
			ws.cell('E'+str(i)).value = float(act_total)
			ws.cell('F'+str(i)).value = float(proj_total)
			ws.cell('G'+str(i)).value = abs(float(variance))

			ws.cell('A'+str(i)).style = my_style
			ws.cell('B'+str(i)).style = my_style
			ws.cell('c'+str(i)).style = my_style
			ws.cell('D'+str(i)).style = my_style
			ws.cell('E'+str(i)).style = my_style
			ws.cell('F'+str(i)).style = my_style
			ws.cell('G'+str(i)).style = my_style

			i+=1
			c+=1
		j+=1

	row_count 		   = ws.max_row
	_styles 		   = Style(font=Font(name='Arial', size=11, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_sum_actual_total  = 'E'+str(row_count)
	_sum_proj_total    = 'F'+str(row_count)
	_avg_variance      = 'G'+str(row_count)+","+str('">0"')
	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles
	ws.cell('G'+str(row_count+1)).style = _styles
	ws.cell('G'+str(row_count+1)).value = "=ROUND(AVERAGEIF(G10:"+str(_avg_variance)+"),1)"
	ws.cell('E'+str(row_count+1)).value = "=Sum(E10:"+str(_sum_actual_total)+")"
	ws.cell('F'+str(row_count+1)).value = "=Sum(F10:"+str(_sum_proj_total)+")"
	ws.cell('A'+str(row_count+1)).number_format = '0.0'
	ws.cell('E'+str(row_count+1)).number_format = '0.0'
	ws.cell('F'+str(row_count+1)).number_format = '0.0'
	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))

def completed_voyages_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	client    						= request.GET['client']
	file_name 						= client+"_completed_voyage.xlsx"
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

def export_voyage_details(request):
	vp_details     = json.loads(request.GET['vp_table'])
	client         = request.GET['client']
	ship_name      = request.GET['ship_name']
	select_dir     = os.path.dirname(__file__)[:19]
	srcfile        = select_dir+'hb/static/champ_static/template/all_voyage_details.xlsx'
	dstroot        = select_dir+'/all_voyage_details.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	       = os.path.dirname(__file__)
	location       = (my_dir+'/all_voyage_details.xlsx')
	wb 	   	       = load_workbook(my_dir+'/all_voyage_details.xlsx')
	ws     	       = wb.get_sheet_by_name("Voyage Summary")
	thin_border    = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style       = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
	align_style    = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
 	img_path	   = select_dir+'hb/static/champ_static/img/bw.png'
 	img 		   = Image(img_path)
 	ws.add_image(img, 'A1')
	file_name     = ship_name+'_all_voyage_details.xlsx'
	ws.cell('D4').value = ship_name
	i = 10
	j = 1
	c = 1
	total_act_total  = 0
	total_proj_total = 0
	act_total  = 0
	proj_total = 0
	for ft in vp_details:
		if ft['Act.FO (MT)']:
			voyages_no    = ft['Voyage No']
			act_total	  = ft['Act.FO (MT)']
			proj_total	  = ft['Proj.FO (MT)']
			variance	  = ft['Variance (%)']
			etd_date      = ft['ATD Disch.Port']

			ws.cell('A'+str(i)).value = c
			ws.cell('B'+str(i)).value = voyages_no
			ws.cell('C'+str(i)).value = float(act_total)
			ws.cell('D'+str(i)).value = float(proj_total)
			ws.cell('E'+str(i)).value = abs(float(variance))
			ws.cell('F'+str(i)).value = etd_date

			ws.cell('A'+str(i)).style = align_style
			ws.cell('B'+str(i)).style = align_style
			ws.cell('c'+str(i)).style = align_style
			ws.cell('D'+str(i)).style = align_style
			ws.cell('E'+str(i)).style = align_style
			ws.cell('F'+str(i)).style = align_style
			i+=1
			c+=1
		j+=1

	row_count 		   = ws.max_row
	_styles 		   = Style(font=Font(name='Arial', size=11, bold=True),alignment=Alignment(horizontal='center'),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_sum_actual_total  = 'C'+str(row_count)
	_sum_proj_total    = 'D'+str(row_count)
	_avg_variance      = 'E'+str(row_count)+","+str('">0"')
	ws.cell('E'+str(row_count+1)).value = "=ROUND(AVERAGEIF(E10:"+str(_avg_variance)+"),1)"
	ws.cell('C'+str(row_count+1)).value = "=Sum(C10:"+str(_sum_actual_total)+")"
	ws.cell('D'+str(row_count+1)).value = "=Sum(D10:"+str(_sum_proj_total)+")"
	ws.cell('E'+str(row_count+1)).number_format = '0.0'
	ws.cell('C'+str(row_count+1)).number_format = '0.0'
	ws.cell('D'+str(row_count+1)).number_format = '0.0'

	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles
	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))

def voyage_details_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
    # client    						= request.GET['client']
	ship_name 						= request.GET['ship_name']
	file_name 						= ship_name+"_all_voyage_details.xlsx"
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