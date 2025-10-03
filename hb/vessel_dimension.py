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
from hb import validate_foc as vf
from openpyxl.styles.borders import Border, Side, BORDER_THIN



def vessel_dimensions(request):
	if check_user_type.check_valid(request.user):
		voyage_details 	= models.Voyage.objects.filter(pv_complete_date=None,cancel_voyage=None,pv_status=None)
		ship_list 		= []
		for c in voyage_details:
			chk_dims = models.Tank_Dimension.objects.filter(ship_id=c.ship.id).first()
			if chk_dims!=None:
				msg  = ''
				colr = 'white'
			else:
				msg  = 'No Data'
				colr = '#f29a94'

			if c.ship.other_remarks!=None:
				o_remarks = c.ship.other_remarks
			else:
				o_remarks = None


			ship_list.append({
				'msg' 						: msg,
				'loa'    					: c.ship.loa,
				'colr'						: colr, 
				'mmsi'    					: c.ship.mmsi,
				'depth'    					: c.ship.depth,
				'width'    					: c.ship.width,
				'ship_id'					: c.ship.id,
				'ship_name' 				: c.ship.ship_name,
				'voyage_no' 				: c.voyage_no,
				'imo_number'    			: c.ship.imo_number,
				'dead_weight'    			: c.ship.dead_weight,
				'num_of_tanks'    			: c.ship.num_of_tanks,
				'other_remarks'				: o_remarks,
				'no_power_packs'			: c.ship.no_power_packs,
				'steam_generation'  		: c.ship.steam_generation_capacity,
				'heating_coil_flag' 		: c.ship.heating_coil_flag,
				'deck_mounted_flag' 		: c.ship.deck_mounted_flag,
				'medium_of_heating' 		: c.ship.medium_of_heating,
				'medium_of_heating' 		: c.ship.medium_of_heating,
				'no_electrical_parts'		: c.ship.no_electrical_parts,
				'no_auxillary_engines' 		: c.ship.no_auxillary_engines,
				'designed_capacity_txt' 	: c.ship.designed_capacity_txt,
				'designed_heating_capacity' : c.ship.designed_heating_capacity,
				'full_capacity_deck_heater' : c.ship.full_capacity_deck_heater,
				'capacity_auxillary_engine' : c.ship.capacity_auxillary_engine,

			})

		context={
			'ship_list' : ship_list,
		}
		return render_to_response('data_display/vessel_dimensions.html',context)
	else:
		return HttpResponseRedirect('/hb/user_login')


def update_text_remarks(request):
	try:
		txt 					= json.loads(request.GET['txt'])
		ship_id 				= json.loads(request.GET['ship_id'])
		shipDB  				= models.Ship.objects.filter(id=ship_id).first()
		shipDB.other_remarks 	= txt
		shipDB.save()
		
	except:
		pass

	return HttpResponse(json.dumps('done'))

