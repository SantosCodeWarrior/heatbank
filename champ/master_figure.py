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

def master_figure_details(request):
	if request.user.is_authenticated():
		user       = models.Users.objects.filter(user=request.user)[0]
		user_type  = user.user_type
		vm_id      = user.voyage_manager_id
		shp_id     = user.ship_id
		cl_id      = user.client_id

		context={
		'vmID' : vm_id,
		'clID' : cl_id,
		}
		return render_to_response('champ/data_display/master_figure/figure.html',context)
	else:
		return HttpResponseRedirect('/champ/user_login')


@csrf_exempt
def get_eeoi_details(request):
	clientID 	 = request.POST['clientID']
	date11 	 	 = datetime.now() - timedelta(days=730)
	date1  	 	 = date11.strftime('%Y-%m-%d')
	pool_details = models.Pool.objects.filter(client_id=clientID)
	master_array = []
	all_fuel     = 0
	s_no 		 = 1
	for pl in pool_details:
		ship_details = models.Ship.objects.filter(pool_id=pl.id)
		for sh in ship_details:
			#if sh.id =='443' and sh.id='622':
			voyage_details 	= models.Voyage.objects.filter(ship_id=sh.id,max_etd_discharge__gte=date1,cancel_voyage=None).exclude(pv_complete_date=None).exclude(max_etd_discharge=None)
			ship_det  		= []
			actual_fo 		= 0
			proj_fo   		= 0
			act_total    	= 0
			net_saving 		= 0
			total_saving    = 0
			raises   		= 0
			no_day 			= 0

			for x in voyage_details:
				ee_det 		= models.eeoi.objects.filter(voyage_id=x.id)
				voyage_no 	= x.voyage_no

				for ee in ee_det:
					act_total+=ee.actual_total
					actual_fo+= ee.actual_to_maintain
					raises+=ee.bench_to_raise
					if ee.no_of_day:
						no_day+=ee.no_of_day
				actual     = actual_fo
				act_total  = act_total
				get_raise  = raises
				if get_raise:
					raises = round(get_raise,1)
				else:
					raises = 0
				get_no_day = no_day
				if x.ship_id not in ship_det:
					ship_det.append(x.ship_id)

			get_single_ship = ship_det
			if get_single_ship:
				single_ship_id   = str(get_single_ship[0])
				get_single_ship  = ship_det
				number_of_ship   = models.Voyage.objects.filter(ship_id=single_ship_id,max_etd_discharge__gte=date1,cancel_voyage=None).values('ship_id').annotate(Count('ship_id')).exclude(pv_complete_date=None).exclude(max_etd_discharge=None)
				for xx in number_of_ship:
					shipID      = xx['ship_id']
					ship_detail = models.Ship.objects.filter(id=shipID).first()
					both 		= ship_detail.ship_name
					#print '________',xx['ship_id__count'],'_______',ship_detail.ship_name,'______',x.id,'_______',get_no_day
					if get_no_day:
						per_day_con = (actual/get_no_day)
						if per_day_con:
							per_day_cons = round(per_day_con,1)
						else:
							per_day_cons = 0

						per_day_raise = (raises/get_no_day)
						if per_day_raise:
							per_day_raises = round(per_day_raise,1)
						else:
							per_day_raises = 0

						per_day_total = act_total/get_no_day
						if per_day_total:
							per_total = round(per_day_total,1)
						else:
							per_total = 0

					if shipID!=0:
						master_array.append({
						'total_voyages'     : xx['ship_id__count'],
						'both'     	   	    : both,
						'actual_maintain'   : round(actual,1),
						'vessel'            : ship_detail.ship_name,
						'voyage_id'         : ee.voyage_id,
						's_no' 				: s_no,
						'ship_id'			: ship_detail.id,
						'vm_name' 			: x.ship.pool.client.client_name,
						'no_of_day' 		: get_no_day,
						'actual_total'    	: act_total,
						'raises' 			: raises,
						'per_day_cons'      : per_day_cons,
						'per_day_raises'	: per_day_raises,
						'per_total' 		: per_total,
						})
					s_no+=1


	return HttpResponse(json.dumps(master_array))

def get_vessel_details(request):
	shipID     = request.GET['shipID']
# 	date11     = datetime.now() - timedelta(days=730)
	date_start =	'2015-06-01'
	#date_start = date_start.strftime('%Y-%m-%d')
