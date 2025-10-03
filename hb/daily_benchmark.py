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

from hb import check_user_type

def get_benchmark_cons_for_day(dht_head,flag_maintain,b_type):
	initial_report=models.InitialReport.objects.filter(voyage=dht_head.voyage)
	dht_tanks=models.DHT_tank_wise.objects.filter(dht_head=dht_head)
	grade_temp=find_grade_temp(dht_tanks,dht_head.voyage.total_grades)


	tot_benchmark=0.0
	maintain_temp=0.0
	benchmark_det=[]
	# print "grade+temp",grade_temp
	# print 'date',dht_head.date
	for g in grade_temp:
		# print "---------------------------------------------",g
		if g['cargo_grade_no'] not in flag_maintain:
			flag_maintain[g['cargo_grade_no']]=False
		ir = models.InitialReport.objects.filter(voyage=dht_head.voyage,cargo_grade_no=g['cargo_grade_no']).first()
		# print '-------------',ir.etd_discharge_port
		dht_tanks = models.DHT_tank_wise.objects.filter(dht_head=dht_head,cargo=ir).first()
		if dht_tanks:
			if dht_tanks.raise_temp:# get the raise temp from database situated in each dht tankwise
				raise_temp=dht_tanks.raise_temp
			else:
				raise_temp=0.0
		else:
			raise_temp=0.0
		raise_cons = raise_temp*g['quantity']*0.00007#to calculate raise temperature using BP voyage 4 formaula
		######################- 2016-08-23
		# print "-----",ir.etd_discharge_port,g['cargo_grade_no']
		if ir.etd_discharge_port:
			if dht_head.date>ir.etd_discharge_port:
				tot_benchmark+=0.0
				continue
		else:
			tot_benchmark+=0.0
			continue

		# if dht_head.date>ir.etd_discharge_port:
		# 	tot_benchmark+=0.0
		# 	benchmark_det.append({
		# 		'grade_no':g['cargo_grade_no'],
		# 		'bench_cons':0.0
		# 		})
		# 	continue
		# if not ir.etd_discharge_port:
		# 	tot_benchmark+=0.0
		# 	benchmark_det.append({
		# 		'grade_no':g['cargo_grade_no'],
		# 		'bench_cons':0.0
		# 		})
		# 	continue

		maintain_temp,flag_maintain[g['cargo_grade_no']]= get_maintain_temp(ir,g['avg_temp'],flag_maintain[g['cargo_grade_no']])
		if dht_head.sea_temp:
			sea_temp=dht_head.sea_temp
		else:
			sea_temp=25.0
		if dht_head.air_temp:
			air_temp=dht_head.air_temp
		else:
			air_temp=25.0
		ambient=(sea_temp+air_temp)/2
		quantity=g['quantity']
		raise_factor_2=dht_head.voyage.raise_factor
		#print "quantiyt",quantity
		if quantity!=0.0:
			# print '---1',benchmark_det,g['cargo_grade_no']
			#print g,maintain_temp,ambient,quantity,'------>',cl.Benchmark(maintain_temp,ambient,quantity)
			if(dht_head.voyage.ship.pool.client.client_name=="Navig8 Chemical" or dht_head.voyage.ship.pool.client.client_name=="Stena Weco" or dht_head.voyage.ship.pool.id==76):
				benchmark=cl.Benchmark_VEG(maintain_temp,ambient,quantity)
			else:
				benchmark= cl.Benchmark(maintain_temp,ambient,quantity)
			# if b_type=='normal':
				# print dht_head.date,"----",maintain_temp,"------------------->",ambient,"--->",benchmark
			benchmark_det.append({
				'grade_no':g['cargo_grade_no'],
				'bench_cons':(benchmark*raise_factor_2)+raise_cons
				})
			tot_benchmark+=benchmark
		else:
			# print '---2',benchmark_det
			benchmark_det.append({
				'grade_no':g['cargo_grade_no'],
				'bench_cons':0.0
				})
		if b_type=='normal':
			tot_benchmark+=raise_cons/raise_factor_2
		else:
			tot_benchmark+=(raise_cons/dht_head.voyage.vef_factor)

	raise_factor=dht_head.voyage.raise_factor
	if b_type=='normal':
		tot_benchmark=tot_benchmark*raise_factor
	else:
		tot_benchmark=tot_benchmark*dht_head.voyage.vef_factor
	# get_maintain_temp(initial_report)
	ir_full=models.InitialReport.objects.filter(voyage=dht_head.voyage).order_by('cargo_grade_no')
	all_grade=[]
	for bdt in benchmark_det:
		all_grade.append(bdt['grade_no'])
	for ift in ir_full:
		if ift.cargo_grade_no in all_grade:
			pass
		else:
			benchmark_det.append({
			'grade_no':int(ift.cargo_grade_no),
			'bench_cons':0.0
			})
	benchmark_det = sorted(benchmark_det, key=lambda k: k['grade_no'])

	#print '---------------',benchmark_det,dht_head.date
	return tot_benchmark,flag_maintain,benchmark_det

def find_grade_temp(dht_tw, total_grades ):

	grade_temp = []
	for i in xrange(0, total_grades): # for($i = 0; $i < total_grades; $i++)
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

def get_maintain_temp(ir,avg_temp,flag_maintain):
	#print "flag_maintain",flag_maintain
	maintain_temp=0.0
	#print '----------------------------------------->',ir.trans_temp_for_maintain
	if ir.trans_temp_for_maintain and ir.trans_temp_for_maintain!=0:
		if flag_maintain is False:

			if ir.trans_temp_for_maintain>ir.load_temp_for_maintain:
				maintain_temp=(ir.trans_temp_for_maintain+ir.load_temp_for_maintain)/2
			elif ir.trans_temp_for_maintain-ir.load_temp_for_maintain==0:
				maintain_temp=ir.trans_temp_for_maintain
			elif ir.trans_temp_for_maintain<ir.load_temp_for_maintain:
				maintain_temp=(ir.load_temp_for_maintain+ir.disch_temp_for_maintain)/2
			else:
				maintain_temp=0.0
			if avg_temp!=0:
				if avg_temp>ir.trans_temp_for_maintain:
					flag_maintain=True
					maintain_temp=ir.trans_temp_for_maintain
			else:
				maintain_temp=0.0
		else:
			maintain_temp=ir.trans_temp_for_maintain
	else:
		maintain_temp =(ir.load_temp_for_maintain+ir.disch_temp_for_maintain)/2
	return maintain_temp,flag_maintain

def update_raise_factor(request):
	if check_user_type.check_valid(request.user):
		voyage_id=request.GET['voyage_id']
		raise_factor=request.GET['raise_factor']
		voyage=models.Voyage.objects.filter(id=voyage_id).first()
		voyage.raise_factor=raise_factor
		voyage.save()
		return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_vef_factor(request):
	if check_user_type.check_valid(request.user):
		voyage_id=request.GET['voyage_id']
		vef_factor=request.GET['vef_factor']
		voyage=models.Voyage.objects.filter(id=voyage_id).first()
		voyage.vef_factor=vef_factor
		voyage.save()
		return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')