@csrf_exempt
def export_data_dimension(request):
	table_datas 	  		= json.loads(request.GET['table_datas'])	
	select_dir    			= os.path.dirname(__file__)
	srcfile       			= select_dir+'/static/Vessel_Dimensions.xlsx'
	dstroot       			= select_dir+'/Vessel_Dimensions.xlsx'	 
	copyfile(srcfile,dstroot)
	my_dir 	      			= os.path.dirname(__file__)		
	location      			= (my_dir+'/Vessel_Dimensions.xlsx')
	wb 	   	      			= load_workbook(my_dir+'/Vessel_Dimensions.xlsx')
	ws     					= wb.get_sheet_by_name("Sheet1")	
	thin_border = Border(
	left=Side(border_style=BORDER_THIN, color='c1bdbd'),
	right=Side(border_style=BORDER_THIN, color='c1bdbd'),
	top=Side(border_style=BORDER_THIN, color='c1bdbd'),
	bottom=Side(border_style=BORDER_THIN, color='c1bdbd'))	
	_row_style    	= Style(font=Font(name='Calibri', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='left'))
	_row_alignment 	= Style(font=Font(name='Calibri', size=8, bold=False),alignment=Alignment(horizontal='right'))
	_bold_alignment = Style(font=Font(name='Calibri', size=8, bold=True),border=thin_border,alignment=Alignment(horizontal='center'))
	_row_select    	= Style(font=Font(name='Calibri', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
	ii   		    = 2
	jj 	 		    = 1
	# tt=0
	# for i in range(65,86):
	# 	r = chr(i)+str(tt)
	# 	print '-------',r
	# 	tt+=1

	for c in table_datas:		
		ws.cell('A'+str(ii)).value = jj
		ws.cell('B'+str(ii)).value = c['Vessel Name']
		ws.cell('C'+str(ii)).value = float(c['LOA'])
		ws.cell('D'+str(ii)).value = float(c['Width'])
		ws.cell('E'+str(ii)).value = float(c['Depth'])
		ws.cell('F'+str(ii)).value = float(c['DWT'])
		ws.cell('G'+str(ii)).value = float(c['IMO'])
		ws.cell('H'+str(ii)).value = float(c['MMSI'])		
		ws.cell('I'+str(ii)).value = float(c['No.of tanks'])
		ws.cell('J'+str(ii)).value = c['Heating System']
		ws.cell('K'+str(ii)).value = c['Heating Medium']
		ws.cell('L'+str(ii)).value = c['No.of boiler']
		ws.cell('M'+str(ii)).value = c['Steam Generation']
		ws.cell('N'+str(ii)).value = c['Heating Capabiliy']
		ws.cell('O'+str(ii)).value = c['Capacity of Auxillary engines']
		ws.cell('P'+str(ii)).value = c['Number of Auxillary Engines']
		ws.cell('Q'+str(ii)).value = c['Engines Capacity of the pump']
		ws.cell('R'+str(ii)).value = c['How many pumps can be run simultaneously at full capacity']
		ws.cell('S'+str(ii)).value = c['Auxillar Engine consumption used to run cargo heating boiler']
		ws.cell('T'+str(ii)).value = c['Capacity Plan']
		ws.cell('U'+str(ii)).value = c['Remarks']

		ws.cell('A'+str(ii)).style = _row_select
		ws.cell('B'+str(ii)).style = _row_style
		ws.cell('C'+str(ii)).style = _row_select
		ws.cell('D'+str(ii)).style = _row_select
		ws.cell('E'+str(ii)).style = _row_select
		ws.cell('F'+str(ii)).style = _row_select
		ws.cell('G'+str(ii)).style = _row_select
		ws.cell('H'+str(ii)).style = _row_select
		ws.cell('I'+str(ii)).style = _row_select
		ws.cell('J'+str(ii)).style = _row_select
		ws.cell('K'+str(ii)).style = _row_select
		ws.cell('L'+str(ii)).style = _row_select
		ws.cell('M'+str(ii)).style = _row_select
		ws.cell('N'+str(ii)).style = _row_select	
		ws.cell('O'+str(ii)).style = _row_select	
		ws.cell('P'+str(ii)).style = _row_select
		ws.cell('Q'+str(ii)).style = _row_select
		ws.cell('R'+str(ii)).style = _row_select
		ws.cell('S'+str(ii)).style = _row_select
		ws.cell('T'+str(ii)).style = _row_select
		ws.cell('U'+str(ii)).style = _row_select

		ws.cell('C'+str(ii)).number_format = '0.0'
		ws.cell('D'+str(ii)).number_format = '0.0'
		ws.cell('E'+str(ii)).number_format = '0.0'
		ws.cell('F'+str(ii)).number_format = '0.0'
		ws.cell('G'+str(ii)).number_format = '0'
		ws.cell('H'+str(ii)).number_format = '0'
		ws.cell('I'+str(ii)).number_format = '0'
		ws.cell('M'+str(ii)).number_format = '0.0'

		ws.column_dimensions['F'].width    = 9
		ws.column_dimensions['G'].width    = 9
		ws.column_dimensions['H'].width    = 9
		ws.column_dimensions['U'].width    = 17
		

		ii+=1
		jj+=1

	wb.save(my_dir+'/Vessel_Dimensions.xlsx')

	return HttpResponse(json.dumps('done'))


def export_vessel_dimension_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes	
	my_dir 	 	   					= os.path.dirname(__file__)	
	location 	   					= (my_dir+'/Vessel_Dimensions.xlsx')
	filename 	   					= my_dir+'/Vessel_Dimensions.xlsx'
	download_name  					= 'Vessel_Dimensions.xlsx'	
	wrapper        					= FileWrapper(open(filename))	
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name	
	return response