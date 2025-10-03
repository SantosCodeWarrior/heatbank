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
from operator import sub

warnings.filterwarnings("ignore")

# def for_raise_factor(request):	
# 	selected_details = json.loads(request.GET['selected_value'])
# 	voyages  		 = json.loads(request.GET['voyage_id'])[0]
# 	hla_details      = json.loads(request.GET['hla_details'])
# 	chp_date     	 = models.InitialReport.objects.filter(voyage = voyages).order_by('-chp_end_date')[0]	
# 	chp_end_date 	 = str(chp_date.chp_end_date)[0:20]
# 	latest_date  	 = models.CargoHeatingPlan.objects.filter(voyage = voyages,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]	
# 	latest_date  	 = latest_date.update_date
# 	voy_details		 = models.Voyage.objects.filter(id=voyages).first()
# 	i = 1
#  	j = 1
# 	for x in selected_details:
# 	 	dht_head     = models.DHT_head.objects.filter(id=x).first()
# 	 	dht_trans    = models.DHT_tank_wise.objects.filter( dht_head = dht_head.id).select_related('tank', 'cargo__cargo_grade')
# 	 	grade 	     = find_grade_temp(dht_trans,voy_details.total_grades)	 	
# 	 	chp_deta  	 = models.CargoHeatingPlan.objects.filter(voyage=voyages,update_date=latest_date,date=dht_head.date).order_by('date', 'cargo_id')	 	
# 	 	try:	
#  			curr_proj_temp = chp_deta[j].temperature			
#  			prev_date = dht_head.date-timedelta(days=1)
#  			chp_det   = models.CargoHeatingPlan.objects.filter(voyage=voyages,update_date=latest_date,date=prev_date).order_by('date', 'cargo_id')
#  			diff 	  = curr_proj_temp-chp_det[i].temperature
#  			foc 	  = chp_deta[i].total_foc
#  			print '___',diff,'___',curr_proj_temp,'___',chp_det[i].temperature 			
#  		except:
#  			pass 	
# 	j+=1
# 	i+=1
# 	#curr_act_temp  = grade[i]['avg_temp']			
# 	return HttpResponse(json.dumps("done"))


def for_raise_factor(request):	
	if request.GET:
		selected_details 		= json.loads(request.GET['select_value'])		
		voyagex  		 		= json.loads(request.GET['voyage_id'])[0]		
		voyage 			 		= models.Voyage.objects.filter(id = voyagex).first()		
		daily_reports 			= []
		daily_datax 			= []
		daily_grade_data 		= []
		daily_grade_data_proj 	= []
		for i in xrange(0, voyage.total_grades):
			daily_grade_data.append([])
			daily_grade_data_proj.append([])

		chpdata = None
		try:
			chpdata = getChpDataForHla(voyage)
		except:
			pass
		
		counter 		  = 0
		act_valid 		  = 0.0
		proj_valid 		  = 0.0
		avg_temp 		  = 0.0
		proj_temp 		  = 0.0
		mt_per_degree_act = 0.0
		ct=0		
		for record in selected_details:			
			dht_head 	= models.DHT_head.objects.filter(voyage_id = voyage,id=record).first()
			count_dht 	= models.DHT_head.objects.filter(voyage_id = voyage,id=record).count()
		 	ct+=count_dht
		 	dht_tank 	= models.DHT_tank_wise.objects.filter(dht_head = dht_head)	 	
		 	proj_data 	= models.CargoHeatingPlan.objects.filter(voyage = voyage, date = dht_head.date).order_by('-update_date', 'cargo')
		 	voyageID    = dht_head.voyage_id 		
		 	for i in xrange(0, voyage.total_grades):
				flag_is_done = False
				try:
					for pj in proj_data:
						if pj.cargo.cargo_grade_no == i + 1:
							if flag_is_done:
								break
							flag_is_done = True
							try:
								daily_grade_data_proj[i].append({'temp': pj.temperature})
							except:
								daily_grade_data_proj[i].append({'temp': None})
				except:
					pass

				if flag_is_done == False:
					daily_grade_data_proj[i].append({'temp':None})
		
			try:
				ambient_temp = (dht_head.sea_temp+dht_head.air_temp)/2					
			except:
				ambient_temp = 0.0

			proj_foc 			= 0			
			flag_date 			= False
			if chpdata!=None:
				for chp in chpdata['chp_table']:
					if chp['date']==dht_head.date:
						flag_date = True
						try:
							for hh in chp['heating_hours']:
								proj_heating_hours = hh
							for fc in chp['grade_foc']:								
								chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
								chp_end_date = str(chp_date.chp_end_date)[0:20]
								latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
								latest_date  = latest_date.update_date								
								if chp['idl']!=None and chp['idl']!='0':
									yah = models.CargoHeatingPlan.objects.filter(voyage_id = voyage,idl = dht_head.id,update_date__gte=latest_date).first()
									proj_foc = yah.total_foc
								else:
									proj_foc = fc							
						except:
							pass
			else:				
				proj_foc=''
			
			

			daily_datax.append({			
				'id'			  : dht_head.id,
				'ddate' 		  : dht_head.date,
				'sea_temp' 		  : dht_head.sea_temp,
				'air_temp' 		  : dht_head.air_temp,
				'wind_force' 	  : dht_head.wind_force,
				'deck_wetness' 	  : dht_head.deck_wetness,
				'wind_direction'  : dht_head.wind_direction,
				'act_foc'		  : dht_head.boiler_cargo_heating_foc,
				'ambient_temp' 	  : ambient_temp,
				'proj_foc' 		  : proj_foc,
			})
			
			grades = find_grade_temp(dht_tank,voyage.total_grades)
			for i in xrange(0,voyage.total_grades):
				grades[i]['proj_temp'] = daily_grade_data_proj[i][counter]['temp']
				daily_grade_data[i].append(grades[i])
			counter+=1			
			for d in daily_grade_data:
				try:
					d[0]['diff']=0.0
					d[0]['proj_diff']=0.0
				except:
					pass
				
				for j in xrange(0,len(d)):
					if j!=0:
						if d[j]['avg_temp'] and d[j-1]['avg_temp']:
							d[j]['diff'] = (float(d[j]['avg_temp'])-float(d[j-1]['avg_temp']))	
						else:
							d[j]['diff']=0.0							
							
						if d[j]['proj_temp'] and d[j-1]['proj_temp']:						
							d[j]['proj_diff'] = (float(d[j]['proj_temp'])-float(d[j-1]['proj_temp']))
						else:
							d[j]['proj_diff'] = 0.0			
					
		
		context={
		'daily_reports'    : daily_reports,
		'daily_datax'      : daily_datax,
		'daily_grade_data' : daily_grade_data,
		'total_grades' 	   : voyage.total_grades,
		'counter' 		   : ct+1,
		'voyageID' 		   : voyageID,
		}		
		return render_to_response('data_display/raises/mt_raise_factor.html',context)	
	else:
		context={

		}	
		return render_to_response('data_display/raises/mt_raise_factor.html',context)

