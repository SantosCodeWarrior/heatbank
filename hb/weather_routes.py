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
from hb import check_user_type
from hb import prorate_engine

from openpyxl.styles import PatternFill, GradientFill
import re
from lat_lon_parser import parse


def using_weather_route(request):
	voy_id 			= json.loads(request.GET['voy_id'])[0]	
	get_route 		= models.route.objects.filter(voyage_id=voy_id)
	lat_long_arr 	= []
	for c in get_route:		
		lat_long_arr.append({
			'lat' : c.lat,
			'lon' : c.lon,

			})

	dht_route 	= models.DHT_head.objects.filter(voyage_id=voy_id).exclude(lat=None)
	dht_arr 	= []
	for x in dht_route:
		try:
			f_lat = float(parse(x.lat))
		except:
			f_lat = 0

		try:
			f_lon = float(parse(x.lon))
		except:
			f_lon = 0

		_date 		= x.date.date()
		dht_date 	= _date.strftime('%d/%b')

		try:
			dht_ID = x.id
		except:
			dht_ID = ''
		
		
		dht_arr.append({
			'dht_lat'  : f_lat,
			'dht_lon'  : f_lon,
			'dhtid'	   : dht_ID,
			'dht_date' : dht_date
			})

	context={
		'lat_long_arr' 		: lat_long_arr,
		'dht_conversion' 	: dht_arr
	}
	
	return HttpResponse(json.dumps(context))




def dht_route(request):
	if check_user_type.check_valid(request.user):
		

		return render_to_response('data_display/dht_routes.html')
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def dht_lat_lons(request):
	voy_id 			= json.loads(request.GET['voy_id'])		
	dht_details 	= models.DHT_head.objects.filter(voyage_id=voy_id).order_by('date')	
	lon_lat_lt  	= []
	for x in dht_details:
		dhate 		= x.date.date()
		dht_dates 	= dhate#.strftime('%d/%b/%Y')
		lon_lat_lt.append({
			'id'    : x.id,
			'lat' 	: x.lat,
			'lon' 	: x.lon,
			'date' 	: str(dht_dates)
			})
	
	return HttpResponse(json.dumps(lon_lat_lt))

@csrf_exempt
def chp_lat_lons(request):
	voy_id 			= json.loads(request.GET['voy_id'])		
	dht_details 	= models.route_weather.objects.filter(voyage_id=voy_id).order_by('date')	
	chp_lon_lat  	= []
	for f in dht_details:
		dhate 		= f.date.date()
		dht_dates 	= dhate#.strftime('%d/%b/%Y')
		chp_lon_lat.append({
			'id'    : f.id,
			'lat' 	: f.lat,
			'lon' 	: f.lon,
			'date' 	: str(dht_dates)
			})
	
	return HttpResponse(json.dumps(chp_lon_lat))

def dht_lat_lon_entry(request):
	voy_id 	 = json.loads(request.GET['voyage_id'])	
	va_table = json.loads(request.GET['VA_table5'])	
	for x in va_table:	
		db 		 	 = models.DHT_head.objects.filter(voyage_id=voy_id,id=x['id']).first()
		db.lat   	 = x['lat']
		db.lon 	 	 = x['lon']
		db.id 		 = x['id']
		db.voyage_id = voy_id
		db.save()
	return HttpResponse(json.dumps('Done'))

def chp_lat_lon_entry(request):
	voy_id 	 = json.loads(request.GET['voyage_id'])	
	va_table = json.loads(request.GET['VA_table2'])	
	#print '--------',voy_id,'----',va_table
	for x in va_table:	
		db 		 	 = models.route_weather.objects.filter(voyage_id=voy_id,id=x['id']).first()
		db.lat   	 = x['lat']
		db.lon 	 	 = x['lon']
		db.id 		 = x['id']
		db.voyage_id = voy_id
		db.save()
	return HttpResponse(json.dumps('Done'))