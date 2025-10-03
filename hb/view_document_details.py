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
from hb.forms import CHPTemplate

#####################################################################################
warnings.filterwarnings("ignore")


def view_document_details(request):
	if check_user_type.check_valid(request.user):

		return render_to_response('data_display/view_document_details.html')
	else:
		return HttpResponseRedirect('/hb/user_login')


def view_chm_documents(request):
	if check_user_type.check_valid(request.user):
		view_document = models.chm_document_uploader.objects.filter(docs_types=0)
		doc_array     = []
		s_no=1
		single_arr = []

		for v in view_document:
			splt_arr = str(v.link_docs).split('/')
# 			arr1 = splt_arr[6]
# 			arr2 = splt_arr[7]
# 			arr3 = splt_arr[8]
			#arr4 = splt_arr[9]
			arr1 		= splt_arr[2]
			arr2 		= splt_arr[3]
			arr3 		= splt_arr[4]
			arr4 		= splt_arr[5]
			try:
				url_link = '/'+str(arr1)+'/'+str(arr2)+'/'+str(arr3)+'/'+str(arr4)
			except:
				url_link = "/static/chm_documents/CHP Template/"

			client_list = v.client.client_name
			cl_id 		= v.client.id


			if v.client.id not in single_arr:
				single_arr.append(v.client.id)

			doc_array.append({
				'id' : v.id,
				'doc_type' 		: v.docs_types,
				'doc_link' 		: str(url_link),#str(v.link_docs),
				'doc_date' 		: str(v.upload_date),
				'doc_name' 		: v.docs_name,
				's_no'	   		: s_no,
				'cl_name'    	: v.client.client_name,
				'client_name'	: client_list,
				'cl_id'			: cl_id,
				})
			s_no+=1


		cl_array =[]
		for c in single_arr:
			clname = models.Client.objects.filter(id=c).first()
			cl_array.append({
				'cl_id' : c,
				'client_name' : clname.client_name
				})

		return HttpResponse(json.dumps(cl_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

def client_details(request):
	if check_user_type.check_valid(request.user):
		cl_list = models.Client.objects.all().order_by('id')
		client_list =[]
		for c in cl_list:
			client_list.append({
				'id' : c.id,
				'client_name' : c.client_name
				})

		return HttpResponse(json.dumps(client_list))
	else:
		return HttpResponseRedirect('/hb/user_login')


def view_get_id_documents(request):
	if check_user_type.check_valid(request.user):
		import os.path
		client_id 	  = json.loads(request.GET['client_id'])[0]
		view_document = models.chm_document_uploader.objects.filter(client_id=client_id)
		docx_array     = []
		s_no=1
		for v in view_document:
			splt_arr 	= str(v.link_docs).split('/')
# 			arr1 		= splt_arr[6]
# 			arr2 		= splt_arr[7]
# 			arr3 		= splt_arr[8]
# 			arr4 		= splt_arr[9]
			arr1 		= splt_arr[2]
			arr2 		= splt_arr[3]
			arr3 		= splt_arr[4]
			arr4 		= splt_arr[5]
			url_link 	= '/'+str(arr1)+'/'+str(arr2)+'/'+str(arr3)+'/'+str(arr4)
			client_list = v.client.client_name
			cl_id 		= v.client.id
			if splt_arr[5].endswith('.xlsx') or splt_arr[5].endswith('.xls'):
				icon_logo = '/static/img/excel.png'
			elif splt_arr[5].endswith('.docx') or splt_arr[5].endswith('.doc'):
				icon_logo = '/static/img/doc.png'
			elif splt_arr[5].endswith('.pdf'):
				icon_logo = '/static/img/pdf.jpg'
			else:
				icon_logo = '/static/img/download.png'

			if v.docs_types=="0":
				doc_type = ''
			else:
				doc_type = v.docs_types

			file_name_extension = os.path.splitext(arr4)[0]
			docx_array.append({
				'id' : v.id,
				'doc_type' 		: doc_type,
				'doc_link' 		: str(url_link),#str(v.link_docs),
				'doc_date' 		: str(v.upload_date),
				'doc_name' 		: v.docs_name,
				's_no'	   		: s_no,
				'cl_name'    	: v.client.client_name,
				'client_list'	: client_list,
				'cl_id'			: cl_id,
				'icon_logo'		: icon_logo,
				'file_name'		: file_name_extension
				})
			s_no+=1

		return HttpResponse(json.dumps(docx_array))
	else:
		return HttpResponseRedirect('/hb/user_login')


@csrf_exempt
def chp_template(request):
	form = CHPTemplate(request.POST, request.FILES)
	if form.is_valid():
		doc_files = request.FILES['chp_file']
		plan_type = "CHP Template"
		type_list = request.POST['type_list']
		chp_date  = datetime.now().date()
		check_t   = models.chm_document_uploader.objects.filter(docs_name=plan_type,link_docs=doc_files).exclude(docs_types="0").count()
		if check_t>1:
			save_db = models.chm_document_uploader.objects.filter(docs_name=plan_type,link_docs=doc_files).exclude(docs_types="0").first()
		else:
		 	save_db = models.chm_document_uploader()

		dir  = '/var/www/html/heatbank/hb/static/chm_documents/CHP Template/'+str(type_list)
		if not os.path.exists(dir):
			os.makedirs(dir)

		save_db.docs_name	= plan_type #request.POST['plan_list']
		save_db.docs_types  = request.POST['type_list']
		save_db.link_docs   = doc_files
		save_db.upload_date = chp_date
		try:
			save_db.client_id = client_id
		except:
			save_db.flag   	  = type_list
		save_db.save()
		return HttpResponseRedirect(reverse('chp_template'))
	else:
		form = CHPTemplate()
		chp_tmp = models.chm_document_uploader.objects.all()
		return render_to_response('data_display/chp_template.html',{'chp_tmp': chp_tmp, 'form': form},context_instance=RequestContext(request))

def view_chm_template(request):
	if check_user_type.check_valid(request.user):
		view_document = models.chm_document_uploader.objects.all().exclude(docs_types="0")
		chm_array     = []
		s_no 		  = 1
		single_arr    = []

		for v in view_document:
			splt_arr = str(v.link_docs).split('/')
# 			arr1 = splt_arr[6]
# 			arr2 = splt_arr[7]
# 			arr3 = splt_arr[8]
# 			arr4 = splt_arr[9]
			arr1 		= splt_arr[2]
			arr2 		= splt_arr[3]
			arr3 		= splt_arr[4]
			arr4 		= splt_arr[5]
			try:
				url_link = '/'+str(arr1)+'/'+str(arr2)+'/'+str(arr3)+'/'+str(arr4)
			except:
				url_link = "/static/chm_documents/CHP Template/"

			if v.docs_types=="Deck Heater":
				doc_ka_name = "deck"
			if v.docs_types=='Heating Coils':
				doc_ka_name = "coil"

			if v.docs_types not in single_arr:
				single_arr.append(v.docs_types)




			chm_array.append({
				'id'            : v.id,
				'doc_type' 		: v.docs_types,
				'doc_link' 		: str(url_link),
				'doc_date' 		: str(v.upload_date),
				'doc_name' 		: v.docs_name,
				's_no'	   		: s_no,
				'doc_ka_name'   : doc_ka_name
				})

			s_no+=1

		cl_array =[]
		for i in single_arr:
			if i=='Deck Heater':
				flag_name = 'deck'
				doc_type = 'Deck Heater'
			if i=='Heating Coils':
				flag_name = 'coil'
				doc_type = 'Heating Coils'

			cl_array.append({
				'doc_list' : flag_name,
				'doc_type' : doc_type
				})


		return HttpResponse(json.dumps(cl_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_chm_template(request):
	if check_user_type.check_valid(request.user):
		flag = json.loads(request.GET['flag'])[0]
		#print '=======',flag
		if flag=='deck':
			flag_name = 'Deck Heater'
		if flag=='coil':
			flag_name = 'Heating Coils'

		view_document = models.chm_document_uploader.objects.filter(docs_types=flag_name).exclude(docs_types="0")
		chm_list = []
		s_no=1
		for c in view_document:
			splt_arr = str(c.link_docs).split('/')
# 			arr1 = splt_arr[6]
# 			arr2 = splt_arr[7]
# 			arr3 = splt_arr[8]
# 			arr4 = splt_arr[9]
# 			arr5 = splt_arr[10]
			arr1 		= splt_arr[2]
			arr2 		= splt_arr[3]
			arr3 		= splt_arr[4]
			arr4 		= splt_arr[5]
			arr5 		= splt_arr[6]
			#url_link 	= '/'+str(arr1)+'/'+str(arr2)+'/'+str(arr3)+'/'+str(arr4)
			try:
				url_link 	= '/'+str(arr1)+'/'+str(arr2)+'/'+str(arr3)+'/'+str(arr4)+'/'+str(arr5)
			except:
				url_link = "/static/chm_documents/CHP Template/"

			file_name_extension = os.path.splitext(arr5)[0]
			if splt_arr[5].endswith('.xlsx') or splt_arr[5].endswith('.xls'):
				icon_logo = '/static/img/excel.png'
			elif splt_arr[5].endswith('.docx') or splt_arr[5].endswith('.doc'):
				icon_logo = '/static/img/doc.png'
			elif splt_arr[5].endswith('.pdf'):
				icon_logo = '/static/img/pdf.jpg'
			else:
				icon_logo = '/static/img/download.png'

			#print '========',url_link

			chm_list.append({
				'id' : c.id,
				'doc_type' 		: c.docs_types,
				'doc_link' 		: str(url_link),
				'doc_date' 		: str(c.upload_date),
				'doc_name' 		: file_name_extension,#c.docs_name,
				's_no'	   		: s_no,
				'icon_logo' 	: icon_logo,
				})
			s_no+=1
			#print '========',chm_list
		return HttpResponse(json.dumps(chm_list))
	else:
		return HttpResponseRedirect('/hb/user_login')


def view_chm_template_details(request):
	if check_user_type.check_valid(request.user):

		return render_to_response('data_display/view_chm_template_details.html')
	else:
		return HttpResponseRedirect('/hb/user_login')


# def get_delete_documents(request):
# 	if check_user_type.check_valid(request.user):
# 		delID       = request.GET['delID']
# 		chk_files   = models.chm_document_uploader.objects.filter(id=delID).first()
# 		check_split = chk_files.link_docs
# 		try:
# 		    #print('a')
# 			os.remove(str(check_split))
# 			models.chm_document_uploader.objects.filter(id=delID).delete()
# 		except:
# 			pass

# 		return HttpResponse(json.dumps('done'))
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

def get_delete_documents(request):
	if check_user_type.check_valid(request.user):
		delID       = request.GET['delID']
		chk_files   = models.chm_document_uploader.objects.filter(id=delID)
		for c in chk_files:
			check_split = c.link_docs
			try:
				#print('a')
				os.remove(str(check_split))

			except:
				pass
		models.chm_document_uploader.objects.filter(id=delID).delete()

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')