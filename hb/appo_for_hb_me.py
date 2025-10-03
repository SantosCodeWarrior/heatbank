from hb import appo_me as am
from hb import models
import pprint
from django.http import HttpResponse
import json
import string
from hb import calculators
from django.views.decorators.csrf import csrf_exempt
import os
from shutil import copyfile
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.compat import range
from openpyxl.cell import get_column_letter
from django.core.servers.basehttp import FileWrapper
from django.conf import settings
import mimetypes
from datetime import timedelta, datetime


def apportionment(voyage_id, date_today): #main function
	all_grades=[]
	dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	day=0
	amb_temp={}
	quantity={}
	for head in dht_head:
		date = str(head.date)[0:10]
		if day==0:
			start_date = date
		amb_temp[date]=round(((head.sea_temp+head.air_temp)/2),1)
		dht_tanks = models.DHT_tank_wise_appo.objects.filter(dht_head_id = head.id)
		grade_wise = am.get_grade_wise_details(dht_tanks)
		quantity[date]={}
		for gw in grade_wise:
			quantity[date][grade_wise[gw]['cargo_grade']]=grade_wise[gw]['quantity']
			if grade_wise[gw]['cargo_grade'] not in all_grades:
				all_grades.append(grade_wise[gw]['cargo_grade'])
		day+=1
	grade_wise_det, cargos = am.do_it(voyage_id)
	final_grade_det = am.final_check(voyage_id, grade_wise_det, all_grades, 0)
	pprint.pprint(final_grade_det)

	if date_today==start_date:
		print "nothing for day1"
		exit
	else:
		load_temp, disch_temp, transit_min = get_data_from_ir(voyage_id)
		final={}
		for grade in final_grade_det[date_today]:
			final[grade]={}
			date_yest = str(datetime.strptime(date_today,'%Y-%m-%d')-timedelta(1))[0:10]
			morr, mlt, final[grade] = check_for_morr(final[grade], amb_temp[date_today], load_temp[grade], disch_temp[grade], transit_min[grade], final_grade_det[date_today][grade], final_grade_det[date_yest][grade], quantity[date_today][grade])
			final[grade] = proportionate(final[grade], morr, mlt, grade_wise_det[date_today][grade])
			final[grade]['amb_temp'] = amb_temp[date_today]
			final[grade]['load_temp'] = load_temp[grade]
			final[grade]['disch_temp'] = disch_temp[grade]
			final[grade]['transit_min'] = transit_min[grade]
			final[grade]['temp_today'] = final_grade_det[date_today][grade]
			final[grade]['temp__yest'] = final_grade_det[date_yest][grade]
			final[grade]['quantity'] = quantity[date_today][grade]
			final[grade]['date'] = date_today
	pprint.pprint(final)


def proportionate(final, morr, mlt, foc):
	final['morr'] = (morr*foc)/(morr+mlt)
	final['mlt'] = (mlt*foc)/(morr+mlt)
	return final

def check_for_morr(final, amb_temp, load_temp, disch_temp, transit_min, temp_today, temp__yest, quantity):
	remark=''
	if temp_today<load_temp:
		remark+= 'temp_today<load_temp.'
		mlt = calc_mlt(load_temp, amb_temp, quantity)
		malt = 0.0
		rais = 0.0
	else:
		p=1
		if temp_today<=transit_min:
			remark+='temp_today<=transit_min.'
			if transit_flag==0:
				remark+=' transit_flag=1=0.'
				temp_var = temp_today - temp__yest
				rais, malt, mlt = calc_raise(load_temp, transit_min, amb_temp, quantity, temp_var)
			else:
				remark+=' transit_flag=1'
				malt, mlt = calc_malt(load_temp, disch_temp, amb_temp, quantity)
				rais = 0.0
		else:
			remark+='temp_today>transit_min'
			transit_flag=1
			malt, mlt = calc_malt(load_temp, disch_temp, amb_temp, quantity)
			rais = 0.0
	morr = rais+malt
	final['remark'] = remark
	return morr, mlt, final

def calc_mlt(load_temp, amb_temp, quantity):
	mlt = calculators.Benchmark(load_temp,amb_temp,quantity)
	return mlt

def calc_malt(source_temp, dest_temp, amb_temp, quantity):
	mlt = calculators.Benchmark(source_temp,amb_temp,quantity)
	mlt_dest = calculators.Benchmark(dest_temp,amb_temp,quantity)
	malt = mlt_dist - mlt
	return malt, mlt

def calc_raise(load_temp, transit_min, amb_temp, quantity, temp_var):
	mlt = calculators.Benchmark(load_temp,amb_temp,quantity)
	mlt_dest = calculators.Benchmark(transit_temp,amb_temp,quantity)
	malt = mlt_dist - mlt
	rais = temp_var*quantity*0.00007
	return rais, malt, mlt

def get_data_from_ir(voyage_id):
	ir = models.InitialReport.objects.filter(voyage_id=voyage_id)
	load_temp={}
	disch_temp={}
	transit_min={}
	for i in ir:
		load_temp[i.cargo_grade_no]=round(i.load_temp,2)
		disch_temp[i.cargo_grade_no]=round(i.discharge_temp,2)
		if i.transit_temp_lb:
			transit_min[i.cargo_grade_no]=round(i.transit_temp_lb,2)
		else:
			print "please provide transit_temp_lb"
			exit
	return load_temp, disch_temp, transit_min