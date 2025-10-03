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
################################################
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from hb.forms import DocumentForm
################################################
from hb import check_user_type
import re


def create_form(request):
	if check_user_type.check_valid(request.user):
		# single_ship    = []
		voyage_details = models.Ship.objects.all()
		# for vg in voyage_details:
		# 	if vg.ship_name not in single_ship:
		# 		single_ship.append(vg.ship_name)

		vg_array = []
		for s in voyage_details:
			# ship_details = models.Ship.objects.filter(ship_name=s).first()
			vg_array.append({
				'id' 		    : s.id,
				'mail_id'       : s.pool.client.email,
				'ship_name'     : s.ship_name.strip(),
				'pool_name'     : s.pool.pool_name,
				'dead_weight' 	: s.dead_weight,
				})

		context={
			'vg_array' 	: vg_array,
		}
		return render_to_response("data_display/create_form.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def save_pre_define_template(request):
	vessel = request.POST['vessel']
	link   = '/hb/Mirror_template/offline_form.html#ir'+str(vessel)
	return HttpResponse(json.dumps(link))


def offline_form(request):
	if check_user_type.check_valid(request.user):
		if 'ship_id' not in request.GET:
			return HttpResponseRedirect('/hb/user_login')

		ship 	   = models.Ship.objects.filter(id=request.GET['ship_id']).first()
		tank 	   = ship.num_of_tanks
		cargo_list = models.Cargo_Grade.objects.all().order_by('cargo_grade_name')
		cargo_arr  = []
		load_array = []
		for c in cargo_list:
			cargo_arr.append({
				'value' : str(c.id),
				'name'  : c.cargo_grade_name.strip(),
				})

		loading_details  = models.Port.objects.all().order_by('port_name')
		l_list = []
		for lp in loading_details:
			try:
				port_namel = lp.port_name.split('/')
				split_port = port_namel[0]
				port_name  = split_port.split(',')
				if port_name[0]	not in l_list:
					l_list.append(port_name[0])
			except:
				xport_name = ''
		for p in l_list:
			load_array.append({
				'port_name' : p.strip()
				})

# 		vm_list    = []
# 		single_vm  = []
# 		vm_details = models.Voyage_Manager.objects.all().order_by('vm_name')
# 		for c in vm_details:
# 			if c.vm_name not in single_vm:
# 				single_vm.append(c.vm_name)

# 		for v in single_vm:
# 			#vm_details = models.Voyage_Manager.objects.filter(vm_name=v).first()
# 			vm_list.append({
# 				#'id'      : vm_details.id,
# 				'vm_name' : v.strip(),
# 				})

# 		try:
# 			d_flag = request.GET['download']
# 			if d_flag=='true':
# 				offline_html_text 	= render_to_response("data_display/Mirror_template/offline_form.html",{"ship_name":ship.ship_name,"mail_id":ship.pool.client.email,"tank": tank,'cargo_list':json.dumps(cargo_arr),'loading_port': json.dumps(load_array),'vm_list': json.dumps(vm_list)})
# 				fil_name 			= "hb/mirror_uid/MIRROR_offline_form.txt"
# 				file 				= open(fil_name,'w')
# 				file.write(offline_html_text.content)
# 				file.close()
# 				from django.core.servers.basehttp import FileWrapper
# 				import mimetypes
# 				import os
# 				download_name  					= ship.ship_name+"_MIRROR_offline_form.html"
# 				wrapper        					= FileWrapper(open(fil_name))
# 				content_type   					= mimetypes.guess_type(fil_name)[0]
# 				response       					= HttpResponse(wrapper,content_type=content_type)
# 				response['Content-Length']      = os.path.getsize(fil_name)
# 				response['Content-Disposition'] = "attachment; filename=%s"%download_name
# 				return response
# 		except:
# 			pass

		try:
		    d_flag = request.GET['download']
		except:
		    return render_to_response("data_display/Mirror_template/offline_form.html",{"ship_name":ship.ship_name,"mail_id":ship.pool.client.email,"tank": tank,'cargo_list':json.dumps(cargo_arr),'loading_port': json.dumps(load_array),'dead_weight' : ship.dead_weight})
		if d_flag=='true':
			offline_html_text 	= render_to_response("data_display/Mirror_template/offline_form.html",{"ship_name":ship.ship_name,"mail_id":ship.pool.client.email,"tank": tank,'cargo_list':json.dumps(cargo_arr),'loading_port': json.dumps(load_array),'dead_weight' : ship.dead_weight})
			fil_name 			= "chm/hb/mirror_uid/MIRROR_offline_form.txt"
			file 				= open(fil_name,'w')
			file.write(offline_html_text.content)
			file.close()
			from django.core.servers.basehttp import FileWrapper
			import mimetypes
			import os
			download_name  				   	= ship.ship_name+"_MIRROR_offline_form.html"
			wrapper        				   	= FileWrapper(open(fil_name))
			content_type   				   	= mimetypes.guess_type(fil_name)[0]
			response       				   	= HttpResponse(wrapper,content_type=content_type)
			response['Content-Length']      = os.path.getsize(fil_name)
			response['Content-Disposition'] = "attachment; filename=%s"%download_name
			return response
		try:
			p_flag = request.GET['preview']
			return render_to_response("data_display/Mirror_template/offline_form.html",{"ship_name":ship.ship_name,"mail_id":ship.pool.client.email,"tank": tank,'cargo_list':json.dumps(cargo_arr),'loading_port': json.dumps(load_array),'dead_weight' : ship.dead_weight})
		except:
			pass
	else:
		return HttpResponseRedirect('/hb/user_login')

# def template_load_specific_gravity(request):
# 	if check_user_type.check_valid(request.user):
# 		getID   	= request.GET['gradeID']
# 		get_api 	= models.Cargo_Grade.objects.filter(id=getID).first()
# 		api 		= get_api.api
# 		flash_point = get_api.flash_point
# 		sg 			= get_api.specific_gravity
# 		cld_pt 		= get_api.cloud_point
# 		pour_pt     = get_api.pour_point
# 		melt 		= get_api.melting_point
# 		get_array   = []
# 		get_array.append({
# 			'api' 		  	   : api,
# 			'flash_point' 	   : flash_point,
# 			'specific_gravity' : sg,
# 			'cloud_point'      : cld_pt,
# 			'pour_point'  	   : pour_pt,
# 			'melting_point'    : melt,
# 			})
# 		return HttpResponse(json.dumps(get_array))
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')



