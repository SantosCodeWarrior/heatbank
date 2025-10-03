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


def heatbank_login_log(request):
	if check_user_type.check_valid(request.user):
		# vy = models.Voyage.objects.
		dht_details = models.DHT_head.objects.all().exclude(user_name=None).order_by('-date')
		login_array = []
		today = datetime.now().strftime ("%Y-%m-%d")
		for v in dht_details:
			try:
				current_date = v.today.strftime ("%Y-%m-%d")
				if current_date==today:
					chp = models.CargoHeatingPlan.objects.filter(voyage_id=v.voyage_id).first()
					chp_user    = chp
					vessel_name = v.voyage.ship.ship_name
					voyage_no 	= v.voyage.voyage_no
					dht_date    = v.date
					user_name   = v.user_name
					ir_user 	= v.voyage.user_name
					login_array.append({
						'username'    : user_name,
						'vessel_name' : vessel_name,
						'voyage_no'   : voyage_no,
						'dht_date'    : dht_date,
						'ir_user'     : v.voyage.user_name,
						'chp_user'    : 'chp_user',
						})
			except:
				pass
		context={
		'login_array' : login_array
		}
		return render_to_response("login_log.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')