def getChpDataForHla(voyage):
	chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
	chp_end_date = str(chp_date.chp_end_date)[0:20]
	latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
	latest_date  = latest_date.update_date	
	chps         = models.CargoHeatingPlan.objects.filter(voyage = voyage,update_date__gte=latest_date).exclude(total_foc=None).order_by('date', 'cargo_id')
	chpt         = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date,update_date=latest_date).order_by('date', 'cargo_id')
	chpa 	     = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__gt=chp_date.chp_end_date).order_by('date', 'cargo_id')

	add_foc 	 = 0
	for ch in chpa:
		if ch.foc is None:
			ch.foc=0
		add_foc +=ch.foc

	prev_date 	= chps[0].date
	today 		= date.today()
	chp_data 	= []
	counter 	= -1
	total_foc 	= 0
	for chp in chps:
		if chp.sea_temp:
			sea_temp = chp.sea_temp
		else:
			sea_temp = ''
		if chp.air_temp:
			air_temp = chp.air_temp
		else:
			air_temp = ''
		if chp.wind_force:
			wind_force = chp.wind_force
		else:
			wind_force = ''
		if chp.wind_dir:
			wind_dir = chp.wind_dir
		else:
			wind_dir = ''
		if chp.rec_heating_hours:
			rec_hours = chp.rec_heating_hours
		else:
			rec_hours = ''
		chp_data.append({
			'date' 					: chp.date,
			'grade_temp' 			: [chp.temperature],
			'grade_foc' 			: [chp.total_foc],
			'grade_condensate_temp' : [chp.condensate_temp],
			'heating_hours' 		: [chp.heating_hours],
			'idl'                   : chp.idl,
			'sea_temp' 				: [sea_temp],
			'air_temp' 				: [air_temp],
			'wind_dir'				: [wind_dir],
			'wind_force' 			: [wind_force],
			'rec_hours' 			: [rec_hours],
		})

	for cht in chpt:
		if cht.foc is None:
			cht.foc=0
		total_foc += cht.foc
		counter += 1
	sum_total_foc_add_foc = (total_foc+add_foc)
	return {
		'total_foc' : total_foc,
		'chp_table' : chp_data,
		'add_foc'	: add_foc,
		'sum_total_foc_add_foc' : sum_total_foc_add_foc
	}

def find_grade_temp(dht_tw, total_grades ):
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