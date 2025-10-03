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
#####################################################################################

warnings.filterwarnings("ignore")

def check_ir_entry(request):
	if check_user_type.check_valid(request.user):
		client   = request.GET['client']
		pool     = request.GET['pool']
		ship     = request.GET['ship']
		voy_no   = request.GET['voy_no']
		check_ir = models.Voyage.objects.filter(ship_id=ship,ship__pool_id=pool,ship__pool__client_id=client,voyage_no=voy_no).count()

		if check_ir==0:				
			ir_array = []
			msg = 'No'	
			ir_array.append({	
				'ship_name' : 0,
				'voyID'     : 0,				
				'voyage_no' : 0,
			})	
		else:
			msg = 'Already IR submitted'
			ir_details  = models.Voyage.objects.filter(ship_id=ship,ship__pool_id=pool,ship__pool__client_id=client,voyage_no=voy_no)
			ir_array    = []
			for v in ir_details:
				ir_array.append({
					'ship_name' : v.ship.ship_name,
					'voyID'     : v.id,					
					'voyage_no' : v.voyage_no,		
					})
		context={
		'msg'      : msg,
		'ir_array' : ir_array
		}
		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')