# 	date1      = date11.strftime('%Y-%m-%d')
	ship_name  = models.Ship.objects.filter(id=shipID).first()
	vg_details = models.Voyage.objects.filter(max_etd_discharge__gte=date_start,ship_id=shipID,cancel_voyage=None).exclude(pv_complete_date=None).exclude(max_etd_discharge=None)
	ship_array = []
	s_no       = 1
	for v in vg_details:
		eeoi_details = models.eeoi.objects.filter(voyage_id=v.id)
		for ee in eeoi_details:
			if ee.actual_to_maintain:
				per_day_actual = round((ee.actual_to_maintain/ee.no_of_day),1)
			else:
				per_day_actual = 0.0

			if ee.actual_to_maintain:
				actual_maintain = round(ee.actual_to_maintain,1)
			else:
				actual_maintain = 0.0

			if ee.bench_to_raise:
				per_day_raise = round((ee.bench_to_raise/ee.no_of_day),1)
			else:
				per_day_raise = 0.0

			if ee.bench_to_raise:
				bnch_raise = round(ee.bench_to_raise,1)
			else:
				bnch_raise = 0.0

			if ee.actual_total:
				act_tal    = round(ee.actual_total,1)
				total_cons = round(ee.actual_total/ee.no_of_day,1)
			else:
				act_tal    = 0.0
				total_cons = 0.0

			if ee.total_pi==None:
				display = 'none'
				color   = ''
			else:
				display = ''
				color   = '#def0f9'

			if ee.no_of_day:
				day_wise = ee.no_of_day
			else:
				day_wise = ''

			if ee.total_pi:
				pi = round(ee.total_pi,1)
			else:
				pi = ''


			ship_array.append({
				'actual_maintain' : actual_maintain,
				'voyage' 		  : v.voyage_no,
				'vessel' 		  : v.ship.ship_name,
				's_no' 			  : s_no,
				'days' 			  : day_wise,
				'raises' 		  : bnch_raise,
				'act_total' 	  : act_tal,
				'per_day_actual'  : per_day_actual,
				'voyID'   		  : ee.voyage_id,
				'pi' 			  : pi,
				'per_day_raise'   : per_day_raise,
				'total_cons'      : total_cons,
				'display' 		  : display,
				'grade'			  : ee.cargo.cargo_grade.cargo_grade_name,
				'color' 		  : color,
				})

			if ee.total_pi==None:
				s_no=s_no-1+1
			else:
				s_no+=1
	vessel_name = ship_name.ship_name
	context={
	'ship_array' : ship_array,
	'ship_name'  : vessel_name,
	}
	return HttpResponse(json.dumps(context))


@csrf_exempt
def export_single_vessel_details(request):
	vp_details 	  = json.loads(request.POST['vp_table'])
	#ship_name     = json.loads(request.POST['ship_name'])
	select_dir    = os.path.dirname(__file__)[:19]
	srcfile       = select_dir+'hb/static/champ_static/template/Voyage_Summary.xlsx'
	dstroot       = select_dir+'/Voyage_Summary.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	      = os.path.dirname(__file__)
	location      = (my_dir+'/Voyage_Summary.xlsx')
	wb 	   	      = load_workbook(my_dir+'/Voyage_Summary.xlsx')
	ws     	      = wb.get_sheet_by_name("Sheet1")
	thin_border   = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style      = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='right'))
	align_style   = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
 	#img 		  = Image('hb/static/img/bw.png')
 	file_name     = 'Voyage_Summary.xlsx'
 	i = 3
 	j = 1

 	border_style = Style(fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))

 	for x in vp_details:
 		if x['']=='':
			ws.cell('A'+str(i)).value = ''
		else:
			ws.cell('A'+str(i)).value = x['S.No']
			ws.cell('A'+str(i)).style = border_style


 		if x['']!='':
			ws.cell('B'+str(i)).value = x['Vessel']
			ws.cell('C'+str(i)).value = x['No. of Voyages']
			ws.cell('A'+str(i)).style = border_style
		else:
			ws.cell('B'+str(i)).value = ''
			ws.cell('C'+str(i)).value = ''

 		ws.cell('D'+str(i)).value = x['No. of Days']
 		ws.cell('E'+str(i)).value = x['Actual Fuel Oil Cons. Maintain (MT)']
 		ws.cell('F'+str(i)).value = x['Actual Fuel Oil Cons. Raise  (MT)']
 		ws.cell('G'+str(i)).value = x['Actual Fuel Oil Cons. Total  (MT)']
 		ws.cell('H'+str(i)).value = x['Fuel Oil MT/Day Cons.Maintain  (MT)']
 		ws.cell('I'+str(i)).value = x['Fuel Oil MT/Day Cons.Raise  (MT)']
 		ws.cell('J'+str(i)).value = x['Fuel Oil MT/Day Cons.Total FO  (MT)']
 		ws.cell('A'+str(i)).style = align_style
 		ws.cell('B'+str(i)).style = align_style
 		ws.cell('C'+str(i)).style = align_style
 		ws.cell('D'+str(i)).style = align_style
		ws.cell('E'+str(i)).style = align_style
		ws.cell('F'+str(i)).style = align_style
		ws.cell('G'+str(i)).style = align_style
		ws.cell('H'+str(i)).style = align_style
		ws.cell('I'+str(i)).style = align_style
		ws.cell('J'+str(i)).style = align_style
 		i+=1
 		j+=1
	j+=1

	row_count 		= ws.max_row
	_styles 		= Style(font=Font(name='Arial', size=11, bold=True),alignment=Alignment(horizontal='center'),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles
	ws.cell('G'+str(row_count+1)).style = _styles
	ws.cell('H'+str(row_count+1)).style = _styles
	ws.cell('I'+str(row_count+1)).style = _styles
	ws.cell('J'+str(row_count+1)).style = _styles

 	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))


