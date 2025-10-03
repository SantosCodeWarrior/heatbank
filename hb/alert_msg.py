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

def alert_msg(request):
	if check_user_type.check_valid(request.user):
		get_pending_pv 	= models.Voyage.objects.filter(pv_complete_date=None,cancel_voyage=None)
		
		pv_array 	   	= []		
		for x in get_pending_pv:
			dht_details = models.DHT_head.objects.filter(voyage_id=x.id).exclude(idl=None).order_by('-date').first()
			try:
				next_curr_date 	= dht_details.date + timedelta(days=3)			
				if next_curr_date.date()>=x.max_etd_discharge:
					if x.pv_status=='1':
					 	tag= "From PV Module"
					 	ship_name = x.ship.ship_name
					else:
					 	tag= "From Current Voyages"
					 	ship_name = x.ship.ship_name

					pv_array.append({
					    'client_name'	: str(x.ship.pool.client.client_name)+" - "+str(x.ship.pool.pool_name),
						'ship_name' 	: ship_name,
						'voyage_no' 	: x.voyage_no,		
						'tags' 			: tag,								
					})
			except:
				pass
		
		context={
			'pv_array' : pv_array,			
		}
		
		return render_to_response("data_display/alert_msg.html",context)		
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def sent_mail_list(request):
	if check_user_type.check_valid(request.user):
		send_data 		= json.loads(request.POST['send_data'])
		tt_row 			= request.POST['tt_row']
		html_content    = '<body><br>Good Day Heating Team,<br><br>Please note list of Pending Post Voyage Reports for your reference and action--<br><br>Total Number of Pending Post Voyage Reports -'+str(tt_row)+'<br><br><table class="table table-bordered" style="width: 80%;font-size:12px;border-collapse: collapse;" border="1">'+(send_data)+'</table><br><br><br><br><b>Thanks & Best Regards</b><br>IT Team</body>'
		mailto 		   	= 'suhail.gurung@bwesglobal.com'
		bbc_mail        = 'rajender@bwesglobal.com'
		cc_email 	   	= 'santosh@bwesglobal.com'		
		mailsubject    	= '********** Total Pending Post Voyage Report (PVR) : '+str(tt_row)+'**********'
		text_content 	= 'This is an important message.'
		msg 			= EmailMultiAlternatives(mailsubject, text_content, 'santosh@bwesglobal.com',[mailto],cc=[cc_email],bcc=[bbc_mail])
		msg.attach_alternative(html_content, "text/html")
		msg.send()


		return HttpResponse(json.dumps('sent'))
 	else:
 		return HttpResponseRedirect('/hb/user_login')