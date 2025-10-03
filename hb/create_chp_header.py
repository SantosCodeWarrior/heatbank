from django.shortcuts import render
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
import decimal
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

warnings.filterwarnings("ignore")

def initial_chp_header(request):
	if check_user_type.check_valid(request.user):
		pool_list = models.Pool.objects.all()
		ship_list = models.Ship.objects.all()
		return render_to_response('data_display/create_chp_header.html',{'ship_list':ship_list,'pool_list':pool_list})
	else:
		return HttpResponseRedirect('/hb/user_login')

def ir_header(request):
	if check_user_type.check_valid(request.user):
		voy_id 		= json.loads(request.GET['voy_id'])
		types 		= json.loads(request.GET['type'])
		i = 6
		j = 1
		voyage 		= models.Voyage.objects.filter(id=voy_id).first()	
		select_dir  = os.path.dirname(__file__)
		if types=='VEG':
			srcfile     = select_dir+'/static/CHP_Veg.xlsx'
		else:
			srcfile     = select_dir+'/static/CHP_Crude.xlsx'

		file_name = voyage.ship.ship_name+"_"+voyage.voyage_no+".xlsx"
		dstroot     = select_dir+'/CHP_Header/'+file_name
		copyfile(srcfile, dstroot)
		my_dir 	    = os.path.dirname(__file__)
		location    = (my_dir+'/CHP_Header.xlsx')	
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

	 		if types=='VEG':
	 			ws.cell('F'+str(i)).value 	= ir.cargo_grade.melting_point
	 		else:
	 			ws.cell('F'+str(i)).value 	= ir.cargo_grade.pour_point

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

			# if types=="crude":
			# 	ws.cell('F'+str(i)).value = ir.cargo_grade.pour_point
			# elif types=="veg":
			# 	ws.cell('F4').value = 'Pour Point'
				#ws.cell('F'+str(i)).value = ir.cargo_grade.pour_point
			i=i+1		
			j+=1

		
		tg 		  = voyage.total_grades
		total_row = 6+tg	
		end_row   = 18
		for x in range(total_row, end_row):
			ws.row_dimensions[x].hidden = True	
		# file_name = voyage.ship.ship_name+"_"+voyage.voyage_no+".xlsx"
		wb.save(my_dir+'/CHP_Header/'+file_name)
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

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

