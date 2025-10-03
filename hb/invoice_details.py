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

from hb import check_user_type

#import tempfile
#from smb.SMBConnection import SMBConnection


def client_pricing(request):
	if check_user_type.check_valid(request.user):
		user 				= models.Users.objects.filter(user=request.user)[0]
		user_type 			= user.user_type
		client_list 		= models.Client.objects.all().exclude(id=31)
		client_pricing_list = models.client_pricing.objects.all()
		return render_to_response('client_pricing.html',{'client_list':client_list,'client_pricing_list':client_pricing_list})
	else:
		return HttpResponseRedirect('/hb/user_login')

def submit_client_pricing(request):
	if check_user_type.check_valid(request.user):
		user 		= models.Users.objects.filter(user=request.user)[0]
		user_type 	= user.user_type
		client 		= request.GET['client_id']
		price_type 	= request.GET['price_type']
		price 		= request.GET['price']
		count 		= models.client_pricing.objects.filter(client_id=client,price_type=price_type).count()
		if count>0:
			return HttpResponse(json.dumps("Entry already available"))
		else:
			client_pricing_entry 			 = models.client_pricing()
			client_pricing_entry.client_id 	 = client
			client_pricing_entry.price_type  = price_type
			client_pricing_entry.price 		 = price
			unit 							 = USD_to_INR(1)
			client_pricing_entry.rate 		 = unit
			client_pricing_entry.save()
			return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_client_pricing(request):
	if check_user_type.check_valid(request.user):
		user 							= models.Users.objects.filter(user=request.user)[0]
		user_type 						= user.user_type
		c_id  							= request.GET['id']
		price 							= request.GET['price']
		price_type 						= request.GET['price_type']
		client_pricing_entry 			= models.client_pricing.objects.filter(id=c_id).first()
		client_pricing_entry.price  	= price
		client_pricing_entry.price_type = price_type
		client_pricing_entry.save()
		return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_voy_for_invoice(request):
	if check_user_type.check_valid(request.user):
		user 		 = models.Users.objects.filter(user=request.user)[0]
		user_type 	 = user.user_type

		client_list = models.Client.objects.all().order_by('client_name').exclude(id=31).exclude(id=35)
		cl_li = []
		for cl in client_list:
			cl_li.append({
			'client_name' : cl.client_name,
			'id'		  : cl.id,
			})

		return render_to_response('invoice_list.html',{'client_list' : cl_li})
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def datewise_invoice(request):
	if check_user_type.check_valid(request.user):
		start_date   = request.POST['start_date']
		end_date 	 = request.POST['end_date']
		client       	 = request.POST['client']
		status       = request.POST['status']
		pvstatus     = request.POST['pv_status']
		query 		 = None
		finance_date = '2017-04-01'
		#plID = ''



		if client=="0" and start_date=="" and end_date=="" and status=="paid" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and up.payment_status='paid' and up.payment_status<>'cancel' and up.cancel_invoice<>'1' GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______A',query
		elif client=="0" and start_date=="" and end_date=="" and status=="all" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______B',query
		elif client=="0" and start_date=="" and end_date=="" and status=="generated" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and up.status='generated' and up.payment_status is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______C',query
		elif client=="0" and start_date=="" and end_date=="" and status=="not_generated" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and up.status is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______D',query

		elif client!="0" and start_date=="" and end_date=="" and status=="paid" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.payment_status='paid'  GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______E',query
		elif client!="0" and start_date=="" and end_date=="" and status=="all" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______F',query
		elif client!="0" and start_date=="" and end_date=="" and status=="generated" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.status='generated' and up.payment_status is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______G',query
		elif client!="0" and start_date=="" and end_date=="" and status=="not_generated" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.status is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______H',query

		elif client=="0" and start_date!="" and end_date!="" and status=="paid" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and up.payment_status='paid'  GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______I',query
		elif client=="0" and start_date!="" and end_date!="" and status=="all" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______J',query
		elif client=="0" and start_date!="" and end_date!="" and status=="generated" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and up.status='generated' and up.payment_status is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______K',query
		elif client=="0" and start_date!="" and end_date!="" and status=="not_generated" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and up.status is null and vg.cancel_voyage is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______L',query

		elif client!="0" and start_date!="" and end_date!="" and status=="paid" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.payment_status='paid' GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______M',query
		elif client!="0" and start_date!="" and end_date!="" and status=="all" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______N',query
		elif client!="0" and start_date!="" and end_date!="" and status=="generated" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.status='generated' GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______O',query
		elif client!="0" and start_date!="" and end_date!="" and status=="not_generated" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.status is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______P',query
		elif client=="0" and start_date!="" and end_date!="" and status=="0" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______Q',query
		elif client!="0" and start_date=="" and end_date=="" and status=="0" and pvstatus=="0":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______R',query
		elif client=="0" and start_date=="" and end_date=="" and status=="0" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______S',query
		elif client=="0" and start_date=="" and end_date=="" and status=="0" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and vg.pv_complete_date is not null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______T',query

		elif client!="0" and start_date=="" and end_date=="" and status=="0" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______U',query
		elif client!="0" and start_date=="" and end_date=="" and status=="paid" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.payment_status='paid' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______V',query
		elif client!="0" and start_date=="" and end_date=="" and status=="all" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______V',query
		elif client!="0" and start_date=="" and end_date=="" and status=="generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.status='generated' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______W',query
		elif client!="0" and start_date=="" and end_date=="" and status=="not_generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.status is null and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______X',query

		elif client!="0" and start_date!="" and end_date!="" and status=="paid" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.payment_status='paid' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______Y',query
		elif client!="0" and start_date!="" and end_date!="" and status=="all" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and vg.pv_complete_date is null and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______Z',query
		elif client!="0" and start_date!="" and end_date!="" and status=="generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.status='generated' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AA',query
		elif client!="0" and start_date!="" and end_date!="" and status=="not_generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.status is null and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AB',query

		elif client!="0" and start_date!="" and end_date!="" and status=="paid" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.payment_status='paid' and vg.pv_complete_date is not null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AC',query
		elif client!="0" and start_date!="" and end_date!="" and status=="all" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AD',query
		elif client!="0" and start_date!="" and end_date!="" and status=="generated" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.status='generated' and vg.pv_complete_date is not null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AE',query
		elif client!="0" and start_date!="" and end_date!="" and status=="not_generated" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.status is null and vg.pv_complete_date is not null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AF',query

		elif client=="0" and start_date!="" and end_date!="" and status=="paid" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and up.payment_status='paid' and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AG',query
		elif client=="0" and start_date!="" and end_date!="" and status=="all" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AH',query
		elif client=="0" and start_date!="" and end_date!="" and status=="generated" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and up.status='generated' and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AI',query
		elif client=="0" and start_date!="" and end_date!="" and status=="not_generated" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and up.status is null and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AJ',query

		elif client=="0" and start_date=="" and end_date=="" and status=="paid" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and up.payment_status='paid' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AK',query
		elif client=="0" and start_date=="" and end_date=="" and status=="all" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AL',query
		elif client=="0" and start_date=="" and end_date=="" and status=="generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and up.status='generated' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AM',query
		elif client=="0" and start_date=="" and end_date=="" and status=="not_generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and up.status is null and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AN',query

		elif client!="0" and start_date=="" and end_date=="" and status=="paid" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.payment_status='paid' and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AM',query
		elif client!="0" and start_date=="" and end_date=="" and status=="all" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AO',query
		elif client!="0" and start_date=="" and end_date=="" and status=="generated" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.status='generated' and vg.pv_complete_date is NOT Null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AP',query
		elif client!="0" and start_date=="" and end_date=="" and status=="not_generated" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.status is null and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AQ',query

		elif client!="0" and start_date=="" and end_date=="" and status=="paid" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.payment_status='paid' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AR',query
		elif client!="0" and start_date=="" and end_date=="" and status=="all" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AS',query
		elif client!="0" and start_date=="" and end_date=="" and status=="generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.status='generated' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AT',query
		elif client!="0" and start_date=="" and end_date=="" and status=="not_generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and cl.id='"+str(client)+"' and up.status is null and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AU',query

		elif client=="0" and start_date=="" and end_date=="" and status=="paid" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and up.payment_status='paid' and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AV',query
		elif client=="0" and start_date=="" and end_date=="" and status=="all" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AW',query
		elif client=="0" and start_date=="" and end_date=="" and status=="generated" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and up.status='generated' and up.payment_status is null and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AX',query
		elif client=="0" and start_date=="" and end_date=="" and status=="not_generated" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and up.status is null and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AY',query

		elif client!="0" and start_date!="" and end_date!="" and status=="paid" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.payment_status='paid' and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______AZ',query
		elif client!="0" and start_date!="" and end_date!="" and status=="all" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BA',query
		elif client!="0" and start_date!="" and end_date!="" and status=="generated" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.status='generated' and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BB',query
		elif client!="0" and start_date!="" and end_date!="" and status=="not_generated" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.status is null and vg.pv_complete_date is NOT null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BC',query

		elif client!="0" and start_date!="" and end_date!="" and status=="paid" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.payment_status='paid' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BD',query
		elif client!="0" and start_date!="" and end_date!="" and status=="all" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BE',query
		elif client!="0" and start_date!="" and end_date!="" and status=="generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.status='generated' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BF',query
		elif client!="0" and start_date!="" and end_date!="" and status=="not_generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"' and up.status is null and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BG',query

		elif client=="0" and start_date!="" and end_date!="" and status=="paid" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and up.payment_status='paid' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BH',query
		elif client=="0" and start_date!="" and end_date!="" and status=="all" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BI',query
		elif client=="0" and start_date!="" and end_date!="" and status=="generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and up.status='generated' and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BJ',query
		elif client=="0" and start_date!="" and end_date!="" and status=="not_generated" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and up.status is null and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BK',query


		elif client=="0" and start_date!="" and end_date!="" and status=="0" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"'  and vg.pv_complete_date is not null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BL',query
		elif client=="0" and start_date!="" and end_date!="" and status=="0" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and vg.pv_complete_date is not null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BM',query
		elif client=="0" and start_date!="" and end_date!="" and status=="0" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and vg.pv_complete_date is not null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BN',query
		elif client=="0" and start_date!="" and end_date!="" and status=="0" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"'  and vg.pv_complete_date is not null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BO',query
		elif client=="0" and start_date!="" and end_date!="" and status=="0" and pvstatus=="2":
			print '_____',client,'_____',start_date,'______',end_date,'_______',status,'_____',pvstatus
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and up.payment_status is null and vg.pv_complete_date is null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BP',query
		elif client!="0" and start_date!="" and end_date!="" and status=="0" and pvstatus=="1":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"'   and vg.pv_complete_date is  not null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BQ',query
		elif client!="0" and start_date!="" and end_date!="" and status=="0" and pvstatus=="2":
		 	query = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' and cl.id='"+str(client)+"'   and vg.pv_complete_date is  null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
			print '_______BR',query
		else:
		 	query 	   = "SELECT sh.ship_name,cl.client_name,vg.voyage_no,up.payment_status,vm.vm_name,vg.id,cl.id,vg.max_etd_discharge from hb_voyage vg join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_invoice up on vg.id=up.voyage_id Where vg.max_etd_discharge>='"+str(finance_date)+"' and up.payment_status is null and vg.pv_complete_date is not null GROUP BY vg.id ORDER BY vg.max_etd_discharge DESC;"
		  	print '_______E',query



		cursor  	= connection.cursor()
		cursor.execute(query)
		voyage_list	= cursor.fetchall()
		voyage_ready = []
		tag 		 = ''
		error_ship_name = ''
		error_voyage_no = ''
		plID = ''
		bgclr = ''
		block_generate_button = ''
		s_no  = 1
		for v in voyage_list:
			if v[4]:
				voyage_manager = v[4] #v.voyage_manager.vm_name
			else:
				voyage_manager = ""

			discharge_port = models.InitialReport.objects.filter(voyage_id=v[5]).order_by('-etd_discharge_port').first()
			if discharge_port:
				disc_port  = discharge_port.discharging_port
			else:
				disc_port  = ''

			check_address   = models.invoice_pool.objects.filter(client_id=v[6]).count()
			if check_address>0:
				check = '1'
			else:
				check = '0'

			try:
				string_date 	  = v[7]
				format_start_date = datetime.strptime(str(string_date), "%Y-%m-%d").strftime('%d/%b/%Y')
			except:
				format_start_date = ''

			invoice_details = models.Invoice.objects.filter(voyage_id=v[5]).order_by('id').first()
			pv_complete     = models.eeoi.objects.filter(voyage_id=v[5]).count()

			if pv_complete>0:
				pv_status = 'fa-thumbs-o-up'
				button    = ''
				color     = 'green'
			else:
				pv_status = 'fa-thumbs-o-down'
				button    = 'none'
				color     = 'red'

			try:			
				if invoice_details.payment_status=="paid":
					disable = "disabled"
					btn     = "success"
					tag     = "paid"
					edit    = ''
					bgclr   = '#caf871'
				elif invoice_details.payment_status==None:
					disable = "disabled"
					btn     = "info"
					tag     = "Generated"
					edit    = ''
					bgclr   = '#98e698'
				elif invoice_details.payment_status=="cancel" and invoice_details.cancel_invoice=='1':
					disable = "enabled"
					btn     = "danger"
					tag     = "Cancel"
					edit    = 'edit'
					bgclr   = 'red'			
				else:
					disable = "enabled"
					btn     = "info"
					tag     = invoice_details.payment_status
					edit    = 'edit'
					bgclr   = ''	
				
			except:
				try:
					if discharge_port.voyage_id==1571 or discharge_port.voyage_id==1525 or discharge_port.voyage_id==1983 or discharge_port.voyage_id==1533 or discharge_port.voyage_id==1553 or discharge_port.voyage_id==1557 or discharge_port.voyage_id==1570 or discharge_port.voyage_id==1568 or discharge_port.voyage_id==1573 or discharge_port.voyage_id==1593 or discharge_port.voyage_id==1597 or discharge_port.voyage_id==1538 or discharge_port.voyage_id==1167 or discharge_port.voyage_id==1494 or discharge_port.voyage_id==1517 or discharge_port.voyage_id==1509 or discharge_port.voyage_id==1507 or discharge_port.voyage_id==1548 or discharge_port.voyage_id==1161 or discharge_port.voyage_id==1166 or discharge_port.voyage_id==1184 or discharge_port.voyage_id==1516 or discharge_port.voyage_id==1529 or discharge_port.voyage_id==1558 or discharge_port.voyage_id==1549 or discharge_port.voyage_id==1556 or discharge_port.voyage_id==1554 or discharge_port.voyage_id==1561 or discharge_port.voyage_id==1564 or discharge_port.voyage_id==1572 or discharge_port.voyage_id==1574 or discharge_port.voyage_id==1577 or discharge_port.voyage_id==1512 or discharge_port.voyage_id==1493 or discharge_port.voyage_id==1496 or discharge_port.voyage_id==1535 or discharge_port.voyage_id==1555 or discharge_port.voyage_id==1565 or discharge_port.voyage_id==1515 or discharge_port.voyage_id==1601:
						tag 	= 'Paid'
						disable = "disabled"
						edit    = ''
						btn     = "success"
						bgclr   = ''
					elif discharge_port.voyage_id==2261 or discharge_port.voyage_id==2246 or discharge_port.voyage_id==2224 or discharge_port.voyage_id==2203 or discharge_port.voyage_id==2197 or discharge_port.voyage_id==2196:
						disable = "disabled"
						btn     = "info"
						tag     = "Generated"
						edit    = ''
						bgclr   = '#98e698'	
					else:
						tag 	= 'Not Generated'
						disable = 'enabled'
						btn 	= 'primary'
						edit 	= 'edit'
						bgclr   = ''	
				except:
					pass

			vg     			= models.Voyage.objects.filter(id=v[5]).first()
			shipID 			= vg.ship_id
			try:
				poolID_details  = models.pool_address_ship.objects.filter(ship_id=shipID).order_by('-id').first()
				plID 			= poolID_details.pool_id
			except:
				error_ship_name  = vg.ship.ship_name
				error_voyage_no  = vg.voyage_no
				



			voyage_ready.append({
			'id'				: v[5],
			'voyage_no'			: v[2],
			'pv_complete_date'	: str(format_start_date),
			'ship_name'			: v[0],
			'voyage_manager'	: voyage_manager,
			'discharge_port'	: disc_port,
			'client_name'		: v[1],
			'tag' 				: tag,
			'check' 			: check,
			'disable' 		    : disable,
			'btn' 				: btn,
			'edit'				: edit,
			'pv_status'			: pv_status,
			'button'			: button,
			'color' 			: color,
			'pool' 				: plID,
			's_no' 				: s_no,
			'error_ship_name'   : error_ship_name,
			'error_voyage_no'   : error_voyage_no,
			'bgclr' 			: bgclr
			})
			s_no+=1

		return HttpResponse(json.dumps(voyage_ready))
	else:
		return HttpResponseRedirect('/hb/user_login')


def get_invoice_details(request):
	if check_user_type.check_valid(request.user):
		user 		  = models.Users.objects.filter(user=request.user)[0]
		user_type 	  = user.user_type
		voy_id 		  = request.GET['voy_id']
		status 		  = request.GET['cancel']
		pool 	      = request.GET['pool']
		voyage_list   = models.Voyage.objects.filter(id=voy_id)
		voyage_ready  = []
		price_lists   = []
		invoice_lists = []
		x = 0
		for v in voyage_list:
			client_id  		= v.ship.pool.client.id
			price_list 		= models.client_pricing.objects.filter(client_id=client_id)
			client_address  = models.Client.objects.filter(id=client_id).first().address
			invoice_details	= models.invoice_pool.objects.filter(client_id=client_id)
			address_details	= models.pool_address_ship.objects.filter(client_id=client_id,ship_id=v.ship.id)
			if not client_address:
				client_address = ""
			ct = 0
			for p in price_list:
				count	= models.client_pricing.objects.filter(client_id=p.client_id).count()
				price_lists.append({
					'price_type' : p.price_type,
					'price'		 : p.price,
					'ct' 		 : count,
					})
			
			for x in address_details:				
				# if x.pool_id==0 or x.pool_id=='':
				# 	msg = 'No address of'+ v.ship.ship_name + 'and voyage no is '+ v.voyage_no
				# else:
				# 	msg = ''
				invoice_lists.append({
					'id'		   : x.id,
					'invoice_pool' : x.pool.invoice_pool,
					'address'      : x.address,
					'email'        : x.email,
					'email_cc'     : x.email_cc,
					'poolID'       : x.pool_id,
					#'msg'		   : msg,
					})


			# invoice_check = models.Invoice.objects.filter(voyage_id=v.id).count()
			# if v.pv_complete_date and invoice_check==0:
				if v.voyage_manager:
					voyage_manager = v.voyage_manager.vm_name
				else:
					voyage_manager = ""
				discharge_port = models.InitialReport.objects.filter(voyage_id=v.id).order_by('-etd_discharge_port').first()
				try:
					disc_port  		= discharge_port.discharging_port
					format_pv_date 	= v.pv_complete_date
					pv_date  		= format_pv_date.strftime("%d/%b/%Y")
				except:
					disc_port = ""
					pv_date   = ""

				voyage_ready.append({
					'id'				: v.id,
					'voyage_no'			: v.voyage_no,
					'pv_complete_date'	: str(pv_date),
					'ship_name'			: v.ship.ship_name,
					'voyage_manager'	: voyage_manager,
					'discharge_port'	: disc_port,
					'client_name'		: v.ship.pool.client.client_name,
					'address'			: client_address,
					})
			
			check_address	= models.pool_address_ship.objects.filter(client_id=client_id,ship_id=v.ship.id).count()
			if check_address>0:
				pool_id = x.pool_id
				msg 	= ''
			else:
				pool_id  = ''
				msg 	 = v.ship.ship_name + '_______'+ v.ship.pool.client.client_name				

			try:
				disch_details 	  = models.Voyage.objects.filter(id=voy_id).first()
				disch_date 	      = disch_details.max_etd_discharge
				format_disch_date = disch_date.strftime("%d/%b/%Y")
			except:
				format_disch_date = None

			context={
			'voyage_list'   : voyage_ready,
			'price_list'    : price_lists,
			'invoice_lists' : invoice_lists,
			'ct' 			: ct,
			'invoice_id'  	: pool_id,
			'disch_date'    : str(format_disch_date),
			'msg' 			: msg,
			}

			return HttpResponse(json.dumps(context))
		else:
			return HttpResponse(json.dumps("Invoice already Generated"))
	else:
		return HttpResponseRedirect('/hb/user_login')

