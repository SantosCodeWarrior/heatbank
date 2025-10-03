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
from openpyxl.styles import Style
from django.views.decorators.csrf import csrf_exempt
################################################
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from hb.forms import DocumentForm
################################################
from hb import check_user_type
import calendar

def pv_remarks(request):
	if check_user_type.check_valid(request.user):
		client_details = models.Client.objects.all().order_by('client_name')
		client_list 	 = []
		for c in client_details:			
			client_list.append({
				'id' 			: c.id,			
				'client_name' 	: c.client_name
				})

		context={
		'client_list' : client_list,
		}

		return render_to_response('data_display/pv_remarks.html',context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def calling_pv_report(request):
	getID 			= request.GET['id']
	selected_date 	= request.GET['selected_date']
	split_month     = selected_date.split('-')
	years 			= split_month[0]
	mnths 			= split_month[1]
	start_pv_complete_date 	= str(years)+'-'+str(mnths)+'-01'
	last_mnth 				= calendar.monthrange(int(years), int(mnths))
	last_pv_complete_date 	= str(years)+'-'+str(mnths)+'-'+str(last_mnth[1])
	
	get_reports 	= models.Voyage.objects.filter(ship__pool__client_id=getID,pv_complete_date__gte=start_pv_complete_date,pv_complete_date__lte=last_pv_complete_date).exclude(remark_for_pv=None)
	pv_reports 		= []
	for c in get_reports:
		pv_reports.append({
			'voyID'		 : c.id,
			'ship_name'  : c.ship.ship_name,
			'voyage_no'  : c.voyage_no,
			'pv_remarks' : c.remark_for_pv
			})
	
	context={
		'pv_reports' : pv_reports
	}

	return HttpResponse(json.dumps(pv_reports))

def submit_pv_remarks(request):
	voyID 			= json.loads(request.GET['voyage_id'])
	get_pv_remarks 	= models.Voyage.objects.filter(id=voyID).first()
	try:
		remarks = get_pv_remarks.remark_for_pv
	except:
		remarks = ''	

	return HttpResponse(json.dumps(remarks))


def update_pv_remarks(request):
	ids  					= json.loads(request.GET['ids'])
	remarks 				= json.loads(request.GET['remarks'])	
	Update 					= models.Voyage.objects.filter(id=ids).first()
	Update.remark_for_pv 	= remarks
	Update.save()
	return HttpResponse(json.dumps('done'))