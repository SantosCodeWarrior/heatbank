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
#####################################################
from hb import check_user_type

def view_rob_detail(request):
	if check_user_type.check_valid(request.user):
		voy_id 		= request.GET['voyage_id']
		dht_details = models.DHT_head.objects.filter(voyage_id=voy_id).order_by('date')
		voyage      = models.Voyage.objects.filter(id=voy_id).first()
		ship_name   = voyage.ship.ship_name
		voyage_no   = voyage.voyage_no
		rob_array   = []
		c=0
		for dh in dht_details:
			rob_detais = models.DHT_ROBS.objects.filter(dht_id=dh.id)

			for r in rob_detais:
				rob_array.append({
					'dhtid'			     : False,#r.dht_id,
					'date'               : str(dh.date),
					'rob_hsfo'           : r.rob_hsfo,
					'rob_lsfo'           : r.rob_lsfo,
					'rob_vlsfo'	         : r.rob_vlsfo,
					'rob_ulsfo' 	     : r.rob_ulsfo,
					'rob_mgo' 	         : r.rob_mgo,
					'rob_lsmgo'          : r.rob_lsmgo,
					'rob_mdo'	         : r.rob_mdo,

					'me_hsfo'            : r.me_hsfo,
					'me_lsfo'	         : r.me_lsfo,
					'me_vlsfo'	         : r.me_vlsfo,
					'me_ulsfo' 	     	 : r.me_ulsfo,
					'me_mgo' 			 : r.me_mgo,
					'me_lsmgo' 	         : r.me_lsmgo,
					'me_mdo' 			 : r.me_mdo,

					'ae_hsfo' 			 : r.ae_hsfo,
					'ae_lsfo' 			 : r.ae_lsfo,
					'ae_vlsfo'	         : r.ae_vlsfo,
					'ae_ulsfo' 	     	 : r.ae_ulsfo,
					'ae_mgo' 			 : r.ae_mgo,
					'ae_lsmgo' 			 : r.ae_lsmgo,
					'ae_mdo' 			 : r.ae_mdo,

					'tank_hsfo' 		 : r.tank_hsfo,
					'tank_lsfo' 		 : r.tank_lsfo,
					'tank_vlsfo'	     : r.tank_vlsfo,
					'tank_ulsfo' 	   	 : r.tank_ulsfo,
					'tank_mgo' 			 : r.tank_mgo,
					'tank_lsmgo' 		 : r.tank_lsmgo,
					'tank_mdo' 			 : r.tank_mdo,

					'blst_hsfo' 		 : r.blst_hsfo,
					'blst_lsfo' 		 : r.blst_lsfo,
					'blst_vlsfo'	     : r.blst_vlsfo,
					'blst_ulsfo' 	   	 : r.blst_ulsfo,
					'blst_mgo' 			 : r.blst_mgo,
					'blst_lsmgo' 		 : r.blst_lsmgo,
					'blst_mdo' 			 : r.blst_mdo,

					'cargo_hsfo' 		 : r.cargo_hsfo,
					'cargo_lsfo' 		 : r.cargo_lsfo,
					'cargo_vlsfo'	     : r.cargo_vlsfo,
					'cargo_ulsfo' 	   	 : r.cargo_ulsfo,
					'cargo_mgo' 		 : r.cargo_mgo,
					'cargo_lsmgo' 		 : r.cargo_lsmgo,
					'cargo_mdo' 		 : r.cargo_mdo,

					'power_hsfo' 		 : r.power_hsfo,
					'power_lsfo' 		 : r.power_lsfo,
					'power_vlsfo'	     : r.power_vlsfo,
					'power_ulsfo' 	   	 : r.power_ulsfo,
					'power_mgo' 		 : r.power_mgo,
					'power_lsmgo' 		 : r.power_lsmgo,
					'power_mdo' 		 : r.power_mdo,

					'boiler_other_hsfo'  : r.boiler_other_hsfo,
					'boiler_other_lsfo'  : r.boiler_other_lsfo,
					'boiler_other_vlsfo' : r.boiler_other_vlsfo,
					'boiler_other_ulsfo' : r.boiler_other_ulsfo,
					'boiler_other_mgo' 	 : r.boiler_other_mgo,
					'boiler_other_lsmgo' : r.boiler_other_lsmgo,
					'boiler_other_mdo' 	 : r.boiler_other_mdo,

					'other_hsfo' 		 : r.other_hsfo,
					'other_lsfo' 		 : r.other_lsfo,
					'other_vlsfo'	     : r.other_vlsfo,
					'other_ulsfo' 	   	 : r.other_ulsfo,
					'other_mgo' 		 : r.other_mgo,
					'other_lsmgo' 		 : r.other_lsmgo,
					'other_mdo' 		 : r.other_mdo,

					'dht_id'			 : r.dht_id,
					'ship_name' 		 : ship_name,
					'voyage_no' 		 : voyage_no,
					})



		context={
		'rob_array' : rob_array,
		}
		#print '---------------------------'
		#print context

		return HttpResponse(json.dumps(rob_array))
	else:
		return HttpResponseRedirect('/hb/user_login')



