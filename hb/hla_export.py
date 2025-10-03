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
#####################################################################################
from hb import check_user_type
warnings.filterwarnings("ignore")


@csrf_exempt
def export_hla_details(request):
	if check_user_type.check_valid(request.user):
		select_dir  = os.path.dirname(__file__)
		srcfile     = select_dir+'/static/HLA_.xlsx'
		dstroot     = select_dir+'/HLA_.xlsx'
		copyfile(srcfile, dstroot)
		my_dir 	    =  os.path.dirname(__file__)
		location    = (my_dir+'/HLA_.xlsx')
		wb 	   	    = load_workbook(my_dir+'/HLA_.xlsx')
		ws     	    = wb.get_sheet_by_name("HLA")
		thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
		my_style    = Style(font=Font(name='Calibri', size=9, bold=False),border=thin_border)
	 	img 		= Image('chm/hb/static/1/img/1.png')
	 	ws.add_image(img, 'A1')

		voyage 		= json.loads(request.POST['voy_id'])[0]
		voy_details	= models.Voyage.objects.filter(id=voyage).first()
		ir_details 	= models.InitialReport.objects.filter(voyage_id=voyage)
		ws.cell('D6').value = voy_details.ship.ship_name
		ws.cell('D8').value = voy_details.voyage_no
		file_name   = voy_details.ship.ship_name+"_"+voy_details.voyage_no+".xlsx"
		i = 10
		j = 1
		ii= 30

		for ir in ir_details:
			ws.cell('C'+str(i+1)).value = ir.cargo_grade.cargo_grade_name
			ws.cell('D'+str(i+1)).value = ir.loading_port
			try:
	 			etb_load_port			    = str(ir.etb_load_port)[0:10]
	 			etb_load_format 		    = datetime.strptime(etb_load_port, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('E'+str(i+1)).value = etb_load_format
	 		except:
	 			pass

	 		try:
	 			etd_load_port			    = str(ir.etd_load_port)[0:10]
	 			etd_load_format 		    = datetime.strptime(etd_load_port, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('G'+str(i+1)).value = etd_load_format
	 		except:
	 			pass

	 		ws.cell('I'+str(i+1)).value = ir.discharging_port

	 		try:
	 			eta_disch_port			    = str(ir.eta_discharge_port)[0:10]
	 			eta_disch_port_format 		= datetime.strptime(eta_disch_port, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('K'+str(i+1)).value = eta_disch_port_format
	 		except:
	 			pass

	 		try:
	 			etd_disch_port			    = str(ir.etd_discharge_port)[0:10]
	 			etd_disch_port_format 		= datetime.strptime(etd_disch_port, "%Y-%m-%d").strftime('%d/%b/%Y')
	 			ws.cell('M'+str(i+1)).value = etd_disch_port_format
	 		except:
	 			pass

	 		try:
	 			ws.cell('O'+str(i+1)).value = ir.laden_leg_distance
	 		except:
	 			ws.cell('O'+str(i+1)).value = ''

	 		ws.cell('C'+str(ii+1)).value = ir.quantity
	 		ws.cell('D'+str(ii+1)).value = ir.api
	 		ws.cell('E'+str(ii+1)).value = ir.pour_point
	 		ws.cell('G'+str(ii+1)).value = ir.cloud_point
	 		ws.cell('I'+str(ii+1)).value = ir.load_temp
	 		try:
	 			trans_temps = str(ir.ir_transit_temp_lb)+" - "+str(ir_transit_temp_ub)
	 		except:
	 			trans_temps = ""

	 		ws.cell('K'+str(ii+1)).value = trans_temps
	 		ws.cell('M'+str(ii+1)).value = ir.discharge_temp
			i=i+1
			ii+=1
		i=i+1
		ii+=1
		j+=1

		###################### DHT ###############################################################################
		dht_details = models.DHT_head.objects.filter(voyage_id=voyage).order_by('date')
		total_loop  = models.DHT_head.objects.filter(voyage_id=voyage).count()
		d = 72
		k = 1
		boiler_foc = 0
		chp_foc = 0
		total_bench_till_date 		= 0
		total_bench_vef_till_date 	= 0
		flag_maintain={}
		flag_maintain_2={}
		c=1
		for i, value in enumerate(dht_details):
			try:
				bench_cons,flag_maintain,bench_grade=daily_benchmark.get_benchmark_cons_for_day(value,flag_maintain,'normal')
				bench_vef_cons,flag_maintain_2,bench_grade_vef=daily_benchmark.get_benchmark_cons_for_day(value,flag_maintain_2,'vef')
				total_bench_till_date+=bench_cons
				total_bench_vef_till_date+=bench_vef_cons
				dht_trans    = models.DHT_tank_wise.objects.filter( dht_head = value.id).select_related('tank', 'cargo__cargo_grade')
				grade 	     = find_grade_temp(dht_trans,voy_details.total_grades)
				chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
				chp_end_date = str(chp_date.chp_end_date)[0:20]
				latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
				latest_date  = latest_date.update_date
				chp_details  = models.CargoHeatingPlan.objects.filter(voyage_id=voyage,date=value.date,update_date__gte=latest_date)
			except:
				pass
			dhate 		 = value.date.strftime('%d/%b')
			try:
				boiler_foc+=value.boiler_cargo_heating_foc
			except:
				pass

			try:
				chp_foc+=chp_details.total_foc
			except:
				chp_foc=0

			vv=0
			for y in range(0,voy_details.total_grades):
				if grade[y]['avg_temp']<0 or grade[y]['min_temp']<0:
					ws.cell(column=i+9, row=74+vv, value='')
					ws.cell(column=i+9, row=75+vv, value='')
				else:
					ws.cell(column=i+9, row=74+vv, value=grade[y]['avg_temp'])
					ws.cell(column=i+9, row=75+vv, value=grade[y]['min_temp'])
				try:
					ws.cell(column=i+9, row=76+vv, value=chp_details[y].temperature)
				except:
					ws.cell(column=i+9, row=76+vv, value='')

				try:
					ws.cell(column=i+9, row=165, value=chp_details[y].sea_temp)
				except:
					ws.cell(column=i+9, row=165, value='')

				try:
					ws.cell(column=i+9, row=167, value=chp_details[y].air_temp)
				except:
					ws.cell(column=i+9, row=167, value='')

				try:
					ws.cell(column=i+9, row=169, value=chp_details[y].wind_force)
				except:
					ws.cell(column=i+9, row=169, value='')

				try:
					ws.cell(column=i+9, row=171, value=chp_details[y].wind_dir)
				except:
					ws.cell(column=i+9, row=171, value='')

				try:
				    ws.cell(column=i+9, row=154, value=chp_details[y].heating_hours)
				except:
				   ws.cell(column=i+9, row=154, value='')

				try:
				    ws.cell(column=i+9, row=157, value=chp_details[y].total_foc)
				except:
				    ws.cell(column=i+9, row=157, value='')

				try:
				    ws.cell(column=i+9, row=158, value=chp_foc)
				except:
				    ws.cell(column=i+9, row=158, value='')

				ws.cell(column=i+9, row=77+vv, value=bench_grade[y]['bench_cons'])
				vv+=4


			ws.cell(column=i+9, row=73, value=dhate)
			try:
				ws.cell(column=i+9, row=149, value=bench_cons)
				ws.cell(column=i+9, row=150, value=total_bench_till_date)
				ws.cell(column=i+9, row=151, value=bench_vef_cons)
				ws.cell(column=i+9, row=152, value=total_bench_vef_till_date)
				ws.cell(column=i+9, row=153, value=value.heating_hours)
				ws.cell(column=i+9, row=155, value=value.boiler_cargo_heating_foc)
				ws.cell(column=i+9, row=156, value=boiler_foc)
				#try:
					#ws.cell(column=i+9, row=154, value=chp_details.heating_hours)
					#ws.cell(column=i+9, row=157, value=chp_details.total_foc)
					#ws.cell(column=i+9, row=158, value=chp_foc)

				#except:
				#	pass
				ws.cell(column=i+9, row=160, value=value.boiler_cargo_heating_foc)
				ws.cell(column=i+9, row=161, value='')
				ws.cell(column=i+9, row=162, value=value.foc_me_aux)
				ws.cell(column=i+9, row=163, value=value.heating_hours)
				ws.cell(column=i+9, row=164, value=value.sea_temp)
				ws.cell(column=i+9, row=166, value=value.air_temp)
				ws.cell(column=i+9, row=168, value=value.wind_force)
				ws.cell(column=i+9, row=170, value=value.wind_direction)
				ws.cell(column=i+9, row=172, value=value.deck_wetness)
				ws.cell(column=i+9, row=173, value=value.fo_rob)
				ws.cell(column=i+9, row=174, value=value.condensate_temp_dm)
				ws.cell(column=i+9, row=175, value=value.steam_pressure_dm)
				ws.cell(column=i+9, row=176, value=value.lat)
				ws.cell(column=i+9, row=177, value=value.lon)
				ws.cell(column=i+9, row=178, value=value.vessel_speed)
				ws.cell(column=i+9, row=179, value=value.steam_pressure_dm)
				ws.cell(column=i+9, row=180, value=value.port_next)
				ws.cell(column=i+9, row=181, value=value.eta_next_port)
				ws.cell(column=i+9, row=182, value=value.remark)
			except:
				pass
			d+=1
		d+=1
		k+=1



		tg 		  = voy_details.total_grades
		total_row = 11+tg
		end_row   = 29
		for x in range(total_row, end_row):
			ws.row_dimensions[x].hidden = True

		tgg 	  = voy_details.total_grades
		total_rows = 31+tgg
		end_rows   = 49
		for xx in range(total_rows, end_rows):
			ws.row_dimensions[xx].hidden = True


		tggg 	  = voy_details.total_grades
		if tggg==1:
			total_rowss = 77+tggg
		elif tggg==2:
			total_rowss = 77+tggg+3
		elif tggg==3:
			total_rowss = 77+tggg+6
		elif tggg==4:
			total_rowss = 77+tggg+9
		elif tggg==5:
			total_rowss = 77+tggg+12
		elif tggg==6:
			total_rowss = 77+tggg+15
		elif tggg==7:
			total_rowss = 77+tggg+18
		elif tggg==8:
			total_rowss = 77+tggg+21
		elif tggg==9:
			total_rowss = 77+tggg+24
		elif tggg==10:
			total_rowss = 77+tggg+27
		elif tggg==11:
			total_rowss = 77+tggg+30
		elif tggg==12:
			total_rowss = 77+tggg+60
		elif tggg==13:
			total_rowss = 77+tggg+90
		elif tggg==14:
			total_rowss = 77+tggg+120
		elif tggg==15:
			total_rowss = 77+tggg+150
		elif tggg==16:
			total_rowss = 77+tggg+180
		elif tggg==17:
			total_rowss = 77+tggg+210
		elif tggg==18:
			total_rowss = 77+tggg+240
		end_rowss   = 146
		for xxx in range(total_rowss, end_rowss):
			ws.row_dimensions[xxx].hidden = True

		wb.save(my_dir+'/HLA_Export/'+file_name)
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def find_grade_temp(dht_tw, total_grades):
	grade_temp = []
	for i in xrange(0, total_grades):
		temp = 0.0
		qty = 0.0
		name =''
		drop = 0
		min_temp = 500
		for rec in dht_tw:
			try:
				if rec.cargo.cargo_grade_no == i+1:
					if (rec.avg_temp > 0):
						convert = ((rec.avg_temp))
						temp += convert * rec.quantity
					else:
						temp += rec.avg_temp * rec.quantity

					qty += rec.quantity
					name = rec.cargo.cargo_grade.cargo_grade_name

					if rec.rt_top:
						if min_temp< rec.rt_top:
							min_temp = min_temp
						else:
							min_temp = rec.rt_top

					if rec.rt_middle:
						if min_temp< rec.rt_middle:
							min_temp = min_temp
						else:
							min_temp = rec.rt_middle

					if rec.rt_bottom:
						if min_temp< rec.rt_bottom:
							min_temp = min_temp
						else:
							min_temp = rec.rt_bottom

					if rec.mn_top:
						if min_temp< rec.mn_top:
							min_temp = min_temp
						else:
							min_temp = rec.mn_top

					if rec.mn_middle:
						if min_temp< rec.mn_middle:
							min_temp = min_temp
						else:
							min_temp = rec.mn_middle

					if rec.mn_bottom:
						if min_temp< rec.mn_bottom:
							min_temp = min_temp
						else:
							min_temp = rec.mn_bottom
			except:
				pass

		if min_temp == 500:
			min_temp = ''
		if qty == 0:
			temp = 0
		else:
			temp /= qty

		grade_temp.append({
			'avg_temp' : temp,
			'quantity' : qty,
			'name' : name,
			'min_temp' : min_temp,
			'cargo_grade_no' : i+1
			})

	return grade_temp

def hla_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	my_dir 	 	   					= os.path.dirname(__file__)
	voyage_id 						= json.loads(request.GET['voy_id'])[0]
	voyage 							= models.Voyage.objects.filter(id=voyage_id).first()
	file_name   					= voyage.ship.ship_name+"_"+voyage.voyage_no+".xlsx"
	location 	   					= (my_dir+'/HLA_Export/'+file_name)
	filename 	   					= my_dir+'/HLA_Export/'+file_name # Select your file here.
	print '____',filename
	download_name  					= file_name
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response

