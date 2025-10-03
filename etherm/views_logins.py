import django.middleware.csrf
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login, logout
from hb import models
import json

from datetime import datetime
from django.contrib import messages
from django.template import RequestContext
from django.core import serializers
from django.contrib.auth.models import User
from ipware.ip import get_ip
import grequests

from django.conf import settings
import urllib
import urllib2

def user_login(request):
	if request.method == 'POST':
		cap_resp = request.POST.get('g-recaptcha-response')
		url = 'https://www.google.com/recaptcha/api/siteverify'
		values = {
			'secret': settings.GOOGLE_RECAPTCHA_SECRET_KEY,
			'response': cap_resp
		}

		data = urllib.urlencode(values)
		req = urllib2.Request(url, data)
		response = urllib2.urlopen(req)
		result = json.load(response)

		if result['success']:
			username = json.loads(request.POST['username'])
			password = json.loads(request.POST['password'])
			user 	 = authenticate(username = username, password = password)
			select_dir     = os.path.dirname(__file__)
			#print '-____',select_dir
			# user_type=
			if user and models.Users.objects.filter(user=user).first().user_type=='super_admin' or  user and models.Users.objects.filter(user=user).first().user_type== 'account':
				if user.is_active:
					login(request,user)
					return HttpResponse(json.dumps('loggedin'))
				else:
					return HttpResponse(json.dumps("account disabled"))
			else:
				return HttpResponse(json.dumps("invalid"))
		else:
			return HttpResponse(json.dumps("invalid"))
	else:
		# if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'account':
		# 	return HttpResponseRedirect('/etherm/select_voyage/')
		if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'super_admin':
			return HttpResponseRedirect('/etherm/select_voyage')
		return render_to_response('login/ethermx.html',  RequestContext(request, {}))

def user_entry(request):
	if request.method == 'POST':
		user_data = (request.POST)
		if True:
			un 		= user_data['username']
			ps 		= user_data['password']
			email 	= user_data['email']
			user 	= User.objects.create_user(username=un,email=email,password=ps)
			#print '_______',user
			user_model = models.Users()
			user_model.user = user
			user_model.user_type = user_data['user_type']
			if user_data['user_type'] == 'client':
				client = models.Client.objects.filter(id = user_data['obj_id'])[0]
				user_model.client = client
			else:
				voyage_manager = models.Voyage_Manager.objects.filter(id = user_data['obj_id'])[0]
				user_model.voyage_manager = voyage_manager
			user_model.save()
			return HttpResponse(json.dumps('done'))
		else:
			return HttpResponse(errors)
	else:
		return render(request,'login/data_entry_users.html', {})
	# else:
	# 	#return render(request,'login/data_entry_users.html', {})
	# 	return HttpResponseRedirect('/hb/user_login')

def user_logout(request):
	logout(request)
	return HttpResponseRedirect('/hb/user_login')

def usertype_selecthandler(request):
	# if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
	if True:
		data=json.loads(request.GET['client_type'])
		if data=='1':
			list2=list(models.Client.objects.values_list('id','client_name').all())

		elif data=='2':
			list2=list(models.Pool.objects.values_list('id','pool_name').all())
		elif data=='3':
			list2=list(models.Voyage_Manager.objects.values_list('id','name').all())
		elif data=='4':
			list2=list(models.Ship.objects.values_list('id','ship_name').all())
		elif data=='5':
			list2=list(models.Charterer.objects.values_list('id','charterer_name').all())
		elif data=='6':
			list2=list(models.Receiver.objects.values_list('id','receiver_name').all())
		resp_data={}
		resp_data['list']=list2
		resp_data['type']=data
		list2=json.dumps(resp_data)
		return HttpResponse(list2)
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/hb/welcome')
	else:
		return HttpResponseRedirect('/hb/user_login')
