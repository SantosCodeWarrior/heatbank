from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime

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


def select_ship(request):
	if request.user.is_authenticated():
		user       = models.Users.objects.filter(user=request.user)[0]
		user_type  = user.user_type
		vm_id      = user.voyage_manager_id
		shp_id     = user.ship_id
		cl_id      = user.client_id
		date11     = datetime.now() - timedelta(days=120) #120 day
		date1      = date11.strftime('%Y-%m-%d')		
		ship_list  = models.Voyage.objects.filter(ship__pool__client_id=cl_id,cancel_voyage=None,pv_complete_date=None,max_etd_discharge__gte=date1)
		ship_array = []
		for x in ship_list:			
			ship_array.append({
				'ship_name' : x.ship.ship_name,
				'id' 	    : x.ship.id,	
				'voyage_no' : x.voyage_no,		
				})
		context={
		'ship_list' : ship_array,
		}
		return render_to_response("champ/data_display/etherm.html", context)
	else:
		return HttpResponseRedirect('/champ/user_login')


def voyage_handler(request):
	if request.user.is_authenticated():
		user       = models.Users.objects.filter(user=request.user)[0]
		user_type  = user.user_type
		vm_id      = user.voyage_manager_id
		shp_id     = user.ship_id
		cl_id      = user.client_id	
		ship_id 	= request.GET['id']		
		voyage_list = models.Voyage.objects.filter(ship=ship_id,ship__pool__client_id=cl_id,cancel_voyage=None,pv_complete_date=None)
		voyage 		= []
		for v in voyage_list:
			voyage.append({
				'id':v.id,
				'voyage_no':v.voyage_no,
				})
		return HttpResponse(json.dumps(voyage))
	else:
		return HttpResponseRedirect('/hb/user_login')