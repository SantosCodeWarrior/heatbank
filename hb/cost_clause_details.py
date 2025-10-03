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


def cost_details(request):
	voyID     = request.GET['voyIDx']
	cost_arr  = []
	cost_list = models.Voyage.objects.filter(id=voyID)
	for x in cost_list:
		if x.cost_clause:
			cost_data = x.cost_clause
		else:
			cost_data = ''
		
		cost_arr.append({
			'id'          : x.id,
			'cost_clause' : cost_data
			})
		print '=======',cost_arr	
	return HttpResponse(json.dumps(cost_arr))