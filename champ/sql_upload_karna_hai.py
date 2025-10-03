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
from subprocess import Popen, PIPE
import shutil
import os, sys

def sql_upload_karna_hai(request):
    if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
        print 'ok'
    else:
        return HttpResponseRedirect('/hb/user_login')

    return render_to_response('data_display/sql_upload_karna_hai.html')

@csrf_exempt
def upload_log_file(request):
    if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
    	del_file = models.Bin_File.objects.all()
    	try:
    		del_file.delete()
    		shutil.rmtree('champ/python-champ/hb/static/log_files')
    	except:
    		pass
    	newpath = 'champ/python-champ/hb/static/log_files'

    	if not os.path.exists(newpath):
    		os.makedirs(newpath)

    	for f in request.FILES:
    		bin_log_model  = models.Bin_File()
    		bin_log_model.log_file = request.FILES[f]
    		bin_log_model.save()

     	cursor   = connection.cursor()
     	for line in open("champ/python-champ/hb/static/log_files/as.sql"):
     	    try:
     	        cursor.execute(line)
     	    except:
     	        pass
     	connection.close()
    else:
        return HttpResponseRedirect('/hb/user_login')



# 	path = "champ/python-champ/hb/static/log_files/"
# 	dirs = os.listdir(path)
# 	sql_data = dirs[0]



    #for line in open("champ/python-champ/hb/static/log_files/as.sql"):
    #    cursor.execute(line)
   # connection.close()


    #path 	 = "champ/python-champ/hb/static/log_files/"
    #dirs 	 = os.listdir(path)
    #sql_data = dirs[0]

	#process = Popen(['mysql','-h','mysql.server', 'bossbwtw$heatbank', '-u', 'bossbwtw', '-p', 'boss@123'],stdout=PIPE, stdin=PIPE)
	#output = process.communicate('source ' + 'as.sql'+';')[0]
   # sql = "source "+sql_data+";"
    #try:
   #     cursor.execute (sql)
   # except:
  	 #	pass

    return HttpResponse(json.dumps('Done'))

