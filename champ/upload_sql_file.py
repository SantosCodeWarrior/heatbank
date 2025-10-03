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
from django.views.decorators.csrf import csrf_exempt
import sys, MySQLdb
import datetime, time
from subprocess import Popen, PIPE
def import_export(request):
	print 'ok'
	#cursor   = connection.cursor()
	#path 	 = "champ/python-champ/hb/static/log_files/"
	#dirs 	 = os.listdir(path)
	#sql_data = dirs[0]
	#from subprocess import Popen, PIPE
	#process = Popen(['mysql', 'bossbwtw$heatbank', '-u', 'bossbwtw', '-p', 'boss@123'],stdout=PIPE, stdin=PIPE)
	#output = process.communicate('source ' + '/home/bossbwtw/champ/python-champ/hb/static/log_files/as.sql')[0]
 #	sql = "source "+sql_data+";"
#	try:
 	 #   cursor.execute (sql)
 #	except:
 	 #	pass
#
	return render_to_response('champ/data_display/upload_sql_file.html',{})

@csrf_exempt
def upload_sql_file(request):
    if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
    	cursor   = connection.cursor()
    	path 	 = "champ/python-champ/hb/static/log_files/"
    	dirs 	 = os.listdir(path)
    	#sql_data = dirs[0]
    	from subprocess import Popen, PIPE
    	process = Popen(['mysql', 'bossbwtw$heatbank', '-u', 'bossbwtw', '-p', 'boss@123'],stdout=PIPE, stdin=PIPE)
    	output = process.communicate('source ' + 'champ/python-champ/hb/static/log_files/as.sql')[0]
     	#sql = "source "+sql_data+";"
    	try:
     	    cursor.execute (sql)
     	except:
     	 	pass
    else:
        return HttpResponseRedirect('/champ/user_login')

	return HttpResponse(json.dumps('Done'))