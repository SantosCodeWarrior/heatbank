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
from django.db.models import Max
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
import calendar

import smtplib
import pprint
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from django.core.mail import EmailMultiAlternatives
from email.MIMEImage import MIMEImage
#####################################################################################
from hb import check_user_type

warnings.filterwarnings("ignore")
lat_date = datetime.now().date()
def dht_header(request):
	if check_user_type.check_valid(request.user):
		today   	   = datetime.now().date()
		voyage_details = models.Voyage.objects.filter(pv_complete_date=None,cancel_voyage=None,pv_status=None)
		#voyage_details = models.Voyage.objects.filter(nomination_date=lat_date,cancel_voyage=None)
		dht_array 	   = []
		note 		   = ''
		chp_date       = ''
		chp_for_date   = ''
		chp_color      = ''
		date_check     = datetime.now().strftime('%m')
		year_check     = datetime.now().strftime('%Y')
		prev_month     = int(date_check)-1
		if prev_month<9:
			tag_month = "0"+str(prev_month)
		else:
			tag_month = str(prev_month)
		try:
		    last_month = calendar.monthrange(int(year_check),int(tag_month))[1]
		except:
		    last_month = ''

		start_date1 = str(year_check)+'-'+str(tag_month)+'-01'
		end_date1   = str(year_check)+'-'+str(tag_month)+'-'+str(last_month)
		#print('-------',start_date1,'---',end_date1,'----',year_check)
		
		try:
			month_name = calendar.month_name[int(tag_month)]
		except:
			month_name = ''

		check_blank_voyages   = "SELECT vg.nomination_date,sh.ship_name,vg.voyage_no,vg.id,vg.max_etd_discharge FROM hb_voyage vg, hb_ship sh where vg.nomination_date is null and vg.max_etd_discharge>='"+str(start_date1)+"' and vg.cancel_voyage is null and (vg.ship_id=sh.id) and vg.nomination_date is null"
		cursor     		= connection.cursor()
		cursor.execute(check_blank_voyages)
		blank_data   	= cursor.fetchall()
		pending_array 	= []
		for t in blank_data:
			client_details = models.Voyage.objects.filter(id=int(t[3]),cancel_voyage=None).first()
			try:
				client_name = client_details.ship.pool.client.client_name
			except:
				client_name = ''
			
			try:
				pending_disch_date = datetime.strptime(str(t[4]), "%Y-%m-%d").strftime('%d-%b-%Y')					
			except:
				pending_disch_date = ''	

			try:
				pending_nominate_date = datetime.strptime(str(t[0]), "%Y-%m-%d").strftime('%d-%b-%Y')					
			except:
				pending_nominate_date = ''

			pending_array.append({
				'pending_nominate_date' : pending_nominate_date,
				'pending_ship_name' 	: t[1],
				'pending_voyage_no' 	: t[2],
				'pending_voyage_id' 	: t[3],
				'pending_disch_date' 	: pending_disch_date,
				'pending_client_name'   : client_name,
				'pending_link'			: '/hb/view_edit_ir/?voy_id='+str(t[3])
			})


		ct 			= 0
		chp_flag    = ''
		chpdata 	= None
		variance 	= ''
		chp_title   = ''
		bunker_diff = '/static/img/blank.png'
		for x in voyage_details:
			voyage 		= x.id
			dht_details = models.DHT_head.objects.filter(voyage_id=x.id).exclude(idl=None).order_by('-date').first()
			dht		    = models.DHT_head.objects.filter(voyage_id=x.id).order_by('-date').first()
			ship_name 	= x.ship.ship_name
			voyage_no 	= x.voyage_no
			pool_name   = x.ship.pool.pool_name
			
			

			try:
				dht_foc = models.DHT_head.objects.filter(voyage_id=x.id,date__lte=dht.date).aggregate(Sum('boiler_cargo_heating_foc'))
				act_foc = dht_foc['boiler_cargo_heating_foc__sum']
			except:
				act_foc = 0

			try:
				prev_date 			= dht_details.date - timedelta(days=1)
				prev_rob_details 	= models.DHT_head.objects.filter(voyage_id=x.id,date=prev_date).exclude(idl=None).first()
				bunker_check 		= models.bunker_details.objects.filter(voyage_id=voyage,date=prev_date)
				if bunker_check:
					bunker_valid=3
				else:
					bunker_valid=0

				
				#vf.validate_foc(Prev.ID,DHT ID,Voyage ID)

				cpt = vf.validate_foc(prev_rob_details.id,dht_details.id,dht_details.voyage_id)
				if cpt['final_valid']==0:
					bunker_check = models.bunker_details.objects.filter(voyage_id=voyage,date=prev_date).count()
					if bunker_check!=0:
						bunker_diff = '/static/img/blank.png'
					else:
					    bunker_diff     = '/static/img/red.gif'
					
					ship_name       = dht_details.voyage.ship.ship_name
					voyage_no       = dht_details.voyage.voyage_no
					voyIDx   	    = voyage
					to      	    = 'suhail.gurung@bwesglobal.com'
					mail_from       = 'santosh@bwesglobal.com'
					mail_cc 	    = 'rajender@bwesglobal.com'
					subject 	    = 'ALERT! BUNKER INCONSISTENT'
					bcc_email 	    = 'anurag.tiwari@bwesglobal.com'
					text_content    = 'This is an important message.'
					html_content    = 'Good day Team,<br><br>Bunker consumption is inaccurate.May be Bunkering or incorrect consumption. So kindly investigate that whether consumption is correct or not.</br><br><font size="2em">Ship Name:'+str(ship_name)+'<br>Voyage No:'+str(voyage_no)+'<br>Voyage ID:'+str(voyIDx)+'</font></br><br><br/><b>Thanks & Best Regards</b><br>HEATBANK TEAM</b>'
					mailto 		    = to
					cc_email 	    = mail_cc
					mailsubject     = subject
					msg  		    = EmailMultiAlternatives(mailsubject,text_content,'santosh@bwesglobal.com',[mailto],bcc=[bcc_email],cc=[cc_email])
					msg.attach_alternative(html_content,"text/html")
					if bunker_valid==3:
						print('')
					else:
					    print('')
					#msg.send()

				else:
					bunker_diff = '/static/img/blank.png'

				Qry      	  = "SELECT count(update_date) FROM hb_cargoheatingplan where voyage_id='"+str(voyage)+"' group by update_date"
				cursor     	  = connection.cursor()
				cursor.execute(Qry)
				tot_chp   	  = cursor.fetchall()
				total_chp     = len(tot_chp)
				if total_chp>0:
					chp_flag  = total_chp
					chp_title = 'Total '+str(total_chp)+' CHP uploaded'
				else:
					chp_flag  = ''
					chp_title = ''

				chp_date     			= models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
				chp_end_date 			= str(chp_date.chp_end_date)[0:20]
				chp_end_date1 			= (chp_date.chp_end_date)
				latest_date  			= models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
				latest_date  			= latest_date.update_date
				chps         			= models.CargoHeatingPlan.objects.filter(voyage = voyage,update_date__gte=latest_date).exclude(total_foc=None).order_by('-date', 'cargo_id').first()
				chp_date 	 			= chps.date
				chp_format_startdate  	= str(chp_date)[0:10]
				chp_format_start_date	= datetime.strptime(chp_format_startdate, "%Y-%m-%d").strftime('%d-%b-%Y')
				chp_for_date 			= chp_format_start_date
				#print '--------',chp_end_date1,'------',today
				if chp_end_date1.date()<today:
					show_chp_sts = 'CHP Expired'
				else:
					show_chp_sts = ''

				chp_color 				= ''
				chp_msg    				= ''
			except:
				chp_msg   				= 'Req.CHP'
				chp_color 				= 'red'
				show_chp_sts 			= ''

			get_bench_details   	= models.InitialReport.objects.filter(voyage = voyage).aggregate(Sum('quantity'))
			get_total_qty 			= get_bench_details['quantity__sum']

			get_max_eta_port   	= models.InitialReport.objects.filter(voyage = voyage).aggregate(Max('eta_discharge_port'))
			get_max_etd_port   	= models.InitialReport.objects.filter(voyage = voyage).aggregate(Max('etd_discharge_port'))
						
			try:
				if get_max_eta_port['eta_discharge_port__max'].date()<=today:#get_max_etd_port['etd_discharge_port__max']:
					t_port_status = "In Port"
					t_color_code  = 'yellow'
				if get_max_eta_port['eta_discharge_port__max'].date()>=today: #get_max_etd_port['etd_discharge_port__max']:
					t_port_status = 'At Sea'	
					t_color_code  = 'green'								
			except:
				t_port_status    = ''




			try:
				get_air_temp  		= models.DHT_head.objects.filter(voyage_id=x.id,date=dht.date).aggregate(Sum('air_temp'))
				get_sea_temp  		= models.DHT_head.objects.filter(voyage_id=x.id,date=dht.date).aggregate(Sum('sea_temp'))
				total_ambient 		= (get_air_temp['air_temp__sum']+get_sea_temp['sea_temp__sum'])
				get_ambient_temp 	= total_ambient/2
			except:
				get_ambient_temp 	= 0
			get_trans_details   	= models.InitialReport.objects.filter(voyage = voyage).exclude(trans_temp=0).exclude(trans_temp=None).aggregate(Avg('trans_temp'))
			get_trans_temp 			= get_trans_details['trans_temp__avg']
			try:
				get_bench_mark 	= cl.Benchmark(get_trans_temp,get_ambient_temp,get_total_qty)
			except:
				get_bench_mark  = 0

			try:
				chpdata  = getChpDataForHla(x.id,dht_details.date)
				proj_foc = chpdata['total_foc']
				diff  	 = (act_foc-proj_foc)/proj_foc*100

				if diff<0:
					variance = ''
				else:
					variance = diff

			except:
				check_chp = models.CargoHeatingPlan.objects.filter(voyage = voyage).count()
				if check_chp>1:
					print('')
				else:
					try:
						diff_bench = (act_foc-get_bench_mark)/act_foc*100
						variance = diff_bench
					except:
						variance = ''

			try:
				hla       			= '/hb/view_hla/?voy_id='+str(x.id)
				start_date 			= dht_details.date
				format_startdate  	= str(start_date)[0:10]
				format_start_date	= datetime.strptime(format_startdate, "%Y-%m-%d").strftime('%d-%b-%Y')
				dht_date 			= format_start_date
				color    			= ''
				current_port        = dht_details.port_next
				ir_link 			= '/hb/view_edit_ir/?voy_id='+str(x.id)
				f_dht_dates 		= format_startdate
			except:
				dht_date 			= 'Req.DHT'
				color 	 			= 'red'
				current_port 		= ''
				f_dht_dates         = ''

			try:
				acc_name  = x.ship.account.account_tab
			except:
				acc_name = ''

			curr_date 	= datetime.now().date()
			d1 			= (curr_date-start_date.date())
			total_days 	= d1.days*24
			if total_days>=48:
				purani_color = '#f58076'
				show_msg = ''
			else:
				purani_color = 'white'
				show_msg = 'none'

			try:
				edit_tasks = x.edit_tasks
			except:
				edit_tasks = ''
			#print '========',edit_tasks

			try:
				tot_grades = x.total_grades
			except:
				tot_grades = ''

			dht_array.append({
				'ship_name' : ship_name,
				'voyage_no' : voyage_no,
				'dht_date'  : dht_date,
				'client'    : x.ship.pool.client.client_name, #x.voyage_manager.client.client_name,
				'color'     : color,
				'hla'       : hla,
				'chp_date'  : chp_for_date,
				'chp_color' : chp_color,
				'chp_msg' 	: chp_msg,
				'note'      : note,
				'curr_port' : current_port,
				'pool_name' : pool_name,
				'bunkerdf'  : bunker_diff,
				'variance'  : variance,
				'chp_flag'  : chp_flag,
				'chp_title' : chp_title,
				'get_bench' : get_bench_mark,
				'accounts'  : acc_name,
				'ir_link'   : ir_link,
				'puraniclr' : purani_color,
				'p_status'  : t_port_status,
				'show_sts'  : show_chp_sts,
				'dht_dates' : f_dht_dates,
				'show_msg'	: show_msg,
				'voyage_id' : voyage,
				'edit_task' : edit_tasks,
				#'dhtID'	: dhtID,
				'tot_grade' : tot_grades,
 			})
 		#print '-----',dht_array

		#cl.Benchmark(TempMaint,AmbientTemp,Qty)
		query      = "select cl.client_name,count(cl.client_name),vg.id from hb_voyage vg,hb_client cl,hb_ship sh,hb_pool pl where (sh.pool_id=pl.id) and (pl.client_id=cl.id) and (vg.ship_id=sh.id) and vg.nomination_date>='"+str(start_date1)+"' and vg.nomination_date<='"+str(end_date1)+"' and vg.cancel_voyage is null  group by cl.id order by cl.client_name"
		#query     = "select cl.client_name,count(ee.net_fuel) from hb_voyage vg,hb_eeoi ee,hb_client cl,hb_ship sh,hb_pool pl where (sh.pool_id=pl.id) and (ee.voyage_id=vg.id) and (pl.client_id=cl.id) and (vg.ship_id=sh.id)and vg.max_etd_discharge>='2021-12-01' and vg.max_etd_discharge<='2021-12-31' group by cl.id order by cl.client_name"
		#print '------',query
		cursor     = connection.cursor()
		cursor.execute(query)
		all_data   = cursor.fetchall()
		data_array = []
		s_no       = 0
		get_info   = []
		
		for c in all_data:
			s_no+=c[1]
			get_voyage = models.Voyage.objects.filter(ship__pool__client__client_name=c[0],nomination_date__gte=start_date1,nomination_date__lte=end_date1,cancel_voyage=None)
			for v in get_voyage:
				try:
					nomination_date = datetime.strptime(str(v.nomination_date), "%Y-%m-%d").strftime('%d-%b-%Y')
				except:
					nomination_date = ''

				try:
					max_disch = datetime.strptime(str(v.max_etd_discharge), "%Y-%m-%d").strftime('%d-%b-%Y')
				except:
					max_disch = ''

				check_pve = models.eeoi.objects.filter(id=v.id).count()
				if check_pve>1:
					pv_status = 'PV Completed'
				else:
					pv_status = ''
				
				if v.cancel_voyage==1:
					cancel = 'Cancelled'
				else:
					cancel = ''

				get_info.append({
					'ship_name' 		: v.ship.ship_name,
					'voyage_no' 		: v.voyage_no,
					'voyageID'  		: v.id,
					'max_disch_date' 	: max_disch,
					'client_name' 		: v.ship.pool.client.client_name,
					'link'				: '/hb/view_edit_ir/?voy_id='+str(v.id),
					'nomination_date'	: nomination_date,
					'pv_status'			: pv_status,
					'pv_link'			: '/hb/EEOI/?voyage='+str(v.id),
					'cancel'			: cancel,
					})

			data_array.append({
				'client_name'  : c[0],
				'total_voyage' : c[1],
			})

		
		query1     = "select cl.client_name,count(ee.net_fuel) from hb_voyage vg,hb_eeoi ee,hb_client cl,hb_ship sh,hb_pool pl where (sh.pool_id=pl.id) and (ee.voyage_id=vg.id) and (pl.client_id=cl.id) and (vg.ship_id=sh.id)and vg.max_etd_discharge>='"+str(start_date1)+"' and vg.max_etd_discharge<='"+str(end_date1)+"' group by cl.id order by cl.client_name"
		cursor     = connection.cursor()
		cursor.execute(query1)
		all_datas  = cursor.fetchall()
		data_arras = []
		s_nos      = 0
		for c1 in all_datas:
			s_nos+=c1[1]			
			data_arras.append({
				'client_name1'  : c1[0],
				'total_voyage1' : c1[1],
				})

		context={
			'get_info'   	: get_info,
			'dht_array'  	: dht_array,
			'data_array' 	: data_array,
			'last_month' 	: month_name,
			'total_vess' 	: s_no,
			'pending_array' : pending_array,
			'data_arras'    : data_arras,
			'total_vess1' 	: s_nos,
		}

		return render_to_response('data_display/dht_header.html',context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def getChpDataForHla(voyage,dht_date):
	chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
	chp_end_date = str(chp_date.chp_end_date)[0:20]
	latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
	latest_date  = latest_date.update_date
	chps         = models.CargoHeatingPlan.objects.filter(voyage = voyage,update_date__gte=latest_date,date__lte=dht_date)
	c			 = 0
	for chp in chps:
	 	c+=chp.foc
		
	#	
	return {
		'total_foc' : c
	}

def update_other_remarks(request):	
	options 		= json.loads(request.GET['options'])
	voyID 			= json.loads(request.GET['voyID'])	
	eDIT 			= models.Voyage.objects.filter(id=voyID).first()
	eDIT.edit_tasks = options
	eDIT.id 		= voyID
	eDIT.save()
	return HttpResponse(json.dumps('done'))
