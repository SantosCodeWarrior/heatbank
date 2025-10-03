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
from datetime import date
from dateutil.rrule import rrule, DAILY
#####################################################################################
warnings.filterwarnings("ignore")

def update_chp(request):
	ship_list 	= models.Ship.objects.all()
	ship_li   	= []
	voy_id 		= 529
	#voy_id 		= request.GET['voy_id']	
	dht_heads 	= models.DHT_head.objects.filter(voyage_id=voy_id)
	dht_dat 	= []
	tmp 		= []
	empty_dat   = []
	try:
		latest_dht   	= models.DHT_head.objects.filter(voyage_id=voy_id).exclude(idl=None).order_by('-date').first()
		latest_dht_date = latest_dht.date.strftime("%d-%b-%Y")
		get_dht_date 	= latest_dht.date.date()
	except:
		latest_dht_date = None
		get_dht_date 	= None

	try:
		chp_date 		= models.Voyage.objects.filter(id=voy_id).first()
		latest_chp_date = chp_date.max_etd_discharge.strftime("%d-%b-%Y")
		get_chp_date    = chp_date.max_etd_discharge
	except:
		latest_chp_date = None
		get_chp_date    = None

	for d in rrule(DAILY, dtstart=get_dht_date, until=get_chp_date):
		#print '---------',d
		ddate 		= (d.strftime("%d-%b-%Y"))
		dht_dates 	= ddate
		#print '-------',dht_dates
		dht_dat.append(dht_dates)
	

	total_grade	= models.InitialReport.objects.filter(voyage = voy_id).order_by('cargo_grade_no')
	for sh in ship_list:
		ship_li.append({		
		'ship_name' : sh.ship_name,
		'id'		: sh.id,
		'pool_name' : sh.pool.pool_name
		})

	

	print '--------',dht_dat

	context={
		'ship_li' 		: ship_li,
		'dht_heads' 	: dht_dat,
		'total_grade' 	: total_grade,
	}


	return render_to_response("data_entry/update_chp.html",context)


def load_ir_data(request):	
	voy_id 		= request.GET['voy_id']
	grades_IR 	= []
	dht_dat 	= []
	ir_details	= models.InitialReport.objects.filter(voyage = voy_id).order_by('cargo_grade_no')
	dht_heads 	= models.DHT_head.objects.filter(voyage_id=voy_id)
	

	for ir in ir_details:
		try:
			etd_load_port = ir.etd_load_port.strftime("%d-%b-%Y")
		except:
			etd_load_port = ''

		try:
			eta_discharge_port = ir.eta_discharge_port.strftime("%d-%b-%Y")
		except:
			eta_discharge_port = ''

		try:
			etd_discharge_port = ir.etd_discharge_port.strftime("%d-%b-%Y")
		except:
			etd_discharge_port = ''

		try:
			etb_load_port = ir.etb_load_port.strftime("%d-%b-%Y")
		except:
			etb_load_port = ''

		grades_IR.append({
			'grade_no'			: 'Grade'+str(ir.cargo_grade_no),
			'cargo_grade_no' 	: ir.cargo_grade_no,
			'cargo_grade' 		: ir.cargo_grade.cargo_grade_name,
			'etb_load_port' 	: str(etb_load_port),
			'etd_load_port' 	: str(etd_load_port),
			'eta_disch_port' 	: str(eta_discharge_port),
			'etd_disch_port' 	: str(etd_discharge_port),
			'load_port' 		: ir.loading_port,
			'disch_port' 		: ir.discharging_port,
			'qty' 				: ir.quantity,
			'load_temp' 		: ir.load_temp,
			'disch_temp' 		: ir.discharge_temp,
			'trans_temp' 		: ir.trans_temp,
			'melting_point'     : ir.melting_point			
		})

	try:
		latest_dht   		= models.DHT_head.objects.filter(voyage_id=voy_id).exclude(idl=None).order_by('-date').first()
		latest_dht_date  	= latest_dht.date.strftime("%d-%b-%Y")
		get_dht_date 		= latest_dht.date.date()
	except:
		latest_dht_date  	= None
		get_dht_date 		= None

	try:
		chp_date 		= models.Voyage.objects.filter(id=voy_id).first()
		latest_chp_date = chp_date.max_etd_discharge.strftime("%d-%b-%Y")
		get_chp_date    = chp_date.max_etd_discharge
	except:
		latest_chp_date = None
		get_chp_date    = None

	
	d1 			= get_chp_date-get_dht_date	
	total_days 	= d1.days

	context={
		'grades_IR' 		: grades_IR,
		'latest_dht_date'	: str(latest_dht_date),
		'latest_chp_date' 	: str(latest_chp_date),	
	}

	return HttpResponse(json.dumps(context))


def load_dht_data(request):
	from datetime import date
	from dateutil.rrule import rrule, DAILY
	voy_id 		= request.GET['voy_id']	
	dht_heads 	= models.DHT_head.objects.filter(voyage_id=voy_id)
	dht_dat 	= []
	tmp 		= []
	empty_dat   = []
	try:
		latest_dht   	= models.DHT_head.objects.filter(voyage_id=voy_id).exclude(idl=None).order_by('-date').first()
		latest_dht_date = latest_dht.date.strftime("%d-%b-%Y")
		get_dht_date 	= latest_dht.date.date()
	except:
		latest_dht_date = None
		get_dht_date 	= None

	try:
		chp_date 		= models.Voyage.objects.filter(id=voy_id).first()
		latest_chp_date = chp_date.max_etd_discharge.strftime("%d-%b-%Y")
		get_chp_date    = chp_date.max_etd_discharge
	except:
		latest_chp_date = None
		get_chp_date    = None

	for d in rrule(DAILY, dtstart=get_dht_date, until=get_chp_date):
		#print '---------',d
		ddate 		= (d.strftime("%d-%b-%Y"))
		dht_dates 	= ddate
		#print '-------',dht_dates
		dht_dat.append(dht_dates)
		


	temps = ["Air Temp","SW Temp","Wind Force","Wind Dir"]
	for c in temps:
		tmp.append(c)

	#print '-------',tmp

	colHeaders = dht_dat	
	
	context={	
		'colHeaders' : colHeaders,
		'columnss'	 : tmp,	
	}

	return HttpResponse(json.dumps(context))


