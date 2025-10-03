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

def dummy_vessels(request):
	if check_user_type.check_valid(request.user):		
		ship_list = models.Ship.objects.all().order_by('ship_name')		
		sh_arr 	  = []
		del_arr   = []		
		for c in ship_list:
			sh_arr.append({
				'id' 		  : c.id,
				'ship_name'   : c.ship_name,
				'pool_name'   : c.pool.pool_name,
				'client_name' : c.pool.client.client_name,						
			})	


		deleted_dummy_list 	= models.upgrade_dummy_vessel.objects.all()		
		for e in deleted_dummy_list:					
			del_arr.append({
				'id'          : e.id,
				'ship_name'   : e.ship_name,
				'old_ship_id' : e.old_ship_id,
				'client_name' : e.client_name,
				'voyage_id'   : e.voyage_id,
				'entry_date'  : e.entry_date.date(),
				'label' 	  : e.btn_label,
				'voyage_no'   : e.voyage_no,
				'new_ship_id' : e.new_ship_id,
				'pool_name'   : e.pool_name,

			})


		context={
			'ship_details' 			: sh_arr,
			'deleted_dummy_list' 	: del_arr			
		}

		return render_to_response("data_display/dummy_vessels.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')



def pool_master_dummy_vessel(request):
	if check_user_type.check_valid(request.user):
		pool_list = models.Pool.objects.all()
		pl_arr    = []
		for x in pool_list:
			pl_arr.append({
				'id' 			: x.id,
				'pool_name' 	: x.pool_name,
				'client_name' 	: x.client.client_name,			

			})

		context={
		'pl_arr' : pl_arr,
		}

		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')


def get_ship_name_pool_handler(request):
	if check_user_type.check_valid(request.user):
		pool_id   = request.GET['pool_id']
		get_ship  = models.Ship.objects.filter(pool_id=pool_id)		
		ship_arr  = []

		for e in get_ship:			
			ship_arr.append({
				'id' 			: e.id,				
				'ship_name' 	: e.ship_name,
			})

		context={
		'ship_arr' : ship_arr,
		}
		#print '------',request.user

		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')


def get_get_ship_list_handler(request):
	if check_user_type.check_valid(request.user):
		ship_id   = request.GET['ship_id']
		get_ship  = models.Ship.objects.filter(id=ship_id).first()
		#print '---------',ship_id
		return HttpResponse(json.dumps(int(ship_id)))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_merged_voyage_data(request):
	if check_user_type.check_valid(request.user):		
		new_ship_id 	= request.GET['g_shipID']
		old_ship_id     = request.GET['old_ship_id']
		btn_merges 		= request.GET['btn_merges']
		
		if btn_merges=='m':
			label = 'Merged'
		else:
			label = ''
		g_voyID   			= request.GET['g_voyID']
		new_ship_id			= request.GET['g_shipID']
		updateDB  			= models.Voyage.objects.filter(id=g_voyID).first()
		updateDB.id 		= g_voyID
		updateDB.ship_id 	= new_ship_id
		updateDB.save()


		# checkDB 	= models.upgrade_dummy_vessel.objects.filter(voyage_id=g_voyID).count()
		# if checkDB!=0:
		# 	db 		= models.upgrade_dummy_vessel.objects.filter(voyage_id=g_voyID).first()
		# else:
		db 				 = models.upgrade_dummy_vessel()
		get_voyage_no 	 = models.Voyage.objects.filter(id=g_voyID).first()
		db.entry_date 	 = datetime.now().date()
		db.old_ship_id   = old_ship_id
		db.voyage_no     = get_voyage_no.voyage_no
		db.client_name   = get_voyage_no.ship.pool.client.client_name
		db.pool_name 	 = get_voyage_no.ship.pool.pool_name
		db.ship_name     = get_voyage_no.ship.ship_name
		db.voyage_id     = g_voyID
		db.btn_label     = label
		db.username      = request.user
		try:
			db.new_ship_id = new_ship_id		
		except:
			db.new_ship_id = None
		db.save()

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def remove_ship_handler(request):
	if check_user_type.check_valid(request.user):
		g_voyID 		 = request.GET['g_voyID']
		remove_label 	 = request.GET['remove_label']
		remove_ship_id   = request.GET['remove_ship_id']
		get_ship_name    = models.Ship.objects.filter(id=remove_ship_id).first()
		
		print '----------',get_ship_name.ship_name,'-------',remove_ship_id
		if remove_label=='r':
			label = 'Removed'
		else:
			label = 'Removed'
		db 				 = models.upgrade_dummy_vessel()		
		db.entry_date 	 = datetime.now().date()
		db.old_ship_id   = remove_ship_id			
		db.btn_label     = label
		db.ship_name 	 = get_ship_name.ship_name
		try:
			db.pool_name = get_ship_name.ship.pool.pool_name
		except:
			db.pool_name = None	
		db.username      = request.user
		db.save()


		models.Tank_Dimension.objects.filter(ship=remove_ship_id).delete()
		models.rob_mapping_temp.objects.filter(ship_id=remove_ship_id).delete()
		models.dht_tank_mapping.objects.filter(ship_id=remove_ship_id).delete()
		models.Ship.objects.filter(id=remove_ship_id).delete()



		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')