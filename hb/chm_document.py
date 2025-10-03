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

from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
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
import os
from hb.forms import CHPDocuments
from django.conf import settings

from hb import check_user_type


#####################################################################################
warnings.filterwarnings("ignore")


@csrf_exempt
def chm_document(request):
	form = CHPDocuments(request.POST, request.FILES)
	client_list = models.Client.objects.all()
	if form.is_valid():
		doc_files = request.FILES['docfile']
		client_id = request.POST['client_list']
		plan_type = "Standard Template" #request.POST['plan_list']
		#type_list = request.POST['type_list']
		chp_date  = datetime.now().date()
		#print '====',doc_files,'==',client_id,'===',plan_type,'====',type_list,'=====',chp_date
		try:
			cli_name = models.Client.objects.filter(id=client_id).first()
		except:
			cli_name = 'CHP Template'
		if client_id!="0":
			check_t  = models.chm_document_uploader.objects.filter(docs_types="0",docs_name=plan_type,link_docs=doc_files,flag=client_id).count()
			#print '====1',check_t
		else:
			check_t  = models.chm_document_uploader.objects.filter(docs_types="0",docs_name=plan_type,link_docs=doc_files).count()
			#print '====2',check_t
		if check_t>1:
			if client_id!="0":
		 		save_db = models.chm_document_uploader.objects.filter(docs_types="0",docs_name=plan_type,link_docs=doc_files,flag=client_id).first()
				#print '====3',save_db
			else:
				save_db = models.chm_document_uploader.objects.filter(docs_types="0",docs_name=plan_type,link_docs=doc_files).first()
				#print '====4',save_db
		else:
		 	save_db = models.chm_document_uploader()
		 	#print '====5',save_db

		if client_id!="0":
			#print '====6'
			dir  = '/var/www/html/heatbank/hb/static/chm_documents/'+str(cli_name.client_name)
			if not os.path.exists(dir):
				os.makedirs(dir)
		else:
			#print '====7'
			dir  = '/var/www/html/heatbank/hb/static/chm_documents/CHP Template/'+str(type_list)
			if not os.path.exists(dir):
				os.makedirs(dir)

		save_db.docs_name	= "Standard Template" #request.POST['plan_list']
		save_db.docs_types  = 0 #request.POST['type_list']
		save_db.link_docs   = doc_files
		save_db.upload_date = chp_date
		if client_id!='0':
			save_db.client_id = client_id
		else:
			save_db.flag   	  = type_list
		save_db.save()
		return HttpResponseRedirect(reverse('chm_document'))
	else:
		form = CHPDocuments()
		documents = models.chm_document_uploader.objects.all()
		return render_to_response('data_display/chm_document.html',{'documents': documents, 'form': form,'client_list':client_list},context_instance=RequestContext(request))

@csrf_exempt
def submit_chm_documents(request):
	if check_user_type.check_valid(request.user):

		return HttpResponse(json.dumps('Done'))
	else:
		return HttpResponseRedirect('/hb/user_login')



def delete_chm_documents(request):
	delID 		= request.GET['delID']
	del_details = models.chm_document_uploader.objects.filter(id=delID).first()
	try:
		os.remove(str(del_details.link_docs))
		models.chm_document_uploader.objects.filter(id=delID).delete()
	except:
		pass

	return HttpResponse(json.dumps('done'))


def client_details(request):
	if check_user_type.check_valid(request.user):
		cl_list = models.Client.objects.all().order_by('client_name')
		client_list =[]
		for c in cl_list:
			client_list.append({
				'id' : c.id,
				'client_name' : c.client_name
				})

		return HttpResponse(json.dumps(client_list))
	else:
		return HttpResponseRedirect('/hb/user_login')