def view_base_rob(request):
	if check_user_type.check_valid(request.user):
		return render_to_response('data_display/view_rob_details.html')
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def updating_rob_details(request):
	if check_user_type.check_valid(request.user):
		rob_details = json.loads(request.POST['rob_details'])
		voy_id 		= request.POST['voyage_id']
		for x in rob_details:
			update_rob_dht 					  = models.DHT_ROBS.objects.filter(dht_id=x['dht_id']).first()
			update_rob_dht.rob_hsfo           = x['rob_hsfo']
			update_rob_dht.rob_lsfo           = x['rob_lsfo']
			update_rob_dht.rob_lsmgo          = x['rob_lsmgo']
			update_rob_dht.rob_mgo	          = x['rob_mgo']
			update_rob_dht.rob_mdo	          = x['rob_mdo']
			update_rob_dht.rob_ulsfo          = x['rob_ulsfo']
			update_rob_dht.rob_vlsfo          = x['rob_vlsfo']

			update_rob_dht.me_hsfo            = x['me_hsfo']
			update_rob_dht.me_lsfo	          = x['me_lsfo']
			update_rob_dht.me_lsmgo 	      = x['me_lsmgo']
			update_rob_dht.me_mgo			  = x['me_mgo']
			update_rob_dht.me_mdo 			  = x['me_mdo']
			update_rob_dht.me_ulsfo           = x['me_ulsfo']
			update_rob_dht.me_vlsfo           = x['me_vlsfo']

			update_rob_dht.ae_hsfo 		   	  = x['ae_hsfo']
			update_rob_dht.ae_lsfo 		      = x['ae_lsfo']
			update_rob_dht.ae_lsmgo		      = x['ae_lsmgo']
			update_rob_dht.ae_mgo 			  = x['ae_mgo']
			update_rob_dht.ae_mdo 			  = x['ae_mdo']
			update_rob_dht.ae_ulsfo           = x['ae_ulsfo']
			update_rob_dht.ae_vlsfo           = x['ae_vlsfo']

			update_rob_dht.tank_hsfo		  = x['tank_hsfo']
			update_rob_dht.tank_lsfo 		  = x['tank_lsfo']
			update_rob_dht.tank_lsmgo 		  = x['tank_lsmgo']
			update_rob_dht.tank_mgo		      = x['tank_mgo']
			update_rob_dht.tank_mdo		      = x['tank_mdo']
			update_rob_dht.tank_ulsfo         = x['tank_ulsfo']
			update_rob_dht.tank_vlsfo         = x['tank_vlsfo']

			update_rob_dht.blst_hsfo 		  = x['blst_hsfo']
			update_rob_dht.blst_lsfo 		  = x['blst_lsfo']
			update_rob_dht.blst_lsmgo		  = x['blst_lsmgo']
			update_rob_dht.blst_mgo 		  = x['blst_mgo']
			update_rob_dht.blst_mdo 		  = x['blst_mdo']
			update_rob_dht.blst_ulsfo         = x['blst_ulsfo']
			update_rob_dht.blst_vlsfo         = x['blst_vlsfo']

			update_rob_dht.cargo_hsfo 		  = x['cargo_hsfo']
			update_rob_dht.cargo_lsfo 		  = x['cargo_lsfo']
			update_rob_dht.cargo_lsmgo		  = x['cargo_lsmgo']
			update_rob_dht.cargo_mgo 		  = x['cargo_mgo']
			update_rob_dht.cargo_mdo 		  = x['cargo_mdo']
			update_rob_dht.cargo_ulsfo        = x['cargo_ulsfo']
			update_rob_dht.cargo_vlsfo        = x['cargo_vlsfo']

			update_rob_dht.power_hsfo 		  = x['power_hsfo']
			update_rob_dht.power_lsfo 		  = x['power_lsfo']
			update_rob_dht.power_lsmgo		  = x['power_lsmgo']
			update_rob_dht.power_mgo 		  = x['power_mgo']
			update_rob_dht.power_mdo 		  = x['power_mdo']
			update_rob_dht.power_ulsfo        = x['power_ulsfo']
			update_rob_dht.power_vlsfo        = x['power_vlsfo']

			update_rob_dht.boiler_other_hsfo  = x['boiler_other_hsfo']
			update_rob_dht.boiler_other_lsfo  = x['boiler_other_lsfo']
			update_rob_dht.boiler_other_lsmgo = x['boiler_other_lsmgo']
			update_rob_dht.boiler_other_mgo   = x['boiler_other_mgo']
			update_rob_dht.boiler_other_mdo   = x['boiler_other_mdo']
			update_rob_dht.boiler_other_ulsfo = x['boiler_other_ulsfo']
			update_rob_dht.boiler_other_vlsfo = x['boiler_other_vlsfo']

			update_rob_dht.other_hsfo		  = x['other_hsfo']
			update_rob_dht.other_lsfo 		  = x['other_lsfo']
			update_rob_dht.other_lsmgo 		  = x['other_lsmgo']
			update_rob_dht.other_mgo		  = x['other_mgo']
			update_rob_dht.other_mdo		  = x['other_mdo']
			update_rob_dht.other_ulsfo        = x['other_ulsfo']
			update_rob_dht.other_vlsfo        = x['other_vlsfo']
			update_rob_dht.save()

			try:
				details   		   				  = models.DHT_head.objects.filter(voyage_id=voy_id,id= x['dht_id']).first()
				details.ch_FO      				  = float(x['cargo_hsfo'])
				details.ch_MGO  				  = float(x['cargo_mgo'])
				details.ch_LSFO 				  = float(x['cargo_lsfo'])
				details.ch_LSMGO 				  = float(x['cargo_lsmgo'])
				details.ch_MDO   				  = float(x['cargo_mdo'])
				details.ch_ulsfo   				  = float(x['cargo_ulsfo'])
				details.ch_vlsfo   				  = float(x['cargo_vlsfo'])

				details.power_FO 		  = float(x['power_hsfo'])
				details.power_LSFO 		  = float(x['power_lsfo'])
				details.power_LSMGO		  = float(x['power_lsmgo'])
				details.power_MGO 		  = float(x['power_mgo'])
				details.power_MDO 		  = float(x['power_mdo'])
				details.power_ulsfo       = float(x['power_ulsfo'])
				details.power_vlsfo       = float(x['power_vlsfo'])
			except:
				pass

			sum_foc 						  = float(x['cargo_hsfo'])+float(x['cargo_mgo'])+float(x['cargo_lsfo'])+float(x['cargo_mdo'])+float(x['cargo_lsmgo'])+float(x['cargo_ulsfo'])+float(x['cargo_vlsfo'])+float(x['power_hsfo'])+float(x['power_lsfo'])+float(x['power_lsmgo'])+float(x['power_mgo'])+float(x['power_mdo'])+float(x['power_ulsfo'])+float(x['power_vlsfo'])
			details.ch_total_consumption      = sum_foc
			details.boiler_cargo_heating_foc  = sum_foc
			details.save()

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def delete_rob_details(request):
	if check_user_type.check_valid(request.user):
		rob_details = json.loads(request.POST['rob_details'])
		voy_id 		= request.POST['voyage_id']

		for x in rob_details:
			if x['dhtid']==True:
				# dht_details = models.DHT_head.objects.filter(voyage_id=voy_id)
				# for v in dht_details:
				# 	models.DHT_ROBS.objects.filter(dht_id=v.id).delete()

				models.DHT_ROBS.objects.filter(dht_id=x['dht_id']).delete()
				return HttpResponse(json.dumps('delete'))
			elif x['dhtid']==False:
				return HttpResponse(json.dumps('check'))
			else:
				pass

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')
# @csrf_exempt
# def total_rob_details(request):
# 	if check_user_type.check_valid(request.user):
# 		voy_id 		= request.POST['voyage_id']
# 		dht_details = models.DHT_head.objects.filter(voyage_id=voy_id)
# 		dr = 0
# 		c  = 0
# 		for d in dht_details:
# 			chk_foc = (d.ch_FO+d.ch_MGO+d.ch_LSFO+d.ch_LSMGO+d.ch_MDO+d.ch_ulsfo+d.ch_vlsfo)
# 			dr+=chk_foc

