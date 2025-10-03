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
from champ.forms import DocumentForm
from django.contrib.auth.models import User
import math
import urllib2
import urlparse
from django.views.decorators.csrf import csrf_exempt
from decimal import *
from champ import validate_foc as vf
from champ import daily_benchmark
from django.contrib.auth.models import User

def update_password(request):
	if request.user.is_authenticated():	
		user 	  = models.Users.objects.filter(user=request.user)[0]		
		user_type = user.user_type
		user_ID   = user.user_id
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		# vm 		  = models.Voyage_Manager.objects.filter(id=vm_id)[0]
		# vm 		  = vm.vm_name

		context={
		'user_ID' : user_ID,		
		}	
		return render_to_response('champ/data_display/change_password.html',context)
	else:
		return HttpResponseRedirect('/champ/user_login')

def change_update_details(request):
	if request.user.is_authenticated():		
		userID      = request.GET['userID']
		new_pwd     = request.GET['new_pwd']
		#old_pwd     = request.GET['old_pwd']
		conf_pwd    = request.GET['conf_pwd']
		user        = models.Users.objects.filter(user=userID)[0]	
		vm_id       = user.voyage_manager_id
		cl_id       = user.client_id
		
		if new_pwd==conf_pwd:
	 		u = User.objects.get(id=userID)
			u.set_password(conf_pwd)
			u.save()						
	 	else:
	 		return HttpResponse(json.dumps('not_match'))	
		

		chk     = models.new_users.objects.filter(user=userID).count()
		if chk>0:			
			new = models.new_users.objects.filter(user=userID).first()
		else:			
			new = models.new_users()		
		new.user_id				= userID
		new.change_password 	= new_pwd
		new.voyage_manager_id  	= vm_id
		new.client_id  			= cl_id
		new.save()
		
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/champ/user_login')