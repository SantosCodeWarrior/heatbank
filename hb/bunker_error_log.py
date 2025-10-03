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


def bunker_error_log(request):
	if check_user_type.check_valid(request.user):
		voy_id 	 	= json.loads(request.GET['voy_id'])
		dht_date 	= json.loads(request.GET['dht_date'])
		f_dht_date 	= datetime.strptime(dht_date, "%d-%b-%Y").strftime('%Y-%m-%d') 
		g_dht_head 	= models.DHT_head.objects.filter(voyage_id=voy_id,date=f_dht_date).first()		
		rob_details = models.DHT_ROBS.objects.filter(dht_id=g_dht_head.id)
		rob_array   = []
		for c in rob_details:
			rob_array.append({
				'me_vlsfo' 				: c.me_vlsfo,
				'ae_vlsfo' 				: c.ae_vlsfo,
				'cargo_vlsfo' 			: c.cargo_vlsfo,
				'power_vlsfo'			: c.power_vlsfo,
				'boiler_vlsfo'  		: c.boiler_other_vlsfo,
				'boiler_other_vlsfo'  	: c.other_vlsfo,
			})

		print '----',rob_array

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