# 			rob_detais = models.DHT_ROBS.objects.filter(dht_id=d.id)
# 			for b in rob_detais:
# 				tot = (b.cargo_hsfo+ b.cargo_lsfo+b.cargo_lsmgo+b.cargo_mgo+b.cargo_mdo+b.cargo_ulsfo+b.cargo_vlsfo)
# 				c+=tot
# 		try:
# 			tot_foc = round(c,2)
# 		except:
# 			tot_foc = 0.0

# 		# if dr!=tot_foc:
# 		# 	return HttpResponse(json.dumps('nahi'))
# 		# else:
# 		# 	pass
# 		return HttpResponse(json.dumps(tot_foc))
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def total_rob_details(request):
	if check_user_type.check_valid(request.user):
		voy_id 		= request.POST['voyage_id']
		dht_details = models.DHT_head.objects.filter(voyage_id=voy_id)
		dr = 0
		c  = 0
		for d in dht_details:
			chk_foc = (d.ch_FO+d.ch_MGO+d.ch_LSFO+d.ch_LSMGO+d.ch_MDO+d.ch_ulsfo+d.ch_vlsfo+d.power_FO+d.power_MGO+d.power_LSFO+d.power_LSMGO+d.power_MDO+d.power_ulsfo+d.power_vlsfo)
			dr+=chk_foc

			rob_detais = models.DHT_ROBS.objects.filter(dht_id=d.id)
			for b in rob_detais:
				tot = (b.cargo_hsfo+b.cargo_lsfo+b.cargo_lsmgo+b.cargo_mgo+b.cargo_mdo+b.cargo_ulsfo+b.cargo_vlsfo+b.power_hsfo+b.power_lsfo+b.power_lsmgo+b.power_mgo+b.power_mdo+b.power_ulsfo+b.power_vlsfo)
				c+=tot
		try:
			tot_foc = round(c,2)
		except:
			tot_foc = 0.0

		# if dr!=tot_foc:
		# 	return HttpResponse(json.dumps('nahi'))
		# else:
		# 	pass
		return HttpResponse(json.dumps(tot_foc))
	else:
		return HttpResponseRedirect('/hb/user_login')

