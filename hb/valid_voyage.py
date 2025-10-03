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
import xlsxwriter
#####################################################################################
from hb import check_user_type
warnings.filterwarnings("ignore")

def get_invalid_dimension(request):
	if check_user_type.check_valid(request.user):
		i = 2
		j = 1
		select_dir  = os.path.dirname(__file__)
		srcfile     = select_dir+'/static/invalid_dimension.xlsx' #template
		dstroot     = select_dir+'/invalid_dimension.xlsx'
		copyfile(srcfile, dstroot)
		my_dir 	    =  os.path.dirname(__file__)
		location    = (my_dir+'/invalid_dimension.xlsx')
		wb 	   	    = load_workbook(my_dir+'/invalid_dimension.xlsx')
		ws     	    = wb.get_sheet_by_name("Sheet1")

		ship_details = models.Ship.objects.all()
		for sh in ship_details:
			fals_flag=0
			voyage_details = models.Voyage.objects.filter(ship_id=sh.id)
			for v in voyage_details:
				# print '---1',v.id
				if fals_flag==1:
					break
					continue
				dim_details = models.Tank_Dimension.objects.filter(ship_id=v.ship.id)
				for dim in dim_details:
					if fals_flag==1:

						break
					dht_details = models.DHT_tank_wise.objects.filter(tank_id=dim.tank_id,dht_head__voyage=v).order_by('tank_id')
					for dt in dht_details:
						if dt.cargo:
							if dt.cargo.cargo_grade.specific_gravity:
								sg = dt.cargo.cargo_grade.specific_gravity
								print '___________from Grade',sg
							elif dt.cargo.specific_gravity:
								sg = dt.cargo.specific_gravity
								print '___from IR',sg
							else:
								sg = 0.9
								print '_______________no sg',sg
						else:
							continue
						# print 'dt--',dt.quantity
						# if dt.quantity!=0:
						# 	continue
						try:
							sounding = dt.quantity/sg/dim.length/dim.breadth
							ullage   = dim.height-sounding
							#print 'shi voyages',sh.ship_name,'______',v.id,'______',dt.tank.tank_name
							if ullage<=0:
								fals_flag=1
								print "---gaalat h",sh.id,sh.ship_name,v.id
								ws.cell('B'+str(i)).value = sh.ship_name
								ws.cell('C'+str(i)).value = v.voyage_no
								ws.cell('D'+str(i)).value = v.id
								ws.cell('E'+str(i)).value = dt.tank.tank_name
								ws.cell('F'+str(i)).value = dt.dht_head_id
								ws.cell('G'+str(i)).value = ullage
								ws.cell('H'+str(i)).value = v.total_grades
								wb.save(my_dir+'/invalid_dimension.xlsx')
								i+=1
								j+=1

								break
						except:
							pass

		return render_to_response('data_display/valid_voyage.html')
	else:
		return HttpResponseRedirect('/hb/user_login')
