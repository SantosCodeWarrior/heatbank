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
import pdfkit
import webbrowser
#####################################################################################
from hb import check_user_type

import smtplib
import pprint
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from django.core.mail import EmailMultiAlternatives
from email.MIMEImage import MIMEImage

warnings.filterwarnings("ignore")

def alert_chp_msgs(request):
	if check_user_type.check_valid(request.user):
		get_pending_chp 	= models.Voyage.objects.filter(pv_complete_date=None,cancel_voyage=None).order_by('id')		
		chp_pending 		= []
		curr_date 			= datetime.now().date()
		current_dates		= datetime.now().date() + timedelta(days=2)
		for c in get_pending_chp:
			chp_date     	= models.InitialReport.objects.filter(voyage = c.id).order_by('-chp_end_date')[0]			
			last_dates 		= chp_date.chp_end_date
			cl_name     	= str(c.ship.pool.client.client_name)+' -- '+str(c.ship.pool.pool_name)
			if last_dates!=None:
				t=0
				if (last_dates).date()>=curr_date:
					cursor 			= connection.cursor()					
					CHK_CHP  		= 'SELECT count(update_date) FROM hb_cargoheatingplan WHERE voyage_id='+str(c.id)+' GROUP BY update_date;'
					cursor.execute(CHK_CHP)
					focs = cursor.fetchall()
					t=0
					if len(focs)>1:
						t+=1

					if len(focs)==1:
						status_chp = 'First Time'
					else:
						status_chp = ''			


					chp_pending.append({
						'vessel_names'  : c.ship.ship_name,
						'voyage_no'     : c.voyage_no,
						'client_name'   : cl_name,
						'tags'		    : status_chp,
						'current_dates' : (curr_date),
						'till_chp_date' : (last_dates),
						'voyage_id'		: c.id,
					})

		context={
			'chp_pending' : chp_pending
		}

		return render_to_response("data_display/alert_chp_msg.html",context)		
	else:
		return HttpResponseRedirect('/hb/user_login')

# @csrf_exempt
# def sent_chp_mail(request):
# 	if check_user_type.check_valid(request.user):
# 		send_data 		= json.loads(request.POST['send_data'])
# 		tt_row 			= request.POST['tt_row']
# 		html_content    = '<body><br>Good Day Heating Team,<br><br>Please note list of Pending Post Voyage Reports for your reference and action--<br><br>Total Number of Pending Post Voyage Reports -'+str(tt_row)+'<br><br><table class="table table-bordered" style="width: 80%;font-size:12px;border-collapse: collapse;" border="1">'+(send_data)+'</table><br><br><br><br><b>Thanks & Best Regards</b><br>IT Team</body>'
# 		mailto 		   	= 'suhail.gurung@bwesglobal.com'
# 		bbc_mail        = 'rajender@bwesglobal.com'
# 		cc_email 	   	= 'santosh@bwesglobal.com'		
# 		mailsubject    	= '********** Total Pending Post Voyage Report (PVR) : '+str(tt_row)+'**********'
# 		text_content 	= 'This is an important message.'
# 		msg 			= EmailMultiAlternatives(mailsubject, text_content, 'santosh@bwesglobal.com',[mailto],cc=[cc_email],bcc=[bbc_mail])
# 		msg.attach_alternative(html_content, "text/html")
# 		msg.send()


# 		return HttpResponse(json.dumps('sent'))
#  	else:
#  		return HttpResponseRedirect('/hb/user_login')



