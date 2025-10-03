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

from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
from collections import Counter
import numpy as np
from django.shortcuts import render_to_response
from django.contrib.auth import authenticate, login
from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import HttpResponseRedirect
from django.core.urlresolvers import reverse
from hb.forms import DocumentForm
from django.contrib.auth.models import User
import os
from hb.forms import CHPForm
from django.conf import settings


#####################################################################################
warnings.filterwarnings("ignore")


@csrf_exempt
def get_base_upload(request):
	PYTH_DIR = os.path.dirname(os.path.dirname(__file__))
	if request.method == 'POST':
		form = CHPForm(request.POST, request.FILES)
		if form.is_valid():
		 	filename 	 	= str(request.FILES['docfile'])
		 	instance        = models.chp_upload_list()
		 	instance.file 	= request.FILES['docfile']
		 	p 			 	= '/home/bossbwtw/chm/hb/CHP_UPLOAD/'+str(instance.file) #os.path.join(os.path.join(settings.PYTH_DIR,"/hb/CHP_UPLOAD/",str(instance.file)))
		 	p 			 	= p.replace(" ","_")
		 	if os.path.isfile(p):
				os.remove(p)
				dele = models.chp_upload_list.objects.filter(file=p)
				dele.delete()
			instance.save()

		try:
			path = p
		except:
			return HttpResponse("<script>alert('Please Upload CHP'); window.location.href='/hb/upload';</script>")

		wb1   		   = load_workbook(filename = path)
		ws1   		   = wb1.get_sheet_by_name('Sheet5')
		crude_veg      = ws1.cell(row=4, column=7).value
		if crude_veg=='Pour Point':
			pr = 'pour'
		else:
			pr = 'veg'

		wb   		   = load_workbook(filename = path,data_only=True)
		ws   		   = wb.get_sheet_by_name('Sheet5')
		vessel_name    = ws.cell(row=2, column=3).value
		if pr=='pour':
			voyage_no      = ws.cell(row=2, column=27).value
		elif pr== 'veg':
			voyage_no      = ws.cell(row=2, column=22).value


		voyage_details = models.Voyage.objects.filter(ship__ship_name=vessel_name,voyage_no=voyage_no,cancel_voyage=None).order_by('-id').first()
		print(voyage_details)
		tg 			   = voyage_details.total_grades
		ir_details     = models.InitialReport.objects.filter(voyage_id=voyage_details)
		ir_list        = models.InitialReport.objects.filter(voyage_id=voyage_details)
		ir_sum_qty	   = models.InitialReport.objects.filter(voyage_id = voyage_details).aggregate(Sum('quantity'))
		tot_qty 	   = ir_sum_qty['quantity__sum']

		for e in ir_list:
			update_ir  				 = models.InitialReport.objects.filter(voyage_id=e.voyage_id).first()
			update_ir.chp_start_date = e.etd_load_port
			update_ir.chp_end_date   = e.etd_discharge_port
			update_ir.save()

		if pr=='pour':
			if tg==1:
				j = 14
				z = 0
				f = 0
			elif tg==2:
				j = 14
				z = 0
				f = 0
			elif tg==3:
				j = tg+13-4+2
				z = 0
				f = 0
			elif tg==4:
				j = 14
				z = 0
				f = 0
			elif tg==5:
				j = 14
				z = 0
				f = 0
			elif tg==6:
				j = 14
				z = 0
				f = 0
			elif tg==7:
				j = 14+1
				z = 1
				f = 2
			elif tg==8:
				j = 14+2
				z = 2
				f = 3
			elif tg==9:
				j = 14+3
				z = 3
				f = 4
			elif tg==10:
				j = 14+4
				z = 4
				f = 5
			elif tg==11:
				j = 14+5
				z = 5
				f = 6
			elif tg==12:
				j = 14+6
				z = 6
				f = 7
		if pr=='veg':
			if tg==1:
				j = 20
				z = 0
				f = 0
			elif tg==2:
				j = 20
				z = 0
				f = 0
			elif tg==3:
				j = 20
				z = 0
				f = 0
			elif tg==4:
				j = 20
				z = 0
				f = 0
			elif tg==5:
				j = 20
				z = 0
				f = 0
		try:
			chp_all  = models.CargoHeatingPlan.objects.filter(voyage = voyage_details).order_by('-update_date')
			if len(chp_all) > 0:
				lat_date = chp_all[0].update_date + timedelta(days = 1)
				chp_max=chp_all[0]
			else:
				lat_date = date.today()
		except:
			pass

		cursor = connection.cursor()
		power_pack = 0
		for t in range(4,28):
			if pr=='veg':
				horse_cons = ws.cell(row=55,column=t).value
				if horse_cons!=None:
					power_pack+=horse_cons
			else:
				pass

			for ir in range(0,tg):
				chp_details = models.CargoHeatingPlan()
				cargo_id   	= ir_details[ir].id
				ct 		   	= ir
				grade 	   	= ws.cell(row=j+5+ct,column=t).value
				if pr=="pour":
					grd_foc     = ws.cell(row=j+16+ct+z,column=t).value
					condensate 	= ws.cell(row=j+23+ct+f,column=t).value
				elif pr=='veg':
					try:
						grd_foc    = ws.cell(row=43+ct,column=t).value
						condensate = 0
					except:
						pass

				if ws.cell(row=j-1,column=t).value:
					chp_dt 						= ws.cell(row=j-1,column=t).value
					chp_details.date        	= ws.cell(row=j-1,column=t).value
					chp_details.temperature 	= grade
					chp_details.cargo_id    	= cargo_id
					chp_details.condensate_temp = condensate
					chp_details.voyage_id   	= voyage_details.id
					chp_details.air_temp    	= ws.cell(row=j,column=t).value
					chp_details.sea_temp    	= ws.cell(row=j+1,column=t).value
					chp_details.wind_force  	= ws.cell(row=j+2,column=t).value
					chp_details.wind_dir    	= ws.cell(row=j+3,column=t).value
					total_focz 					= ws.cell(row=j+22+f,column=t).value
					if grd_foc!='Total FO Cons Till Date':
						if grd_foc!=None:
							chp_details.foc   = grd_foc
						else:
							chp_details.foc   = 0

					if ws.cell(row=55,column=t).value:
						chp_details.power_pack = ws.cell(row=55,column=t).value
					else:
						chp_details.power_pack = 0

					if pr=='veg':
						chp_details.heating_hours = ws.cell(row=j+22+z,column=t).value
					if pr=='pour':
						chp_details.heating_hours = ws.cell(row=j+15+z,column=t).value

					if pr=='veg':
						if ws.cell(row=j+36+z,column=t).value:
							chp_details.total_foc = ws.cell(row=j+36+z,column=t).value
						else:
							chp_details.total_foc = 0

					if pr=='pour':
						if ws.cell(row=j+22+z,column=t).value:
							chp_details.total_foc = ws.cell(row=j+22+z,column=t).value
						else:
							chp_details.total_foc = 0

					if pr=='veg':
						if ws.cell(row=j+4,column=t).value=='IDL' or ws.cell(row=j+4,column=t).value=='Disch..' or ws.cell(row=j+4,column=t).value=='Disch.' or ws.cell(row=j+4,column=t).value=='Disch...':
							chp_details.cargo_qty = ws.cell(row=j+4,column=t-3).value
						else:
							chp_details.cargo_qty = ws.cell(row=j+4,column=t).value
					if pr=='pour':
						if ws.cell(row=j+4,column=t).value=='IDL' or ws.cell(row=j+4,column=t).value=='Disch..' or ws.cell(row=j+4,column=t).value=='Disch.' or ws.cell(row=j+4,column=t).value=='Disch...':
							chp_details.cargo_qty = ws.cell(row=j+4,column=t-3).value
						else:
							chp_details.cargo_qty = ws.cell(row=j+4,column=t).value

					try:
						if pr=='veg':
							heat_to_date 	= ws.cell(row=j+19,column=t).value
							heat_hour_date 	= ws.cell(row=j+20,column=t).value
						if pr=='pour':
							heat_to_date 	= ws.cell(row=j+13,column=t).value
							heat_hour_date 	= ws.cell(row=j+14,column=t).value

						to_heat_date 	= (heat_to_date).strftime('%d/%b')
						to_heat_time 	= (heat_hour_date).strftime('%H:%M')
						heat_to 		= str(to_heat_date)+' '+str(to_heat_time)
						if heat_to:
							chp_details.heat_to   = heat_to
						else:
							chp_details.heat_to   = ''
					except:
						if pr=='veg':
							chp_details.heat_to  = ws.cell(row=j+19,column=t).value
						elif pr=='pour':
							chp_details.heat_to  = ws.cell(row=j+13,column=t).value

					if heat_to_date==None:
						chp_details.heat_to   = ''

					if pr=='veg':
						if ws.cell(row=j+17,column=t).value=="C' current with disch.." or ws.cell(row=j+17,column=t).value=="As per ETA ETB" or ws.cell(row=j+17,column=t).value=="C'current with disch..":
							chp_details.heat_from = ws.cell(row=j+17,column=t).value
						else:
							heating_date 		  = ws.cell(row=j+17,column=t).value
							hour_date 			  = ws.cell(row=j+18,column=t).value

							try:
								for_heat_date 	  = (heating_date).strftime('%d/%b')
								for_heat_time 	  = (hour_date).strftime('%H:%M')
								heat_from 		  = str(for_heat_date)+' '+str(for_heat_time)
								if heat_from:
									chp_details.heat_from = heat_from
								else:
									chp_details.heat_from = ''
							except:
								chp_details.heat_from = ws.cell(row=j+17,column=t).value
					if pr=='pour':
						if ws.cell(row=j+13,column=t).value=="C' current with disch.." or ws.cell(row=j+13,column=t).value=="As per ETA ETB":
							chp_details.heat_from = ws.cell(row=j+13,column=t).value
						else:
							heating_date 		  = ws.cell(row=j+11,column=t).value
							hour_date 			  = ws.cell(row=j+12,column=t).value
							try:
								for_heat_date 	  = (heating_date).strftime('%d/%b')
								for_heat_time 	  = (hour_date).strftime('%H:%M')
								heat_from 		  = str(for_heat_date)+' '+str(for_heat_time)
								if heat_from:
									chp_details.heat_from = heat_from
								else:
									chp_details.heat_from = ''
							except:
								chp_details.heat_from = ws.cell(row=j+11,column=t).value


			 		chp_details.update_date   = lat_date
			 		chp_details.save()


			try:
				voyage_id 	  = voyage_details.id
				dht_ID 	  	  = models.DHT_head.objects.filter(voyage_id=voyage_id,date=chp_dt).first()
				dht_ID.date   = chp_dt
				dht_ID.save()
			except:
				dht           = models.DHT_head()
				dht.voyage_id = voyage_id
				dht.date      = chp_dt
				dht.save()



		if pr=='veg':
			check_till_foc   = ws.cell(row=43,column=4).value
			if check_till_foc=='Total FO Cons Till Date':
				chp_date 	 = ws.cell(row=19,column=4).value
				till_foc     = ws.cell(row=56,column=4).value
				total_foc_till_date = (power_pack+till_foc)
				for c in range(0,tg):
					split        = (ir_details[c].quantity)/(tot_qty)
					split_foc    = (split*total_foc_till_date)
					foc_details  = "UPDATE heatbank.hb_cargoheatingplan SET foc='"+str(split_foc)+"' WHERE date='"+str(chp_date)+"' AND cargo_id='"+str(ir_details[c].id)+"' AND update_date='"+str(lat_date)+"' AND voyage_id='"+str(voyage_details.id)+"'"
	 			 	cursor.execute(foc_details)


	 	if pr=='pour':
			check_till_foc   = ws.cell(row=30,column=4).value
			if check_till_foc=='Total FO Cons Till Date':
			 	chp_date 	 = ws.cell(row=13,column=4).value
			 	till_foc  	 = ws.cell(row=36,column=4).value
				total_foc_till_date = (till_foc)
				for c in range(0,tg):
				 	split        = (ir_details[c].quantity)/(tot_qty)
				 	split_foc    = (split*total_foc_till_date)
				 	foc_details  = "UPDATE heatbank.hb_cargoheatingplan SET foc='"+str(split_foc)+"' WHERE date='"+str(chp_date)+"' AND cargo_id='"+str(ir_details[c].id)+"' AND update_date='"+str(lat_date)+"' AND voyage_id='"+str(voyage_details.id)+"'"
	 		 	 	cursor.execute(foc_details)

		return HttpResponseRedirect("upload")
	else:
		form = CHPForm()
	return render_to_response('data_display/chp_upload.html',{'form': form},context_instance=RequestContext(request))
