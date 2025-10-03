from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
from collections import Counter
import numpy as np
import decimal
#for uploading
from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import HttpResponseRedirect
from django.core.urlresolvers import reverse
##############################################
import xlsxwriter
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.compat import range

try:
    from openpyxl.cell import get_column_letter
except ImportError:
    from openpyxl.utils import get_column_letter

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
from django.views.decorators.csrf import csrf_exempt
################################################
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from hb.forms import DocumentForm
################################################
from hb import check_user_type
from openpyxl.styles.borders import Border, Side, BORDER_THIN

def master_tracker(request):
	if check_user_type.check_valid(request.user):
		last_date = models.Voyage.objects.all().order_by('-max_etd_discharge')
		end_date  = last_date[0].max_etd_discharge
		
		context={
			'lasting_date' : str(end_date)
		}
		
		return render_to_response('invoices/tracker.html',context)
	else:
		return HttpResponseRedirect('/hb/user_login')


def load_tracker(request):
	start_date   = json.loads(request.GET['start_date'])
	end_date  	 = json.loads(request.GET['end_date'])	
	
	qry 		 = "select sh.ship_name,vg.voyage_no,max(dh.date),min(dh.date),vg.id,vg.nomination_date,vg.pv_complete_date,vg.max_etd_discharge,vg.cancel_voyage,pl.pool_name,cl.client_name,vg.edit_reason,vm.vm_name,vg.invoice_status from hb_dht_head dh, hb_ship sh,hb_voyage vg, hb_pool pl, hb_client cl,hb_voyage_manager vm where (pl.client_id=cl.id) and (sh.pool_id=pl.id) and (vg.ship_id=sh.id) and (vg.id=dh.voyage_id) and (vg.voyage_manager_id=vm.id) and dh.date>='"+str(start_date)+"' and dh.date<='"+str(end_date)+"' group by vg.id;" #and dh.idl is not null
	#vg_details   = models.Voyage.objects.filter(max_etd_discharge__lte=end_date, max_etd_discharge__gte=start_date)
	cursor 		 = connection.cursor()
	cursor.execute(qry)
	vg_details 	 = cursor.fetchall()
	vg_list      = []
	s_no 		 = 0
	
	for c in vg_details:		
		#print '----',c[0],'----',c[1],'----',c[5],'----',c[6],'----',c[7]
		disch_port = models.InitialReport.objects.filter(voyage_id=c[4]).order_by('-etd_discharge_port')
		
		try:
			disport = disch_port[0].discharging_port
		except:
			disport = ''

		try:
			lsdate       = models.DHT_head.objects.filter(voyage_id=c[4]).exclude(idl=None).order_by('-date')
			last_datess  = lsdate[0].date.date()
			sdate        = models.DHT_head.objects.filter(voyage_id=c[4]).exclude(idl=None).order_by('date')
			start_datess = sdate[0].date.date()
		except:
			last_dates   = ''
			start_dates  = ''


		try:
			last_dates = (last_datess).strftime('%d-%b-%Y')
		except:
			last_dates = ''

		try:
			start_dates = (start_datess).strftime('%d-%b-%Y')
		except:
			start_dates = ''

		try:
			nomination_date = (c[5]).strftime('%d-%b-%Y')
		except:
			nomination_date = ''

		try:
			pv_complete_date = (c[6]).strftime('%d-%b-%Y')
		except:
			pv_complete_date = ''

		try:
			max_etd_discharge = (c[7]).strftime('%d-%b-%Y')
		except:
			max_etd_discharge = ''

		try:
			vm_name = c[12]
		except:
			vm_name = ""

		if c[13]==1:
			tag_done = "Done"
		else:
			tag_done = ""	
		#print '-----',	tag_done

		try:
			if c[8]==1:
				status = 'Cancelled'
			else:
				status = ''
		except:
			status = ''
		

		vg_list.append({
			'sno' 					: s_no+1,
			'status' 				: status,
			'voyage_no'				: c[1],
			'pool_name'				: c[9], 
			'ship_name' 			: c[0].strip(),
			'client_name' 			: c[10].strip(),
			'nomination_date' 		: str(nomination_date),
			'pv_complete_date'  	: str(pv_complete_date),
			'max_discharge_date' 	: str(max_etd_discharge),		
			'end_dht_date' 			: str(last_dates),
			'start_dht_date'		: str(start_dates),
			'discharge_port' 		: disport,
			'vm_name'				: vm_name,
			'tag_done' 				: tag_done,
		})

		s_no+=1

	#print vg_list

	context={
		'vg_list' : vg_list,			
	}

	return HttpResponse(json.dumps(context))


