# coding: utf8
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
from django.views.decorators.csrf import csrf_exempt
from num2words import num2words
#####################################################
import smtplib
from django.core.mail.message import EmailMessage
from django.core.mail import send_mail
from email import Encoders
from email.MIMEBase import MIMEBase
from email.MIMEText import MIMEText
from email.MIMEMultipart import MIMEMultipart
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import time
import os,sys
from os import path
import re
import sys, ast
import subprocess
from subprocess import Popen, PIPE
import pprint
from django.core.mail import EmailMultiAlternatives
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
import requests
import re
from bs4 import BeautifulSoup
from decimal import Decimal
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, inch, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import pdfkit
import webbrowser

from shutil import copyfile
import shutil

# accounting_tab
# 938e67ec-e20f-408b-9bd5-5913bfdc1d7b
def get_chm_data(request):
	key_finder 	  = models.api_key.objects.filter(key=request.GET['key']).first()
	name 		  = request.GET['name']
	try:
		ship_type = request.GET['ship_type']
	except:
		ship_type = None

	start_date_format 	= request.GET['start_date']
	end_date_format 	= request.GET['end_date']

	finance_array  = []
	arr 		   = []
	cl_array = []
	pool = ''
	address   	   = ''
	email     	   = ''
	email_cc  	   = ''
	cl_name   	   = ''
	pool_name 	   = ''
	arr1 	       = ''
	#print '---------',start_date_format
	if key_finder:
		financedate = '2019-04-01'
		s_no 	    = 1
		# if name=='Navig8':
		# 	if ship_type=='V8':
		# 		arr = ['V8 - Aframax','Suez8 - Suezmax','MR Tanker','Alpha8 - LR2','Handy Tanker'] #'V8 - Aframax'
		# 	if ship_type=='Navig8':
		# 		arr = ['LR8 - LR1']
		pool_name = ''
		for xx in arr:
			vg_details = models.Voyage.objects.filter(ship__pool__client__client_name=name,pv_complete_date__gte=start_date_format,pv_complete_date__lte=end_date_format).first()
			if vg_details:
				print '--------hello 1 number par hu'
				pool_namess    = vg_details.ship.pool.pool_name					
				voyage_details = models.Voyage.objects.filter(ship__pool__client__client_name=name,pv_complete_date__gte=start_date_format,pv_complete_date__lte=end_date_format)
				
				for x in voyage_details:
					ir = models.InitialReport.objects.filter(voyage_id=x.id).order_by('-etd_discharge_port').first()						
					if ir:
						disch_date  	 	= ir.eta_discharge_port
						disch_port  	 	= ir.discharging_port
						vm_name     	 	= x.voyage_manager.vm_name
						client_name 	 	= x.voyage_manager.client.client_name
						cl_name     		= x.voyage_manager.client.client_name
						voyage_no   	 	= x.voyage_no
						ship_name   	 	= x.ship.ship_name
						ship_id 		 	= x.ship.id
						disch_update_date 	= str(disch_date)[0:10]
						try:
							lsdate          	= models.DHT_head.objects.filter(voyage_id=x.id).order_by('-date')						
							last_dates 			= lsdate[0].date
							sdate          		= models.DHT_head.objects.filter(voyage_id=x.id).order_by('date')
							start_dates 		= sdate[0].date
							#print '---------',last_dates,'---',x.id,'----',start_dates
						except:
							last_dates   = None
							start_dates  = None
						client_id      		= x.voyage_manager.client.id
						pool_name   		= x.ship.pool.pool_name
						#print '---------',last_dates

						if pool_name=='V8 - Aframax':
							rename_pool_name = 'V8 Pool'
						elif pool_name=='LR8 - LR1':
							rename_pool_name = 'Navig8 Pool'
						elif pool_name=='Suez8 - Suezmax':
							rename_pool_name = 'V8 Pool'
						else:
							rename_pool_name = pool_name

						try:
							pool_names 		  = models.invoice_pool.objects.filter(client_id=x.voyage_manager.client.id).first()
							invoice_pool_name = pool_names.invoice_pool

						except:
							invoice_pool_name = ''

						try:
							disch_date_format = datetime.strptime(disch_update_date, "%Y-%m-%d").strftime('%d-%b-%Y')
						except:
							disch_date_format = ''
						
						proj_name 			= 'CHM'
						url 			 	= '/it/vessel_details/?vessel='+ship_name+'&voy_no='+voyage_no+'&vm_name='+vm_name+'&client='+client_name+'&disch_port='+disch_port+'&disch_date='+str(disch_date_format)+'&clientID='+str(client_id)+'&proj_name='+proj_name
						ship_address 	 	= models.pool_address_ship.objects.filter(ship_id=x.ship.id).first()
						finance_date 	    = x.nomination_date #x.max_etd_discharge
						
						try:
							disch_dates =  ir.eta_discharge_port.date()
						except:
							pass

						if x.pv_complete_date!=None:
							pv_made     = 'Completed'
							showbutton  = ''
							button 		= ''
						else:
							pv_made     = 'Not Completed'
							showbutton  = 'hide'
							button 		= 'disabled'
					try:
						account_tab     = x.ship.account.account_tab
					except:
						account_tab     = x.ship.pool.client.client_name

					try:
						account_address = x.ship.account.address
					except:
						account_address = None

					try:
						can_staus = x.cancel_voyage
					except:
						can_staus = ''

					try:
						edit_reasons = x.edit_reason
					except:
						edit_reasons = ''
						

					finance_array.append({
						's_no' 			    : s_no,
						'pv_made'           : pv_made,
						'ship_name'         : ship_name,
						'voyage_no' 	    : voyage_no,
						'client_name' 	    : client_name,
						'disch_date' 	    : str(x.max_etd_discharge),
						'disch_port' 	    : disch_port,
						'vm_name' 		    : vm_name,
						'showbutton'        : showbutton,
						'ship_id'           : ship_id,
						'url' 			    : url,
						'button'   		    : button,
						'cl_name'  		    : cl_name,
						'voyage_id'         : x.id,
						'pool_namex'        : rename_pool_name,
						'proj_name'         : proj_name,
						'finance_date'      : str(finance_date),
						'disch_dates'       : str(x.max_etd_discharge),
						'invoice_pool_name' : invoice_pool_name,
						'account_tab'       : account_tab,
						'account_address'   : account_address,
						'can_staus'			: can_staus,
						'last_dht_date' 	: str(last_dates),
						'start_dht_date' 	: str(start_dates),
						'edit_reasons' 		: edit_reasons,
						'pv_dates'			: str(x.pv_complete_date)
						})
					s_no+=1
		else:
			print '--------hello 2 number par hu'
		 	voyage_detailx = models.Voyage.objects.filter(ship_id__pool__client__client_name=name,pv_complete_date__gte=start_date_format,pv_complete_date__lte=end_date_format)

		 	for x in voyage_detailx:
		 		ir = models.InitialReport.objects.filter(voyage_id=x.id).order_by('-etd_discharge_port').first()
				
				if ir:
					disch_date  	 	= ir.eta_discharge_port
					disch_port  	 	= ir.discharging_port
					vm_name     	 	= x.voyage_manager.vm_name
					client_name 	 	= x.voyage_manager.client.client_name
					cl_name     		= x.voyage_manager.client.client_name
					voyage_no   	 	= x.voyage_no
					ship_name   	 	= x.ship.ship_name
					ship_id 		 	= x.ship.id
					disch_update_date 	= str(disch_date)[0:10]
					client_id      		= x.voyage_manager.client.id
					pool_name   		= x.ship.pool.pool_name
					try:
						lsdate          	= models.DHT_head.objects.filter(voyage_id=x.id).order_by('-date')						
						last_dates 			= lsdate[0].date
						sdate          		= models.DHT_head.objects.filter(voyage_id=x.id).order_by('date')
						start_dates 		= sdate[0].date
						#print '---------',last_dates,'---',x.id,'----',start_dates
					except:
						last_dates   = None
						start_dates  = None

					if pool_name=='V8 - Aframax':
						rename_pool_name = 'V8'
					elif pool_name=='LR8 - LR1':
						rename_pool_name = 'Navig8'
					elif pool_name=='Suez8 - Suezmax':
						rename_pool_name = 'V8 Pool'
					else:
						rename_pool_name = pool_name


					try:
						pool_names 		  = models.invoice_pool.objects.filter(client_id=x.voyage_manager.client.id).first()
						invoice_pool_name = pool_names.invoice_pool

					except:
						invoice_pool_name = ''

					try:
						disch_date_format = datetime.strptime(disch_update_date, "%Y-%m-%d").strftime('%d-%b-%Y')
					except:
						disch_date_format = ''
					proj_name 			= 'CHM'
					
					try:
						url 			= '/it/vessel_details/?vessel='+ship_name+'&voy_no='+voyage_no+'&vm_name='+vm_name+'&client='+client_name+'&disch_port='+disch_port+'&disch_date='+str(disch_date_format)+'&clientID='+str(client_id)+'&proj_name='+proj_name
					except:
						url 			= ''
					
					ship_address 	 	= models.pool_address_ship.objects.filter(ship_id=x.ship.id).first()
					finance_date 	    = x.nomination_date #x.max_etd_discharge


					try:
						disch_dates = ir.eta_discharge_port.date()
					except:
						pass

					if x.pv_complete_date!=None:
						pv_made     = 'Completed'
						showbutton  = ''
						button 		= ''
					else:
						pv_made     = 'Not Completed'
						showbutton  = 'hide'
						button 		= 'disabled'

				try:
					account_tab     = x.ship.account.account_tab
				except:
					# if x.references!='' and x.references!=None:
					# 	account_tab     = x.references
					# else:
					account_tab     = x.ship.pool.client.client_name #

				try:
					account_address = x.ship.account.address
				except:
					account_address = None

				try:
					crude_fuel_list  = x.crude_fuel_list
				except:
					crude_fuel_list  = ''

				try:
					ref_name = x.referencess
				except:
					ref_name = ''

				try:
					can_staus = x.cancel_voyage
				except:
					can_staus = ''

				try:
					edit_reasons = x.edit_reason
				except:
					edit_reasons = ''

				finance_array.append({
					's_no' 			    : s_no,
					'pv_made'           : pv_made,
					'ship_name'         : ship_name,
					'voyage_no' 	    : voyage_no,
					'client_name' 	    : client_name,
					'disch_date' 	    : str(x.max_etd_discharge),#str(finance_date),
					'disch_port' 	    : disch_port,
					'vm_name' 		    : vm_name,
					'showbutton'        : showbutton,
					'ship_id'           : ship_id,
					'url' 			    : url,
					'button'   		    : button,
					'cl_name'  		    : cl_name,
					'voyage_id'         : x.id,
					'pool_namex'        : rename_pool_name,
					'proj_name'         : proj_name,
					'finance_date'      : str(finance_date),
					'disch_dates'       : str(x.max_etd_discharge), #str(finance_date),
					'invoice_pool_name' : invoice_pool_name,
					'account_tab'       : account_tab,
					'account_address'   : account_address,
					'crude_fuel_list'	: crude_fuel_list,
					'ref_name'          : ref_name,
					'can_staus' 		: can_staus,
					'last_dht_date' 	: str(last_dates),
					'start_dht_date' 	: str(start_dates),
					'edit_reasons' 		: edit_reasons,
					'pv_dates'			: str(x.pv_complete_date)
				})
				s_no+=1

		client_details = models.Client.objects.all()
		cl_array 	   = []
		n_no=1
		for cl in client_details:
			cl_det = models.client_pricing.objects.filter(client_id=cl.id).first()
			if cl_det:
				client_price = cl_det.price
				price_type   = cl_det.price_type
				price_rate 	 = cl_det.rate

			cl_array.append({
				'id'   		   : cl.id,
				'client_name'  : cl.client_name,
				'proj_name'	   : 'CHM',
				'curr_type'    : 'USD',
				'dur_type'     : 'Voyagewise',
				'client_price' : client_price,
				'price_type'   : price_type,
				'price_rate'   : price_rate,
				'num' 		   : n_no,
				})
			n_no+=1

		pool_details = models.invoice_pool.objects.all()
		pool = []
		for pl in pool_details:
			client = models.Client.objects.filter(id=pl.client_id).first()
			pool.append({
				'pool_name'   : pl.invoice_pool,
				'client_name' : pl.client.client_name,
				})

		
		start_date   = start_date_format
		end_date  	 = end_date_format		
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

			try:
				if c[8]==1:
					status = 'Cancelled'
				else:
					status = ''
			except:
				pass
			
			#try:
			if c[11]!=None and c[11]!='' and c[11]!='None' and c[11]!='NULL':
				get_resons = c[11]
			else:
				get_resons = ''
			#except:
			#	get_resons = ''

			vg_list.append({
				'sno' 					: s_no+1,
				'status' 				: status,
				'voyage_no'				: c[1].strip(),
				'pool_name'				: c[9],
				'ship_name' 			: c[0].strip(),
				'client_name' 			: c[10].strip(),
				'nomination_date' 		: str(nomination_date),
				'pv_complete_date'  	: str(pv_complete_date),
				'max_discharge_date' 	: str(max_etd_discharge),		
				'end_dht_date' 			: str(last_dates),
				'start_dht_date'		: str(start_dates),
				'discharge_port' 		: disport,
				'get_resons'		 	: get_resons,
				'vm_name'				: vm_name,
				'tag_done' 				: tag_done,
				'voyage_id'				: c[4],
			})
			s_no+=1







		# pool_details = models.Pool.objects.all()
		# pool_array   = []
		# for pl in pool_details:
		# 	source   = 0
		# 	e_date   = 0
		# 	if pl.source:
		# 		source = pl.source
		# 	elif pl.e_date:
		# 		e_date = str(pl.e_date)

		# 	pool_array.append({
		# 	'pool_name' : pl.pool_name,
		# 	'source'  	: source,
		# 	'client'  	: pl.client_id,
		# 	'e_date'  	: e_date,
		# 	})


		# ship_details = models.Ship.objects.all()
		# sh_array 	 = []
		# for sh in ship_details:
		# 	loa  			  = 0
		# 	width  			  = 0
		# 	depth  			  = 0
		# 	dead_weight  	  = 0
		# 	num_of_tanks  	  = 0
		# 	heating_coil_flag = 0
		# 	deck_mounted_flag = 0
		# 	medium_of_heating = 0
		# 	imo_number  	  = 0
		# 	if sh.loa:
		# 		loa = float(sh.loa)
		# 	elif sh.width:
		# 		width = float(sh.width)
		# 	elif sh.depth:
		# 		depth = float(sh.depth)
		# 	elif sh.dead_weight:
		# 		dead_weight = float(sh.dead_weight)
		# 	elif sh.num_of_tanks:
		# 		num_of_tanks = sh.num_of_tanks
		# 	elif sh.heating_coil_flag:
		# 		heating_coil_flag = float(sh.heating_coil_flag)
		# 	elif sh.deck_mounted_flag:
		# 		deck_mounted_flag = float(sh.deck_mounted_flag)
		# 	elif sh.medium_of_heating:
		# 		medium_of_heating = float(sh.medium_of_heating)


		# 	sh_array.append({
		# 		'id'   		  		: sh.id,
		# 		'ship_name' 		: sh.ship_name,
		# 		'pool' 				: sh.pool_id,
		# 		'loa' 				: loa,
		# 		'width' 			: width,
		# 		'depth' 			: depth,
		# 		'dead_weight' 		: dead_weight,
		# 		'num_of_tanks' 		: num_of_tanks,
		# 		'heating_coil_flag' : heating_coil_flag,
		# 		'deck_mounted_flag' : deck_mounted_flag,
		# 		'medium_of_heating' : medium_of_heating,
		# 		'imo_number' 		: imo_number,
		# 		})


	context={
	'finance_array' : finance_array,
	'cl_array' 		: cl_array,
	'pool_array' 	: pool,
	'vg_list'       : vg_list,
	#'pool_array'	: pool_array,
	# 'sh_array'      : sh_array,
	}

	return HttpResponse(json.dumps(context))

