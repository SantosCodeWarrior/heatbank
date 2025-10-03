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
import os
from django.db import connection
import os, tempfile, zipfile
from django.core.servers.basehttp import FileWrapper
from django.conf import settings
import mimetypes
from shutil import copyfile
import shutil
import requests

#Export
def binary_log(request):
	
	return render_to_response('binary_log.html')

def data_down(request):	
	fp = open('/var/log/mysql/mysql-bin.index')
	log_file_names = fp.read().split('\n')
	all_file_names = ""
	for fl in log_file_names: all_file_names += (fl + " ")	
	try:
		os.remove("/var/log/mysql/as.sql")
	except:
		pass
	today    = datetime.now()
	os.system('mysqlbinlog '+all_file_names+' > /var/log/mysql/as.sql')
	src_dir  = '/var/log/mysql'
	dst_dir  = 'hb/static/destination/'
	src_file = os.path.join(src_dir, 'as.sql')
	asa      = shutil.copy(src_file,dst_dir)	
	dst_file = os.path.join(dst_dir, 'as.sql')
	new_dst_file_name = os.path.join(dst_dir, str(datetime.now())+'.sql')	
	os.rename(dst_file, new_dst_file_name)	
	date    = today+timedelta(days=1)	
	print date
	cursor  = connection.cursor()
	#QUERY 	= "PURGE BINARY LOGS BEFORE '"+str(date)[0:10]+"'"
	QUERY 	= "RESET MASTER"
	cursor.execute(QUERY)
	
	filename      = "/var/log/mysql/as.sql" # Select your file here.
	data  		= open(filename)
	upload_data(data)
	download_name ="as.sql"
	wrapper       = FileWrapper(open(filename))
	content_type  = mimetypes.guess_type(filename)[0]
	response      = HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)    
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response

def upload_data(data):
	import requests
	
	#r = requests.post("http://127.0.0.1:8520/hb/upload_sql_file/",data={'log_string':json.dumps(data.read())})
	# print r.response
	print data.read()