def export_master_tracker(request):
	data = json.loads(request.GET['data'])
	today 				= datetime.now().date()
	format_year 		= (today).strftime('%Y')
	format_month 		= (today).strftime('%b')
	int_mon				= (today).strftime('%m')
	format_date 		= (today).strftime('%d')
	int_mont 			= int(int_mon)
	mrge_date 			= str(format_date)+'-'+str(format_month)+'-'+str(format_year)
	select_dir    		= os.path.dirname(__file__)
	srcfile       		= select_dir+'/static/Master Tracker.xlsx'
	dstroot       		= select_dir+'/Master Tracker.xlsx'	 
	copyfile(srcfile,dstroot)
	my_dir 	      		= os.path.dirname(__file__)		
	location      		= (my_dir+'/Master Tracker.xlsx')
	wb 	   	      		= load_workbook(my_dir+'/Master Tracker.xlsx')
	ws_usd        		= wb.get_sheet_by_name("Sheet1")
	thin_border   		= Border(left=Side(style='thin',border_style=BORDER_THIN, color='808080'),right=Side(style='thin',border_style=BORDER_THIN, color='808080'),top=Side(style='thin',border_style=BORDER_THIN, color='808080'),bottom=Side(style='thin',border_style=BORDER_THIN, color='808080'))
	#thin_border 		= Border(left=Side(border_style=BORDER_THIN, color='808080'),right=Side(border_style=BORDER_THIN, color='808080'),top=Side(border_style=BORDER_THIN, color='808080'),bottom=Side(border_style=BORDER_THIN, color='808080'))
	my_style      		= Style(font=Font(name='Calibri', size=8, bold=False),border=thin_border)
	thin_border   		= Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style      		= Style(font=Font(name='Calibri', size=8, bold=False),border=thin_border)
	_row_style    		= Style(font=Font(name='Calibri', size=8, bold=False),border=thin_border)
	row_alignment		= Style(font=Font(name='Calibri', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))	
	ii   		  		= 2
	jj 	 		  		= 1
	for f in data:
		ship_name 			= f[1]
		voyage_no 			= f[2]
		vm_name   			= f[3]
		pool_name 			= f[4]
		cl_name   			= f[5]
		nomination_date 	= f[6]
		discharging_port 	= f[7]
		etd_disch_date	 	= f[8]
		pv_complete_date    = f[9]
		status 				= f[10]
		start_dht_date 		= f[11]
		end_dht_date 		= f[12]
		done_status 		= f[13]
		# try:
		# 	format_fin_date = datetime.strptime(str(t['disch_date']), "%Y-%m-%d").strftime('%d-%b-%Y')
		# except:
		# 	format_fin_date = ''	

		ws_usd.cell('A'+str(ii)).value = jj
		ws_usd.cell('B'+str(ii)).value = ship_name
		ws_usd.cell('C'+str(ii)).value = voyage_no
		ws_usd.cell('D'+str(ii)).value = vm_name
		ws_usd.cell('E'+str(ii)).value = pool_name
		ws_usd.cell('F'+str(ii)).value = cl_name
		ws_usd.cell('G'+str(ii)).value = nomination_date
		ws_usd.cell('H'+str(ii)).value = discharging_port
		ws_usd.cell('I'+str(ii)).value = etd_disch_date
		ws_usd.cell('J'+str(ii)).value = pv_complete_date
		ws_usd.cell('K'+str(ii)).value = status
		ws_usd.cell('L'+str(ii)).value = start_dht_date
		ws_usd.cell('M'+str(ii)).value = end_dht_date
		ws_usd.cell('N'+str(ii)).value = done_status


		ws_usd.cell('A'+str(ii)).style = row_alignment	
		ws_usd.cell('B'+str(ii)).style = _row_style	
		ws_usd.cell('C'+str(ii)).style = _row_style	
		ws_usd.cell('D'+str(ii)).style = _row_style	
		ws_usd.cell('E'+str(ii)).style = _row_style	
		ws_usd.cell('F'+str(ii)).style = _row_style	
		ws_usd.cell('G'+str(ii)).style = _row_style	
		ws_usd.cell('H'+str(ii)).style = _row_style	
		ws_usd.cell('I'+str(ii)).style = _row_style	
		ws_usd.cell('J'+str(ii)).style = _row_style	
		ws_usd.cell('K'+str(ii)).style = _row_style	
		ws_usd.cell('L'+str(ii)).style = _row_style	
		ws_usd.cell('M'+str(ii)).style = _row_style
		ws_usd.cell('N'+str(ii)).style = _row_style

		wb.save(my_dir+'/Master Tracker'+str(mrge_date)+'.xlsx')
		ii+=1
		jj+=1


	return HttpResponse(json.dumps('done'))


def export_tracker_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes	
	today 							= datetime.now().date()
	format_year 					= (today).strftime('%Y')
	format_month 					= (today).strftime('%b')
	int_mon							= (today).strftime('%m')
	format_date 					= (today).strftime('%d')
	int_mont 						= int(int_mon)
	mrge_date 						= str(format_date)+'-'+str(format_month)+'-'+str(format_year)	
	my_dir 	 	   					= os.path.dirname(__file__)	
	location 	   					= (my_dir+'/Master Tracker'+str(mrge_date)+'.xlsx')
	filename 	   					= my_dir+'/Master Tracker'+str(mrge_date)+'.xlsx'
	download_name  					= 'Master Tracker'+str(mrge_date)+'.xlsx'	
	wrapper        					= FileWrapper(open(filename))	
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name	
	return response