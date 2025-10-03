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

def post_voyage(request):
	if check_user_type.check_valid(request.user):
		voyage_id           = request.GET['voyage']
		voyage              = models.Voyage.objects.filter(id=voyage_id).first()
		vessel_name         = voyage.ship.ship_name
		client_nm           = voyage.ship.pool.client.client_name
		voyage_no           = voyage.voyage_no
		select_dir          = os.path.dirname(__file__)
		srcfile   = select_dir+'/static/Post_Voyage.docx'
		file_name = vessel_name+'_'+voyage_no+'.docx'


     
		ir_details          = models.InitialReport.objects.filter(voyage_id = voyage_id)
		row                 = []
		doc                 = DocxTemplate(srcfile)
		chp_date            = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
		chp_end_date        = str(chp_date.chp_end_date)[0:20]
		latest_date         = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
		latest_date         = latest_date.update_date
		total_chp_fo        = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date,update_date=latest_date).aggregate(Sum('foc'))
		proj_foc            = total_chp_fo['foc__sum']
		additional          = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__gt=chp_date.chp_end_date).aggregate(Sum('foc'))

		total_foc_1 = additional['foc__sum']

		try:
			foc_with_additional = total_foc_1+proj_foc
			projected_foc       = proj_foc
		except:
			foc_with_additional  = 0
			projected_foc  = 0

        #### For PI
		pi                  = models.eeoi.objects.filter(voyage_id=voyage_id).exclude(total_pi=None).first()
		try:
			pi_total            = pi.total_pi
			if pi_total:
				total_pi = round(pi_total,2)
			else:
				total_pi = ''
		except:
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
				start_date          = ir.etd_load_port
				format_startdate    = str(start_date)[0:10]
				format_start_date   = datetime.strptime(format_startdate, "%Y-%m-%d").strftime('%d-%b-%Y')
				load_date           = format_start_date
			except:
				pass
			try:
				eta_date            = ir.etd_discharge_port
				format_eta_date     = datetime.strptime(str(eta_date)[0:10], "%Y-%m-%d").strftime('%d-%b-%Y')
				disch_date          = format_eta_date
			except:
				pass
			row.append({
				'grade'      : ir.cargo_grade.cargo_grade_name ,
				'load_port'  : ir.loading_port,
				'load_date'  : load_date,
				'disch_port' : ir.discharging_port,
				'disch_date' : disch_date,
			})
        
		eeoi_details  = models.eeoi.objects.filter(voyage_id=voyage_id)
		eeoi      = []
		qty       = 0
		main      = 0
		ryes      = 0
		tt        = 0
		chp_fo    = 0
		chp_mgo   = 0
		chp_lsfo  = 0
		chp_lsmgo = 0
		chp_mdo   = 0
		chp_vlsfo = 0
		chp_ulsfo = 0
		tot_bench = 0

        #total_focs = 0
		for ee in eeoi_details:
			if ee.actual_to_maintain:
				maintain = (ee.actual_to_maintain)
			else:
				maintain = 0
			if ee.bench_to_raise:
				raises = (ee.bench_to_raise)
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
				ryes = 0.0

			try:
				main+=ee.actual_to_maintain
				if main:
					total_main = round(main,2)
				else:
					total_main = 0
			except:
				total_main = 0


			tt+=(maintain+raises)
			if tt:
				tt = round(tt,2)
			else:
				tt = 0

			if ee.bench_to_maintain:
				tot_bench+=ee.bench_to_maintain
			else:
				tot_bench = 0

			eeoi.append({
				'lt'     : ee.cargo.load_temp,
				'tt'     : ee.cargo.trans_temp,
				'dt'     : ee.cargo.discharge_temp,
				'main'   : round(ee.actual_to_maintain,2),
				'raise'  : round(ee.bench_to_raise,2),
				'total'  : round((maintain+raises),2),
				'actual' : round(ee.mtday_actual,2),
				'ld'     : ee.no_of_day,
				'qty'    : round(ee.cargo.quantity,2),
				'grade'  : ee.cargo.cargo_grade.cargo_grade_name
			})

       
		Qry_Lst         =   "SELECT SUM(ch_FO) as sum_ch_FO, SUM(ch_MGO) as sum_ch_MGO, SUM(ch_LSFO) as sum_ch_LSFO, SUM(ch_LSMGO) as sum_ch_LSMGO, SUM(ch_ULSFO) as sum_ch_ulsfo, SUM(ch_VLSFO) as sum_ch_vlsfo, SUM(power_FO) as sum_power_fo, SUM(power_MGO) as sum_power_mgo, SUM(power_LSFO) as sum_power_lsfo, SUM(power_LSMGO) as sum_power_lsmgo, SUM(power_ulsfo) as sum_power_ulsfo, SUM(power_vlsfo) as sum_power_vlsfo, SUM(power_LSMDO) as sum_power_lsmdo, SUM(ch_MDO) as sum_ch_mdo from hb_dht_head where voyage_id='"+str(voyage_id)+"'"
		cursor      = connection.cursor()
		cursor.execute(Qry_Lst)
		sum_ch_FO       = cursor.fetchall()
		fo              = sum_ch_FO[0][0]
		lsfo            = sum_ch_FO[0][2]
		vlsfo           = sum_ch_FO[0][5]
		ulsfo           = sum_ch_FO[0][4]
		mgo             = sum_ch_FO[0][1]
		lsmgo           = sum_ch_FO[0][3]
		mdo             = sum_ch_FO[0][13]

		fo_pck          = sum_ch_FO[0][6]
		lsfo_pck        = sum_ch_FO[0][8]
		vlsfo_pck       = sum_ch_FO[0][11]
		ulsfo_pck       = sum_ch_FO[0][10]
		mgo_pck         = sum_ch_FO[0][7]
		lsmgo_pck       = sum_ch_FO[0][9]
		lsmdo_pck       = sum_ch_FO[0][12]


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
		if mdo:
			mdo = mdo
		else:
			pass

		if fo_pck:
			fo_pck = fo_pck
		else:
			fo_pck = 0

		if mgo_pck:
			mgo_pck = mgo_pck
		else:
			mgo_pck = 0

		if lsfo_pck:
			lsfo_pck = lsfo_pck
		else:
			lsfo_pck = 0

		if lsmgo_pck:
			lsmgo_pck = lsmgo_pck
		else:
			lsmgo_pck = 0

		if ulsfo_pck:
			ulsfo_pck = ulsfo_pck
		else:
			ulsfo_pck = 0

		if vlsfo_pck:
			vlsfo_pck = vlsfo_pck
		else:
			vlsfo_pck = 0

		if lsmdo_pck:
			lsmdo_pck = lsmdo_pck
		else:
			lsmdo_pck = 0

		act_fo = fo+mgo+lsfo+lsmgo+vlsfo+ulsfo+mdo+fo_pck+mgo_pck+lsfo_pck+lsmgo_pck+ulsfo_pck+vlsfo_pck+lsmdo_pck
		if act_fo:
			act_fo = round(act_fo,1)
		else:
			act_fo = 0


		projected_fuel = total_chp_fo['foc__sum']
		try:
			sum_fo=fo+fo_pck
			sum_lsfo=lsfo+lsfo_pck
			sum_mgo=mgo_pck+mgo
			sum_vlsfo=vlsfo+vlsfo_pck
			sum_ulsfo=ulsfo+ulsfo_pck
			sum_lsmgo=lsmgo+lsmgo_pck
			sum_mdo=mdo+lsmdo_pck
		except:
			sum_fo       = 0.0
			sum_lsfo     = 0.0
			sum_mgo      = 0.0
			sum_vlsfo    = 0.0
			sum_ulsfo    = 0.0
			sum_lsmgo    = 0.0
			sum_mdo      = 0.0

		if total_foc_1==None:
			tot_foc = 0
		else:
			tot_foc = total_foc_1

		if act_fo!=0:
			try:
				chp_fo  = round((projected_fuel+tot_foc)*(fo+fo_pck)/(act_fo),1)
				#print '========CHP FO',chp_fo
			except:
				chp_fo = ''
				#print '========CHP FO',chp_fo
			try:
				chp_mgo = round((projected_fuel+tot_foc)*(mgo+mgo_pck)/(act_fo),1)
				#print '========CHP MGO',chp_mgo
			except:
				chp_mgo = ''
			try:
				chp_lsfo = round((projected_fuel+tot_foc)*(lsfo+lsfo_pck)/(act_fo),1)
				#print '========CHP LSFO',chp_lsfo
			except:
				chp_lsfo = ''
			try:
				chp_lsmgo = round((projected_fuel+tot_foc)*(lsmgo+lsmgo_pck)/(act_fo),1)
				#print '========CHP LSMGO',chp_lsmgo
			except:
				chp_lsmgo = ''
			try:
				chp_mdo = round((projected_fuel+tot_foc)*(mdo+lsmdo_pck)/(act_fo),1)
				#print '========CHP LSMGO',chp_lsmgo
			except:
				chp_mdo = ''
			try:
				chp_vlsfo = round((projected_fuel+tot_foc)*(vlsfo+vlsfo_pck)/(act_fo),1)
				#print '========CHP LSMGO',chp_lsmgo
			except:
				chp_vlsfo = ''
			try:
				chp_ulsfo = round((projected_fuel+tot_foc)*(ulsfo+ulsfo_pck)/(act_fo),1)
				#print '========CHP LSMGO',chp_lsmgo
			except:
				chp_ulsfo = ''
		else:
			chp_fo = foc


		try:
			total_focs = (chp_fo+chp_mgo+chp_lsfo+chp_lsmgo+chp_mdo+chp_vlsfo+chp_ulsfo)
		except:
			total_focs = 0
			total_focs = foc

		try:
			soup   = BeautifulSoup(voyage.remark_for_pv)
			remark = soup.get_text()
		except:
			remark = 'None'

		chp_date     = models.InitialReport.objects.filter(voyage = voyage_id).order_by('-chp_end_date')[0]
		chp_end_date = str(chp_date.chp_end_date)[0:20]
		latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage_id,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
		latest_date  = latest_date.update_date

		Qry_additional  =   "SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"'  and date>'"+str(latest_date)+"'"
		try:
			cursor.execute(Qry_additional)
		except:
			pass

		additiona_foc   =   cursor.fetchone()[0]
		if additiona_foc:
			additiona_foc = additiona_foc
		else:
			additiona_foc = 0.0

		Qry_Dt      = "SELECT sum(boiler_cargo_heating_foc) FROM hb_dht_head where voyage_id='"+str(voyage_id)+"'"
		cursor      = connection.cursor()
		cursor.execute(Qry_Dt)
		total_fo    = cursor.fetchall()
		actual_fo   = total_fo[0][0]
		c   = 0
		v   = 0
		dc  = 0
		cal = 0
		follow_rem = []
		for x in eeoi_details:
			ir_details = models.InitialReport.objects.filter(voyage_id=x.voyage_id,id=x.cargo_id).first()
			try:
				if x.voyage.column_for_pv:
					column_pv = x.voyage.column_for_pv
				else:
					column_pv = 'Total Projected Bunker Consumption after allowing for delays'
			except:
				column_pv = ''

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
			c +=no_day
			dc +=x.bench_to_raise
		get_bench_to_raise = dc
		get_bench_maintain = cal

		bw_engage = get_bench_maintain+get_bench_to_raise
		bw_engagement = bw_engage
		saving_basi  = (bw_engagement-actual_fo)
		if saving_basi>1:
			if bw_engagement:
				bw_engagement = round(bw_engagement,1)
				saving_basis  = round(saving_basi,1)
			else:
				bw_engagement = 0.0
				saving_basis  = 0.0
		else:
			saving_basis  = 0.0

		if vessel_foc:
			vess_focx = round(vessel_foc,1)
		else:
			vess_focx = 0

		focx = total_chp_fo['foc__sum']
		try:
			focx = round(focx,1)
		except:
			focx = 0

		try:
			tt_bench = round(tot_bench,1)
		except:
			tt_bench = 0.0

		try:
			diff_past_exp = round(tt_bench - total_chp_fo['foc__sum'],1)
		except:
			diff_past_exp = 0.0


		try:
			st_total_main = total_main
		except:
			st_total_main = 0

		try:
			sv_column_pv = column_pv
		except:
			sv_column_pv = ''

		try:
			dht_detaiuls 	= models.DHT_head.objects.filter(voyage_id=x.voyage_id).first()
			follow_remarks 	= dht_detaiuls.follow_remark
			dht_date 		= datetime.strptime(date, "%Y-%m-%d").strftime('%d-%b-%Y')			
			follow_date     = dht_date
			follow_rem.append({
				'd_date'	: dht_date,
				'f_remkr' 	: follow_remarks,
			})
		except:
			pass
			



		context = {
			'vessel_name'   	: vessel_name,
			'voyage_no'     	: voyage_no,
			'items'         	: row,
			'fo_vessel'     	: vess_focx,
			'proj_delay'    	: foc,
			'proj_fo'       	: focx,#total_chp_fo['foc__sum'],
			'vpi'          	 	: total_pi,
			'total_qty'    	 	: qty,
			'tt_main'       	: st_total_main,#total_main,
			'tt_raise'      	: ryes,
			'total'        	 	: tt,
			'pv'           	 	: eeoi,
			'fo'            	: sum_fo,
			'mgo'           	: sum_mgo,
			'lsfo'          	: sum_lsfo,
			'lsmgo'         	: sum_lsmgo,
			'mdo'           	: sum_mdo,
			'vlsfo'         	: sum_vlsfo,
			'ulsfo'         	: sum_ulsfo,
			'total_act'     	: act_fo,
			'chp_fo'        	: chp_fo,
			'chp_mgo'       	: chp_mgo,
			'chp_lsfo'      	: chp_lsfo,
			'chp_lsmgo'     	: chp_lsmgo,
			'chp_mdo'       	: chp_mdo,
			'chp_vlsfo'     	: chp_vlsfo,
			'chp_ulsfo'     	: chp_ulsfo,
			'total_chp'     	: total_focs,
			'remarks'       	: remark,
			'bw_engagement' 	: bw_engagement,
			'saving_basis'  	: saving_basis,
			'column_pv'     	: sv_column_pv,#column_pv,
			'tt_bench'      	: tt_bench,
			'diff_past_exp' 	: diff_past_exp,
			
			'follow_rem'		: follow_rem
		}
		

		doc.render(context)
		dstpv  		= select_dir+'/PV_REPORT/'+file_name
		doc.save(dstpv)

		select_dir  = os.path.dirname(__file__)
		dstroot     = select_dir+'/PV_REPORT/'+file_name
		files       = '/hb/pv_download/?voyage='+voyage_id
		
		context={
			'file_name' : file_name,
			'download'  : files,
		}
		return render_to_response("data_display/view_report.html",context1)
	else:
		return HttpResponseRedirect('/hb/user_login')

def pv_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	
	try:
		voy_id = json.loads(request.GET['voyage'])[0]
	except:
		voy_id = request.GET['voyage']

	voyage    = models.Voyage.objects.filter(id=voy_id).first()
	ship_name = voyage.ship.ship_name
	voyage_no = voyage.voyage_no
	file_name = voyage.ship.ship_name+"_"+voyage.voyage_no+".docx"
	my_dir                          = os.path.dirname(__file__)
	location                        = (my_dir+'/PV_REPORT/'+file_name)
	filename                        = (my_dir+'/PV_REPORT/'+file_name)
	download_name                   = file_name
	wrapper                         = FileWrapper(open(filename))
	content_type                    = mimetypes.guess_type(filename)[0]
	response                        = HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response