@csrf_exempt
def single_vessel_report_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	#shipname    					= request.POST['ship_name']
	file_name    					= "Voyage_Summary.xlsx"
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
	return HttpResponse(json.dumps('done'))


@csrf_exempt
def export_master_details(request):
	master_table  = json.loads(request.POST['master_table'])
	select_dir    = os.path.dirname(__file__)[:19]
	srcfile       = select_dir+'hb/static/champ_static/template/Master_Summary.xlsx'
	dstroot       = select_dir+'/Master_Summary.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	      = os.path.dirname(__file__)
	location      = (my_dir+'/Master_Summary.xlsx')
	wb 	   	      = load_workbook(my_dir+'/Master_Summary.xlsx')
	ws     	      = wb.get_sheet_by_name("Sheet1")
	thin_border   = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style      = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='right'))
	align_style   = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
 	#img 		  = Image('hb/static/img/bw.png')
 	file_name     = 'Master_Summary.xlsx'
 	i = 3
 	j = 1
 	for r in master_table:
 		ws.cell('A'+str(i)).value = r['S.No']
 		ws.cell('B'+str(i)).value = r['Vessel Name']
 		ws.cell('C'+str(i)).value = r['No. of Voyages']
 		ws.cell('D'+str(i)).value = r['Total No. of Days']
 		ws.cell('E'+str(i)).value = r['Actual Fuel Oil Cons.Maintain (MT)']
 		ws.cell('F'+str(i)).value = r['Actual Fuel Oil Cons.Raise (MT)']
 		ws.cell('G'+str(i)).value = r['Actual Fuel Oil Cons.Total (MT)']
 		ws.cell('H'+str(i)).value = r['Fuel Oil MT/Day Cons. Maintain (MT)']
 		ws.cell('I'+str(i)).value = r['Fuel Oil MT/Day Cons. Raise (MT)']
 		ws.cell('J'+str(i)).value = r['Fuel Oil MT/Day Cons. Total FO (MT)']
 		ws.cell('A'+str(i)).style = align_style
 		ws.cell('B'+str(i)).style = align_style
 		ws.cell('C'+str(i)).style = align_style
 		ws.cell('D'+str(i)).style = align_style
		ws.cell('E'+str(i)).style = align_style
		ws.cell('F'+str(i)).style = align_style
		ws.cell('G'+str(i)).style = align_style
		ws.cell('H'+str(i)).style = align_style
		ws.cell('I'+str(i)).style = align_style
		ws.cell('J'+str(i)).style = align_style
 		i+=1
 		j+=1
	j+=1

	row_count 		= ws.max_row
	_styles 		= Style(font=Font(name='Arial', size=11, bold=True),alignment=Alignment(horizontal='center'),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles
	ws.cell('G'+str(row_count+1)).style = _styles
	ws.cell('H'+str(row_count+1)).style = _styles
	ws.cell('I'+str(row_count+1)).style = _styles
	ws.cell('J'+str(row_count+1)).style = _styles
 	wb.save(my_dir+'/View_Over_ALL/'+file_name)
	return HttpResponse(json.dumps('done'))


def master_table_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	file_name    					= "Master_Summary.xlsx"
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
	return HttpResponse(json.dumps('done'))