#This function is activated when GENERATE button clicked
def generate_invoice(request):
	if check_user_type.check_valid(request.user):
		user 			= models.Users.objects.filter(user=request.user)[0]
		user_type 		= user.user_type
		s_o = 1
		voy_id 			= request.GET['voyage_id']
		invoice_amount 	= request.GET['invoice_amount']
		proj_name 		= request.GET['proj_name']
		proj_type 		= request.GET['proj_type']
		adress 			= request.GET['adress']
		old_invoice   	= request.GET['old_invoice']
		pool 			= json.loads(request.GET['pool_id'])
		status 			= "generated"
		voyage 			= models.Voyage.objects.filter(id=voy_id).first()
		client_ab 		= models.Client.objects.filter(id=voyage.ship.pool.client.id).first().abbre
		client_name     = voyage.voyage_manager.client.client_name
		
		invoice_count 	= models.Invoice.objects.all().count()
		invoice_offset  = (2360-304)		
		invoice_count+=1
		if invoice_count>=0 and invoice_count<=9:
			append_str='000'
		if invoice_count>=10 and invoice_count<=99:
			append_str='00'
		if invoice_count>=100 and invoice_count<=999:
			append_str='0'
		if invoice_count>=1000 and invoice_count<=9999:
			append_str=''

		today      = datetime.now().date()
		#invoice_no = str(invoice_count)+"/1617"
		invoice_no = str(append_str+ str(invoice_count+invoice_offset))+"/1718"
		client_ab  = client_ab
		proj_id    = client_ab+"/BW/CHS"


		check_invoice = models.Invoice.objects.filter(voyage_id=voy_id).exclude(cancel_invoice=1).count()
		if check_invoice==0:
			invoice = models.Invoice()
			invoice.voyage_id 			= voy_id
			invoice.invoice_amount  	= invoice_amount
			invoice.invoice_no 			= invoice_no
			invoice.status 				= status
			invoice.proj_name 			= proj_name
			invoice.proj_type 			= proj_type
			invoice.proj_id 			= proj_id
			invoice.client_address  	= adress
			invoice.old_invoice_remark  = old_invoice
			invoice.pool_id 			= pool
			invoice.client_id       	= voyage.voyage_manager.client.id
			invoice.dollars 			= USD_to_INR(1)		
			invoice.voyage_no 			= voyage.voyage_no	
			invoice.save()
			##############################################################################
			ir_details 					= models.InitialReport.objects.filter(voyage_id=voy_id).order_by('etd_discharge_port').first()
			voy_details 				= models.Voyage.objects.filter(id=voy_id).first()
			vm_name 					= voy_details.voyage_manager.vm_name
			client 						= voy_details.voyage_manager.client.client_name
			voyage_no 					= voy_details.voyage_no
			pv_complete_date 			= voy_details.pv_complete_date
			disch_port 					= ir_details.discharging_port
			ship_name 					= voy_details.ship.ship_name
			invoice_no 					= invoice_no
			amount 						= invoice_amount
			proj_name					= proj_name
			proj_type					= proj_type
			cl_details 					= voy_details.ship.pool.client.id
			client_update 				= models.Client.objects.filter(id=cl_details).first()
			client_update.address   	= adress
			client_update.save()
			##################################- Date Tracker-###########################################
			get_invoice_id     			= models.Invoice.objects.filter(voyage_id=voy_id).first()
			date_tracker  				= models.due_date_details()#models.date_tracker()
			if client== "Shell":
				due_date = get_invoice_id.invoice_date + timedelta(days=60)
			else:
				due_date = get_invoice_id.invoice_date + timedelta(days=30)
			date_tracker.due_date 	= due_date
			date_tracker.invoice_id = get_invoice_id.id
			date_tracker.save()

			voyage_details  = models.Voyage.objects.filter(id=voy_id).first()
			vm_name		    = voyage_details.voyage_manager.vm_name
			cl_name		    = voyage_details.voyage_manager.client.client_name
			cl_id		    = voyage_details.voyage_manager.client.id
			price_details   = models.client_pricing.objects.filter(client_id=cl_id)
			try:
				price  = price_details[0].price
			except:
				price  = 0
			invoice_db = models.invoice_details()
			invoice_db.invoice_id   = invoice.id
			invoice_db.quantity     = '1'
			invoice_db.unit_cost   	= invoice_amount #price
			invoice_db.description 	= proj_name
			invoice_db.price   	   	= invoice_amount #(price*1)
			invoice_db.save()

			#######################################################################################
			try:
				if cl_name=='Shell':
					format_due_date = get_invoice_id.invoice_date + timedelta(days=60)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
				else:
					format_due_date = get_invoice_id.invoice_date + timedelta(days=30)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______::',due_date
			except:
				due_date = ''


			voyage_details  	     = models.Invoice.objects.filter(id= invoice.id).first()
			voyage 				     = models.Voyage.objects.filter(id=voyage_details.voyage_id).first()
			bill_details 		     = models.invoice_details.objects.filter(invoice_id=invoice.id).first()
			ir_details 			     = models.InitialReport.objects.filter(voyage_id=voyage_details.voyage_id).order_by('-etd_discharge_port').first()
			client_name   		     = voyage.voyage_manager.client.client_name
			vm_name 			     = voyage.voyage_manager.vm_name
			voyage_no 			     = voyage.voyage_no
			invoice_no 			     = voyage_details.invoice_no
			#address				     = voyage_details.client_address
			addss					 = voyage_details.client_address.encode('utf-8')
			add1 					 = addss.split(',')
			company_name=add1[0]
			adr=add1[1:]
			final_adr=""
			for a in adr:
				final_adr+=a
				final_adr+=","
			final_address = final_adr
			comp_name 	  = company_name

			

			invoice_date 		     = voyage_details.invoice_date
			invoice_date_format      = invoice_date.strftime("%m/%d/%Y")
			vessel_name			     = voyage.ship.ship_name
			disch_port			     = ir_details.discharging_port
			disch_date  		     = ir_details.etd_discharge_port
			disch_date_format 	     = disch_date.strftime("%m/%d/%Y")
			proj_id				     = voyage_details.proj_id
			proj_name			     = voyage_details.proj_name
			proj_type			     = voyage_details.proj_type
			desc				     = bill_details.description
			unit_cost 			     = bill_details.unit_cost
			qty					     = bill_details.quantity
			total_price 		     = bill_details.price
			heading 			     = client_name+''+proj_id
			in_words 			     = num2words(bill_details.price)
			remove_splash_invoice_no = voyage_details.invoice_no.replace('/', '_')
			space_splash_ship_name   = ship_name.replace(' ', '_')
			extension_in_html 	   	 = space_splash_ship_name+"_"+voyage.voyage_no+"_"+remove_splash_invoice_no+".html"
			extension_in_pdf  	   	 = space_splash_ship_name+"_"+voyage.voyage_no+"_"+remove_splash_invoice_no+".pdf"
			client_name 			 = voyage.voyage_manager.client.client_name

			dir = '/var/www/html/heatbank/hb/static/pdf/'+client_name
			if not os.path.exists(dir):
				os.makedirs(dir)
			srcfile     = '/var/www/html/heatbank/hb/static/pdf/1.png'
			dstroot     = '/var/www/html/heatbank/hb/static/pdf/'+client_name+'/1.png'			
			copyfile(srcfile, dstroot)

			srcfile1     = '/var/www/html/heatbank/hb/static/pdf/rings.png'
			dstroot1     = '/var/www/html/heatbank/hb/static/pdf/'+client_name+'/rings.png'			
			copyfile(srcfile1, dstroot1)			
			
			#f = os.listdir('172.16.5.100\sharedata\Santosh\chmod.txt')
			


			Html_file = open("/var/www/html/heatbank/hb/static/pdf/"+client_name+"/"+extension_in_html,"w")				
			Html_file.write('<html>')
			Html_file.write('<body>')
			Html_file.write('<table width="99%" border="0" cellspacing="0" cellpadding="0">')
			Html_file.write('<tr>')
			Html_file.write('<td align="left" valign="top" style="padding:10px;border-top:1px solid #484848;border-left:1px solid #484848;border-right:1px solid #484848"><img src="1.png">')
			Html_file.write('</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td align="center" valign="top" style="border-left:1px solid #484848;border-right:1px solid #484848;border-bottom:1px solid #484848"><table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="3" style="background:#D6D6D6;font-family:Arial, Helvetica, sans-serif;font-size:11pt;padding:5px;border-top:1px solid #000000;border-left:1px solid #000000">Customer s Name and Address </td>')
			Html_file.write('<td colspan="3" style=" background:#D6D6D6;font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:11pt;padding-left:5px;border-top:1px solid #000000;border-left:1px solid #000000;border-right:1px solid #000000">Invoice No..: '+invoice_no+'</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="3" rowspan="4" align="left" valign="top" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;"><b>'+comp_name.encode('utf-8')+'</b><br>'+final_address.encode('utf-8')+'</td>')
			Html_file.write('<td width="16%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Date</td>')
			Html_file.write('<td width="16%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;:1px solid #000000;padding:6px;">'+str(invoice_date_format)+'</td>')
			Html_file.write('<td width="16%" style="border-top:1px solid #000000;border-right:1px solid #000000;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;;padding:6px">Our Reference: </td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt; border-left:1px solid #000000;;padding:6px;">'+invoice_no+'</td>')
			Html_file.write('<td style="border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td  colspan="3"  style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-top:1px solid #000000;border-left:1px solid #000000;padding:6px;">Person2 Incharge: '+vm_name+' </td>')
			# Html_file.write('<td style=" font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-top:1px solid #000000;padding:6px;">'+vm_name+'</td>')
			# Html_file.write('<td width="16%" style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Your Reference: </td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+vessel_name+'</td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-right:1px solid #000000;border-top:1px solid #000000;padding:6px;">Voy '+voyage_no+'</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-top:1px solid #000000;border-left:1px solid #000000;;padding:6px;">Hub Agents: </td>')
			Html_file.write('<td style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Port</td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+disch_port+',&nbsp;</td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-right:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+str(disch_date_format)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="5" style="background:#D6D6D6;font-family:Arial, Helvetica, sans-serif;font-size:11pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;;padding:4px;">Project Details </td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td width="17%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Project ID: </td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+heading+'</td>')
			Html_file.write('<td width="17%" style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style="border-top:1px solid #000000;border-right:1px solid #000000;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-top:1px solid #000000;padding:6px;">Project Name: </td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+proj_name+'</td>')
			Html_file.write('<td style="border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-right:1px solid #000000;;padding:6px;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;padding:6px;">Project Type:: </td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;;padding:6px;">'+proj_type+'</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-bottom:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-bottom:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-right:1px solid #000000;border-bottom:1px solid #000000;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('</table> ')
			Html_file.write('<br>')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="6" style="font-family:Arial, Helvetica, sans-serif;font-size:11pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:5px;background:#D6D6D6;">Particulars</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td width="7%" align="center" valign="middle"  style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;" >S.No.</td>')
			Html_file.write('<td width="27%" colspan="2" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;"">Service Details </td>')
			Html_file.write('<td width="17%" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Qty</td>')
			Html_file.write('<td width="17%" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Rate</td>')
			Html_file.write('<td width="17%" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:6px;">Amount</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">1</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+desc+'Charges</td>')
			Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+str(qty)+'</td>')
			Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+str(unit_cost)+'</td>')
			Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:6px;">'+str(total_price)+'</td>')
			Html_file.write('</tr>')

			##############################
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')



			##################################


			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')
			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')
			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;"">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')
			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')
			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			#############################

			Html_file.write('<tr>')
			Html_file.write('<td colspan="5" align="right" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;padding:6px;"">Total</td>')
			Html_file.write('<td align="center" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;border-right:1px solid #000000;padding:6px;text-align:center;">'+str(total_price)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<br> ')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td width="20%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:4px;">Total Amount Due: </td>')
			Html_file.write('<td  width="80%" colspan="4" align="right" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;;border-right:1px solid #000000;padding:6px;">$ '+str(total_price)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="5" align="left" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:4px;">'+in_words.title()+' Dollars and Cent Zero Only</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td  width="80%" colspan="2" align="right" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;;padding:4px;">Payment Due Date: </td>')
			Html_file.write('<td width="10%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;;border-right:1px solid #000000;padding:6px;">'+str(due_date)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<br>')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write(' <tr>')
			Html_file.write('<td colspan="6" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:5px;"">Terms of Payment: </td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="4" style="font-family:Arial, Helvetica, sans-serif;font-size:9pt;;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;"><span style=" font-weight:bold;margin-bottom:2px;">By wire transfer to our account &quot;Blue Water Trade Winds Pvt Ltd&quot; with-</span><br>')
			Html_file.write(' State Bank of India<br> (04207) PBB, Vasant Vihar, Dehradun - 248001 <br>')
			Html_file.write('Uttarakhand, INDIA<br> Bank Swift Code: SBININBB155 <br>')
			Html_file.write('Bank Account: 30512553698 <br>')
			Html_file.write('Bank Tel. # +91-135 276 5135 </td>')
			Html_file.write('<td width="17%" style=";border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";border-right:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td width="17%" style=";border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td colspan="2" align="right" valign="top" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-bottom:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:6px;">For Blue Water Trade Winds Pvt Ltd<br>')
			Html_file.write('Seema Gupta<br>')
			Html_file.write('Auth. Signatory </td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="6" style=";padding:6px;" align="right"><img src="rings.png" width="95" height="36"><br>Visit us at : www.bwesglobal.com</center></td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<p>&nbsp;</p></td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<div>')
			Html_file.write('<br>')
			Html_file.write('<b><center style="font-family:arial;font-size:10pt">Blue Water Trade Winds Pvt. Ltd.</center></b>')
			Html_file.write('<center style="font-family:arial;font-size:9pt">')
			Html_file.write('4, Siddarth Enclave, GMS Road, Ballupur, Dehradun - 248001, Uttarkhand INDIA<br>')
			Html_file.write('Tel:+91-135-2723301, 6453882 Corporate Email: info@bwesglobal.com Website:www.bwesglobal.com')
			Html_file.write('</center>')
			Html_file.write('</div>')
			Html_file.write('</body>')
			Html_file.write('</html>')
			Html_file.close()
			#
			#html 				= "smb://172.16.5.100/finance/Finance/Current/Finance/HIM/Teekay/New/"+extension_in_html
			#pdf  				= "smb://172.16.5.100/finance/Finance/Current/Finance/HIM/Teekay/New/"+extension_in_pdf					
			html  				= "/var/www/html/heatbank/hb/static/pdf/"+client_name+"/"+extension_in_html
			pdf 				= "/var/www/html/heatbank/hb/static/pdf/"+client_name+"/"+extension_in_pdf
			pdfkit.from_file([html],pdf)
			path_save  			= models.Invoice.objects.filter(id= invoice.id).first()
			path_save.pdf_path  = pdf
			path_save.save()
			return HttpResponse(json.dumps("Invoice Generated"))
		else:
			return HttpResponse(json.dumps("Invoice already generated for the selected voyage"))
	else:
		return HttpResponseRedirect('/hb/user_login')


def invoice(request):
	if check_user_type.check_valid(request.user):
		user 			= models.Users.objects.filter(user=request.user)[0]
		user_type 		= user.user_type
		voyage_id 	    = request.GET['voyage_id']
		status 			= request.GET['status']
		invoice_id      = request.GET['invoice_id']
		chk_voyage_no   = models.Invoice.objects.filter(id=invoice_id).count()
		if status==1:
			cancel_status = '1'
		else:
			cancel_status = '0'

		if invoice_id!=0:
			client_details  = models.Invoice.objects.filter(voyage_id=voyage_id,id=invoice_id)
		else:
			client_details  = models.Invoice.objects.filter(voyage_id=voyage_id)
		voyage_details  = models.Voyage.objects.filter(id=voyage_id).first()
		vm_name		    = voyage_details.voyage_manager.vm_name
		cl_name		    = voyage_details.voyage_manager.client.client_name
		cl_id		    = voyage_details.voyage_manager.client.id
		price_details   = models.client_pricing.objects.filter(client_id=cl_id)
		try:
			price  = price_details[0].price
		except:
			price  = 0
		ship_name   = voyage_details.ship.ship_name
		vg_no 		= models.Invoice.objects.filter(id=invoice_id).first()
		voyage_no 	= vg_no.voyage_no
		# else:
		# 	voyage_no = voyage_details.voyage_no
		ir_details      = models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('-etd_discharge_port').exclude(etd_discharge_port=None)
		max_disch_port  = ir_details[0].discharging_port
		etd_disch_date  = ir_details[0].etd_discharge_port
		cl_array  	    = []
		for cl in client_details:
			voy 		 	= models.Voyage.objects.filter(id=request.GET['voyage_id']).first()
			invoice_details = models.invoice_details.objects.filter(invoice_id=cl.id)
			check_invoice   = models.invoice_details.objects.filter(invoice_id=cl.id).count()
			invoice_remark  = cl.old_invoice_remark

			if check_invoice>0:
				try:
					del_det = models.invoice_details.objects.filter(unit_cost=None).first()
					del_det.delete()
				except:
					pass
			else:
				invoice_db = models.invoice_details()
				invoice_db.invoice_id   = cl.id
				invoice_db.quantity     = '1'
				invoice_db.unit_cost   	= price
				invoice_db.description 	= cl.proj_name
				invoice_db.price   	   	= (price*1)
				invoice_db.save()

			invoice_array = []
			s_sm = 0
			total_price = 0
			term = ''
			for pl in invoice_details:
				s_sm +=(pl.unit_cost*pl.quantity)
				total_price = s_sm
				term = pl.term


				invoice_array.append({
					'description' : pl.description,
					'unit_cost'   : pl.unit_cost,
					'quantity' 	  : pl.quantity,
					'price' 	  : pl.price,
					'term' 		  : pl.term,
					})
			#
			client_address  = voy.ship.pool.client.address
			# if cl_name=='Teekay':
			# 	name=  cl.proj_id
			# else:
			name = cl.proj_id
			############################################################################################################
			try:
				if cl_name=='Shell':
					format_due_date = cl.invoice_date + timedelta(days=60)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
				else:
					format_due_date = cl.invoice_date + timedelta(days=30)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
			except:
				due_date = ''

			voyage_details  		 = models.Invoice.objects.filter(id= cl.id).first()
			voyage 					 = models.Voyage.objects.filter(id=voyage_details.voyage_id).first()
			ir_details 				 = models.InitialReport.objects.filter(voyage_id=voyage_details.voyage_id).order_by('-etd_discharge_port').first()
			client_name   			 = voyage.voyage_manager.client.client_name
			vm_name 				 = voyage.voyage_manager.vm_name
			voyage_no 				 = vg_no.voyage_no#voyage.voyage_no
			invoice_no 				 = voyage_details.invoice_no
			#address					 = voyage_details.client_address
			addss					 = voyage_details.client_address
			add1 					 = addss.split(',')
			company_name=add1[0]
			adr=add1[1:]
			final_adr=""
			for a in adr:
				final_adr+=a
				final_adr+=","
			final_address = final_adr
			comp_name 	  = company_name

			invoice_date 			 = voyage_details.invoice_date
			invoice_date_format 	 = invoice_date.strftime("%m/%d/%Y")
			vessel_name				 = voyage.ship.ship_name
			disch_port				 = ir_details.discharging_port
			disch_date  			 = ir_details.etd_discharge_port
			disch_date_format 		 = disch_date.strftime("%m/%d/%Y")
			proj_id					 = voyage_details.proj_id
			proj_name				 = voyage_details.proj_name
			proj_type				 = voyage_details.proj_type
			remove_splash_invoice_no = voyage_details.invoice_no.replace('/', '_')
			space_splash_ship_name   = ship_name.replace(' ', '_')
			extension_in_html 	   	 = space_splash_ship_name+"_"+voyage.voyage_no+"_"+remove_splash_invoice_no+".html"
			extension_in_pdf  	   	 = space_splash_ship_name+"_"+voyage.voyage_no+"_"+remove_splash_invoice_no+".pdf"
			bill_details 			 = models.invoice_details.objects.filter(invoice_id=cl.id)
			client_name 			 = voyage.voyage_manager.client.client_name

			client_name = voyage.voyage_manager.client.client_name
			dir = '/var/www/html/heatbank/hb/static/pdf/'+client_name
			if not os.path.exists(dir):
				os.makedirs(dir)
			srcfile     = '/var/www/html/heatbank/hb/static/pdf/1.png'
			dstroot     = '/var/www/html/heatbank/hb/static/pdf/'+client_name+'/1.png'			
			copyfile(srcfile, dstroot)

			srcfile1     = '/var/www/html/heatbank/hb/static/pdf/rings.png'
			dstroot1     = '/var/www/html/heatbank/hb/static/pdf/'+client_name+'/rings.png'			
			copyfile(srcfile1, dstroot1)

			Html_file = open("/var/www/html/heatbank/hb/static/pdf/"+client_name+"/"+extension_in_html,"w")	
			# Html_file = open("/var/www/html/heatbank/hb/static/pdf/"+extension_in_html,"w")
			Html_file.write('<html>')
			Html_file.write('<body>')
			Html_file.write('<table width="99%" border="0" cellspacing="0" cellpadding="0">')
			Html_file.write('<tr>')
			Html_file.write('<td align="left" valign="top" style="padding:10px;border-top:1px solid #484848;border-left:1px solid #484848;border-right:1px solid #484848"><img src="1.png">')
			Html_file.write('</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td align="center" valign="top" style="border-left:1px solid #484848;border-right:1px solid #484848;border-bottom:1px solid #484848"><table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="3" style="background:#D6D6D6;font-family:Arial, Helvetica, sans-serif;font-size:11pt;padding:5px;border-top:1px solid #000000;border-left:1px solid #000000">Customer s Name and Address </td>')
			Html_file.write('<td colspan="3" style=" background:#D6D6D6;font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:11pt;padding-left:5px;border-top:1px solid #000000;border-left:1px solid #000000;border-right:1px solid #000000">Invoice No..: '+invoice_no+'</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="3" rowspan="4" align="left" valign="top" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;"><b>'+comp_name.encode('utf-8')+'</b><br>'+final_address.encode('utf-8')+'</td>')
			Html_file.write('<td width="16%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Date</td>')
			Html_file.write('<td width="16%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;:1px solid #000000;padding:6px;">'+str(invoice_date_format)+'</td>')
			Html_file.write('<td width="16%" style="border-top:1px solid #000000;border-right:1px solid #000000;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;;padding:6px">Our Reference: </td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt; border-left:1px solid #000000;;padding:6px;">'+invoice_no+'</td>')
			Html_file.write('<td style="border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td  colspan="3"  style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-top:1px solid #000000;border-left:1px solid #000000;padding:6px;">Person2 Incharge: '+vm_name+' </td>')
			# Html_file.write('<td style=" font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-top:1px solid #000000;padding:6px;">'+vm_name+'</td>')
			# Html_file.write('<td width="16%" style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Your Reference: </td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+vessel_name+'</td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-right:1px solid #000000;border-top:1px solid #000000;padding:6px;">Voy '+voyage_no+'</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-top:1px solid #000000;border-left:1px solid #000000;;padding:6px;">Hub Agents: </td>')
			Html_file.write('<td style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Port</td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+disch_port+',&nbsp;</td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-right:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+str(disch_date_format)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="5" style="background:#D6D6D6;font-family:Arial, Helvetica, sans-serif;font-size:11pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;;padding:4px;">Project Details </td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td width="17%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Project ID: </td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+name+'</td>')
			Html_file.write('<td width="17%" style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style="border-top:1px solid #000000;border-right:1px solid #000000;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-top:1px solid #000000;padding:6px;">Project Name: </td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+proj_name+'</td>')
			Html_file.write('<td style="border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-right:1px solid #000000;;padding:6px;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;padding:6px;">Project Type:: </td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;;padding:6px;">'+proj_type+'</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-bottom:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-bottom:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-right:1px solid #000000;border-bottom:1px solid #000000;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('</table> ')
			Html_file.write('<br>')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="6" style="font-family:Arial, Helvetica, sans-serif;font-size:11pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:5px;background:#D6D6D6;">Particulars</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td width="7%" align="center" valign="middle"  style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;" >S.No.</td>')
			Html_file.write('<td width="27%" colspan="2" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;"">Service Details </td>')
			Html_file.write('<td width="17%" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Qty</td>')
			Html_file.write('<td width="17%" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Rate</td>')
			Html_file.write('<td width="17%" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:6px;">Amount</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')

			s_sm = 0
			net_price = 0
			term = ''
			for pl in invoice_details:
				s_sm +=(pl.unit_cost*pl.quantity)
				net_price = s_sm
				term = pl.term
				in_words = num2words(net_price)
			s_no = 1
			for b in bill_details:
				desc		= b.description
				unit_cost 	= b.unit_cost
				qty			= b.quantity
				total_price = net_price#b.price
				gross_price   = b.price
				
				# Html_file.write('<td align="center" valign="middle" style="border:2px solid #000000;">'+str(s_no)+'</td>')
				# Html_file.write('<td colspan="3"  style="border:2px solid #000000;font:arial;font-size:12px">'+desc+' Charges</td>')
				# Html_file.write('<td align="right" valign="middle" style="border:2px solid #000000;font:arial;font-size:12px"><center>'+str(unit_cost)+'</center></td>')
				# Html_file.write('<td align="right" valign="middle" style="border:2px solid #000000;font:arial;font-size:12px"><center>'+str(qty)+'</center></td>')
				# Html_file.write('<td align="right" valign="middle" style="border:2px solid #000000;font:arial;font-size:12px"><center>'+str(total_price)+'</center></td>')
				# Html_file.write('</tr>')

				Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+str(s_no)+'</td>')
				Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+desc+'Charges</td>')
				Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+str(qty)+'</td>')
				Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+str(unit_cost)+'</td>')
				Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:6px;">'+str(gross_price)+'</td>')
				Html_file.write('</tr>')
				s_no+=1

			##############################
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			##################################

			Html_file.write('<tr>')
			Html_file.write('<td colspan="5" align="right" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;padding:6px;"">Total</td>')
			Html_file.write('<td align="center" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;border-right:1px solid #000000;padding:6px;text-align:center;">'+str(total_price)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<br> ')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td width="20%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:4px;">Total Amount Due: </td>')
			Html_file.write('<td  width="80%" colspan="4" align="right" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;;border-right:1px solid #000000;padding:6px;">$ '+str(total_price)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="5" align="left" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:4px;">'+in_words.title()+' Dollars and Cent Zero Only</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td  width="80%" colspan="2" align="right" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;;padding:4px;">Payment Due Date:</td>')
			Html_file.write('<td width="10%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;;border-right:1px solid #000000;padding:6px;on">'+str(due_date)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<br>')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write(' <tr>')
			Html_file.write('<td colspan="6" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:5px;"">Terms of Payment: </td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="4" style="font-family:Arial, Helvetica, sans-serif;font-size:9pt;;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;"><span style=" font-weight:bold;margin-bottom:2px;">By wire transfer to our account &quot;Blue Water Trade Winds Pvt Ltd&quot; with-</span><br>')
			Html_file.write(' State Bank of India<br> (04207) PBB, Vasant Vihar, Dehradun - 248001 <br>')
			Html_file.write('Uttarakhand, INDIA<br> Bank Swift Code: SBININBB155 <br>')
			Html_file.write('Bank Account: 30512553698 <br>')
			Html_file.write('Bank Tel. # +91-135 276 5135 </td>')
			Html_file.write('<td width="17%" style=";border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";border-right:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td width="17%" style=";border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td colspan="2" align="right" valign="top" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-bottom:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:6px;">For Blue Water Trade Winds Pvt Ltd<br>')
			Html_file.write('Seema Gupta<br>')
			Html_file.write('Auth. Signatory </td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="6" style=";padding:6px;" align="right"><img src="rings.png" width="95" height="36"><br><span style="font-family:Arial, Helvetica, sans-serif;font-size:9pt;">Visit us at : www.bwesglobal.com</span></center></td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<p>&nbsp;</p></td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<div>')
			Html_file.write('<br>')
			Html_file.write('<b><center style="font-family:arial;font-size:10pt">Blue Water Trade Winds Pvt. Ltd.</center></b>')
			Html_file.write('<center style="font-family:arial;font-size:9pt">')
			Html_file.write('4, Siddarth Enclave, GMS Road, Ballupur, Dehradun - 248001 Uttarkhand INDIA<br>')
			Html_file.write('Tel:+91-135-2723301, 2621464 Corporate Email: info@bwesglobal.com Website:www.bwesglobal.com')
			Html_file.write('</center>')
			Html_file.write('</div>')
			Html_file.write('</body>')
			Html_file.write('</html>')
			Html_file.close()

			html  	= "/var/www/html/heatbank/hb/static/pdf/"+client_name+"/"+extension_in_html
			pdf 	= "/var/www/html/heatbank/hb/static/pdf/"+client_name+"/"+extension_in_pdf

			# html 				= "/var/www/html/heatbank/hb/static/pdf/"+extension_in_html
			# pdf  				= "/var/www/html/heatbank/hb/static/pdf/"+extension_in_pdf
			pdfkit.from_file([html], pdf)
			path_save  			= models.Invoice.objects.filter(id= cl.id).first()
			path_save.pdf_path  = pdf
			path_save.save()

			cl_array.append({
				'client_address' : client_address,
				'invoice_no'     : cl.invoice_no,
				'vm_name' 		 : vm_name,
				'ship_name'      : ship_name,
				'voyage_no' 	 : voyage_no,
				'max_disch_port' : max_disch_port,
				'etd_disch_date' : etd_disch_date,
				'proj_id'		 : cl.proj_id,
				'proj_name'      : cl.proj_name,
				'proj_type' 	 : cl.proj_type,
				'heading'        : cl.proj_id, #name +''+cl.proj_id,
				'invoice_date'   : cl.invoice_date,
				'price' 		 : price,
				'due_date'       : cl.invoice_date + timedelta(days=30),
				'num_word'       : num2words(price),
	 			})
			context ={
			'cl_array' 		: cl_array,
			'invoice_array' : invoice_array,
			'total_price'   : total_price,
			'term'    		: term,
			'remark'  		: invoice_remark,
			}
		return render_to_response("invoice.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def invoice_tracker(request):
	if check_user_type.check_valid(request.user):
		user 				= models.Users.objects.filter(user=request.user)[0]
		user_type 			= user.user_type
		client_list = models.Client.objects.all().order_by('client_name').exclude(id=31)
		cl_li = []
		for cl in client_list:
			cl_li.append({
			'client_name' : cl.client_name,
			'id'		  : cl.id,
			})
		return render_to_response("tracker.html",{'client_list' : cl_li})
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def invoice_tracker_details(request):
	if check_user_type.check_valid(request.user):
		import time
		start = time.clock()
		status 		= json.loads(request.POST['status'])
		client 		= json.loads(request.POST['client'])
		start_date  = json.loads(request.POST['start_date'])
		end_date    = json.loads(request.POST['end_date'])
		if status=="unpaid":
			entry = None
		elif status=="paid":
			entry = 'paid'
		finance_date = '2017-01-01'

		if client=='0' and status=='0' and start_date=='' and end_date=='':
			print '____1'
			track_details   = models.Invoice.objects.filter(invoice_date__gte=finance_date).select_related('voyage').order_by('-invoice_no')
			#track_details   = models.Invoice.objects.all().select_related('voyage').order_by('-id')
		elif client!='0' and status=='0' and start_date=='' and end_date=='':
			print '____2'
			track_details   = models.Invoice.objects.filter(voyage__voyage_manager__client_id=client).select_related('voyage').order_by('invoice_no')
		elif client!='0' and status!='0' and start_date=='' and end_date=='':
			print '____3'
			track_details   = models.Invoice.objects.filter(voyage__voyage_manager__client_id=client,payment_status=entry).select_related('voyage').order_by('invoice_no')
		elif client=='0' and status!='0' and start_date=='' and end_date=='':
			print '____4'
			track_details   = models.Invoice.objects.filter(payment_status=entry).order_by('-id')
		elif client!='0' and status!='0' and start_date!='' and end_date!='':
			print '____5'
			track_details   = models.Invoice.objects.filter(voyage__voyage_manager__client_id=client,payment_status=entry,invoice_date__gte=start_date,invoice_date__lte=end_date).select_related('voyage').order_by('invoice_no')
		elif client=='0' and status!='0' and start_date!='' and end_date!='':
			print '____6'
			track_details   = models.Invoice.objects.filter(payment_status=entry,invoice_date__gte=start_date,invoice_date__lte=end_date).select_related('voyage').order_by('invoice_no')
		elif client!='0' and status=='0' and start_date!='' and end_date!='':
			print '____7'
			track_details   = models.Invoice.objects.filter(voyage__voyage_manager__client_id=client,invoice_date__gte=start_date,invoice_date__lte=end_date).select_related('voyage').order_by('invoice_no')
		elif client=='0' and status=='0' and start_date!='' and end_date!='':
			print '____8'
			track_details   = models.Invoice.objects.filter(invoice_date__gte=start_date,invoice_date__lte=end_date).select_related('voyage').order_by('invoice_no')
		#print "11111111111111111111111",time.clock() - start
		track_array      	= []
		alert_array 	 	= []
		rate 				= ''
		s_no=1
		# all_irs = models.InitialReport.objects.filter(voyage=tr).order_by('-etd_discharge_port').exclude(etd_discharge_port=None)
		for td in track_details:
			voyage      	= td.voyage
			vm 	         	= voyage.voyage_manager
			#print "22222222222222222222222222222222222",time.clock() - start
			today 	     	= datetime.now().date()
			invoice_date 	= (td.invoice_date).date()
			ir_details     	= models.InitialReport.objects.filter(voyage=voyage).order_by('-etd_discharge_port').exclude(etd_discharge_port=None)
			max_disch_port 	= ir_details[0].discharging_port
			etd_disch_date 	= ir_details[0].etd_discharge_port
			client_name     = vm.client.client_name
			#print "3333333333333333333333333333",time.clock() - start
			# rate_details 	= models.client_pricing.objects.filter(client=td.client).first()
			# try:
			# 	rate  = rate_details.rate
			# except:
			# 	rate  = 0.0

			diff 			= (invoice_date-today).days
			rec_date  		= td.received_date
			#invoice_det     = models.invoice_details.objects.filter(invoice_id=td.id)
			sum_price       = 0
			total_price     = 0
			#for ii in invoice_det:
			#	sum_price+=ii.price
			total_price = 0

			try:
				string_rec_date 	 = td.received_date
				#string_date 		 = td.invoice_date.date()
				#format_invoice_date = datetime.strptime(str(string_date), "%Y-%m-%d").strftime('%d/%b/%Y')
				format_rec_date	     = datetime.strptime(str(string_rec_date), "%Y-%m-%d").strftime('%d/%b/%Y')
				#print '_________',format_rec_date
			except:
				#format_invoice_date = ''
				format_rec_date     = ''

			try:
				string_date 		= td.invoice_date.date()
				format_invoice_date = datetime.strptime(str(string_date), "%Y-%m-%d").strftime('%d-%b-%Y')
			except:
				format_invoice_date = ""





			#check_details   = models.Invoice.objects.filter(id=td.id,received_date=None)
			notification 	= ''
			due_date 		= ''
			display 		= ''
			compare_color   = ''
			compare_id 		= ''
			compare_status  = ''
			send_mail 		= ''
			#for x in check_details:
				# today  		 = datetime.now().date()
				# date   		 = x.invoice_date
				# if client_name!='Shell':
				# 	date1  		 = date + timedelta(days=30)
				# 	invoice_date = date1.date()
				# 	notification = '1'
				# 	due_date 	 = x.invoice_date + timedelta(days=30)
				# else:
				# 	date1  		 = date + timedelta(days=60)
				# 	invoice_date = date1.date()
				# 	notification = '0'
				# 	due_date 	 = x.invoice_date + timedelta(days=60)

				# if x.payment_status==None:
				# 	mode = 'Unpaid'
				# elif x.payment_status=="cancel":
				# 	mode = 'Cancel'

				# if invoice_date < today:
				# 	#if due date extended,so the action will take it.
				# 	next_due_date 				= invoice_date + timedelta(days=7)
				# 	check_hoga_due_date_k_liye  = models.Invoice.objects.filter(id=td.id).first()
				# 	check_due_detail 			= models.due_date_details.objects.filter(invoice_id=check_hoga_due_date_k_liye.id,due_date=next_due_date).count()
				# 	if check_due_detail>0:
				# 		due_details = models.due_date_details.objects.filter(invoice_id=check_hoga_due_date_k_liye.id,due_date=next_due_date).first()
				# 	else:
				# 		due_details = models.due_date_details()
				# 	due_date    	 		   = next_due_date
				# 	due_details.due_date   	   = due_date
				# 	due_details.invoice_id 	   = check_hoga_due_date_k_liye.id
				# 	due_details.cancel_invoice = check_hoga_due_date_k_liye.cancel_invoice
				# 	due_details.remainder_date = datetime.now().date()
				# 	due_details.save()

				# 	alert_array.append({
				# 		'ship_name' : vm.ship.ship_name,
				# 		'voy_no'    : vm.voyage_no,
				# 		'check'     : mode,
				# 		'client'    : client_name,
				# 		'invoice_dt': str(x.invoice_date),
				# 		'vm_name'   : vm.voyage_manager.vm_name,
				# 		'due_date'  : str(due_date),
				# 		'status'    : x.payment_status,
				# 		})
				# else:
				# 	notification = '0'

			if td.payment_status=="paid":
				stats 	= 'fa-thumbs-o-up'
				color  	= 'green'
			elif td.payment_status==None:
				stats 	= 'fa-thumbs-o-down'
				color  	= 'red'
			elif td.payment_status=="cancel":
				stats 	= 'fa-times-circle'
				color  	= 'red'
				display = 'none'
			else:
				stats 	= 'fa-thumbs-o-down'
				color  	= 'red'
				display = ''

			if td.active=='1' or td.payment_status=="paid":
				hidden = 'none'
			else:
				hidden = ''

			if td.payment_status=='paid' and td.payment_status!="cancel":
				bill 				= '1'
				status 				= 'fa-thumbs-o-up'
				paid_huwa_ki_nahi   = 'none'
				send_mail 	   		= ''
			elif td.payment_status!='paid' and td.payment_status=="cancel":
				bill 				= '1'
				status 				= 'fa-times-circle'
				paid_huwa_ki_nahi   = 'none'
				send_mail 	   		= ''
			else:
				bill  				= '0'
				status 				= ''
				paid_huwa_ki_nahi   = ''
				send_mail 	   		= 'fa fa-envelope'

			if td.cancel_invoice==0:
				check_cancel = 0
			else:
				check_cancel = 1

			if td.active=='1' or td.payment_status=="paid" or td.payment_status=="cancel":
				hidden = 'none'
			else:
				hidden = ''

			if td.payment_status=='paid' and td.payment_status!="cancel":
				bill 				= '1'
				status 				= 'fa-thumbs-o-up'
				paid_huwa_ki_nahi   = 'none'
				send_mail 	   		= ''
				display_paid 		= 'none'
			elif td.payment_status!='paid' and td.payment_status=="cancel":
				bill   				= '1'
				status 				= 'fa-times-circle'
				paid_huwa_ki_nahi   = 'none'
				send_mail 	   		= ''
				display_paid 		= ''
			else:
				bill   				= '0'
				status 				= ''
				paid_huwa_ki_nahi   = 'none'
				send_mail 	   		= 'fa fa-envelope'
				display_paid 		= 'none'
			if td.cancel_invoice==0:
				check_cancel = 0
			else:
				check_cancel = 1


			date = td.invoice_date
			verify_hoga_due_date_ka=models.due_date_details.objects.filter(invoice_id=td.id).order_by('-due_date').first()
			if client_name=='Shell':
				if td.received_date==None:
					ch_due_date = td.invoice_date + timedelta(days=60)
					# check_hoga_due_date_k_liye 	= models.Invoice.objects.filter(id=td.id).first()
					try:
						compare_due_date 		= verify_hoga_due_date_ka.due_date
						check_compare_due_date 	= compare_due_date

						if check_compare_due_date < today:
						  	compare_status = 'fa-check-circle'
						  	compare_color  = 'red'
						  	#send_mail      = 'fa fa-envelope'
						  	compare_id 	   = check_hoga_due_date_k_liye.id
						else:
							compare_status = 'fa-times-circle'
							compare_color  = 'green'
							#send_mail 	   = 'fa fa-envelope'
							compare_id 	   = check_hoga_due_date_k_liye.id
					except:
						compare_status = ''
				else:
					date1  		 = date + timedelta(days=60)
					invoice_date = date1.date()
					ch_due_date  = td.invoice_date + timedelta(days=60)
			else:
				if td.received_date!=None:
					ch_due_date = ''
		 		else:
					date1  		 = date + timedelta(days=30)
					invoice_date = date1.date()
					ch_due_date  = td.invoice_date + timedelta(days=30)
					# check_hoga_due_date_k_liye 	= models.Invoice.objects.filter(id=td.id).first()
					try:
						compare_due_date 		= verify_hoga_due_date_ka.due_date
						check_compare_due_date 	= compare_due_date

						if check_compare_due_date < today:
						  	compare_status = 'fa-check-circle'
						  	compare_color  = 'red'
						  	#send_mail      = 'fa fa-envelope'
						  	compare_id 	   = check_hoga_due_date_k_liye.id
						else:
							compare_status = 'fa-times-circle'
							compare_color  = 'green'
							#send_mail 	   = 'fa fa-envelope'
							compare_id 	   = check_hoga_due_date_k_liye.id
					except:
						compare_status = ''

			try:
				static_folder = td.pdf_path.split("/pdf/")
				path 		  = static_folder[1]
			except:
				pass
			ship       = td.voyage.ship.ship_name
			voy_no     = td.voyage_no
			vesselname = 'Ship Name  : '+str(ship) +',    Voyage No  :  ' +str(voy_no)
			track_array.append({
			'invoice_amount'    : total_price,
			'vessel' 		    : vesselname,
			'status'		    : td.status,
			'invoice_no'        : td.invoice_no,
			'invoice_date'      : format_invoice_date,#str(td.invoice_date.date()),
			'voyage_id'		    : td.voyage.id,
			'vm_name' 		    : vm.vm_name,
			'ship_name'         : td.voyage.ship.ship_name,
			'voyage_no'		    : td.voyage_no,
			'client_name'       : vm.client.client_name,
			'num_word'          : num2words(td.invoice_amount),
			'disch_port'        : str(max_disch_port),
			'disch_date'        : str(etd_disch_date),
			'check' 		    : stats,
			'color'			    : color,
			'rec_date'		    : (format_rec_date),
			'notification' 	    : notification,
			#'bill' 			    : bill,
			'due_date' 		    : str(ch_due_date),
			'display'    	    : display,
			'cancel_invoice'    : check_cancel,
			'id' 			    : td.id,
			'invoice_amount'    : int(td.invoice_amount),
			'dollar_rec' 	    : td.dollar_received,
			'rupee_received'    : td.rupees_received,
			'dollar' 	        : td.dollars,
			'compare_status'    : compare_status,
			'compare_color'     : compare_color,
			'due_date_id'       : compare_id,
			'send_mail' 	    : send_mail,
			'mail' 			    : td.mail,
			'today'			    : str(today),
			'paid_huwa_ki_nahi' : paid_huwa_ki_nahi,
			'location'          : '/static/pdf/'+path,
			'hidden'			: hidden,
			'old_invoice'       : td.old_invoice_remark,
			's_no'				: s_no,
			'tag' 				: stats,
			'color'				: color,
	 		})
			s_no+=1


		my_dir 	 = os.path.dirname(__file__)
		location = (my_dir+'/Tracker_Export/TRACKER-EXPORT.xlsx')

		context={
		'track_array' 	 : track_array,
		'alert_array' 	 : alert_array,
		'location' 		 : location
		}
		#print("--- %s seconds ---" % (time.time() - start_time))
		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')

def invoice_export(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= (my_dir+'/Tracker_Export/TRACKER-EXPORT.xlsx')
	filename 	   					= my_dir+'/Tracker_Export/TRACKER-EXPORT.xlsx' #Select your file here.
	download_name  					= "TRACKER-EXPORT.xlsx.xlsx"
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response

def update_invoice_details(request):
	if check_user_type.check_valid(request.user):
		user 	   		= models.Users.objects.filter(user=request.user)[0]		
		user_type  		= user.user_type
		address 		= request.GET['address']
		voy_id  		= json.loads(request.GET['voy_id'])[0]
		term  			= json.loads(request.GET['term'])
		action 			= request.GET['action']
		rec_date 		= None
		details 		= json.loads(request.GET['details'])
		get_invoice_id  = json.loads(request.GET['get_invoice_id'])[0]
		cancel 			= request.GET['cancel']

		if cancel==1:
			check_cancel = models.Invoice.objects.filter(id=get_invoice_id,cancel_invoice=0).count()
			if check_cancel>0:
				return HttpResponse(json.dumps('Check'))
			else:
				change_cancel = models.Invoice.objects.filter(id=get_invoice_id,cancel_invoice=1).first()
				change_cancel.cancel_invoice = 0
				change_cancel.payment_status = None
				change_cancel.received_date  = None
				change_cancel.save()
				
		
		
		
		invoice = models.Invoice.objects.filter(id=get_invoice_id).first()
		if action=="0":			
			print '---'
		elif action=="2":
			invoice.payment_status  = None
			invoice.received_date   = None
			invoice.dollar_received = None
			invoice.rupees_received = None
			invoice.remark 			= None			
			invoice.save()
			
		# for i in invoice:
		if invoice:
			models.invoice_details.objects.filter(invoice=get_invoice_id).delete()
			# invoice.delete()
		for dc in details:
			invoice_id    = models.Invoice.objects.filter(voyage_id=voy_id).first()
			proj_name     = dc['text']
			unit_cost     = dc['unit_cost']
			qty 	      = dc['qty']
			total_cost    = dc['total_cost']
			status        = json.loads(request.GET['status'])[0]
			update_invoice_detail = models.invoice_details()
			update_invoice_detail.description = proj_name
			update_invoice_detail.unit_cost   = unit_cost
			update_invoice_detail.quantity    = qty
			update_invoice_detail.price 	  = total_cost
			update_invoice_detail.term 	   	  = term
			update_invoice_detail.invoice_id  = get_invoice_id
			update_invoice_detail.save()

		voy_id  				= json.loads(request.GET['voy_id'])[0]
		voy_details 			= models.Voyage.objects.filter(id=voy_id).first()
		client_details 			= models.Client.objects.filter(id=voy_details.ship.pool.client.id).first()
		client_details.address 	= str(address)
		client_details.save()
		##################################################################################################
		invoice_address 				= models.Invoice.objects.filter(id=get_invoice_id).first()
		invoice_address.client_address 	= str(address)
		if cancel==1:
			print '____________huhuhu'
			invoice_address.received_date  = None
		else:
			if rec_date!='NaN-aN-aN':
				invoice_address.received_date    = rec_date
			else:
				invoice_address.received_date  = None		
		#print '______',term
		# if term!=None:
		invoice_address.old_invoice_remark = str(term)
		invoice_address.save()
		##################################################################################################
		invoice_pool    		= models.invoice_pool.objects.filter(id=invoice_address.pool_id).first()
		invoice_pool.address 	= str(address)
		invoice_pool.save()

		#########################################################################################################
		invoice_pool    		= models.pool_address_ship.objects.filter(pool=invoice_address.pool_id,ship_id=voy_details.ship.id).first()
		invoice_pool.address 	= str(address)
		invoice_pool.save()
		#########################################################################################################

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_status_paid_unpaid(request):
	if check_user_type.check_valid(request.user):
		user 		   		 = models.Users.objects.filter(user=request.user)[0]
		user_type 	   		 = user.user_type
		status 	   	   		 = request.GET['check_id_invoice']
		#invoice_id 		 = request.GET['invoice_id']
		split_date   		 = request.GET['rec_date'].split('/')
		try:
			day   = split_date[0]
			month = split_date[1]
			year  = split_date[2]
			date  = year+'-'+day+'-'+month
		except:
			date  = request.GET['rec_date']

		voyage_id 	   		 = request.GET['voy_id']
		check_cancel_invoice = models.Invoice.objects.filter(voyage_id=voyage_id).first()
		check_status   		 = check_cancel_invoice.cancel_invoice
		try:
			act_amount  = json.loads(request.GET['act_amt'])
			rec_amount 	= json.loads(request.GET['rec_amt'])
		except:
			pass
		cancel_invoice 	 = json.loads(request.GET['cancel_invoice'])
		remark 	   	   	 = request.GET['remark']
		save_invoice   	 = models.Invoice.objects.filter(voyage_id=voyage_id,id=status).first()
		invoice_date   	 = (save_invoice.invoice_date).strftime("%Y-%m-%d")
		print '_______',act_amount,'_______',rec_amount
		# check_if_cancel  = models.Invoice.objects.filter(voyage_id=voyage_id,cancel_invoice=0,invoice_date__gt=invoice_date).count()
		# if check_if_cancel>0:
		# 	return HttpResponse(json.dumps('check'))
		#print '__________',invoice_date,'_________',date
		if date!='':
			if invoice_date > date:
				return HttpResponse(json.dumps('check'))
			else:
				save_invoice.check 	= status
		else:
			save_invoice.check 		= status
		if cancel_invoice!=1:
			save_invoice.received_date 			= date
			save_invoice.dollar_received		= act_amount
			convert_indian_amount 				= USD_to_INR(act_amount)
			save_invoice.rupees_received 		= rec_amount#convert_indian_amount
			save_invoice.cancel_invoice 	    = cancel_invoice
			save_invoice.dollars 				= USD_to_INR(1)
			save_invoice.remark 				= remark
			save_invoice.payment_status 		= 'paid'
			save_invoice.save()
		else:
			save_invoice.received_date  		= None#datetime.now().date()
			save_invoice.actual_amount_received	= None
			save_invoice.received_amount 		= None
			save_invoice.cancel_invoice 	    = cancel_invoice
			save_invoice.remark 				= remark
			save_invoice.payment_status 		= 'cancel'
			save_invoice.save()
			update_cancel_invoice = models.invoice_details.objects.filter(invoice_id=request.GET['check_id_invoice']).first()
			update_cancel_invoice.cancel_invoice = cancel_invoice
			update_cancel_invoice.save()
			return HttpResponse(json.dumps('cancel'))


		###################################=- ONLINE DUR -=############################################
		voy_details 			= models.Voyage.objects.filter(id=voyage_id).first()
		client_id   			= voy_details.voyage_manager.client.id
		daily_update_rate 		= models.client_pricing.objects.filter(client_id=client_id).first()
		daily_update_rate.rate 	= USD_to_INR(1)
		daily_update_rate.save()
		################################################################################################
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def view_invoice(request):
	if check_user_type.check_valid(request.user):
		user 			= models.Users.objects.filter(user=request.user)[0]
		user_type 		= user.user_type
		voyage_id  		= json.loads(request.GET['voyage_id'])
		client_details  = models.Invoice.objects.filter(voyage_id=voyage_id)
		voyage_details  = models.Voyage.objects.filter(id=voyage_id).first()
		vm_name		    = voyage_details.voyage_manager.vm_name
		cl_name		    = voyage_details.voyage_manager.client.client_name
		cl_id		    = voyage_details.voyage_manager.client.id
		price_details   = models.client_pricing.objects.filter(client_id=cl_id)
		try:
			price = price_details[0].price
		except:
			price = 0.0
		ship_name       = voyage_details.ship.ship_name
		voyage_no 	    = voyage_details.voyage_no
		ir_details      = models.InitialReport.objects.filter(voyage=voyage).order_by('-etd_discharge_port').exclude(etd_discharge_port=None)
		max_disch_port  = ir_details[0].discharging_port
		etd_disch_date  = ir_details[0].etd_discharge_port
		cl_array  	    = []
		invoice_array 	= []
		total_price 	= 0.0
		term 			= ''
		for cl in client_details:
			voy 			= models.Voyage.objects.filter(id=request.GET['voyage_id']).first()
			invoice_details = models.invoice_details.objects.filter(invoice_id=cl.id)
			s_sm = 0
			for pl in invoice_details:
				s_sm +=(pl.unit_cost*pl.quantity)
				if s_sm:
					total_price = s_sm
				else:
					total_price = ''
				term = pl.term
				invoice_array.append({
					'description' : pl.description,
					'unit_cost'   : pl.unit_cost,
					'quantity' 	  : pl.quantity,
					'price' 	  : pl.price,
					'term' 		  : pl.term,

					})

			client_address  = voy.ship.pool.client.address
			if cl_name=='Teekay':
				name= 'TK'
			else:
				name = cl_name
			cl_array.append({
				'client_address' : client_address,
				'invoice_no'     : cl.invoice_no,
				'vm_name' 		 : vm_name,
				'ship_name'      : ship_name,
				'voyage_no' 	 : voyage_no,
				'max_disch_port' : max_disch_port,
				'etd_disch_date' : etd_disch_date,
				'proj_id'		 : cl.proj_id,
				'proj_name'      : cl.proj_name,
				'proj_type' 	 : cl.proj_type,
				'heading'        : cl.proj_id,
				'invoice_date'   : cl.invoice_date,
				'price' 		 : price,
				'due_date'       : cl.invoice_date + timedelta(days=30),
				'num_word'       : num2words(price),
	 			})

			context={
			'cl_array' 		: cl_array,
			'invoice_array' : invoice_array,
			'total_price'   : total_price,
			'term'    		: term,
			}
		return render_to_response("view_invoice.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')


def printing_invoice(request):
	if check_user_type.check_valid(request.user):
		user 	   		= models.Users.objects.filter(user=request.user)[0]
		user_type  		= user.user_type
		voyage_id  		= json.loads(request.GET['voyage_id'])
		status          = (request.GET['status'])		
		client_details  = models.Invoice.objects.filter(voyage_id=voyage_id,cancel_invoice=status)
		voyage_details  = models.Voyage.objects.filter(id=voyage_id).first()
		vm_name		    = voyage_details.voyage_manager.vm_name
		cl_name		    = voyage_details.voyage_manager.client.client_name
		cl_id		    = voyage_details.voyage_manager.client.id
		price_details   = models.client_pricing.objects.filter(client_id=cl_id)
		vg 				= models.Invoice.objects.filter(voyage_id=voyage_id).first()
		try:
			price = price_details[0].price
		except:
			price = 0.0
		ship_name       = voyage_details.ship.ship_name
		voyage_no 	    = vg.voyage_no #voyage_details.voyage_no
		ir_details      = models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('-etd_discharge_port').exclude(etd_discharge_port=None)
		max_disch_port  = ir_details[0].discharging_port
		etd_disch_date  = ir_details[0].etd_discharge_port
		cl_array  	    = []
		invoice_array 	= []
		total_price 	= 0.0
		term 			= ''
		for cl in client_details:
			check_id = cl.id
			check_invoice_cancel = models.Invoice.objects.filter(id=check_id).first()
			cancel_invoice_hai   = check_invoice_cancel.cancel_invoice
			voy 				 = models.Voyage.objects.filter(id=voyage_id).first()
			invoice_details 	 = models.invoice_details.objects.filter(invoice_id=cl.id)
			s_sm = 0
			for pl in invoice_details:
				s_sm +=(pl.unit_cost*pl.quantity)
				if s_sm:
					total_price = s_sm
				else:
					total_price = ''
				term = pl.term

				invoice_array.append({
					'description' : pl.description,
					'unit_cost'   : pl.unit_cost,
					'quantity' 	  : pl.quantity,
					'price' 	  : pl.price,
					'term' 		  : pl.term,
					})

			img = '1.png'
			client_address  = voy.ship.pool.client.address
			try:
				if cl_name=='Shell':
					format_due_date = cl.invoice_date + timedelta(days=60)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
				else:
					format_due_date = cl.invoice_date + timedelta(days=30)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
			except:
				due_date = ''

			cl_array.append({
				'client_address' : client_address,
				'invoice_no'     : cl.invoice_no,
				'vm_name' 		 : vm_name,
				'ship_name'      : ship_name,
				'voyage_no' 	 : voyage_no,
				'max_disch_port' : max_disch_port,
				'etd_disch_date' : etd_disch_date,
				'proj_id'		 : cl.proj_id,
				'proj_name'      : cl.proj_name,
				'proj_type' 	 : cl.proj_type,
				'heading'        : cl.proj_id,
				'invoice_date'   : cl.invoice_date,
				'price' 		 : price,
				#'due_date'       : due_date,
				'num_word'       : num2words(total_price),
	 			})
			print '______',due_date#
			context={
			'cl_array' 		: cl_array,
			'invoice_array' : invoice_array,
			'total_price'   : total_price,
			'term'    		: term,
			'status'        : status,
			'img'  			: img,
			'due_date'		: due_date,
			}

		return render_to_response("printing_invoice.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def USD_to_INR(USD):
	is_latest = False
	exchange_rate = 1
	# if not is_latest:
	# 	r 				= requests.get('http://www.xe.com/currencyconverter/convert/?Amount=1&From=USD&To=INR',headers={'User-agent': 'Mozilla/5.0 (Windows NT 6.2; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/37.0.2062.120 Safari/537.36'})
	# 	soup 			= BeautifulSoup(r.content,"lxml")
	# 	price_tag 		= soup.find("table",{"class":"ucc-result-table"}).find('td',{'class':'rightCol'})
	# 	exchange_rate 	= Decimal(re.findall("\d+\.\d+",price_tag.text)[0])
	convert 		= (USD * 1)
	return convert

def get_due_date_details(request):
	if check_user_type.check_valid(request.user):
		due_date_id   = request.GET['id']
		check_details = models.due_date_details.objects.filter(invoice_id=due_date_id)
		check_voyage  = models.Invoice.objects.filter(id=due_date_id).first()
		voyage_detail = models.Voyage.objects.filter(id=check_voyage.voyage_id).first()
		client_name   = voyage_detail.voyage_manager.client.client_name
		vm_name 	  = voyage_detail.voyage_manager.vm_name
		voyage_no 	  = voyage_detail.voyage_no
		ship_name     = voyage_detail.ship.ship_name
		invoice_date  = check_voyage.invoice_date.date()
		due_array  	  = []
		for x in check_details:
			try:
				due_date_format     = x.due_date.strftime("%m/%d/%Y")
				invoice_date_format = invoice_date.strftime("%m/%d/%Y")
			except:
			 	due_date_format		= ''
				invoice_date_format = ''
			due_array.append({
				'due_date'  	: str(due_date_format),
				'vm_name'		: vm_name,
				'voyage_no' 	: voyage_no,
				'ship_name' 	: ship_name,
				'invoice_date' 	: str(invoice_date_format),
				'client_name'   : client_name,
				'id' 			: x.id,
				'invoice_no'    : check_voyage.invoice_no,
				'invoice_id'    : check_voyage.id,
				})

		return HttpResponse(json.dumps(due_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_extend_date(request):
	if check_user_type.check_valid(request.user):
		get_id 		= request.GET['id']
		split_date 	= request.GET['get_date'].split('-')
		invoice_id 	= request.GET['invoice_id']
		year  	 	= split_date[0]
		month 	 	= split_date[1]
		day   	 	= split_date[2]
		get_date 	= year+'-'+month+'-'+day
		chk = models.due_date_details.objects.filter(invoice_id=invoice_id,due_date__gte=get_date).order_by('-due_date').count()
		if chk>1:
			return HttpResponse(json.dumps("never"))
		chk1 = models.due_date_details.objects.filter(invoice_id=invoice_id,due_date=get_date).order_by('-due_date').count()
		if chk1>1:
			return HttpResponse(json.dumps("same"))
		########################################################################################################################
		new_due_date_extend 	       = models.due_date_details()
		new_due_date_extend.due_date   = get_date
		new_due_date_extend.invoice_id = invoice_id
		new_due_date_extend.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def send_mail_for_due_date(request):
	if check_user_type.check_valid(request.user):
		import smtplib
		import pprint
		from email.mime.multipart import MIMEMultipart
		from email.mime.text import MIMEText
		from django.core.mail import EmailMultiAlternatives
		from shutil import copyfile
		getID 			= json.loads(request.POST['id'])
		invoice_details = models.Invoice.objects.filter(id=getID)
		mail_array      = []

		for i in invoice_details:
			voyage 		 	  = models.Voyage.objects.filter(id=i.voyage_id).first()
			ir_details   	  = models.InitialReport.objects.filter(voyage_id=i.voyage_id).order_by('-etd_discharge_port').first()
			max_due_date 	  = models.due_date_details.objects.filter(invoice_id=getID).order_by('-due_date').first()
			pool_details 	  = models.pool_address_ship.objects.filter(client_id=voyage.voyage_manager.client.id,address=i.client_address).first()
			i.mail  	 	  = pool_details.email
			i.save()
			client  		  = voyage.voyage_manager.client.client_name
			vessel_invoice_no = i.invoice_no.replace('/', '_')
			text 			  = voyage.ship.ship_name+"_"+voyage.voyage_no+"_"+vessel_invoice_no+".pdf"
			destination 	  = '/var/www/html/heatbank/hb/static/pdf/'+client+"/"+text
			dst         	  = '/var/www/html/pdf/'+client+"/"+text
			doc 			  = SimpleDocTemplate(destination, pagesize=A4, rightMargin=30,leftMargin=30, topMargin=30,bottomMargin=18)
			doc.pagesize 	  = landscape(A4)
			elements 		  = []
			i.pdf_path 		  = destination
			i.save()
			#########################################################################################################################
			#check karna hai ki kitne bar mail send kiya hai
			today 	     	   = datetime.now().date()
			update_send_detail = models.due_date_details()
			update_send_detail.due_date   = max_due_date.due_date + timedelta(days=7)
			update_send_detail.invoice_id = getID
			update_send_detail.send_date  = today
			update_send_detail.save()
			#########################################################################################################################
			# data = [
			# ["Invoice No","Vessel","Voy No","PIC","Disch.Port"],
			# [ i.invoice_no,voyage.ship.ship_name,voyage.voyage_no,voyage.voyage_manager.vm_name,ir_details.discharging_port ]
			# ]
			# #TODO: Get this line right instead of just copying it from the docs
			# style = TableStyle([('ALIGN',(1,1),(-2,-2),'RIGHT'),
			#                        ('TEXTCOLOR',(1,1),(-2,-2),colors.red),
			#                        ('VALIGN',(0,0),(0,-1),'TOP'),
			#                        ('TEXTCOLOR',(0,0),(0,-1),colors.blue),
			#                        ('ALIGN',(0,-1),(-1,-1),'CENTER'),
			#                        ('VALIGN',(0,-1),(-1,-1),'MIDDLE'),
			#                        ('TEXTCOLOR',(0,-1),(-1,-1),colors.green),
			#                        ('INNERGRID', (0,0), (-1,-1), 0.25, colors.black),
			#                        ('BOX', (0,0), (-1,-1), 0.25, colors.black),
			#                        ])

			# #Configure style and word wrap
			# s = getSampleStyleSheet()
			# s = s["BodyText"]
			# s.wordWrap = 'CJK'
			# data2 = [[Paragraph(cell, s) for cell in row] for row in data]
			# t=Table(data2)
			# t.setStyle(style)

			# #Send the data and build the file
			# elements.append(t)
			# doc.build(elements)

			text_content = 'This is an important message.'
			html_content = 'Good day,<br><br><font size="1.2em">Please find attached invoices on account of cargo heating services, rendered on following voyages for the month of June- 2016.</font><br><br><table style="border-collapse: collapse;border:1px solid black;" border="1"><thead><tr><th>Invoice No</th><th>Invoice Date</th><th>Vessel</th><th>Voy.No</th><th>PIC.</th><th>Disch.Port</th><th>Disch.Date</th></tr></thead><tbody><tr></tr></tbody></table>'

			mailsubject  = 'INVOICE: AUTO-GENERATED ALERT'
			msg 		 = EmailMultiAlternatives(mailsubject, text_content, 'account@bwesglobal.com',[mailto])
			msg.attach_alternative(html_content, "text/html")
			msg.attach_file(destination)
			#msg.send()
			shutil.copy2(destination, dst)

			mail_array.append({
				'invoice_date' : str(i.invoice_date),
				'invoice_no'   : i.invoice_no,
				'ship_name'    : voyage.ship.ship_name,
				'voyage_no'    : voyage.voyage_no,
				'vm_manager'   : voyage.voyage_manager.vm_name,
				'disch_port'   : ir_details.discharging_port,
				'disch_date'   : str(ir_details.etd_discharge_port),
				'client_name'  : voyage.voyage_manager.client.client_name,
				'invoice_amt'  : i.invoice_amount,
				'due_date' 	   : str(max_due_date.due_date),
				'email' 	   : pool_details.email,
				})

		return HttpResponse(json.dumps(mail_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

def due_date_log(request):
	if check_user_type.check_valid(request.user):
		getID 	    = json.loads(request.GET['id'])
		list_array  = []
		due_details = models.due_date_details.objects.filter(invoice_id=getID)
		s_no        = 1
		for x in due_details:
			invoice_details      = models.Invoice.objects.filter(id=x.invoice_id).first()
			voyage 			     = models.Voyage.objects.filter(id=invoice_details.voyage_id).first()
			ship_name 	         = voyage.ship.ship_name
			voyage_no            = voyage.voyage_no
			due_date             = x.due_date
			invoice_no           = invoice_details.invoice_no
			client 			     = voyage.voyage_manager.client.client_name
			vm_name 		     = voyage.voyage_manager.vm_name
			invoice_date         = invoice_details.invoice_date
			due_date_format  	 = due_date.strftime("%d-%b-%Y")
			invoice_date_format  = invoice_date.strftime("%m/%d/%Y")
			try:
				remainder_date_format = x.send_date.strftime("%m/%d/%Y")
			except:
				remainder_date_format = ''
			list_array.append({
				'ship_name'  	 : ship_name,
				'voyage_no'  	 : voyage_no,
				'due_date'   	 : str(due_date_format),
				'invoice_no' 	 : invoice_no,
				'client'     	 : client,
				'vm_name'    	 : vm_name,
				'invoice_date' 	 : str(invoice_date_format),
				's_no'			 : s_no,
				'sent_date' 	 : str(remainder_date_format),
				})
			s_no+=1

		return HttpResponse(json.dumps(list_array))
	else:
		return HttpResponseRedirect('/hb/user_login')


@csrf_exempt
def convert_html_to_pdf(request):
	if check_user_type.check_valid(request.user):
		user 		    = models.Users.objects.filter(user=request.user)[0]
		user_type 	    = user.user_type
		getID 		    = json.loads(request.POST['invoice_id'])[0]
		table 		    = request.POST['table']
		voyage_details  = models.Invoice.objects.filter(id=getID).first()
		check_pdf 		= models.Invoice.objects.filter(voyage_id=voyage_details.voyage_id).first()
		if check_pdf.pdf_path!=None:
			return HttpResponse(json.dumps('same'))

		voyage 		    = models.Voyage.objects.filter(id=voyage_details.voyage_id).first()
		client_name     = voyage.voyage_manager.client.client_name
		invoice_no      = voyage_details.invoice_no
		ship_name 	    = voyage.ship.ship_name
		voyage_no 	    = voyage.voyage_no
		remove_splash_invoice_no = voyage_details.invoice_no.replace('/', '_')
		space_splash_ship_name   = ship_name.replace(' ', '_')
		extension_in_html 		 = space_splash_ship_name+"_"+voyage.voyage_no+"_"+remove_splash_invoice_no+".html"
		extension_in_pdf  		 = space_splash_ship_name+"_"+voyage.voyage_no+"_"+remove_splash_invoice_no+".pdf"
		Html_file = open("/var/www/html/heatbank/hb/static/pdf/"+extension_in_html,"w")
		Html_file.write(table)
		Html_file.close()
		html = "/var/www/html/heatbank/hb/static/pdf/"+extension_in_html
		pdf  = "/var/www/html/heatbank/hb/static/pdf/"+extension_in_pdf
		pdfkit.from_file([html], pdf)
		voyage_details.pdf_path = pdf
		voyage_details.save()
		return HttpResponse(json.dumps('done'))

	else:
	 	return HttpResponseRedirect('/hb/user_login')


def master_details_for_generating_n_unsend(request):
	if check_user_type.check_valid(request.user):
		user 	  	= models.Users.objects.filter(user=request.user)[0]
		user_type 	= user.user_type
		client_list = models.Client.objects.all().order_by('id')
		client_arr  = []
		for cl in client_list:
			client_arr.append({
				'id'  : cl.id,
				'client_name' : cl.client_name
				})
		return render_to_response("check_generating_invoice_and_send_mail.html",{'client_arr' : client_arr })
	else:
	 	return HttpResponseRedirect('/hb/user_login')

def invoice_pool_selecthandler(request):
	if check_user_type.check_valid(request.user):
		getID 		 = json.loads(request.GET['id'])
		pool_details = models.invoice_pool.objects.filter(client_id=getID)
		pool_array   = []
		for pl in pool_details:
			pool_array.append({
				'id' 		: pl.id,
				'pool_name' : pl.invoice_pool,
				'address'   : pl.address
				})
		return HttpResponse(json.dumps(pool_array))
	else:
	 	return HttpResponseRedirect('/hb/user_login')

def master_list_pool(request):
	if check_user_type.check_valid(request.user):
		user 	  		= models.Users.objects.filter(user=request.user)[0]
		user_type 		= user.user_type
		client_id 		= json.loads(request.GET['id'])
		poolID 			= json.loads(request.GET['pool'])
		invoice_array   = []

		if poolID!= 'All':
			invoice_details = models.Invoice.objects.filter(pool_id=poolID,status='generated',received_date=None).exclude(payment_status='paid')
		else:
			invoice_details = models.Invoice.objects.filter(status='generated',client_id=client_id,received_date=None).exclude(payment_status='paid')

		s_no = 1
		for i in invoice_details:
			voyage        = models.Voyage.objects.filter(id=i.voyage_id).first()
			ir_details    = models.InitialReport.objects.filter(voyage_id=i.voyage_id).order_by('-etd_discharge_port').first()
			due_detail    = models.due_date_details.objects.filter(invoice_id=i.id).order_by('-due_date').first()
			today 	      = datetime.now().date()
			invoice_date  = (i.invoice_date).date()
			if voyage.voyage_manager.client.client_name== 'Shell':
				due_date  		= invoice_date + timedelta(days=60)
				due_date_format = due_date.strftime("%m/%d/%Y")
			else:
				due_date  		= invoice_date + timedelta(days=30)
				due_date_format = due_date.strftime("%m/%d/%Y")

			invoice_date_format   = i.invoice_date.strftime("%m/%d/%Y")
			disch_date_format     = ir_details.etd_discharge_port.strftime("%m/%d/%Y")
			try:
				extended_date_format  = due_detail.due_date.strftime("%m/%d/%Y")
			except:
				extended_date_format = ''

			amount_details  = models.invoice_details.objects.filter(invoice_id=i.id)
			sum_amt         = 0
			total_amount    = 0
			for r in amount_details:
				sum_amt+=r.price
			total_amount = sum_amt

			invoice_array.append({
				'id'   			  : i.id,
				'invoice_no'   	  : i.invoice_no,
				'invoice_date' 	  : str(invoice_date_format),
				'vessel_name'  	  : voyage.ship.ship_name,
				'voyage_no'    	  : voyage.voyage_no,
				'vm_name'		  : voyage.voyage_manager.vm_name,
				'client_name'     : voyage.voyage_manager.client.client_name,
				'disch_port'      : ir_details.discharging_port,
				'disch_date' 	  : str(disch_date_format),
				'invoice_amount'  : total_amount,#i.invoice_amount,
				'dollars_rece'    : i.dollar_received,
				'rupees_received' : i.rupees_received,
				'due_date'   	  : str(due_date_format),
				'extended_date'   : str(extended_date_format),
				's_no'			  : s_no,
				'voyage_id'       : i.voyage_id,
			})
			s_no+=1
		context={
		'invoice_array' : invoice_array,
		}

		return HttpResponse(json.dumps(invoice_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def send_details_with_attach(request):
	if check_user_type.check_valid(request.user):
		get_selected_ID = json.loads(request.POST['getID'])
		attach_array    = []
		del_det = models.daily_log.objects.all().delete()
		for x in get_selected_ID:
			getID = x
			if getID:
				invoice_details = models.Invoice.objects.filter(id=getID)
				for i in invoice_details:
					log_details   = models.daily_log()
					log_details.selected_id 	= getID
					log_details.voyage_id 		= i.voyage.id
					log_details.invoice_amount 	= i.invoice_amount
					log_details.invoice_no  	= i.invoice_no
					log_details.mail   			= i.pool.email
					log_details.mail_cc 		= i.pool.email_cc
					log_details.client 			= i.voyage.voyage_manager.client.client_name
					log_details.vessel_name     = i.voyage.ship.ship_name
					log_details.voy_no 			= i.voyage.voyage_no
					log_details.pdf_path      	= i.pdf_path
					log_details.invoice_date    = i.invoice_date
					log_details.today 			= i.invoice_date + timedelta(days=i.id)
					log_details.save()
					mail_details  = models.pool_address_ship.objects.filter(ship_id=i.voyage.ship.id).first()
					email 		  = mail_details.email
					email_cc 	  = mail_details.email_cc
	 				static_folder = i.pdf_path.split("/pdf/")
					path 		  = static_folder[1]
					attach_array.append({
						'id' 		 : i.id,
						'invoice_no' : i.invoice_no,
						'ship_name'  : i.voyage.ship.ship_name,
						'voyage_no'  : i.voyage.voyage_no,
						'pdf_path'   : path,
						'location'   : '/static/pdf/'+path,
						'email'		 : email,
						'email_cc'	 : email_cc,
						'client_name': i.voyage.voyage_manager.client.client_name
						})

		return HttpResponse(json.dumps(attach_array))
	else:
		return HttpResponseRedirect('/hb/user_login')



def send_karna_hai(request):
	if check_user_type.check_valid(request.user):
		client   	= request.GET['client']
		log_details = models.daily_log.objects.filter(client=client).order_by('-today').order_by('invoice_no')
		log_array   = []
		for log in log_details:
			voyage_det 	  = models.Invoice.objects.filter(id=log.selected_id).first()
			ir_det 		  = models.InitialReport.objects.filter(voyage_id=log.voyage_id).exclude(etd_discharge_port=None).exclude(discharging_port=None).order_by('-etd_discharge_port').first()
			disch_date 	  = ir_det.etd_discharge_port.strftime("%m/%d/%Y")
			disch_port    = ir_det.discharging_port
			invoice_date  = voyage_det.invoice_date.strftime("%m/%d/%Y")
			voyage 		  = models.Voyage.objects.filter(id=log.voyage_id).first()
			static_folder = log.pdf_path.split("/pdf/")
			path 		  = static_folder[1]
			client_name   = voyage.voyage_manager.client.client_name
			log_array.append({
				'vessel_name'  : log.vessel_name,
				'voy_no' 	   : log.voy_no,
				'invoice_no'   : voyage_det.invoice_no,
				'disch_date'   : disch_date,
				'disch_port'   : disch_port,
				'invoice_date' : invoice_date,
				'pdf_path'     : path,
				'to' 		   : log.mail,
				'from' 		   : 'accounts@bwesglobal.com',
				'location'     : '/static/pdf/'+path,
				'vm_name'  	   : voyage.voyage_manager.vm_name,
				'mail_cc' 	   : log.mail_cc,
				})

		context = {
		'log_array' : log_array
		}

		return render_to_response("sending_mail_for_invoice.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def send_ho_gaya(request):
	if check_user_type.check_valid(request.user):
		import smtplib
		import pprint
		from email.mime.multipart import MIMEMultipart
		from email.mime.text import MIMEText
		from django.core.mail import EmailMultiAlternatives
		from email.MIMEImage import MIMEImage

		client 		   = json.loads(request.GET['client'])[0]
		details        = json.loads(request.GET['details'])
		sign 		   = json.loads(request.GET['sign'])
		to      	   = json.loads(request.GET['to'])
		mail_from      = json.loads(request.GET['from'])
		mail_cc 	   = json.loads(request.GET['cc'])
		log_details    = models.daily_log.objects.filter(client=client)
		bcc_email 	   = 'accountsbackup@bwesglobal.com'
		text_content   = 'This is an important message.'
		select_dir     = os.path.dirname(__file__)

		for x in log_details:
			vm_name    = x.voyage.voyage_manager.vm_name

		log 		   = request.GET['log']
		html_content   = 'Good day,<br><br><br>'+log+'<br><br><font size="3em">'+(details)+'</font><br><br><br>'+(sign)+''
		mailto 		   = to
		cc_email 	   = mail_cc
		mailsubject    = client+'/Blue Water/ Cargo Heating Service/ Invoices'
		msg 		   = EmailMultiAlternatives(mailsubject,text_content,'accounts@bwesglobal.com',[mailto],bcc=[bcc_email],cc=[cc_email])
		msg.attach_alternative(html_content, "text/html")

		# image_file = open(_image, 'rb')
		# msg_image = MIMEImage(image_file.read())
		# image_file.close()

		# msg_image.add_header('Content-ID', '<image1>')
		# msg.attach(msg_image)




		attach_details = models.daily_log.objects.filter(client=client)
		for x in attach_details:
			msg.attach_file(x.pdf_path)
		# check_mail   = models.daily_log.objects.filter(client=client).first()
		# already_mail = models.Invoice.objects.filter(voyage_id=check_mail.voyage_id).first()
		# if already_mail.mail=='sent':
		# 	return HttpResponse(json.dumps('never'))
		# else:
		msg.send()

		details  = models.daily_log.objects.filter(client=client)
		for x in details:
			voyage 						= models.Voyage.objects.filter(id=x.voyage_id).first()
			update_check  	  			= models.Invoice.objects.filter(voyage_id=x.voyage_id).first()
			update_check.mail 			= 'sent'
			update_check.sent_mail_date = datetime.now().date()
			update_check.mail_to 		= to
			update_check.mail_from 		= mail_from
			update_check.mail_cc 		= mail_cc
			update_check.save()

			# check_log = models.inbox_invoice_details.objects.filter(voyage_id=x.voyage_id).count()
			# if check_log>0:
			# 	inbox_details  = models.inbox_invoice_details.objects.filter(voyage_id=x.voyage_id).first()
			# else:
			inbox_details  = models.inbox_invoice_details()
			#inbox_details.selected_id 	 = update_check.id
			inbox_details.voyage_id 	 = x.voyage_id
			inbox_details.invoice_amount = x.invoice_amount
			inbox_details.invoice_no  	 = x.invoice_no
			inbox_details.mail 		 	 = to
			inbox_details.mail_from 	 = mail_from
			inbox_details.mail_cc 		 = mail_cc
			inbox_details.client 		 = voyage.voyage_manager.client.client_name
			inbox_details.vessel_name    = voyage.ship.ship_name
			inbox_details.voy_no 		 = voyage.voyage_no
			inbox_details.pdf_path       = x.pdf_path
			inbox_details.invoice_date   = x.invoice_date
			inbox_details.sent_mail_date = datetime.now().date()
			inbox_details.save()
		return HttpResponse(json.dumps('sent'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def welcome_invoice(request):
	if check_user_type.check_valid(request.user):
		print '______',request.user
		invoice_details = models.Invoice.objects.filter(cancel_invoice=0,received_date=None)
		alert_array     = []
		invoice_array   = []
		notification    = 0
		check_generate 	= 0
		check_pending 	= 0
		check_mail 		= 0
		check_paid 		= 0
		check_cancel 	= 0
		for x in invoice_details:
			voyage 		    = models.Voyage.objects.filter(id=x.voyage_id).first()
			client_name     = voyage.voyage_manager.client.client_name
			vessel_name     = voyage.ship.ship_name
			voyage_no       = voyage.voyage_no
			today 	     	= datetime.now().date()
			invoice_date 	= x.invoice_date.date()
			today  		 	= datetime.now().date()
			date   		 	= x.invoice_date
			due_date 		= ''

			if client_name!='Shell':
				date1  		 	= date + timedelta(days=30)
				invoice_date 	= date1.date()
				due_date 	 	= x.invoice_date + timedelta(days=30)
				check_due_date 	= due_date.date()
			else:
				date1  		 	= date + timedelta(days=60)
				invoice_date  	= date1.date()
				due_date 	  	= x.invoice_date + timedelta(days=60)
				check_due_date 	= due_date.date()

			if check_due_date < today:
				notification = '1'
				if x.payment_status==None:
					status = "Unpaid"
				else:
					status = ''
				alert_array.append({
					'ship_name' 	: vessel_name,
					'voyage_no' 	: voyage_no,
					'client'  		: voyage.voyage_manager.client.client_name,
					'vm'			: voyage.voyage_manager.vm_name,
					'invoice_date'  : x.invoice_date,
					'due_date' 		: due_date,
					'status' 		: status,
					})
			else:
				pass


		current_details  = models.Invoice.objects.all().order_by('invoice_date')
		gt  = 0
		rec = 0
		st  = 0
		pd  = 0
		cl  = 0
		for c in current_details:
			if c.status=="generated":
				gt+=1
			check_generate = gt
			if c.received_date==None:
				rec+=1
			check_pending = rec
			if c.mail=="sent":
				st+=1
			check_mail = st
			if c.payment_status=="paid":
				pd+=1
			check_paid = pd
			if c.payment_status=="cancel":
				cl+=1
			check_cancel = cl
			inv_date  	 = c.invoice_date

		context={
		'notification' 		    : notification,
		'alert_array'  		    : alert_array,
		'check_generate'	    : check_generate,
		'check_pending'		    : check_pending,
		'check_mail'		    : check_mail,
		'check_paid'		    : check_paid,
		'check_cancel'          : check_cancel,
		}
		return render_to_response('welcome_invoice.html',context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def invoice_pool_address(request):
	if check_user_type.check_valid(request.user):
		client_list  = models.Client.objects.all()
		client_array = []
		pool_list    = models.invoice_pool.objects.all()
		for pl in pool_list:
			try:
				client = pl.client.client_name
			except:
				pass
			client_array.append({
				'address' 	  : pl.address,
				'pool'	  	  : pl.invoice_pool,
				'mail'	  	  : pl.email,
				'email_cc'	  : pl.email_cc,
				'client_name' : client,
				'id' 		  : pl.id,
				})
			context={
			'client_array' : client_array,
			'client_list'  : client_list
			}

		return render_to_response('invoice_pool_address.html',context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def submit_invoice_pool_address(request):
	if check_user_type.check_valid(request.user):
		client_id = json.loads(request.GET['client_id'])
		address   = json.loads(request.GET['address'])
		mail 	  = json.loads(request.GET['email'])
		pool 	  = json.loads(request.GET['pool'])
		emails_cc = json.loads(request.GET['emails_cc'])
		check 	  = models.invoice_pool.objects.filter(invoice_pool=pool,client_id=client_id).count()
		if check>0:
			#submit_pool  = models.invoice_pool.objects.filter(invoice_pool=pool,client_id=client_id).first()
			#submit_pool  = models.invoice_pool.objects.filter(invoice_pool=pool,client_id=client_id).first()
			return HttpResponse(json.dumps('same'))
		else:
			submit_pool  = models.invoice_pool()
		submit_pool.address 	 = address
		submit_pool.client_id 	 = client_id
		submit_pool.email 		 = mail
		submit_pool.invoice_pool = pool
		submit_pool.email_cc 	 = emails_cc
		submit_pool.save()

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def remainder_date(request):
	# invoiceID   = request.GET['id']
	# split_date 	= request.GET['get_date'].split('-')
	# year  	 	= split_date[0]
	# month 	 	= split_date[1]
	# day   	 	= split_date[2]
	# get_date 	= year+'-'+month+'-'+day
	# check       = models.due_date_details.objects.filter(invoice_id=invoiceID,due_date=get_date).order_by('-due_date').count()
	# if check>0:
	# 	remainder  = models.due_date_details.objects.filter(invoice_id=invoiceID,due_date=get_date).first()
	# else:
	# 	remainder  = models.due_date_details()
	# remainder.send_date  = datetime.now().date()
	# remainder.invoice_id = invoiceID
	# remainder.due_date   = get_date
	# remainder.save()

	return HttpResponse(json.dumps('done'))

def delete_client_price(request):
	if check_user_type.check_valid(request.user):
		getID 		  = request.GET['id']
		price_details = models.client_pricing.objects.filter(id=getID).delete()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def selected_download_pdf(request):
	if check_user_type.check_valid(request.user):
		multiple_selected  = json.loads(request.GET['multiple_selected'])
		dwnld_array 	   = []
		for x in multiple_selected:
			#if x!='e_cancel_invoice':
			getID = x
			if getID:
				#invoice_details = models.Invoice.objects.filter(id=getID,received_date=None,cancel_invoice=0)
				#active_details  = models.Invoice.objects.filter(id=getID,received_date=None,cancel_invoice=0).first()

				invoice_details = models.Invoice.objects.filter(id=getID)
				active_details  = models.Invoice.objects.filter(id=getID).first()
				try:
					active_details.active = '1'
					active_details.save()
				except:
					pass

				#update_invoice_sent = models.Invoice.objects.filter(id=getID,cancel_invoice=0,received_date=None).first()
				#update_invoice_sent = models.Invoice.objects.filter(id=getID).first()
				#try:
					#update_invoice_sent.mail 			= 'sent'
					#update_invoice_sent.sent_mail_date 	= datetime.now().date()
					#update_invoice_sent.save()
				#except:
				#	pass

				for i in invoice_details:
					static_folder = i.pdf_path.split("/pdf/")
					path 		  = static_folder[1]
					dwnld_array.append({
						'location' : '/static/pdf/'+path,
						'name'     : path,
					})

		return HttpResponse(json.dumps(dwnld_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

def log_for_active_download(request):
	if check_user_type.check_valid(request.user):
		log_details = models.Invoice.objects.filter(active='1')
		log_array 	= []
		for x in log_details:
			voyage 	= models.Voyage.objects.filter(id=x.voyage_id).first()
			log_array.append({
				'vessel_name' 	 : voyage.ship.ship_name,
				'voyage_no'   	 : voyage.voyage_no,
				'vm_name'     	 : voyage.voyage_manager.vm_name,
				'client' 	  	 : voyage.voyage_manager.client.client_name,
				'invoice_no' 	 : x.invoice_no,
				'invoice_date'   : x.invoice_date,
				'invoice_amount' : x.invoice_amount,
				'rece_date' 	 : x.received_date,
				'dollar_rece'	 : x.dollar_received,
				'rece_amount'    : x.rupees_received,
				'active' 		 : x.active,
				'invoice_id'	 : x.id,
				})

		context={
		'log_array' : log_array
		}

		return render_to_response('log_for_active_download.html',context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def updated_selected_checkbox(request):
	print '________',json.loads(request.GET['id'])
	print '________',json.loads(request.GET['active'])

	return HttpResponse(json.dumps('done'))

def total_generated(request):
	if check_user_type.check_valid(request.user):
		generated = models.Invoice.objects.filter(status="generated")
		gen_array = []
		s_no = 1
		for x in generated:
			voyage       = models.Voyage.objects.filter(id=x.voyage_id).first()
			ir_det       = models.InitialReport.objects.filter(voyage_id=x.voyage_id).order_by('-etd_discharge_port').first()
			ship_name    = voyage.ship.ship_name
			voyage_no    = voyage.voyage_no
			vm_name      = voyage.voyage_manager.vm_name
			client       = voyage.voyage_manager.client.client_name
			invoice_date = x.invoice_date.strftime("%d-%b-%Y")
			disch_date   = ir_det.etd_discharge_port.strftime("%d-%b-%Y")

			if x.payment_status=='paid':
				try:
					if client=='Shell':
						format_due_date = x.invoice_date + timedelta(days=60)
						due_date 		= format_due_date.strftime("%d-%b-%Y")
						#print '_______',due_date
					else:
						format_due_date = x.invoice_date + timedelta(days=30)
						due_date 		= 'Paid' #format_due_date.strftime("%d-%b-%Y")
						#print '_______',due_date
				except:
					due_date = ''

			elif x.payment_status=='cancel':
				try:
					if client=='Shell':
						format_due_date = x.invoice_date + timedelta(days=60)
						due_date 		= format_due_date.strftime("%d-%b-%Y")
						#print '_______',due_date
					else:
						format_due_date = x.invoice_date + timedelta(days=30)
						due_date 		= 'Cancel'#format_due_date.strftime("%d-%b-%Y")
						#print '_______',due_date
				except:
					due_date = ''

			elif x.payment_status==None:
				try:
					if client=='Shell':
						format_due_date = x.invoice_date + timedelta(days=60)
						due_date 		= format_due_date.strftime("%d-%b-%Y")
						#print '_______',due_date
					else:
						format_due_date = x.invoice_date + timedelta(days=30)
						due_date 		= format_due_date.strftime("%d-%b-%Y")
						#print '_______',due_date
				except:
					due_date = ''

			gen_array.append({
				'ship_name'	      : ship_name,
				'voyage_no'	      : voyage_no,
				'vm_name'	      : vm_name,
				'client'	      : client,
				'invoice_no' 	  : x.invoice_no,
				'invoice_amount'  : x.invoice_amount,
				'invoice_date'    : invoice_date,
				'received_amount' : x.rupees_received,
				'status' 		  : x.status,
				'disch_port' 	  : ir_det.discharging_port,
				'disch_date' 	  : disch_date,
				's_no' 			  : s_no,
				'due_date' 		  : due_date,
				})
			s_no+=1


		return HttpResponse(json.dumps(gen_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

def total_pending(request):
	if check_user_type.check_valid(request.user):
		generated = models.Invoice.objects.filter(status="generated",received_date=None,payment_status=None)
		pending_array = []
		s_no = 1
		for x in generated:
			voyage       = models.Voyage.objects.filter(id=x.voyage_id).first()
			ir_det       = models.InitialReport.objects.filter(voyage_id=x.voyage_id).order_by('-etd_discharge_port').first()
			ship_name    = voyage.ship.ship_name
			voyage_no    = voyage.voyage_no
			vm_name      = voyage.voyage_manager.vm_name
			client       = voyage.voyage_manager.client.client_name
			invoice_date = x.invoice_date.strftime("%d-%b-%Y")
			disch_date   = ir_det.etd_discharge_port.strftime("%d-%b-%Y")
			try:
				if client=='Shell':
					format_due_date = x.invoice_date + timedelta(days=60)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
				else:
					format_due_date = x.invoice_date + timedelta(days=30)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
			except:
				due_date = ''

			pending_array.append({
				'ship_name'	      : ship_name,
				'voyage_no'	      : voyage_no,
				'vm_name'	      : vm_name,
				'client'	      : client,
				'invoice_no' 	  : x.invoice_no,
				'invoice_amount'  : x.invoice_amount,
				'invoice_date'    : invoice_date,
				'received_amount' : x.rupees_received,
				'status' 		  : x.status,
				'disch_port' 	  : ir_det.discharging_port,
				'disch_date' 	  : disch_date,
				's_no' 			  : s_no,
				'due_date' 		  : due_date,
				})
			s_no+=1


		return HttpResponse(json.dumps(pending_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

def total_paid(request):
	if check_user_type.check_valid(request.user):
		generated = models.Invoice.objects.filter(status="generated",payment_status="paid")
		paid_array = []
		s_no = 1
		for x in generated:
			voyage       = models.Voyage.objects.filter(id=x.voyage_id).first()
			ir_det       = models.InitialReport.objects.filter(voyage_id=x.voyage_id).order_by('-etd_discharge_port').first()
			ship_name    = voyage.ship.ship_name
			voyage_no    = voyage.voyage_no
			vm_name      = voyage.voyage_manager.vm_name
			client       = voyage.voyage_manager.client.client_name
			invoice_date = x.invoice_date.strftime("%d-%b-%Y")
			disch_date   = ir_det.etd_discharge_port.strftime("%d-%b-%Y")
			try:
				if client=='Shell':
					format_due_date = x.invoice_date + timedelta(days=60)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
				else:
					format_due_date = x.invoice_date + timedelta(days=30)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
			except:
				due_date = ''

			paid_array.append({
				'ship_name'	      : ship_name,
				'voyage_no'	      : voyage_no,
				'vm_name'	      : vm_name,
				'client'	      : client,
				'invoice_no' 	  : x.invoice_no,
				'invoice_amount'  : x.invoice_amount,
				'invoice_date'    : invoice_date,
				'received_amount' : x.rupees_received,
				'status' 		  : x.status,
				'disch_port' 	  : ir_det.discharging_port,
				'disch_date' 	  : disch_date,
				's_no' 			  : s_no,
				'due_date' 		  : 'Paid'
				})
			s_no+=1

		return HttpResponse(json.dumps(paid_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

def total_sent(request):
	if check_user_type.check_valid(request.user):
		generated  = models.Invoice.objects.filter(mail="sent")
		sent_array = []
		s_no       = 1
		for x in generated:
			voyage       = models.Voyage.objects.filter(id=x.voyage_id).first()
			ir_det       = models.InitialReport.objects.filter(voyage_id=x.voyage_id).order_by('-etd_discharge_port').first()
			ship_name    = voyage.ship.ship_name
			voyage_no    = voyage.voyage_no
			vm_name      = voyage.voyage_manager.vm_name
			client       = voyage.voyage_manager.client.client_name
			invoice_date = x.invoice_date.strftime("%d-%b-%Y")
			disch_date   = ir_det.etd_discharge_port.strftime("%d-%b-%Y")
			try:
				if client=='Shell':
					format_due_date = x.invoice_date + timedelta(days=60)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
				else:
					format_due_date = x.invoice_date + timedelta(days=30)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
			except:
				due_date = ''

			sent_array.append({
				'ship_name'	      : ship_name,
				'voyage_no'	      : voyage_no,
				'vm_name'	      : vm_name,
				'client'	      : client,
				'invoice_no' 	  : x.invoice_no,
				'invoice_amount'  : x.invoice_amount,
				'invoice_date'    : invoice_date,
				'received_amount' : x.rupees_received,
				'status' 		  : x.status,
				'disch_port' 	  : ir_det.discharging_port,
				'disch_date' 	  : disch_date,
				's_no' 			  : s_no,
				'due_date' 		  : due_date,
				})
			s_no+=1

		return HttpResponse(json.dumps(sent_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

def total_cancel(request):
	if check_user_type.check_valid(request.user):
		generated  = models.Invoice.objects.filter(payment_status="cancel")
		cancel_array = []
		s_no       = 1
		for x in generated:
			voyage       = models.Voyage.objects.filter(id=x.voyage_id).first()
			ir_det       = models.InitialReport.objects.filter(voyage_id=x.voyage_id).order_by('-etd_discharge_port').first()
			ship_name    = voyage.ship.ship_name
			voyage_no    = voyage.voyage_no
			vm_name      = voyage.voyage_manager.vm_name
			client       = voyage.voyage_manager.client.client_name
			invoice_date = x.invoice_date.strftime("%d-%b-%Y")
			disch_date   = ir_det.etd_discharge_port.strftime("%d-%b-%Y")
			try:
				if client=='Shell':
					format_due_date = x.invoice_date + timedelta(days=60)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
				else:
					format_due_date = x.invoice_date + timedelta(days=30)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
			except:
				due_date = ''

			cancel_array.append({
				'ship_name'	      : ship_name,
				'voyage_no'	      : voyage_no,
				'vm_name'	      : vm_name,
				'client'	      : client,
				'invoice_no' 	  : x.invoice_no,
				'invoice_amount'  : x.invoice_amount,
				'invoice_date'    : invoice_date,
				'received_amount' : x.rupees_received,
				'status' 		  : x.status,
				'disch_port' 	  : ir_det.discharging_port,
				'disch_date' 	  : disch_date,
				's_no' 			  : s_no,
				'due_date'		  : 'Cancel',
				})
			s_no+=1

		return HttpResponse(json.dumps(cancel_array))
	else:
		return HttpResponseRedirect('/hb/user_login')


@csrf_exempt
def tracker_export(request):
	select_dir    = os.path.dirname(__file__)
	srcfile       = select_dir+'/static/TRACKER-EXPORT.xlsx'
	dstroot       = select_dir+'/Tracker_Export/TRACKER-EXPORT.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	      = os.path.dirname(__file__)
	location      = (my_dir+'/Tracker_Export/TRACKER-EXPORT.xlsx')
	wb 	   	      = load_workbook(my_dir+'/Tracker_Export/TRACKER-EXPORT.xlsx')
	ws     	      = wb.get_sheet_by_name("Track Invoice")
	thin_border   = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style      = Style(font=Font(name='Calibri', size=8, bold=False),border=thin_border)

	# selectedID    = json.loads(request.GET['selection'])
	# if selectedID!='':
	# 	for c in selectedID:
	# 		details = models.Invoice.objects.filter(id=c)
	# 		s_no = 1
	# 		i    = 3
	# 		j 	 = 1
	# 		for xx in details:
	# 			try:
	# 				voyage         	= models.Voyage.objects.filter(voyage_no=x['Voyage No'],ship_id=ship).first()
	# 				ir_det         	= models.InitialReport.objects.filter(voyage_id=voyage.id).order_by('-etd_discharge_port').first()
	# 				disch_port     	= ir_det.discharging_port
	# 				disch_date     	= ir_det.etd_discharge_port.strftime("%m/%d/%Y")
	# 				ship_name  		= voyage.ship.ship_name
	# 				voy_no 			= voyage.voyage_no
	# 				vm_name 		= voyage.voyage_manager.vm_name
	# 				client 			= voyage.voyage_manager.client.client_name
	# 				invoice_no 		= xx.invoice_no
	# 				invoice_amount 	= xx.invoice_amount
	# 				invoice_date 	= xx.invoice_date
	# 				rece_date 		= xx.received_date
	# 				thin_border    	= Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	# 				my_style       	= Style(font=Font(name='Calibri', size=8, bold=False),border=thin_border)
	# 				_row_style     	= Style(font=Font(name='Calibri', size=8, bold=True),border=thin_border)
	# 				ws.cell('A'+str(i)).value = j
	# 				ws.cell('B'+str(i)).value = invoice_no
	# 				ws.cell('C'+str(i)).value = invoice_date
	# 				ws.cell('D'+str(i)).value = ship_name
	# 				ws.cell('E'+str(i)).value = voy_no
	# 				ws.cell('F'+str(i)).value = vm_name
	# 				ws.cell('G'+str(i)).value = disch_port
	# 				ws.cell('H'+str(i)).value = disch_date
	# 				ws.cell('I'+str(i)).value = client
	# 				ws.cell('J'+str(i)).value = invoice_amount
	# 				ws.cell('K'+str(i)).value = rece_date

	# 				ws.cell('A'+str(i)).style = _row_style
	# 				ws.cell('B'+str(i)).style = _row_style
	# 				ws.cell('C'+str(i)).style = _row_style
	# 				ws.cell('D'+str(i)).style = _row_style
	# 				ws.cell('E'+str(i)).style = _row_style
	# 				ws.cell('F'+str(i)).style = _row_style
	# 				ws.cell('G'+str(i)).style = _row_style
	# 				ws.cell('H'+str(i)).style = _row_style
	# 				ws.cell('I'+str(i)).style = _row_style
	# 				ws.cell('J'+str(i)).style = _row_style
	# 				ws.cell('K'+str(i)).style = _row_style
	# 				i=i+1
	# 				j+=1
	# 				wb.save(my_dir+'/Tracker_Export/TRACKER-EXPORT.xlsx')
	# 			except:
	# 				pass
	# else:
	s_no = 1
	i    = 3
	j 	 = 1
	track_details = json.loads(request.POST['track_details'])
	for x in track_details:
		thin_border    = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
		my_style       = Style(font=Font(name='Calibri', size=8, bold=False),border=thin_border)
		_row_style     = Style(font=Font(name='Calibri', size=8, bold=True),border=thin_border)
		ship           = models.Ship.objects.filter(ship_name=x['Vessel Name']).first()
		vm_name = ''
		try:
			voyage         = models.Voyage.objects.filter(voyage_no=x['Voyage No'],ship_id=ship).first()
			ir_det         = models.InitialReport.objects.filter(voyage_id=voyage.id).order_by('-etd_discharge_port').first()
			disch_port     = ir_det.discharging_port
			disch_date     = ir_det.etd_discharge_port.strftime("%m/%d/%Y")
			vm_name        = voyage.voyage_manager.vm_name
		except:
			disch_port 		= ''
			disch_date 		= ''
			vm_name 		= ''
		ship_name 	   = x['Vessel Name']
		voy_no    	   = x['Voyage No']
		invoice_no 	   = x['Invoice No.']
		invoice_date   = x['Invoice Dated']
		client 		   = x['Client']
		rece_date 	   = x['Rec. Date']
		invoice_amount = x['Invoice Amount(USD)']
		ws.cell('A'+str(i)).value = j
		ws.cell('B'+str(i)).value = invoice_no
		ws.cell('C'+str(i)).value = invoice_date
		ws.cell('D'+str(i)).value = ship_name
		ws.cell('E'+str(i)).value = voy_no
		ws.cell('F'+str(i)).value = vm_name
		ws.cell('G'+str(i)).value = disch_port
		ws.cell('H'+str(i)).value = disch_date
		ws.cell('I'+str(i)).value = client
		ws.cell('J'+str(i)).value = invoice_amount
		ws.cell('K'+str(i)).value = rece_date
		ws.cell('A'+str(i)).style = _row_style
		ws.cell('B'+str(i)).style = _row_style
		ws.cell('C'+str(i)).style = _row_style
		ws.cell('D'+str(i)).style = _row_style
		ws.cell('E'+str(i)).style = _row_style
		ws.cell('F'+str(i)).style = _row_style
		ws.cell('G'+str(i)).style = _row_style
		ws.cell('H'+str(i)).style = _row_style
		ws.cell('I'+str(i)).style = _row_style
		ws.cell('J'+str(i)).style = _row_style
		ws.cell('K'+str(i)).style = _row_style
		i=i+1
		j+=1
		wb.save(my_dir+'/Tracker_Export/TRACKER-EXPORT.xlsx')
	return HttpResponse(json.dumps('done'))


def master_log(request):
	if check_user_type.check_valid(request.user):
		return render_to_response('master_log.html')
	else:
		return HttpResponseRedirect('/hb/user_login')

def master_log_date_wise(request):
	date_to   = request.GET['to']
	date_from = request.GET['from']
	call 	  = call_master_log(date_to,date_from)
	return call

def call_master_log(date_to,date_from):
	if date_to=='' and date_from=='':
		invoice_details = models.Invoice.objects.filter(payment_status='paid')
	else:
		invoice_details = models.Invoice.objects.filter(invoice_date__gte=date_to,invoice_date__lte=date_from,payment_status='paid')

	master_log      = []
	s_no = 1
	for x in invoice_details:
		voyage = models.Voyage.objects.filter(id=x.voyage_id).first()
		ir     = models.InitialReport.objects.filter(voyage_id=x.voyage_id).order_by('-etd_discharge_port').first()
		if x.cancel_invoice==0:
			cancel = ''
		else:
			cancel = 'fa fa-check'
		if x.payment_status==None:
			payment_status = 'Generated'
		else:
			payment_status = x.payment_status

		try:
			static_folder = x.pdf_path.split("/pdf/")
			path = static_folder[1]
			hide = ''
		except:
			path = ''
			hide = 'none'

		if x.invoice_date:
			invoice_date 	= x.invoice_date.strftime("%m/%d/%Y")
		if ir.etd_discharge_port:
			disch_date 		= ir.etd_discharge_port.strftime("%m/%d/%Y")
		if x.received_date:
			rece_date  		= x.received_date.strftime("%m/%d/%Y")
		else:
			rece_date = ''
		if x.sent_mail_date:
			sent_date 		= x.sent_mail_date.strftime("%m/%d/%Y")
		else:
			sent_date = ''

		if x.invoice_amount:
			invoice_amount  = x.invoice_amount
		else:
			invoice_amount = ''
		if x.rupees_received:
			rupees_rece     = x.rupees_received
		else:
			rupees_rece = ''
		if x.dollar_received:
			dollar_rece 	= x.dollar_received
		else:
			dollar_rece = ''

		# try:
		# 	invoice_date 	= x.invoice_date.strftime("%m/%d/%Y")
		# 	disch_date 		= ir.etd_discharge_port.strftime("%m/%d/%Y")
		# 	rece_date  		= x.received_date.strftime("%m/%d/%Y")
		# 	sent_date 		= x.sent_mail_date.strftime("%m/%d/%Y")
		# 	invoice_amount  = x.invoice_amount
		# 	rupees_rece     = x.rupees_received,
		# 	dollar_rece 	= x.dollar_received
		# except:
		# 	invoice_date   	= ''
		# 	disch_date   	= ''
		# 	rece_date   	= ''
		# 	sent_date   	= ''
		# 	invoice_amount  = ''
		# 	rupees_rece 	= ''
		# 	dollar_rece 	= ''

		master_log.append({
			'invoice_no'     : x.invoice_no,
			'invoice_date'   : str(invoice_date),
			'mail'           : x.mail,
			'vessel'         : voyage.ship.ship_name,
			'voyage_no'      : voyage.voyage_no,
			'vm_name'        : voyage.voyage_manager.vm_name,
			'client_name'    : voyage.voyage_manager.client.client_name,
			'disch_date'     : str(disch_date),
			'disch_port'     : ir.discharging_port,
			'invoice_amount' : invoice_amount,
			'received_date'  : str(rece_date),
			'payment_status' : payment_status,
			'rupees_received': rupees_rece,
			'dollar_received': dollar_rece,
			'cancel'         : cancel,
			'sent_mail'      : str(sent_date),
			'view_invoice'   : path,
			'link_for_pdf'   : '/static/pdf/'+path,
			'hide' 			 : hide,
			's_no'			 : s_no,
			})
		s_no+=1


	return HttpResponse(json.dumps(master_log))

def update_invoice_address_pool(request):
	if check_user_type.check_valid(request.user):
		getID                     = json.loads(request.GET['id'])
		getAddress                = json.loads(request.GET['address'])
		getMailto                 = json.loads(request.GET['emailto'])
		getMailcc                 = json.loads(request.GET['emailcc'])
		getPool                   = json.loads(request.GET['pool'])
		update_pool               = models.invoice_pool.objects.filter(id=getID).first()
		update_pool.address 	  = getAddress
		update_pool.email         = getMailto
		update_pool.email_cc 	  = getMailcc
		update_pool.invoice_pool  = getPool
		update_pool.save()
		return HttpResponse(json.dumps('update'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def inbox(request):
	if check_user_type.check_valid(request.user):
		inbox_details = models.inbox_invoice_details.objects.all()
		sent_array = []
		for a in inbox_details:
			try:
				static_folder = a.pdf_path.split("/pdf/")
				path = static_folder[1]
			except:
				path = ''
			sent_array.append({
				'invoice_no'   : a.invoice_no,
				'mail_to'      : a.mail,
				'mail_from'    : a.mail_from,
				'mail_cc' 	   : a.mail_cc,
				'vessel_name'  : a.vessel_name,
				'voy_no' 	   : a.voy_no,
				'client'  	   : a.client,
				'invoice_date' : a.invoice_date,
				'invoice_amt'  : a.invoice_amount,
				'path' 		   : path,
				'sent_date'    : a.sent_mail_date
				})
		context={
		'sent_array' : sent_array,
		}

		return render_to_response('mail_sent_item.html',context)
	else:
		return HttpResponseRedirect('/hb/user_login')


def update_invoice_date(request):
	if check_user_type.check_valid(request.user):
		invoice_date	= json.loads(request.GET['invoice_date'])
		due_date     	= json.loads(request.GET['calc_due_date'])
		invoiceID    	= json.loads(request.GET['invoiceID'])[0]
		cost_details    = json.loads(request.GET['details'])
		edit_voyage_no  = request.GET['edit_voyage_no']	
		
		#edit_invoice 	= models.Invoice.objects.filter(id=invoiceID).first()
		#if edit_invoice.payment_status=='None':
		update_invoice 			 = models.Invoice.objects.filter(id=invoiceID).first()
		update_invoice.voyage_no = edit_voyage_no
		print '_________',update_invoice.voyage_no
		update_invoice.save()

		for x in cost_details:
			modify_invoice	= models.Invoice.objects.filter(id=invoiceID).first()
			modify_invoice.invoice_amount = x['total_cost']
			modify_invoice.save()

		update 				= models.Invoice.objects.filter(id=invoiceID).first()
		update.invoice_date = invoice_date
		update.save()

		sec_update 			= models.due_date_details.objects.filter(invoice_id=invoiceID).first()
		sec_update.due_date = due_date
		sec_update.save()

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def edit_invoice(request):
	if check_user_type.check_valid(request.user):
		user 			= models.Users.objects.filter(user=request.user)[0]
		user_type 		= user.user_type
		voyage_id 	    = request.GET['voyage_id']
		status 			= request.GET['status']
		invoice_id      = request.GET['invoice_id']
		if status==1:
			cancel_status = '1'
		else:
			cancel_status = '0'

		if invoice_id!=0:
			client_details  = models.Invoice.objects.filter(voyage_id=voyage_id,id=invoice_id)
		else:
			client_details  = models.Invoice.objects.filter(voyage_id=voyage_id)
		voyage_details  = models.Voyage.objects.filter(id=voyage_id).first()
		vm_name		    = voyage_details.voyage_manager.vm_name
		cl_name		    = voyage_details.voyage_manager.client.client_name
		cl_id		    = voyage_details.voyage_manager.client.id
		price_details   = models.client_pricing.objects.filter(client_id=cl_id)
		try:
			price  = price_details[0].price
		except:
			price  = 0
		ship_name       = voyage_details.ship.ship_name
		voyage_no 	    = voyage_details.voyage_no
		ir_details      = models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('-etd_discharge_port').exclude(etd_discharge_port=None)
		max_disch_port  = ir_details[0].discharging_port
		etd_disch_date  = ir_details[0].etd_discharge_port
		cl_array  	    = []
		for cl in client_details:
			voy 		 	= models.Voyage.objects.filter(id=request.GET['voyage_id']).first()
			invoice_details = models.invoice_details.objects.filter(invoice_id=cl.id)
			check_invoice   = models.invoice_details.objects.filter(invoice_id=cl.id).count()
			invoice_remark  = cl.old_invoice_remark
			#print '______',invoice_remark
			if check_invoice>0:
				try:
					del_det = models.invoice_details.objects.filter(unit_cost=None).first()
					del_det.delete()
				except:
					pass
			else:
				invoice_db = models.invoice_details()
				invoice_db.invoice_id   = cl.id
				invoice_db.quantity     = '1'
				invoice_db.unit_cost   	= price
				invoice_db.description 	= cl.proj_name
				invoice_db.price   	   	= (price*1)
				invoice_db.save()

			invoice_array = []
			s_sm = 0
			total_price = 0
			term = ''
			for pl in invoice_details:
				s_sm +=(pl.unit_cost*pl.quantity)
				total_price = s_sm
				term = pl.term

				invoice_array.append({
					'description' : pl.description,
					'unit_cost'   : pl.unit_cost,
					'quantity' 	  : pl.quantity,
					'price' 	  : pl.price,
					'term' 		  : pl.term,
					})
			#
			client_address  = voy.ship.pool.client.address
			if cl_name=='Teekay':
				name= 'TK'+''+cl.proj_id
			else:
				name = cl.proj_id
			############################################################################################################
			try:
				if cl_name=='Shell':
					format_due_date = cl.invoice_date + timedelta(days=60)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
				else:
					format_due_date = cl.invoice_date + timedelta(days=30)
					due_date 		= format_due_date.strftime("%d-%b-%Y")
					#print '_______',due_date
			except:
				due_date = ''

			#vg_no 		= models.Invoice.objects.filter(id=cl.id).first()
			#voyage_no 	= vg_no.voyage_no

			voyage_details  		 = models.Invoice.objects.filter(id= cl.id).first()
			voyage 					 = models.Voyage.objects.filter(id=voyage_details.voyage_id).first()
			ir_details 				 = models.InitialReport.objects.filter(voyage_id=voyage_details.voyage_id).order_by('-etd_discharge_port').first()
			client_name   			 = voyage.voyage_manager.client.client_name
			vm_name 				 = voyage.voyage_manager.vm_name
			voyage_no 				 = voyage_details.voyage_no#voyage.voyage_no
			invoice_no 				 = voyage_details.invoice_no
			#address					 = voyage_details.client_address
			addss					 = voyage_details.client_address
			add1 					 = addss.split(',')
			company_name=add1[0]
			adr=add1[1:]
			final_adr=""
			for a in adr:
				final_adr+=a
				final_adr+=","
			final_address = final_adr
			comp_name 	  = company_name

			invoice_date 			 = voyage_details.invoice_date
			invoice_date_format 	 = invoice_date.strftime("%m/%d/%Y")
			vessel_name				 = voyage.ship.ship_name
			disch_port				 = ir_details.discharging_port
			disch_date  			 = ir_details.etd_discharge_port
			disch_date_format 		 = disch_date.strftime("%m/%d/%Y")
			proj_id					 = voyage_details.proj_id
			proj_name				 = voyage_details.proj_name
			proj_type				 = voyage_details.proj_type
			remove_splash_invoice_no = voyage_details.invoice_no.replace('/', '_')
			space_splash_ship_name   = ship_name.replace(' ', '_')
			extension_in_html 	   	 = space_splash_ship_name+"_"+voyage.voyage_no+"_"+remove_splash_invoice_no+".html"
			extension_in_pdf  	   	 = space_splash_ship_name+"_"+voyage.voyage_no+"_"+remove_splash_invoice_no+".pdf"
			bill_details 			 = models.invoice_details.objects.filter(invoice_id=cl.id)

			client_name = voyage.voyage_manager.client.client_name
			dir = '/var/www/html/heatbank/hb/static/pdf/'+client_name
			if not os.path.exists(dir):
				os.makedirs(dir)
			srcfile     = '/var/www/html/heatbank/hb/static/pdf/1.png'
			dstroot     = '/var/www/html/heatbank/hb/static/pdf/'+client_name+'/1.png'			
			copyfile(srcfile, dstroot)

			srcfile1     = '/var/www/html/heatbank/hb/static/pdf/rings.png'
			dstroot1     = '/var/www/html/heatbank/hb/static/pdf/'+client_name+'/rings.png'			
			copyfile(srcfile1, dstroot1)

			#Html_file = open("/var/www/html/heatbank/hb/static/pdf/"+extension_in_html,"w")
			Html_file = open("/var/www/html/heatbank/hb/static/pdf/"+client_name+"/"+extension_in_html,"w")	
			Html_file.write('<html>')
			Html_file.write('<body>')
			Html_file.write('<table width="99%" border="0" cellspacing="0" cellpadding="0">')
			Html_file.write('<tr>')
			Html_file.write('<td align="left" valign="top" style="padding:2px;border-top:1px solid #484848;border-left:1px solid #484848;border-right:1px solid #484848"><img src="1.png">')
			Html_file.write('</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td align="center" valign="top" style=";border-left:1px solid #484848;border-right:1px solid #484848;border-bottom:1px solid #484848"><table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="3" style="background:#D6D6D6;font-family:Arial, Helvetica, sans-serif;font-size:11pt;padding:5px;border-top:1px solid #000000;border-left:1px solid #000000">Customer s Name and Address </td>')
			Html_file.write('<td colspan="3" style=" background:#D6D6D6;font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:11pt;padding-left:5px;border-top:1px solid #000000;border-left:1px solid #000000;border-right:1px solid #000000">Invoice No..: '+invoice_no+'</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="3" rowspan="4" align="left" valign="top" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;"><b>'+comp_name.encode('utf-8')+'</b><br>'+final_address.encode('utf-8')+'</td>')
			Html_file.write('<td width="16%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Date</td>')
			Html_file.write('<td width="16%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;:1px solid #000000;padding:6px;">'+str(invoice_date_format)+'</td>')
			Html_file.write('<td width="16%" style="border-top:1px solid #000000;border-right:1px solid #000000;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;;padding:6px;">Our Reference: </td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt; border-left:1px solid #000000;;padding:6px;">'+invoice_no+'</td>')
			Html_file.write('<td style="border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-left:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')

			Html_file.write('<td  colspan="2"  style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-top:1px solid #000000;border-left:1px solid #000000;padding:6px;">Person3 Incharge: '+vm_name+' </td>')
			# Html_file.write('<td style=" font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-top:1px solid #000000;padding:6px;">'+vm_name+'</td>')
			Html_file.write('<td width="16%" style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Your Reference: </td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+vessel_name+'</td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-right:1px solid #000000;border-top:1px solid #000000;padding:6px;">Voy '+voyage_no+'</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-top:1px solid #000000;border-left:1px solid #000000;;padding:6px;">Hub Agents: </td>')
			Html_file.write('<td style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Port</td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+disch_port+',&nbsp;</td>')
			Html_file.write('<td style="font-weight:bold;font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-right:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+str(disch_date_format)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="5" style="background:#D6D6D6;font-family:Arial, Helvetica, sans-serif;font-size:11pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;;padding:4px;">Project Details </td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td width="17%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Project ID: </td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+name+'</td>')
			Html_file.write('<td width="17%" style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style="border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style="border-top:1px solid #000000;border-right:1px solid #000000;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-top:1px solid #000000;padding:6px;">Project Name: </td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+proj_name+'</td>')
			Html_file.write('<td style="border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-right:1px solid #000000;;padding:6px;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;padding:6px;">Project Type:: </td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;;padding:6px;">'+proj_type+'</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-bottom:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-bottom:1px solid #000000;">&nbsp;</td>')
			Html_file.write('<td style="border-top:1px solid #000000;border-right:1px solid #000000;border-bottom:1px solid #000000;">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('</table> ')
			Html_file.write('<br>')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="6" style="font-family:Arial, Helvetica, sans-serif;font-size:11pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:5px;background:#D6D6D6;">Particulars</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td width="7%" align="center" valign="middle"  style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;" >S.No.</td>')
			Html_file.write('<td width="27%" colspan="2" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;"">Service Details </td>')
			Html_file.write('<td width="17%" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Qty</td>')
			Html_file.write('<td width="17%" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">Rate</td>')
			Html_file.write('<td width="17%" align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:6px;">Amount</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')

			s_sm = 0
			net_price = 0
			term = ''
			for pl in invoice_details:
				s_sm +=(pl.unit_cost*pl.quantity)
				net_price = s_sm
				term = pl.term
				in_words = num2words(net_price)
			s_no = 1
			for b in bill_details:
				desc		= b.description
				unit_cost 	= b.unit_cost
				qty			= b.quantity
				total_price = net_price#b.price
				gross_price   = b.price	
				

				Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+str(s_no)+'</td>')
				Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+desc+'Charges</td>')
				Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+str(qty)+'</td>')
				Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">'+str(unit_cost)+'</td>')
				Html_file.write('<td align="center" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:6px;">'+str(gross_price)+'</td>')
				Html_file.write('</tr>')
				s_no+=1

			##############################
			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			# Html_file.write('<tr>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			# Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			# Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			# Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			Html_file.write('<tr>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;">&nbsp;</td>')
			Html_file.write('<td colspan="2" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')

			##################################

			Html_file.write('<tr>')
			Html_file.write('<td colspan="5" align="right" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;padding:6px;"">Total</td>')
			Html_file.write('<td align="center" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;border-right:1px solid #000000;padding:6px;text-align:center;">'+str(total_price)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<br> ')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write('<tr>')
			Html_file.write('<td width="20%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;padding:4px;">Total Amount Due: </td>')
			Html_file.write('<td  width="80%" colspan="4" align="right" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;;border-right:1px solid #000000;padding:6px;">$ '+str(total_price)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="5" align="left" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:4px;">'+in_words.title()+' Dollars and Cent Zero Only</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td  width="80%" colspan="2" align="right" valign="middle" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;;padding:3px;">Payment Due Date: </td>')
			Html_file.write('<td width="10%" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000;;border-right:1px solid #000000;padding:6px;">'+str(due_date)+'</td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<br>')
			Html_file.write('<table width="99%" border="0" cellpadding="0" cellspacing="0">')
			Html_file.write(' <tr>')
			Html_file.write('<td colspan="6" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;;border-left:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:5px;"">Terms of Payment: </td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="4" style="font-family:Arial, Helvetica, sans-serif;font-size:9pt;;border-left:1px solid #000000;border-top:1px solid #000000;padding:6px;"><span style=" font-weight:bold;margin-bottom:2px;">By wire transfer to our account &quot;Blue Water Trade Winds Pvt Ltd&quot; with-</span><br>')
			Html_file.write(' State Bank of India<br> (04207) PBB, Vasant Vihar, Dehradun - 248001 <br>')
			Html_file.write('Uttarakhand, INDIA <br>Bank Swift Code: SBININBB155 <br>')
			Html_file.write('Bank Account: 30512553698 <br>')
			Html_file.write('Bank Tel. # +91-135 276 5135 </td>')
			Html_file.write('<td width="17%" style=";border-left:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";border-right:1px solid #000000;border-top:1px solid #000000">&nbsp;</td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td width="17%" style=";border-left:1px solid #000000;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td width="17%" style=";;border-top:1px solid #000000;border-bottom:1px solid #000000">&nbsp;</td>')
			Html_file.write('<td colspan="2" align="right" valign="top" style="font-family:Arial, Helvetica, sans-serif;font-size:10pt;border-bottom:1px solid #000000;border-top:1px solid #000000;border-right:1px solid #000000;padding:6px;">For Blue Water Trade Winds Pvt Ltd<br>')
			Html_file.write('Seema Gupta<br>')
			Html_file.write('Auth. Signatory </td>')
			Html_file.write('</tr>')
			Html_file.write('<tr>')
			Html_file.write('<td colspan="6" style=";padding:6px;margin-right:10px" align="right"><img src="rings.png" width="95" height="36"><br><span style="font-size:9px">Visit us at : www.bwesglobal.com</span></center></td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<p>&nbsp;</p></td>')
			Html_file.write('</tr>')
			Html_file.write('</table>')
			Html_file.write('<div>')
			Html_file.write('<br>')
			Html_file.write('<br>')
			# Html_file.write('<br>')
			Html_file.write('<b><center style="font-family:arial;font-size:10pt">Blue Water Trade Winds Pvt. Ltd.</center></b>')
			Html_file.write('<center style="font-family:arial;font-size:9pt">')
			Html_file.write('4, Siddarth Enclave, GMS Road, Ballupur, Dehradun - 248001 Uttarkhand INDIA<br>')
			Html_file.write('Tel:+91-135-2723301, 6453882 Corporate Email: info@bwesglobal.com Website:www.bwesglobal.com')
			Html_file.write('</center>')
			Html_file.write('</div>')
			Html_file.write('</body>')
			Html_file.write('</html>')
			Html_file.close()

			html  	= "/var/www/html/heatbank/hb/static/pdf/"+client_name+"/"+extension_in_html
			pdf 	= "/var/www/html/heatbank/hb/static/pdf/"+client_name+"/"+extension_in_pdf
			# html 				= "/var/www/html/heatbank/hb/static/pdf/"+extension_in_html
			# pdf  				= "/var/www/html/heatbank/hb/static/pdf/"+extension_in_pdf
			pdfkit.from_file([html], pdf)
			path_save  			= models.Invoice.objects.filter(id= cl.id).first()
			path_save.pdf_path  = pdf
			path_save.save()			

			cl_array.append({
				'client_address' : client_address,
				'invoice_no'     : cl.invoice_no,
				'vm_name' 		 : vm_name,
				'ship_name'      : ship_name,
				'voyage_no' 	 : voyage_no,
				'max_disch_port' : max_disch_port,
				'etd_disch_date' : etd_disch_date,
				'proj_id'		 : cl.proj_id,
				'proj_name'      : cl.proj_name,
				'proj_type' 	 : cl.proj_type,
				'heading'        : cl.proj_id, #name +''+cl.proj_id,
				'invoice_date'   : cl.invoice_date,
				'price' 		 : price,
				'due_date'       : cl.invoice_date + timedelta(days=30),
				'num_word'       : num2words(price),
				'rec_date' 		 : cl.received_date,
	 			})

			cancel_invoice = models.Invoice.objects.filter(id=invoice_id).first()
			if cancel_invoice.received_date==None:
				disabled = 'disabled'				
			else:
				disabled = ''

			if cancel_invoice.cancel_invoice==1 or cancel_invoice.payment_status==None:
				hidden = 'none'
				print '________',hidden
			else:
				hidden = ''
				print '_______;_',hidden

			if cancel_invoice.payment_status==None or cancel_invoice.cancel_invoice==0:
				hide = "none"
			else:
				hide = ""

			context ={
			'cl_array' 		: cl_array,
			'invoice_array' : invoice_array,
			'total_price'   : total_price,
			'term'    		: term,
			'remark'  		: invoice_remark,
			'display' 		: hidden,
			'disabled'		: disabled,
			'hide'			: hide,
			}
		return render_to_response("edit_invoice.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')


def shipwise_pool_address(request):
	if check_user_type.check_valid(request.user):
		ship_list = models.Ship.objects.all().order_by('ship_name')
		shp_li    = []
		for sh in ship_list:
			shp_li.append({
			'ship_name'   : sh.ship_name,
			'id'		  : sh.id,
			'client_name' : sh.pool.client.client_name,
			})

		pool_details = models.pool_address_ship.objects.all()
		pl_array     = []
		for x in pool_details:
			pl_array.append({
				'id'        : x.id,
				'owner' 	: x.client.client_name,
				'ship'  	: x.ship.ship_name,
				'address'	: x.address,
				'pool'		: x.pool.invoice_pool,
				'shipID' 	: x.ship_id,
				'email'     : x.email,
				'mail_cc'   : x.email_cc,
				'poolID'    : x.pool_id,
	 			})

		return render_to_response("shipwise_pool_address.html",{'ship_list':shp_li,'pool_details' : pl_array})
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def submit_pool_db(request):
	if check_user_type.check_valid(request.user):
		shipID  	= json.loads(request.POST['ship_id'])	
		owner   	= json.loads(request.POST['owner'])
		address 	= json.loads(request.POST['address'])	
		pool 		= json.loads(request.POST['pool'])
		check_ship  = models.pool_address_ship.objects.filter(ship_id=shipID).first()
		if check_ship>0:
			poolDB = models.pool_address_ship.objects.filter(ship_id=shipID).first()
		else:
			poolDB = models.pool_address_ship()
		poolDB.ship_id   = shipID
		poolDB.client_id = owner
		poolDB.pool_id   = pool
		poolDB.address   = address
		poolDB.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def ship_handler_invoice(request):
	if check_user_type.check_valid(request.user):
		shipID   		= request.GET['id']	
		getClientID 	= models.Ship.objects.filter(id=shipID).first()
		clientID 		= getClientID.pool.client.id
		clientName      = getClientID.pool.client.client_name
		select_client 	= models.invoice_pool.objects.filter(client_id=clientID)

		sl_list 		= []
		for sl in select_client:		
			sl_list.append({
				'address'     : sl.address,
				'pool'        : sl.invoice_pool,
				'id'          : sl.id,
				'clID'        : clientID,
				'client_name' : clientName,
				})

		return HttpResponse(json.dumps(sl_list))
	else:
		return HttpResponseRedirect('/hb/user_login')

def pool_handler_invoice(request):
	if check_user_type.check_valid(request.user):
		pl 		 		= request.GET['plID']
		select_client 	= models.invoice_pool.objects.filter(id=pl).first()
		address 		= select_client.address
		return HttpResponse(json.dumps(address))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_pool_DB(request):
	if check_user_type.check_valid(request.user):
		getID   		= json.loads(request.GET['id'])
		address 		= json.loads(request.GET['address'])
		pool 			= json.loads(request.GET['pool'])
		mail 			= json.loads(request.GET['mail'])
		mail_cc 		= json.loads(request.GET['mail_cc'])
		update  		= models.pool_address_ship.objects.filter(id=getID).first()
		update.address  = address
		update.email    = mail
		update.email_cc = mail_cc
		update.pool_id  = pool
		update.save()
		return HttpResponse(json.dumps('update'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def get_invoice_pool(request):
	if check_user_type.check_valid(request.user):
		client_name  = request.GET['client_name']
		clID 		 = models.Client.objects.filter(client_name=client_name).first()
		pool_details = models.invoice_pool.objects.filter(client_id=clID)
		pl_array 	 = []
		for pl in pool_details:
			pl_array.append({
			'id' 		: pl.id,
			'pool' 		: pl.invoice_pool,
			'address' 	: pl.address,
			})

		return HttpResponse(json.dumps(pl_array))
	else:
		return HttpResponseRedirect('/hb/user_login')


@csrf_exempt
def get_dsr_export_in_pdf(request):
	if check_user_type.check_valid(request.user):
		from datetime import datetime
		from pytz import timezone 
		system_date	 	  = datetime.now()
		india 		 	  = timezone('Asia/Kolkata')
		system_time  	  = datetime.now(india)
		current_date 	  = system_time.strftime('%d_%b_%Y')	
		dsr_details  	  = json.loads(request.POST['dsr_details'])
		extension_in_pdf  = "Invoice_DSR_"+current_date+".pdf"
		extension_in_html = "Invoice_DSR_"+current_date+".html"	
		
		Html_file = open("/var/www/html/heatbank/hb/static/Invoice_DSR/"+extension_in_html,"w")	
		Html_file.write('<center>')	
		Html_file.write('<html>')
		Html_file.write('<h2> Invoice Generator (DSR) </H2><p></p>')
		Html_file.write('<table cellpadding="10px" cellspacing="10px" border="1" style="border-collapse:collapse">')
		Html_file.write('<tr style="border-collapse:collapse;background-color:#99D6F0;border-color:#999;color:white;font-family:Arial, sans-serif;font-size:14px;font-weight:normal;border-style:outset;border-width:1px;font-weight:bold">')
		Html_file.write('<th>ID</th>')
		Html_file.write('<th>Client</th>')
		Html_file.write('<th>PV Made?</th>')
		Html_file.write('<th>Ship Name</th>')
		Html_file.write('<th>Voyage No</th>')
		Html_file.write('<th>Voyage Manager</th>')
		Html_file.write('<th>Disch.Port</th>')
		Html_file.write('<th>Disch.Date</th>')
		Html_file.write('<th>Status</th>')
		Html_file.write('</tr>')

		for dsr in dsr_details:
			voyID 		= dsr[""]
			_check 		= models.eeoi.objects.filter(voyage_id=voyID).first()
			if _check>0:			
				logo_status = '&#10004;'
				color 		= "black"
			else:
				logo_status = '&#10008;'
				color 		= "blue"

			s_no 		= dsr['ID']
			client 		= dsr['Client']
			pv_status 	= logo_status
			ship_name  	= dsr['Ship Name']
			voy_no     	= dsr['Voyage No.']
			vm_name    	= dsr['Voy. Mngr']
			disch_port 	= dsr['Disch.Port']		
			disch_date 	= dsr['Disch.Date']
			status     	= dsr['Status']

			if status=="Generated":
				bcolor = "#CDF1F9"			
			else:
				bcolor = ''

			if status=="paid":
				bgcolor = "#C6FCA9"
			else:
				bgcolor = ''

			if status=="Cancel":
				b_gcolor = "#FCA9B7"
			else:
				b_gcolor = ''

			Html_file.write('<tr style="font-family:Arial, sans-serif;font-size:12px;font-weight:normal;border-style:solid;border-width:1px;font-weight:bold;background-color:'+bgcolor+' '+bcolor+';color:'+color+'" >')
			Html_file.write('<td style="background-color:'+b_gcolor+'"><center>'+s_no+'</center></td>')
			Html_file.write('<td style="background-color:'+b_gcolor+'"><center>'+client+'</center></td>')	
			Html_file.write('<td style="background-color:'+b_gcolor+'"><center>'+pv_status+'</center></td>')		
			Html_file.write('<td style="background-color:'+b_gcolor+'"><center>'+ship_name+'</center></td>')	
			Html_file.write('<td style="background-color:'+b_gcolor+'"><center>'+voy_no+'</center></td>')		
			Html_file.write('<td style="background-color:'+b_gcolor+'"><center>'+vm_name+'</center></td>')
			Html_file.write('<td style="background-color:'+b_gcolor+'"><center>'+disch_port+'</center></td>')	
			Html_file.write('<td style="background-color:'+b_gcolor+'"><center>'+disch_date+'</center></td>')	
			Html_file.write('<td style="background-color:'+b_gcolor+'"><center>'+status+'</center></td>')	
			Html_file.write('</tr>')		      
		Html_file.write('</table>')
		Html_file.write('</html>')
		Html_file.write('</center>')			
		Html_file.close()
		html = "/var/www/html/heatbank/hb/static/Invoice_DSR/"+extension_in_html
		pdf  = "/var/www/html/heatbank/hb/static/Invoice_DSR/"+extension_in_pdf
		pdfkit.from_file([html], pdf)	
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def invoice_pdf_export(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	from datetime import datetime
	from pytz import timezone 
	my_dir 	 	   					= os.path.dirname(__file__)
	system_date	 	  				= datetime.now()
	india 		 	  				= timezone('Asia/Kolkata')
	system_time  	  				= datetime.now(india)
	current_date 	  				= system_time.strftime('%d_%b_%Y')		
	extension_in_pdf  				= "Invoice_DSR_"+current_date+".pdf"
	extension_in_html 				= "Invoice_DSR_"+current_date+".html"    
	location 	   					= (my_dir+'/static/Invoice_DSR/'+extension_in_pdf)
	filename 	   					= my_dir+'/static/Invoice_DSR/'+extension_in_pdf
	download_name  					= extension_in_pdf	
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response


@csrf_exempt
def get_tracker_export_in_pdf(request):
	from datetime import datetime
	from pytz import timezone 
	system_date	 	  = datetime.now()
	india 		 	  = timezone('Asia/Kolkata')
	system_time  	  = datetime.now(india)
	current_date 	  = system_time.strftime('%d_%b_%Y')		
	extension_in_pdf  = "Tracker_"+current_date+".pdf"
	extension_in_html = "Tracker_"+current_date+".html"
	Html_file = open("/var/www/html/heatbank/hb/static/Invoice_DSR/"+extension_in_html,"w")	
	Html_file.write('<center>')
	Html_file.write('<html>')	
	Html_file.write('<h2> Invoice Tracker </H2><p></p>')
	Html_file.write('<table cellspacing="10" cellpadding="10">')
	# Html_file.write('<thead>')
	Html_file.write('<tr>')
	Html_file.write('<td>S.N.</td>')
	Html_file.write('<td style="white-space:nowrap">Invoice No.</td>')
	Html_file.write('<td>Dated</td>')
	Html_file.write('<td>Vessel</td>')
	Html_file.write('<td>Voy.No.</td>')
	Html_file.write('<td>PIC</td>')
	Html_file.write('<td style="white-space:nowrap;">Disch.Port</td>')
	Html_file.write('<td style="white-space:nowrap;">Disch Date</td>')
	Html_file.write('<td>Client</td>')
	Html_file.write('<td>Invoice Amount USD</td>')
	Html_file.write('<td style="white-space:nowrap">Received Date</td>')
	Html_file.write('</tr>')
	# Html_file.write('</thead>')

	track_details  	  = json.loads(request.POST['track_details'])
	total_rec 		  = 0
	amount 			  = 0
	for t in track_details:
		s_no 		 = t['S.No']
		invoice_no   = t['Invoice No.']
		vessel_name  = t['Vessel Name']
		voyage_no    = t['Voyage No']
		invoice_date = t['Invoice Dated']	
		shipID 		 = models.Ship.objects.filter(ship_name=vessel_name).first()
		voyage       = models.Voyage.objects.filter(ship_id=shipID,voyage_no=voyage_no).first()
		ir_details   = models.InitialReport.objects.filter(voyage_id=voyage).order_by('-etd_discharge_port').first()
		try:
			disch_port   = ir_details.discharging_port
		except:
			disch_port   = ""
		try:
			format_date  = ir_details.etd_discharge_port
			disch_date   = format_date.strftime('%d-%b-%Y')
		except:
			disch_date  = ''
		try:
			vm_name  = voyage.voyage_manager.vm_name
		except:
			vm_name  = ''
		client_name    = t['Client']
		invoice_amount = t['Invoice Amount(USD)']
		rec_date 	   = t['Rec. Date']
		if rec_date!="":
			bgcolor = "#C6FCA9"
		else:
			bgcolor = ""

		if rec_date!="":
			total_rec+=1
			amount+=int(invoice_amount)
		total_amount   = amount
		total_recevice = total_rec	
		Html_file.write('<tr style="font-family:Arial, sans-serif;font-size:12px;font-weight:normal;background-color:'+bgcolor+'">')
		Html_file.write('<td><center>'+s_no+'</center></td>')
		Html_file.write('<td><center>'+invoice_no+'</center></td>')	
		Html_file.write('<td><center >'+invoice_date+'</center></td>')
		Html_file.write('<td><center >'+vessel_name+'</center></td>')		
		Html_file.write('<td><center>'+voyage_no+'</center></td>')	
		Html_file.write('<td><center >'+vm_name+'</center></td>')	
		Html_file.write('<td><center >'+disch_port+'</center></td>')	
		Html_file.write('<td><center >'+disch_date+'</center></td>')	
		Html_file.write('<td><center >'+client_name+'</center></td>')	
		Html_file.write('<td><center >'+invoice_amount+'</center></td>')	
		Html_file.write('<td><center >'+rec_date+'</center></td>')
		Html_file.write('</tr>')
	Html_file.write('</table>')
	Html_file.write('</html>')
	Html_file.write('</center>')
	Html_file.write('<br>')
	Html_file.write('<br>')
	Html_file.write('<div> <b style="font-family:Arial, sans-serif;font-size:16px;font-weight:normal">Total Received </b>: '+str(total_recevice)+'</div>')
	Html_file.write('<div> <b style="font-family:Arial, sans-serif;font-size:16px;font-weight:normal">Total Received Amount </b>: $'+str(total_amount)+'</div>')
	Html_file.close()
	html = "/var/www/html/heatbank/hb/static/Invoice_DSR/"+extension_in_html
	pdf  = "/var/www/html/heatbank/hb/static/Invoice_DSR/"+extension_in_pdf	
	
	options = {
		'page-size' : 'A3',
		'encoding'  : "UTF-8",
		'user-style-sheet' : '/var/www/html/heatbank/hb/htmltopdf.css'				
	}
	pdfkit.from_file([html],pdf,options=options)
	return HttpResponse(json.dumps('done'))

def tracker_pdf_export(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	from datetime import datetime
	from pytz import timezone 
	my_dir 	 	   					= os.path.dirname(__file__)
	system_date	 	  				= datetime.now()
	india 		 	  				= timezone('Asia/Kolkata')
	system_time  	  				= datetime.now(india)
	current_date 	  				= system_time.strftime('%d_%b_%Y')		
	extension_in_pdf  				= "Tracker_"+current_date+".pdf"
	extension_in_html 				= "Tracker_"+current_date+".html"    
	location 	   					= (my_dir+'/static/Invoice_DSR/'+extension_in_pdf)
	filename 	   					= my_dir+'/static/Invoice_DSR/'+extension_in_pdf
	download_name  					= extension_in_pdf	
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response

def automatic_response(request):
	from datetime import datetime
	from pytz import timezone 
	system_date	  	= datetime.now()
	india 		  	= timezone('Asia/Kolkata')
	system_time   	= datetime.now(india)
	response_date 	= system_time.date()
	
	invoice_details = models.Invoice.objects.filter(received_date=None,cancel_invoice=0,invoice_date__gte='2017-05-01',invoice_date__lte=response_date)
	for i in invoice_details:
		resp = models.due_date_details.objects.filter(invoice_id=i.id).first()
		if resp.due_date>response_date:
			print '_______'
		else:
			ship_name 	   = i.voyage.ship.ship_name
			voyage_no 	   = i.voyage.voyage_no
			due_date  	   = resp.due_date			
			text_content   = 'Following invoice is pending...'					
			html_content   = '<br>Vessel Name : ' +ship_name+' <br>Voyage No: '+voyage_no+'<br> Due Date: '+str(due_date)+''
			mailto 		   = 'santosh@bwesglobal.com'			
			mailsubject    = 'Automation Response Invoice(s)'

			# msg 		   = EmailMultiAlternatives(mailsubject,text_content,'santosh@bwesglobal.com',[mailto])
			# msg.attach_alternative(html_content, "text/html")
			# print '_____||||||>>',html_content			
			# msg.send()

	return HttpResponse(json.dumps('done'))

#automatic_response