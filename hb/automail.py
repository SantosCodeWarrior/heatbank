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
#from openpyxl.styles import Style
from django.views.decorators.csrf import csrf_exempt
################################################
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from hb.forms import DocumentForm
################################################
from hb import check_user_type

###################################################################################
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

#from openpyxl.styles import Color, Fill
from openpyxl.cell import Cell
#from openpyxl.styles.borders import Border, Side
from shutil import copyfile
import shutil
from openpyxl.styles import Style
#from openpyxl.styles import Border
from openpyxl.drawing.image import Image
from openpyxl.styles import colors
from openpyxl.styles import Font, Color
from openpyxl.styles import colors

import smtplib
import pprint
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from django.core.mail import EmailMultiAlternatives
from email.MIMEImage import MIMEImage

def auto_export(request):
	if check_user_type.check_valid(request.user):
		client_list 	= models.Client.objects.all().order_by('id')
		voyage_man_list = models.Voyage_Manager.objects.all()
		vm_data 		= []
		i 				= 1
		j 				= 1
		select_dir  = os.path.dirname(__file__)
		srcfile     = select_dir+'/static/voyage_manager.xlsx' #template
		dstroot     = select_dir+'/voyage_manager.xlsx'
		copyfile(srcfile, dstroot)
		my_dir 	    = os.path.dirname(__file__)
		location    = (my_dir+'/voyage_manager.xlsx')
		wb 	   	    = load_workbook(my_dir+'/voyage_manager.xlsx')
		ws     	    = wb.get_sheet_by_name("vm")

		for vm in voyage_man_list:
			vm_id		= vm.id
			vm_name 	= vm.vm_name
			email 		= vm.email
			phone		= vm.phone
			client_name	= vm.client.client_name
			thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
			my_style    = Style(font=Font(name='Calibri', size=9, bold=False),border=thin_border)
			_border	    = Style(font=Font(name='Arial', size=9, italic=False,bold=True,color=colors.BLACK),alignment=Alignment(horizontal='left'))
			_font_style	= Style(font=Font(name='Arial', size=9, italic=False,bold=False,color=colors.BLACK),alignment=Alignment(horizontal='left'))
			ws.cell('A'+str(i+1)).value = (i+0)
			ws.cell('B'+str(i+1)).value = vm_name
			ws.cell('C'+str(i+1)).value = email
			ws.cell('D'+str(i+1)).value = phone
			ws.cell('E'+str(i+1)).value = client_name
		 	i=i+1
		i=i+1
		j+=1
		wb.save(my_dir+'/voyage_manager.xlsx')

		date_time = datetime.now().date() #+ timedelta(days=1)
		#timer(date_time)
		return HttpResponse(json.dumps('auto'))
	else:
		return HttpResponseRedirect('/hb/user_login')

#def timer(date_time):
	#fixed_date 	   = '2020-12-09'
	#if str(fixed_date)==str(date_time):
	# to      	   = 'santosh@bwesglobal.com'
	# mail_from      = 'santosh@bwesglobal.com'
	# mail_cc 	   = 'santosh@bwesglobal.com'
	# subject 	   = "AUTO MAIL VOYAGE MANAGER LIST"
	# bcc_email 	   = 'santosh@bwesglobal.com'
	# text_content   = 'This is an important message.'
	# select_dir     = os.path.dirname(__file__)
	# html_content   = 'Good day,<br><br><br>Attached is the Voyage Manager data<br><br>From:<br><br>CHM Team'
	# mailto 		   = to
	# cc_email 	   = mail_cc
	# mailsubject    = 'AUTO MAIL VOYAGE MANAGER LIST'
	# msg  		   = EmailMultiAlternatives(mailsubject,text_content,'santosh@bwesglobal.com',[mailto],bcc=[bcc_email],cc=[cc_email])
	# msg.attach_alternative(html_content, "text/html")
	# select_excel_file  = select_dir+"/voyage_manager.xlsx"
	# msg.attach_file(select_excel_file)
	# msg.send()
	# else:
	# 	print '-------nahi aya'




	# return HttpResponse(json.dumps('done'))

def vm_export(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= (my_dir+'/voyage_manager.xlsx')
	filename 	   					= my_dir+'/voyage_manager.xlsx' #Select your file here.
	download_name  					= "voyage_manager.xlsx"
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response