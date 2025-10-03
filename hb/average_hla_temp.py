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

from collections import Counter
from itertools import groupby
#####################################################################################
warnings.filterwarnings("ignore")

def get_hla_averge(request):
	voyage_id 	= json.loads(request.GET['voyage_id'])[0]
	dht_details = models.DHT_head.objects.filter(voyage_id = voyage_id,idl=0).order_by('date')
	tot 		= {}
	tott 		= {}
	#tot_dht     = models.DHT_head.objects.filter(voyage_id = voyage_id,idl=0).order_by('date').count()
	#Qry 		= "select count(dh.date) from hb_dht_tank_wise dt,hb_dht_head dh where (dt.dht_head_id=dh.id) and (dh.voyage_id='"+str(voyage_id)+"') and dt.avg_temp<>0 and dh.idl=0 AND dt.avg_temp<>'' group by dh.date;"
	Qry 		= "SELECT dt.cargo_id FROM hb_dht_tank_wise dt,hb_dht_head dh WHERE (dt.dht_head_id=dh.id) AND (dh.voyage_id='"+str(voyage_id)+"' ) AND dt.avg_temp<>0.0 AND dh.idl='0' AND dt.avg_temp<>'' AND dt.avg_temp is not null GROUP BY dt.cargo_id,dt.dht_head_id"
	cursor 	    = connection.cursor()
	cursor.execute(Qry)
	tr_details  = cursor.fetchall()
	y  = 0
	vc = []



	voyage = models.Voyage.objects.filter(id=voyage_id).first()
	for x in dht_details:
		cursor 	= connection.cursor()
		query 	= "SELECT AVG(dt.avg_temp),ir.cargo_grade_no FROM hb_dht_tank_wise dt,hb_initialreport ir WHERE dt.dht_head_id='"+str(x.id)+"' AND ir.voyage_id='"+str(voyage_id)+"' AND dt.avg_temp<>0.0 AND dt.avg_temp<>'' AND (dt.cargo_id=ir.id) AND dt.avg_temp is not null GROUP BY dt.cargo_id"
		cursor 	= connection.cursor()
		cursor.execute(query)
		tot_details = cursor.fetchall()
		for k in tot_details:
			if k[1] in tot:
				tot[k[1]]+=k[0]
			else:
				tot[k[1]]=k[0]

	arr = []
	xc = 1
	grade_details = Counter(tr_details)
	for k, v in grade_details.iteritems():
		c = v
		avg_temp = round(tot[xc],1)
		tot_ct_avg_temp = avg_temp/v
		xc+=1
		arr.append({
			'avg_temp': tot_ct_avg_temp})


	return HttpResponse(json.dumps(arr))