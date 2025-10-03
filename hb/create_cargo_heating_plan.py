from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
import pprint
import os
import time
from collections import Counter
import numpy as np
from django.shortcuts import render_to_response
from django.contrib.auth import authenticate, login
from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import HttpResponseRedirect
from django.core.urlresolvers import reverse
from hb.forms import DocumentForm
from django.contrib.auth.models import User
import math
import urllib2
import urlparse
from django.views.decorators.csrf import csrf_exempt
from decimal import *
import json
from operator import itemgetter
from django.db.models import Sum
import random
#####################################################################################

def tank_details_percentage(request):
	if check_user_type.check_valid(request.user):		
		voyage_id 	  = json.loads(request.GET['voy_id'])[0]	
		route_weather = models.route_weather.objects.filter(voyage_id=voyage_id).order_by('date').first()	
		latest_date   = route_weather.date
		voyage 		  = models.Voyage.objects.filter(id=voyage_id).first()
		ship_name     = voyage.ship.ship_name
		voyage_no 	  = voyage.voyage_no
		client_name   = voyage.voyage_manager.client.client_name
		dht_details   = models.DHT_head.objects.filter(date=latest_date,voyage_id=voyage_id).first()
		dht_tank 	  = models.DHT_tank_wise.objects.filter(dht_head_id=dht_details.id)
		count_tank    = models.DHT_tank_wise.objects.filter(dht_head_id=dht_details.id).count()	
		tank_array    = []	
		chk_dim 	  = models.Tank_Dimension.objects.filter(ship_id=voyage.ship.id).exclude(volume=None).count()
		if chk_dim==0:
			return HttpResponse(json.dumps('check'))
		
		for dt in dht_tank:		
			dim 	   = models.Tank_Dimension.objects.filter(ship_id=voyage.ship.id,tank_id=dt.tank.id).first()
			meter_cube = (dt.quantity)/(dt.cargo.cargo_grade.specific_gravity)	#converting into Metric Ton	
			percent    = (meter_cube/dim.volume)*100
			
			if (dt.tank_id%2==0):
				port =  'S'
			else:
				port = 'P'

			if percent:
				percent = percent
			else:
				percent = 0

			if dt.cargo.melting_point:
				mp  = str(round(dt.cargo.melting_point,1))+u'\N{DEGREE SIGN}'+'C'				
			else:
				mp  = 'NA'			

			if dt.cargo.flash_point:
				fp = str(round(dt.cargo.flash_point,1))+u'\N{DEGREE SIGN}'+'C'
			else:
				fp = 'NA'
				

			if dt.cargo.pour_point:
				pp = str(round(dt.cargo.pour_point,1))+u'\N{DEGREE SIGN}'+'C'
			else:
				pp = 'NA'

			if dt.cargo.cloud_point:
				cp = str(round(dt.cargo.cloud_point,1))+u'\N{DEGREE SIGN}'+'C'
			else:
				cp = 'NA'

			if dt.cargo.specific_gravity:
				sg = str(round(dt.cargo.specific_gravity,1))+u'\N{DEGREE SIGN}'+'C'
			else:
				sg = 'NA'

			if dim.volume<=1000:
				tank_name =  'COT '+'SL '+str(port)
			else:
				tank_name = 'COT '+str(dt.tank.tank_name)
			
			tank_array.append({
				'tank_name'  : tank_name,
				'qty'        : dt.quantity,
				'percent'    : percent,
				'ship_name'  : ship_name,
				'voyage_no'  : voyage_no,
				'grade' 	 : dt.cargo.cargo_grade.cargo_grade_name,
				'pp' 		 : pp,
				'sg' 		 : sg,			
				'ff' 		 : fp,
				'cp'		 : cp,
				'mp' 		 : mp,			
				})
		
		return HttpResponse(json.dumps(tank_array))	
	else:
		return HttpResponseRedirect('/hb/user_login')
	
def stowage_tank(request):

	return render_to_response('data_display/stowage_tank.html')

def ir_details(request):
	if check_user_type.check_valid(request.user):
		voyage_id 	  = json.loads(request.GET['voy_id'])[0]		
		ir_array 	  = []
		ir_details    = models.InitialReport.objects.filter(voyage_id=voyage_id)
		voyage 		  = models.Voyage.objects.filter(id=voyage_id).first()
		total_grade   = voyage.total_grades
		for ir in ir_details:
			if ir.specific_gravity:
				sg = round(ir.specific_gravity,2)
			else:
				sg = ''

			if ir.pour_point:
				pp = round(ir.pour_point,1)
			else:
				pp = ''

			if ir.cloud_point:
				cp = round(ir.cloud_point,1)
			else:
				cp = ''

			if ir.api:
				api = round(ir.api,1)
			else:
				api = ''

			if ir.flash_point:
				fp = round(ir.flash_point,1)
			else:
				fp = ''

			if ir.melting_point:
				mp = round(ir.melting_point,1)
			else:
				mp = ''
			ir_array.append({
				'sg'    : sg,
				'pp'    : pp,
				'cp'    : cp,
				'api'   : api,
				'fp'    : fp,
				'grade' : ir.cargo_grade.cargo_grade_name,
				'total_grade' : total_grade,
				'mp'    : mp,
				})
			
		return HttpResponse(json.dumps(ir_array))
	else:
		return HttpResponseRedirect('/hb/user_login')