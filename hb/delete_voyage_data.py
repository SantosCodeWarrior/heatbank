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

warnings.filterwarnings("ignore")

def delete_voyage_data(request):
	if check_user_type.check_valid(request.user):		
		ship_list = models.Ship.objects.all()
		arr 	  = []
		for c in ship_list:
			arr.append({
				'ship_name' : c.ship_name,
				'id' 		: c.id,
				'pool_name' : c.pool.pool_name,
			})

		context={
			'ship_details' : arr
		}

		return render_to_response("data_display/delete_voyage_data.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')


def get_voyage_data(request):
	voyage_id 		= request.GET['voyage_id']	
	ir_count  		= models.InitialReport.objects.filter(voyage_id=voyage_id).count()
	dht_count 		= models.DHT_head.objects.filter(voyage_id=voyage_id).count()
	dht_tank_count 	= models.DHT_tank_wise.objects.filter(dht_head__voyage_id=voyage_id).count()
	route_count 	= models.route_weather.objects.filter(voyage_id=voyage_id).count()
	discharge_count = models.Discharge_date.objects.filter(voyage_id=voyage_id).count()
	rob_count 		= models.DHT_ROBS.objects.filter(dht__voyage_id=voyage_id).count()
	chp_count 		= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('-update_date').count()
	pvr_count 		= models.eeoi.objects.filter(voyage_id=voyage_id).count()

	if ir_count!=0:
		ir_log   = '<i class="fa fa-check-square" aria-hidden="true"></i>'
		ir_color = 'green'
	else:
		ir_log   = '<i class="fa fa-times-circle" aria-hidden="true"></i>' 
		ir_color = 'red'

	if dht_count!=0 and dht_tank_count!=0:
		dht_head_log   = '<i class="fa fa-check-square" aria-hidden="true"></i>'
		dht_head_color = 'green'
	else:
		dht_head_log   = '<i class="fa fa-times-circle" aria-hidden="true"></i>' 
		dht_head_color = 'red'

	if route_count!=0:
		route_log   = '<i class="fa fa-check-square" aria-hidden="true"></i>'
		route_color = 'green'
	else:
		route_log   = '<i class="fa fa-times-circle" aria-hidden="true"></i>' 
		route_color = 'red'

	if rob_count!=0:
		rob_log   = '<i class="fa fa-check-square" aria-hidden="true"></i>'
		rob_color = 'green'
	else:
		rob_log   = '<i class="fa fa-times-circle" aria-hidden="true"></i>' 
		rob_color = 'red'

	if chp_count!=0:
		chp_log   = '<i class="fa fa-check-square" aria-hidden="true"></i>'
		chp_color = 'green'
	else:
		chp_log   = '<i class="fa fa-times-circle" aria-hidden="true"></i>' 
		chp_color = 'red'

	if pvr_count!=0:
		pvr_log   = '<i class="fa fa-check-square" aria-hidden="true"></i>'
		pvr_color = 'green'
	else:
		pvr_log   = '<i class="fa fa-times-circle" aria-hidden="true"></i>' 
		pvr_color = 'red'

	context={
	'ir_log' 			: ir_log,
	'ir_color' 			: ir_color,
	'dht_head_log' 		: dht_head_log,
	'dht_head_color' 	: dht_head_color,
	'route_log' 		: route_log,
	'route_color' 		: route_color,
	'rob_log' 			: rob_log,
	'rob_color' 		: rob_color,
	'chp_log'  			: chp_log,
	'chp_color'  		: chp_color,
	'pvr_log' 			: pvr_log,
	'pvr_color' 		: pvr_color,
	}
	
	return HttpResponse(json.dumps(context))

def gdelete_voyage_data(request):
	voyage_id = request.GET['voy_id']	
	models.Discharge_date.objects.filter(voyage_id=voyage_id).delete()
	models.DHT_tank_wise.objects.filter(dht_head__voyage_id=voyage_id).delete()
	models.DHT_tank_wise_appo.objects.filter(dht_head__voyage_id=voyage_id).delete()
	models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).delete()
	models.eeoi.objects.filter(voyage_id=voyage_id).delete()
	models.etherm_chp_export_gradewise.objects.filter(voyage_id=voyage_id).delete()
	models.api_chp.objects.filter(voyage_id=voyage_id).delete()
	models.route.objects.filter(voyage=voyage_id).delete()
	models.DHT_head.objects.filter(voyage_id=voyage_id).delete()
	models.DHT_ROBS.objects.filter(dht__voyage_id=voyage_id).delete()
	models.route_weather.objects.filter(voyage=voyage_id).delete()
	models.InitialReport.objects.filter(voyage_id=voyage_id).delete()	
	models.Voyage.objects.filter(id=voyage_id).delete()
	

	return HttpResponse(json.dumps('done'))
