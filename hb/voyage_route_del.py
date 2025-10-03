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

def voyage_route_delete(request):
	if check_user_type.check_valid(request.user):
		ship_details = models.Ship.objects.all().order_by('id')
		ship_array   = []
		for c in ship_details:
			try:
				g_voy_no = models.Voyage.objects.filter(ship_id=c.id).first()
				ship_array.append({
					'id' 		 : c.id,
					'select_shp' : str(c.ship_name)+' - '+str(c.pool.pool_name),
					'voyage_no'  : g_voy_no.voyage_no,
					'ship_name'  : c.ship_name,
				})
			except:
				pass

		context={
		'ship_array' : sorted(ship_array),
		}

		return render_to_response("data_display/voyage_route_del.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')


def select_voyage_handler(request):
	if check_user_type.check_valid(request.user):
		ids 		= json.loads(request.GET['ids'])
		g_voy_no 	= models.Voyage.objects.filter(ship_id=ids)
		voy_list 	= []
		for e in g_voy_no:
			voy_list.append({
				'id' : e.id,
				'voyage_no' :  e.voyage_no,
			})

		context={
			'voy_list' : voy_list
		}
		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_route_table(request):
	if check_user_type.check_valid(request.user):
		shipID  	= json.loads(request.GET['shipID'])
		voyageID  	= json.loads(request.GET['voyageID'])		
		vg_details  = models.Voyage.objects.filter(id=voyageID).first()
		route_deta  = models.route.objects.filter(voyage_id=voyageID) 
		route_list  = []
		for c in route_deta:
			try:
				dh_dte = c.dht.date.date()
		
				dht_date = datetime.strptime(str(dh_dte),"%Y-%m-%d").strftime('%d-%b-%Y')
			except:
				dht_date = ''
			

			route_list.append({
				'vessel'    : c.voyage.ship.ship_name,
				'voy_no'    : c.voyage.voyage_no,
				'ids' 		: c.id,
				'lat' 		: c.lat,
				'lon' 		: c.lon,
				'dis' 		: c.distance,
				'dht_date' 	: str(dht_date)
			})
		
		context={
			'route_list' : route_list
		}
		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')


def del_route_table(request):
	if check_user_type.check_valid(request.user):	
		voyageID  	= json.loads(request.GET['voyageID'])
		dht_date 	= models.route.objects.filter(voyage_id=voyageID).first()	
		models.route.objects.filter(voyage_id=voyageID).delete()	
		dht_dates 	= dht_date.dht.date.date()
		models.DHT_head.objects.filter(date=dht_dates,voyage_id=voyageID).delete()
		
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')