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
#from openpyxl.styles import PatternFill, Border, Side, Alignment, Protection, Font
from openpyxl.worksheet.properties import WorksheetProperties, PageSetupProperties
#from openpyxl.styles import Color, Fill
from openpyxl.cell import Cell
#from openpyxl.styles.borders import Border, Side
from shutil import copyfile
import shutil
#from openpyxl.styles import Style
#from openpyxl.styles import Border
from django.db.models import Avg
from django.views.decorators.csrf import csrf_exempt
from hb import validate_foc as vf
from hb import daily_benchmark

from openpyxl.drawing.image import Image
#from openpyxl.styles import colors
#from openpyxl.styles import Font, Color
#from openpyxl.styles import colors
import numpy as np
from hb import check_user_type
#####################################################################################

warnings.filterwarnings("ignore")


def accounting_tab(request):
	if check_user_type.check_valid(request.user):

		return render_to_response('data_display/account_tab_entry.html',{})
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def account_tab_entry(request):
	if check_user_type.check_valid(request.user):
		tabs_name = json.loads(request.POST['tabs_name'])
		for tab in tabs_name:
			if tab['id']=='' or not tab['id'] or tab['id']=='None':
				tabID=None
			else:
				tabID = tab['id']
			if tabID:
				account_tabs_db = models.account_tab_entry.objects.filter(id=tabID).first()
			else:
				account_tabs_db = models.account_tab_entry()

			account_tabs_db.account_tab = tab['name']
			try:
				account_tabs_db.address 	= tab['client_address']
			except:
				account_tabs_db.address 	= None
			try:
				client_details = models.Client.objects.filter(client_name=tab['client_name']).first()
				account_tabs_db.client_id = client_details.id
			except:
				account_tabs_db.client_id = None

			try:
				account_tabs_db.bank_name = tab['bank_name']
			except:
				account_tabs_db.bank_name = None
			account_tabs_db.save()
		return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_tab_name(request):
	if check_user_type.check_valid(request.user):
		tabs 	= models.account_tab_entry.objects.all()
		tab_l 	= []
		for r in tabs:
			if r.client_id:
				client_name = r.client.client_name
			else:
				client_name = ""
			tab_l.append({
				"id"	         : r.id,
				"name"	         : r.account_tab,
				"client_name"    : client_name,
				"client_address" : r.address,
				"bank_name" 	 : r.bank_name,
			})
		
		return HttpResponse(json.dumps(tab_l))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_client_name(request):
	if check_user_type.check_valid(request.user):
		client_array   	= []
		client_details 	= models.Client.objects.all()
		for c in client_details:
			#print '------------', c.client_name
			client_array.append({
				'client_name' 	: c.client_name,
				})

		context={
			'client_array' :  client_array,
		}
		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')