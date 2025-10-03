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

from docx import Document
from docx.shared import Inches
from docxtpl import DocxTemplate
import jinja2

import urllib
from bs4 import BeautifulSoup
from hb import check_user_type

def post_voyage_raise(request):
	if check_user_type.check_valid(request.user):
		voyage_id   		= request.GET['voyage']
		voyage 				= models.Voyage.objects.filter(id=voyage_id).first()
		vessel_name 		= voyage.ship.ship_name
		client_nm 		 	= voyage.voyage_manager.client.client_name
		voyage_no   		= voyage.voyage_no
		select_dht_id 		= json.loads(request.GET['select_value'])

		select_dir  		= os.path.dirname(__file__)
		if client_nm == 'Shell' or client_nm == 'BP' or client_nm=='Reliance':
			srcfile    = select_dir+'/static/Post Voyage/Post_Voyage_vessel.docx'
		else:
			srcfile    = select_dir+'/static/Post Voyage/Post_Voyage.docx'
		file_name   		= vessel_name+'_'+voyage_no+'.docx'
		ir_details  		= models.InitialReport.objects.filter(voyage_id = voyage_id)
		row 		 		= []
		doc 		 		= DocxTemplate(srcfile)
		chp_date     		= models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
		chp_end_date 		= str(chp_date.chp_end_date)[0:20]
		latest_date  		= models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
		latest_date  		= latest_date.update_date
		total_chp_fo 		= models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date,update_date=latest_date).aggregate(Sum('foc'))
		proj_foc     		= total_chp_fo['foc__sum']
		additional   		= models.CargoHeatingPlan.objects.filter(voyage = voyage,date__gt=chp_date.chp_end_date).aggregate(Sum('foc'))

		total_foc_1 = additional['foc__sum']
		total_main= 0

		try:
			foc_with_additional = total_foc_1+proj_foc
			projected_foc 		= proj_foc
		except:
			foc_with_additional  = 0
			projected_foc  = 0

		#### For PI
		pi 					= models.eeoi.objects.filter(voyage_id=voyage_id).exclude(total_pi=None).first()
		try:
		    pi_total 			= pi.total_pi
		except:
		    pi_total = 0
		if pi_total:
			total_pi = round(pi_total,2)
		else:
			total_pi = ''

		if foc_with_additional:
			foc = round(foc_with_additional,1)
		else:
			foc = total_chp_fo['foc__sum']

		if projected_foc:
			projfoc = round(projected_foc,1)
		else:
			projfoc = ''


		total_foc   = models.DHT_head.objects.filter(voyage = voyage).aggregate(Sum('boiler_cargo_heating_foc'))
		vessel_foc  = total_foc['boiler_cargo_heating_foc__sum']
		for ir in ir_details:
			try:
				start_date 			= ir.etd_load_port
				format_startdate  	= str(start_date)[0:10]
				format_start_date	= datetime.strptime(format_startdate, "%Y-%m-%d").strftime('%d-%b-%Y')
				load_date 			= format_start_date
			except:
				pass
			try:
				eta_date 			= ir.etd_discharge_port
				format_eta_date		= datetime.strptime(str(eta_date)[0:10], "%Y-%m-%d").strftime('%d-%b-%Y')
				disch_date 			= format_eta_date
			except:
				pass
			row.append({
				'grade' 	 : ir.cargo_grade.cargo_grade_name,
				'load_port'  : ir.loading_port,
				'load_date'  : load_date,
				'disch_port' : ir.discharging_port,
				'disch_date' : disch_date,
				})
		eeoi_details  = models.eeoi.objects.filter(voyage_id=voyage_id)
		eeoi = []
		qty  = 0
		main = 0
		ryes = 0
		tt   = 0
		chp_fo = 0
		chp_mgo = 0
		chp_lsfo = 0
		chp_lsmgo = 0
		#total_focs = 0
		for ee in eeoi_details:
			if ee.actual_to_maintain:
				maintain = round(ee.actual_to_maintain,2)
			else:
				maintain = 0
			if ee.bench_to_raise:
				raises = round(ee.bench_to_raise,2)
			else:
				raises = 0

			qty+=ee.cargo.quantity
			if qty:
				qty = round(qty,2)
			else:
				qty = 0

			ryes+=ee.bench_to_raise
			if ryes:
				ryes = round(ryes,2)
			else:
				ryes = 0

			main+=ee.actual_to_maintain
			if main:
				total_main = round(main,2)
			else:
				total_main = 0

			tt+=(maintain+raises)
			if tt:
				tt = round(tt,2)
			else:
				tt = 0

			eeoi.append({
				'lt'     : ee.cargo.load_temp,
				'tt'     : ee.cargo.trans_temp,
				'dt'     : ee.cargo.discharge_temp,
				'main' 	 : round(ee.actual_to_maintain,2),
				'raise'  : round(ee.bench_to_raise,2),
				'total'  : (maintain+raises),
				'actual' : round(ee.mtday_actual,2),
				'ld'     : ee.no_of_day,
				'qty'    : round(ee.cargo.quantity,2),
				'grade'  : ee.cargo.cargo_grade.cargo_grade_name,
				'tg'     : ee.cargo.cargo_grade_no,
				})

		Qry_Lst		= "SELECT SUM(ch_FO) as sum_ch_FO, SUM(ch_MGO) as sum_ch_MGO, SUM(ch_LSFO) as sum_ch_LSFO, SUM(ch_LSMGO) as sum_ch_LSMGO from hb_dht_head where voyage_id='"+str(voyage_id)+"'"
		cursor      = connection.cursor()
		cursor.execute(Qry_Lst)
		sum_ch_FO 	= cursor.fetchall()
		fo    		= sum_ch_FO[0][0]
		mgo   		= sum_ch_FO[0][1]
		lsfo  		= sum_ch_FO[0][2]
		lsmgo 		= sum_ch_FO[0][3]

		if fo:
			fo=fo
		else:
			pass
		if mgo:
			mgo=mgo
		else:
			pass
		if lsfo:
			lsfo=lsfo
		else:
			pass
		if lsmgo:
			lsmgo=lsmgo
		else:
			pass

		act_fo = fo+mgo+lsfo+lsmgo

		if act_fo:
			act_fo = round(act_fo,1)
		else:
			act_fo = 0


		projected_fuel = total_chp_fo['foc__sum']
		#print '________',projected_fuel
		if total_foc_1==None:
			tot_foc = 0
		else:
			tot_foc = total_foc_1

		if act_fo!=0:
			try:
				chp_fo  = round((projected_fuel+tot_foc)*(fo/act_fo),1)
				#print '========CHP FO',chp_fo
			except:
				chp_fo = ''
				#print '========CHP FO',chp_fo
			try:
				chp_mgo = round((projected_fuel+tot_foc)*(mgo/act_fo),1)
				#print '========CHP MGO',chp_mgo
			except:
				chp_mgo = ''
			try:
				chp_lsfo = round((projected_fuel+tot_foc)*(lsfo/act_fo),1)
				#print '========CHP LSFO',chp_lsfo
			except:
				chp_lsfo = ''
			try:
				chp_lsmgo = round((projected_fuel+tot_foc)*(lsmgo/act_fo),1)
				#print '========CHP LSMGO',chp_lsmgo
			except:
				chp_lsmgo = ''
		else:
			chp_fo = foc


		try:
			total_focs = (chp_fo+chp_mgo+chp_lsfo+chp_lsmgo)
		except:
			total_focs = 0
			total_focs = foc

		try:
			soup   = BeautifulSoup(voyage.remark_for_pv)
			remark = soup.get_text()
		except:
			remark = 'None'



		#if 'BP' == client_nm or 'Chevron' == client_nm or 'Shell' == client_nm or  'Cargill' == client_nm:
		chp_date     = models.InitialReport.objects.filter(voyage = voyage_id).order_by('-chp_end_date')[0]
		chp_end_date = str(chp_date.chp_end_date)[0:20]
		latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage_id,date__gte=chp_date.chp_end_date).order_by('-update_date')[0]
		latest_date  = latest_date.update_date

		Qry_additional	=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"'  and date>'"+str(latest_date)+"'"
		try:
		    cursor.execute(Qry_additional)
		except:
		    pass
		additiona_foc	=	cursor.fetchone()[0]
		if additiona_foc:
		    additiona_foc = additiona_foc
		else:
		    additiona_foc = 0.0

		Qry_Dt   	= "SELECT sum(boiler_cargo_heating_foc) FROM hb_dht_head where voyage_id='"+str(voyage_id)+"'"
		cursor      = connection.cursor()
		cursor.execute(Qry_Dt)
		total_fo	= cursor.fetchall()
		actual_fo	= total_fo[0][0]
		c   = 0
		v   = 0
		dc  = 0
		cal = 0
		for x in eeoi_details:
			ir_details = models.InitialReport.objects.filter(voyage_id=x.voyage_id,id=x.cargo_id).first()
			if x.no_of_day:
				v+=1
			if x.no_of_day:
				no_day=x.no_of_day
				try:
					cal_bench = x.no_of_day*ir_details.actual_benchmark
					cal+=cal_bench
				except:
					cal = 0
			else:
				no_day=0
			c+=no_day
			dc+=x.bench_to_raise
		get_bench_to_raise = dc
		get_bench_maintain = cal

		bw_engage = get_bench_maintain+get_bench_to_raise
		bw_engagement = bw_engage
		saving_basis  = (bw_engagement-actual_fo)
		if bw_engagement:
			bw_engagement = round(bw_engagement,1)
			saving_basis  = round(saving_basis,1)
		else:
			bw_engagement = 0
			saving_basis  = 0

		ct=0
		proj_foc  = 0
		dht_array = []

		daily_grade_data 		= []
		daily_grade_data_proj 	= []
		for ji in xrange(0, voyage.total_grades):
			daily_grade_data.append([])
			daily_grade_data_proj.append([])


		chpdata = None
		try:
			chpdata = getChpDataForHla(voyage)
		except:
			pass


		counter=0
		for x in select_dht_id:
			dht_head  	  = models.DHT_head.objects.filter(id=x).first()
			dht_tank  	  = models.DHT_tank_wise.objects.filter(dht_head = dht_head)
			count_dht 	  = models.DHT_head.objects.filter(voyage_id = voyage,id=x).count()
			ct+=count_dht
			#grades    	  = find_grade_temp(dht_tank,voyage.total_grades)
		 	format_date   = datetime.strptime(str(dht_head.date.date()), "%Y-%m-%d").strftime('%d-%b')
		 	chp_date      = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
			chp_end_date  = str(chp_date.chp_end_date)[0:20]
			latest_date   = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
			latest_date   = latest_date.update_date
		 	chp_details   = models.CargoHeatingPlan.objects.filter(voyage_id=voyage,update_date=latest_date,date=dht_head.date)
		 	proj_data     = models.CargoHeatingPlan.objects.filter( voyage = voyage, date = dht_head.date)
		 	for ix in xrange(0, voyage.total_grades):
				flag_is_done = False
				try:
					for pj in proj_data:
						if pj.cargo.cargo_grade_no == ix + 1:
							if flag_is_done:
								break
							flag_is_done = True
							try:
								daily_grade_data_proj[ix].append({'temp': pj.temperature})
							except:
								daily_grade_data_proj[ix].append({'temp': None})
				except:
					pass

				if flag_is_done == False:
					daily_grade_data_proj[ix].append({'temp':None})

			grades = find_grade_temp(dht_tank,voyage.total_grades)
			for ii in xrange(0, voyage.total_grades):
				grades[ii]['proj_temp'] = daily_grade_data_proj[ii][counter]['temp']
				daily_grade_data[ii].append( grades[ii])
			counter+=1

			try:
			 	chp_foc = chp_details[0].total_foc
			except:
			 	chp_foc = ''

			ac_diff  = 0
			pro_diff = 0
			for d in daily_grade_data:
				try:
					d[0]['diff']=0.0
					d[0]['proj']=0.0
				except:
					pass

				for j in xrange(0,len(d)):
					if j!=0:
						if d[j]['avg_temp'] and d[j-1]['avg_temp']:
							d[j]['diff'] = (float(d[j]['avg_temp'])-float(d[j-1]['avg_temp']))
						else:
							d[j]['diff']=0.0

						if d[j]['proj_temp'] and d[j-1]['proj_temp']:
							d[j]['proj'] = (float(d[j]['proj_temp'])-float(d[j-1]['proj_temp']))
						else:
							d[j]['proj'] = 0.0


				ac_diff+=d[j]['diff']
				if ac_diff>0:
					act_diff = ac_diff
					try:
						act_factor = (dht_head.boiler_cargo_heating_foc)/act_diff
					except:
						act_factor = 0
				else:
					act_diff   = 0
					act_factor = 0

				pro_diff+=d[j]['proj']
				if pro_diff>0:
					proj_diff   = pro_diff
					try:
						proj_factor = chp_foc/proj_diff
					except:
						proj_factor = 0
				else:
					proj_diff = 0
					proj_factor = 0



		 	amb_temp = (dht_head.sea_temp+dht_head.air_temp)/2
		 	dht_array.append({
		 		'date' 			: str(format_date),
		 		'sea_temp' 		: dht_head.sea_temp,
		 		'air_temp' 		: dht_head.air_temp,
		 		'wind_force' 	: dht_head.wind_force,
		 		'deck_wetness' 	: dht_head.deck_wetness,
		 		'amb_temp' 		: amb_temp,
		 		'act_foc'		: dht_head.boiler_cargo_heating_foc,
		 		'proj_foc'		: chp_foc,
		 		'act_diff' 		: act_diff,
		 		'proj_diff' 	: proj_diff,
		 		'act_factor' 	: act_factor,
		 		'proj_factor'	: proj_factor,
		 	})



		context = {
		    'vessel_name'   		: vessel_name,
		    'voyage_no'     		: voyage_no,
		    'items'		    		: row,
		    'fo_vessel'     		: vessel_foc,
		    'proj_delay'    		: foc,
		    'proj_fo'       		: total_chp_fo['foc__sum'],
		    'vpi'           		: total_pi,
		    'total_qty'     		: qty,
		    'tt_main'  	    		: total_main,
		    'tt_raise'      		: ryes,
		    'total'		    		: tt,
		    'pv'		    		: eeoi,
		   	'fo'		    		: fo,
			'mgo'		    		: mgo,
			'lsfo'		    		: lsfo,
			'lsmgo'		    		: lsmgo,
			'total_act'     		: act_fo,
			'chp_fo'	    		: chp_fo,
			'chp_mgo'	    		: chp_mgo,
			'chp_lsfo'	    		: chp_lsfo,
			'chp_lsmgo'	    		: chp_lsmgo,
			'total_chp'     		: total_focs,
			'remarks'       		: remark,
			'bw_engagement' 		: bw_engagement,
			'saving_basis'  		: saving_basis,
			'counter'				: ct+1,
			'dht_array'     		: dht_array,
			'total_grade'   		: voyage.total_grades,
			'daily_grade_data' 		: daily_grade_data,
			'daily_grade_data_proj' : daily_grade_data_proj,
		}


		doc.render(context)
		dstpv  = select_dir+'/PV_REPORT/'+file_name
		doc.save(dstpv)

		select_dir  = os.path.dirname(__file__)
		dstroot     = select_dir+'/PV_REPORT/'+file_name
		files 		= '/hb/pv_download/?voyage='+voyage_id
		context={
		'file_name' : file_name,
		'download'  : files,
		}
		return render_to_response("data_display/view_report.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def pv_download(request):
	if check_user_type.check_valid(request.user):
		import os, tempfile, zipfile
		from django.core.servers.basehttp import FileWrapper
		from django.conf import settings
		import mimetypes
		try:
			voy_id    = json.loads(request.GET['voyage'])[0]
		except:
			voy_id    = request.GET['voyage']
		voyage 	  = models.Voyage.objects.filter(id=voy_id).first()
		ship_name = voyage.ship.ship_name
		voyage_no = voyage.voyage_no
		file_name = voyage.ship.ship_name+"_"+voyage.voyage_no+".docx"
		my_dir 	 	   					= os.path.dirname(__file__)
		location 	   					= (my_dir+'/PV_REPORT/'+file_name)
		filename 	   					= (my_dir+'/PV_REPORT/'+file_name)
		download_name  					= file_name
		wrapper        					= FileWrapper(open(filename))
		content_type   					= mimetypes.guess_type(filename)[0]
		response       					= HttpResponse(wrapper,content_type=content_type)
		response['Content-Length']      = os.path.getsize(filename)
		response['Content-Disposition'] = "attachment; filename=%s"%download_name
		return response
	else:
		return HttpResponseRedirect('/hb/user_login')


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