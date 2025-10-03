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

def ir_status(request):
	if check_user_type.check_valid(request.user):
		
		return render_to_response("data_display/ir_status.html")
	else:
		return HttpResponseRedirect('/hb/user_login')



def ir_issue_lists(request):
	if check_user_type.check_valid(request.user):
		
		error_logs 		= []		
		Qry1 			= "SELECT sh.ship_name,vg.voyage_no,ir.cargo_grade_no,ir.etb_load_port,vg.id,vg.pv_status,vg.pv_complete_date,ir.etd_load_port,ir.discharging_port,ir.eta_discharge_port,ir.etd_discharge_port,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ir.laden_leg_distance FROM hb_initialreport ir, hb_ship sh, hb_voyage vg WHERE (ir.voyage_id=vg.id) AND (vg.ship_id=sh.id) AND vg.cancel_voyage is null"
		cursor 			= connection.cursor()
		cursor.execute(Qry1)
		voyage_details 	= cursor.fetchall()
		grades1    	   	= ''
		grades2    	   	= ''
		grades3    	   	= ''
		grades4    	   	= ''

		for c in voyage_details:
			pv_statuss 			= c[5]
			etb_load_ports 		= c[3]
			pv_complete_dates 	= c[6]
			etd_load_ports 		= c[7]
			n_discharging_port	= c[8]
			eta_discharge_port	= c[9]
			etd_discharge_port  = c[10]
			n_quantity 			= c[11]
			n_load_temp 		= c[12]
			n_trans_temp 		= c[13]
			n_disch_temp 		= c[14]
			n_distance			= c[15]
			
			if pv_statuss==None and etb_load_ports==None and pv_complete_dates==None:
				ship_name 	= c[0]
				voyage_no 	= c[1]
				grades1 	= c[2]
				error_logs.append({
					'ship_name' : ship_name,
					'voyage_no' : voyage_no,
					'grades1'   : "Grades "+str(grades1),

				})

			if pv_statuss==None and etd_load_ports==None and pv_complete_dates==None:
				ship_name 	= c[0]
				voyage_no 	= c[1]
				grades2 	= c[2]
				error_logs.append({
					'ship_name' : ship_name,
					'voyage_no' : voyage_no,					
					'grades2'   : "Grades "+str(grades2),

				})

			if pv_statuss==None and n_discharging_port==None and pv_complete_dates==None:
				ship_name 	= c[0]
				voyage_no 	= c[1]
				grades3 	= c[2]
				error_logs.append({
					'ship_name' : ship_name,
					'voyage_no' : voyage_no,
					'grades3'   : "Grades "+str(grades3),	

				})

			if pv_statuss==None and eta_discharge_port==None and pv_complete_dates==None:
				ship_name 	= c[0]
				voyage_no 	= c[1]
				grades4 	= c[2]
				error_logs.append({
					'ship_name' : ship_name,
					'voyage_no' : voyage_no,
					'grades4'   : "Grades "+str(grades4),
				})

			if pv_statuss==None and etd_discharge_port==None and pv_complete_dates==None:
				ship_name 	= c[0]
				voyage_no 	= c[1]
				grades5 	= c[2]
				error_logs.append({
					'ship_name' : ship_name,
					'voyage_no' : voyage_no,
					'grades5'   : "Grades "+str(grades5),
				})

			if pv_statuss==None and n_quantity==None and pv_complete_dates==None:
				ship_name 	= c[0]
				voyage_no 	= c[1]
				grades6 	= c[2]
				error_logs.append({
					'ship_name' : ship_name,
					'voyage_no' : voyage_no,
					'grades6'   : "Grades "+str(grades6),
				})

			if pv_statuss==None and n_load_temp==None and pv_complete_dates==None:
				ship_name 	= c[0]
				voyage_no 	= c[1]
				grades7 	= c[2]
				error_logs.append({
					'ship_name' : ship_name,
					'voyage_no' : voyage_no,
					'grades7'   : "Grades "+str(grades7),
				})

			if pv_statuss==None and n_trans_temp==None and pv_complete_dates==None:
				ship_name 	= c[0]
				voyage_no 	= c[1]
				grades8 	= c[2]
				error_logs.append({
					'ship_name' : ship_name,
					'voyage_no' : voyage_no,
					'grades8'   : "Grades "+str(grades8),
				})
				
			if pv_statuss==None and n_disch_temp==None and pv_complete_dates==None:
				ship_name 	= c[0]
				voyage_no 	= c[1]
				grades9 	= c[2]
				error_logs.append({
					'ship_name' : ship_name,
					'voyage_no' : voyage_no,
					'grades9'   : "Grades "+str(grades9),
				})

			if pv_statuss==None and n_distance==None and pv_complete_dates==None:
				ship_name 	= c[0]
				voyage_no 	= c[1]
				grades10 	= c[2]
				error_logs.append({
					'ship_name' : ship_name,
					'voyage_no' : voyage_no,
					'grades10'  : "Grades "+str(grades10),
				})			

		context={
			'error_logs' : error_logs
		}
		

		return HttpResponse(json.dumps(context))
 	else:
 		return HttpResponseRedirect('/hb/user_login')