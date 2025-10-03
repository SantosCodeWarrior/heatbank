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


def admin_heading(request):
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		client_list = models.Client.objects.all()
		return render_to_response('champ/data_display/admin/header.html',{'client_list' : client_list})
	else:
		return HttpResponseRedirect('/champ/user_login')

@csrf_exempt
def submit_admin_header(request):
	client      = request.POST['client']
	head1       = request.POST['head1']
	head4       = request.POST['head4']
	head5       = request.POST['head5']
	times       = request.POST['timez']
	perf   		= request.POST['per']
	pool   		= request.POST['pool']

	check_head = models.report_heading.objects.filter(client_id=client,timex=times,pool_id=pool).count()
	if check_head>0:
		new_head = models.report_heading.objects.filter(client_id=client,timex=times,pool_id=pool).first()
	else:
		new_head = models.report_heading()
	new_head.client_id  = client
	new_head.head1 		= head1
	new_head.head2 		= perf
	new_head.head3 		= ''
	new_head.head4 		= head4
	new_head.head5 		= head5
	new_head.timex      = times
	new_head.pool_id    = pool
	new_head.save()
	return HttpResponse(json.dumps('done'))

def tanker_price(request):
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		price_list  = models.bunker_price.objects.all()
		price_array = []
		for pl in price_list:
			price_array.append({
				'id' : pl.id,
				'price' : pl.price,
				'year'  : pl.year,
				})
		context={
		'price_array'  : price_array,
		}
		return render_to_response('champ/data_display/admin/tanker_price.html',context)
	else:
		return HttpResponseRedirect('/champ/user_login')


def edit_month(request):
	month_details 	= json.loads(request.GET['edit_month'])
	for i in month_details:
		month        = i['Month']
		price        = i['Price']
		year         = i['Year']
		update_price = models.bunker_price.objects.filter(id=month).first()
		if i['Price']:
			update_price.price = float(i['Price'])
			update_price.year  = (i['Year'])
		update_price.save()


	return HttpResponse(json.dumps('done'))

def view_header_details(request):
	client     = request.GET['clients']
	times      = request.GET['time']
	pool       = request.GET['pool']
	rpt_array  = []
	new_head   = models.report_heading.objects.filter(client_id=client,timex=times,pool_id=pool).first()
	try:
		head1 = new_head.head1
		head4 = new_head.head4
		head5 = new_head.head5
		head2 = new_head.head2
	except:
		head1 = ''
		head4 = ''
		head5 = ''
		head2 = ''
	rpt_array.append({
		'foreword'   : head1,
		'comparison' : head4,
		'going_fwd'  : head5,
		'perform'    : head2,
		})

	return HttpResponse(json.dumps(rpt_array))

def pool_selecthandler_ir(request):
	id_client 	= request.GET['id']
	client 		= models.Client.objects.filter(id=id_client)
	pool 		= models.Pool.objects.filter(client=client)
	vms 		= models.Voyage_Manager.objects.filter(client = client)
	mstrs 		= models.Master.objects.filter(client=client)

	vm_list 	= []
	pool_list   = []
	master_list = []
	for p in pool:
		pool_list.append({
			'pool_id':p.id,
			'pool_name':p.pool_name
			})

	for vm in vms:
		vm_list.append({
			'vm_id':vm.id,
			'vm_name':vm.vm_name
			})

	for ml in mstrs:
		master_list.append({
			'm_id':ml.id,
			'm_name':ml.master_name
			})

	context = {
		'pool_list' : pool_list,
		'vm_list' : vm_list,
		'master_list':master_list
	}
	return HttpResponse(json.dumps(context))

