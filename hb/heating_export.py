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
import numpy as np
from hb import check_user_type
#####################################################################################
from openpyxl.styles.borders import Border, Side, BORDER_THIN

from openpyxl.styles import Font
from openpyxl.styles.colors import Color

warnings.filterwarnings("ignore")

@csrf_exempt
def heating_export(request):
	table_dat 	  = json.loads(request.POST['table_dat'])
	total_cons    = json.loads(request.POST['total_cons'])	
	#print '-----',total_cons
	select_dir    = os.path.dirname(__file__)
	srcfile       = select_dir+'/static/Daily_Heating_Consumption.xlsx'
	dstroot       = select_dir+'/Daily_Heating_Consumption.xlsx'	 
	copyfile(srcfile,dstroot)
	my_dir 	      = os.path.dirname(__file__)		
	location      = (my_dir+'/Daily_Heating_Consumption.xlsx')
	wb 	   	      = load_workbook(my_dir+'/Daily_Heating_Consumption.xlsx')
	ws_usd        = wb.get_sheet_by_name("Sheet1")

	
	thin_border = Border(
	left=Side(border_style=BORDER_THIN, color='c1bdbd'),
	right=Side(border_style=BORDER_THIN, color='c1bdbd'),
	top=Side(border_style=BORDER_THIN, color='c1bdbd'),
	bottom=Side(border_style=BORDER_THIN, color='c1bdbd'))	
	_row_style    	= Style(font=Font(name='Calibri', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
	_row_alignment 	= Style(font=Font(name='Calibri', size=8, bold=False),alignment=Alignment(horizontal='right'))
	_bold_alignment = Style(font=Font(name='Calibri', size=8, bold=True),border=thin_border,alignment=Alignment(horizontal='center'))

	ii   		  = 6
	jj 	 		  = 1
	ws_usd.cell('C1').value = table_dat[0]['vessel_name'] 
	ws_usd.cell('C2').value = table_dat[0]['voyage_no'] 
	ws_usd.cell('C3').value = total_cons
	ws_usd.cell('C1').style = _row_alignment
	ws_usd.cell('C2').style = _row_alignment	 
	ws_usd.cell('C3').style = _row_alignment	 
	s_fo    	= 0
	s_mdo   	= 0 	 
	s_mgo   	= 0
	s_lsfo  	= 0
	s_vlsfo 	= 0
	s_ulsfo 	= 0
	s_lsmgo 	= 0
	s_fo_pck 	= 0
	s_lsfo_pck  = 0
	s_vlsfo_pck = 0
	s_ulsfo_pck = 0
	s_mgo_pck  	= 0
	s_lsmgo_pck = 0
	s_mdo_pck  	= 0
	f_total 	= 0

	for c in table_dat:	
		format_date 					= c['date']
		dhate 							= datetime.strptime(format_date, "%Y-%m-%d  00:00:00+00:00").strftime('%d-%b-%Y')
		ws_usd.cell('A'+str(ii)).value 	= jj
		ws_usd.cell('B'+str(ii)).value 	= dhate
		ws_usd.cell('C'+str(ii)).value 	= c['fo']
		ws_usd.cell('D'+str(ii)).value 	= c['lsfo']
		ws_usd.cell('E'+str(ii)).value 	= c['vlsfo']
		ws_usd.cell('F'+str(ii)).value 	= c['ulsfo']
		ws_usd.cell('G'+str(ii)).value 	= c['mgo']
		ws_usd.cell('H'+str(ii)).value 	= c['lsmgo']
		ws_usd.cell('I'+str(ii)).value 	= c['mdo']

		ws_usd.cell('J'+str(ii)).value 	= c['fo_pck']
		ws_usd.cell('K'+str(ii)).value 	= c['lsfo_pck']
		ws_usd.cell('L'+str(ii)).value 	= c['vlsfo_pck']
		ws_usd.cell('M'+str(ii)).value 	= c['ulsfo_pck']
		ws_usd.cell('N'+str(ii)).value 	= c['mgo_pck']
		ws_usd.cell('O'+str(ii)).value 	= c['lsmgo_pck']
		ws_usd.cell('P'+str(ii)).value 	= c['mdo_pck']
		ws_usd.cell('Q'+str(ii)).value 	= c['heating_hrs']
		ws_usd.cell('R'+str(ii)).value 	= "=SUM(C"+str(ii)+":P"+str(ii)+")"#c['total']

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
		ws_usd.cell('Q'+str(ii)).style = _row_style
		ws_usd.cell('R'+str(ii)).style = _bold_alignment

		ws_usd.cell('C'+str(ii)).number_format  = '0.0'
		ws_usd.cell('D'+str(ii)).number_format  = '0.0'
		ws_usd.cell('E'+str(ii)).number_format  = '0.0'
		ws_usd.cell('F'+str(ii)).number_format  = '0.0'
		ws_usd.cell('G'+str(ii)).number_format  = '0.0'
		ws_usd.cell('H'+str(ii)).number_format  = '0.0'
		ws_usd.cell('I'+str(ii)).number_format  = '0.0'
		ws_usd.cell('J'+str(ii)).number_format  = '0.0'
		ws_usd.cell('K'+str(ii)).number_format  = '0.0'
		ws_usd.cell('L'+str(ii)).number_format  = '0.0'
		ws_usd.cell('M'+str(ii)).number_format  = '0.0'
		ws_usd.cell('N'+str(ii)).number_format  = '0.0'
		ws_usd.cell('O'+str(ii)).number_format  = '0.0'
		ws_usd.cell('P'+str(ii)).number_format  = '0.0'
		ws_usd.cell('R'+str(ii)).number_format  = '0.0'

		s_fo+=c['fo']
		s_mdo+=c['mdo']
		s_mgo+=c['mgo']
		s_lsfo+=c['lsfo']
		s_vlsfo+=c['vlsfo']
		s_ulsfo+=c['ulsfo']
		s_lsmgo+=c['lsmgo']
		s_fo_pck+=c['fo_pck']
		s_lsfo_pck+=c['lsfo_pck']
		s_vlsfo_pck+=c['vlsfo_pck']
		s_ulsfo_pck+=c['ulsfo_pck']
		s_mgo_pck+=c['mgo_pck']
		s_lsmgo_pck+=c['lsmgo_pck']
		s_mdo_pck+=c['mdo_pck']
		f_total+=c['total']
		ii+=1
		jj+=1
		_row_count 	= ws_usd.max_row
	
	last_row  = int(_row_count)
	ws_usd.cell('B'+str(last_row)).value = "Total"
	ws_usd.cell('C'+str(last_row)).value 	= s_fo
	ws_usd.cell('D'+str(last_row)).value 	= s_lsfo
	ws_usd.cell('E'+str(last_row)).value 	= s_vlsfo
	ws_usd.cell('F'+str(last_row)).value 	= s_ulsfo
	ws_usd.cell('G'+str(last_row)).value 	= s_mgo
	ws_usd.cell('H'+str(last_row)).value 	= s_lsmgo
	ws_usd.cell('I'+str(last_row)).value 	= s_mdo

	ws_usd.cell('J'+str(last_row)).value 	= s_fo_pck
	ws_usd.cell('K'+str(last_row)).value 	= s_lsfo_pck
	ws_usd.cell('L'+str(last_row)).value 	= s_vlsfo_pck
	ws_usd.cell('M'+str(last_row)).value 	= s_ulsfo_pck
	ws_usd.cell('N'+str(last_row)).value 	= s_mgo_pck
	ws_usd.cell('O'+str(last_row)).value 	= s_lsmgo_pck
	ws_usd.cell('P'+str(last_row)).value 	= s_mdo_pck
	ws_usd.cell('R'+str(last_row)).value 	= "=SUM(R6:R"+str(last_row-1)+")"#c['total'] #f_total



	_styles 	= Style(font=Font(name='Calibri', size=8, bold=True, color = "FFFFFF"),fill=PatternFill(patternType='solid', fgColor=Color(rgb='0066b3')),border=Border(left=Side(style='thin',border_style=BORDER_THIN, color='c1bdbd'),right=Side(style='thin', border_style=BORDER_THIN, color='c1bdbd'),top=Side(style='thin', border_style=BORDER_THIN, color='c1bdbd'),bottom=Side(style='thin', border_style=BORDER_THIN, color='c1bdbd')),alignment=Alignment(horizontal='center'))
	ws_usd.cell('A'+str(last_row)).style = _styles
	ws_usd.cell('B'+str(last_row)).style = _styles
	ws_usd.cell('C'+str(last_row)).style = _styles
	ws_usd.cell('D'+str(last_row)).style = _styles
	ws_usd.cell('E'+str(last_row)).style = _styles
	ws_usd.cell('F'+str(last_row)).style = _styles
	ws_usd.cell('G'+str(last_row)).style = _styles
	ws_usd.cell('H'+str(last_row)).style = _styles
	ws_usd.cell('I'+str(last_row)).style = _styles
	ws_usd.cell('J'+str(last_row)).style = _styles
	ws_usd.cell('K'+str(last_row)).style = _styles
	ws_usd.cell('L'+str(last_row)).style = _styles
	ws_usd.cell('M'+str(last_row)).style = _styles
	ws_usd.cell('N'+str(last_row)).style = _styles
	ws_usd.cell('O'+str(last_row)).style = _styles
	ws_usd.cell('P'+str(last_row)).style = _styles
	ws_usd.cell('Q'+str(last_row)).style = _styles
	ws_usd.cell('R'+str(last_row)).style = _styles

	ws_usd.cell('C'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('D'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('E'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('F'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('G'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('H'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('I'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('J'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('K'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('L'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('M'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('N'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('O'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('P'+str(last_row)).number_format  = '0.0'
	ws_usd.cell('R'+str(last_row)).number_format  = '0.0'
	
	
	wb.save(my_dir+'/Daily_Heating_Consumption.xlsx')

	return HttpResponse(json.dumps('done'))


def export_heating_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes	
	my_dir 	 	   					= os.path.dirname(__file__)	
	location 	   					= (my_dir+'/Daily_Heating_Consumption.xlsx')
	filename 	   					= my_dir+'/Daily_Heating_Consumption.xlsx'
	download_name  					= 'Daily_Heating_Consumption.xlsx'	
	wrapper        					= FileWrapper(open(filename))	
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name	
	return response