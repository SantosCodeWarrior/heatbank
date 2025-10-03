import django.middleware.csrf
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login, logout
from hb import models
import json
from django.db import connection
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

import smtplib
import pprint
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from django.core.mail import EmailMultiAlternatives
from email.MIMEImage import MIMEImage

def user_login(request):
	if request.method == 'POST':
		#cap_resp = request.POST.get('g-recaptcha-response')
		#url = 'https://www.google.com/recaptcha/api/siteverify'
		# values = {
		# 	'secret': settings.GOOGLE_RECAPTCHA_SECRET_KEY,
		# 	'response': cap_resp
		# 	}
		# data = urllib.urlencode(values)
		# req = urllib2.Request(url, data)
		# response = urllib2.urlopen(req)
		# result = json.load(response)

		#if result['success']:
		username = json.loads(request.POST['username'])
		password = json.loads(request.POST['password'])
		user 	 = authenticate(username = username, password = password)		
		if user and models.Users.objects.filter(user=user).first().user_type=='super_admin' or  user and models.Users.objects.filter(user=user).first().user_type== 'account':			
			if user.is_active:
				login(request,user)
				try:
					ip_detail=get_user_ip(request)
					save_ip_det(ip_detail,user.id,username)
				except:
					pass
				return HttpResponse(json.dumps('loggedin'))
			else:
				return HttpResponse(json.dumps("account disabled"))
		else:
			return HttpResponse(json.dumps("invalid"))
		#else:
			#return HttpResponse(json.dumps("invalid"))
	else:
		if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'account':
			return HttpResponseRedirect('/hb/welcome_invoice')
		elif request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'super_admin':
			return HttpResponseRedirect('/hb/welcome')
		return render_to_response('login/auth.html',  RequestContext(request, {}))

def user_entry(request):
	if request.method == 'POST':
		user_data = (request.POST)
		if True:
			un 						= user_data['username']
			ps 						= user_data['password']
			email 					= user_data['email']
			user 					= User.objects.create_user(username=un,email=email,password=ps)			
			user_model 				= models.Users()
			user_model.user 		= user
			user_model.user_type 	= user_data['user_type']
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


def get_user_ip(request):
	try:
		ip = get_ip(request)
		#print "------------"
		hosts=[]
		if ip is not None:
			#print "we have an IP address for user",ip
			hosts.append('http://api.db-ip.com/addrinfo?addr='+str(ip)+'&api_key=fa871e8abacd62600db9f57aa5746f2e15cd0d40')
			#print "---------------------",hosts
			rs=(grequests.get(u) for u in hosts)
			response=grequests.map(rs)
			for r in response:
				# try:
				ip_detail=json.loads(r.text)
			return ip_detail
		else:
			return 0
	except:
		pass


def save_ip_det(ip_detail,user_id,username):
	if ip_detail!=0:
		log 			=	 	models.login_log()
		log.user_id_id	=	 	user_id
		#print ip_detail['address']
		log.ip_adress	=	 	ip_detail['address']
		log.country 	= 	 	ip_detail['country']
		log.state 		= 		ip_detail['stateprov']
		log.city 		= 		ip_detail['city']
		log.save()
		try:
			send_simple_message(ip_detail['address'],username,ip_detail['city'],ip_detail['country'],ip_detail['stateprov'],str(datetime.now())[0:16])
		except:
			pass
	else:
		log 			= 		models.login_log()
		log.user_id_id	=		user_id
		log.ip_adress	=		0
		log.country		=		"-"
		log.state 		= 		"-"
		log.city 		= 		"-"
		log.save()


def send_simple_message(ip_address,username,city,country,state,e_date):
	import smtplib
	import pprint
	from email.mime.multipart import MIMEMultipart
	from email.mime.text import MIMEText
	from django.core.mail import EmailMultiAlternatives
	from email.MIMEImage import MIMEImage
	try:
		#if ip_address!='202.91.91.101' and ip_address!='59.89.23.220' and ip_address!='139.167.6.122' and ip_address!='117.201.83.188' and ip_address!='127.0.0.1' and ip_address!='139.167.6.137' and ip_address!='139.167.10.23' and ip_address!='139.167.10.238' and ip_address!='139.167.10.74':
		html_content   = "Good day <b><font color='#FFD728'>Heat</font><font color='#323296'>bank</font></b>, <br/><br/> <b>"+str(username)+"</b> logged in to <b><font color='#FFD728'>Heat</font><font color='#323296'>bank</font></b> from <b>"+str(country)+"</b> , <b>"+str(state)+"</b>, <b>"+str(city)+"</b> using IP Address <b>"+str(ip_address)+"</b> on <b>"+str(e_date)+" GMT</b><br/><br/> <b>Thanks & Best Regards</b><br/>HEATBANK TEAM"
		mailto 		   = 'santosh@bwesglobal.com'
		cc_email 	   = 'santosh@bwesglobal.com'
		bcc_email 	   = 'santosh@bwesglobal.com'
		mailsubject    = 'Login Alert from HEATBANK'
		text_content   = 'This is an important message.'
		msg 		   = EmailMultiAlternatives(mailsubject,text_content,'santosh@bwesglobal.com',[mailto],bcc=[bcc_email],cc=[cc_email])
		msg.attach_alternative(html_content, "text/html")
		#msg.send()
		#print(msg)
	except:
		pass

def generate_otp():
	otp = random.randint(1000, 9999)	
	return otp


import random
def get_otp_plan(request):	
	userID  		= json.loads(request.GET['userID'])
	get_user_name 	= models.Users.objects.filter(email = userID).first()	
	try:
		Qry 			= "SELECT id,username FROM heatbank.auth_user where id='"+str(get_user_name.user_id)+"'"
		cursor 			= connection.cursor()
		cursor.execute(Qry)
		user_name_list 	= cursor.fetchall()
		user_names 		= user_name_list[0][1]
		CHK 			= models.otp_verification.objects.filter(user_name=user_names).count()	
		if CHK!=0:
			db = models.otp_verification.objects.filter(user_name=user_names).first()	
		else:
			db 			= models.otp_verification()

		otp 			= generate_otp()
		db.otps 		= otp
		db.user_name    = user_names
		print '-------',userID,'----',otp
		db.current_date = datetime.now().date()
		db.save()
	except:
		return HttpResponse(json.dumps('<script>alert("Ooph ! No Registered. Sign up or Contact CHM Team")</alert>'))
	

	html_content   	= "Good day <font color='orange'><b>"+str(userID)+",</b></font><font color='#007bff'></font><br><br><br>Secure One-Time Password (OTP): <b> "+str(otp)+"</b>.<br><br><i style='font-size:12px;'>For your security, do not share it with anyone.</i><br/><br/> <b>Thanks & Best Regards</b><br/>Heatbank Team"
	m_body 			= "santosh@bwesglobal.com"
	mailto 		   	=  userID
	cc_email 	   	=  m_body
	mailsubject    	= '**** OTP Alert ****'
	text_content   	= 'This is an important message.'
	msg 		   	= EmailMultiAlternatives(mailsubject,text_content,'santosh@bwesglobal.com',[mailto],bcc=[cc_email])
	msg.attach_alternative(html_content, "text/html")
	msg.send()
	return HttpResponse(json.dumps('done'))


def otp_verification(request):	
	ty_input_otp   	= json.loads(request.GET['type_input_otp'])	
	user_nmae 	   	= json.loads(request.GET['user_nmae'])
	chk_user 	   	= models.Users.objects.filter(email = user_nmae).first()
	msgs 	 		= ''
	username 		= ''
	password 		= ''
	
	try:
		Qry 		   	= "SELECT id,username FROM heatbank.auth_user where id='"+str(chk_user.user_id)+"'"
		cursor 		   	= connection.cursor()
		cursor.execute(Qry)
		user_name_list 	= cursor.fetchall()
		user_names 	   	= user_name_list[0][1]
		user_request   	= chk_user.user_type
		otpx  		 	= models.otp_verification.objects.filter(otps=ty_input_otp,user_name=user_names).count()	
		msgs         	= ''
		username 		= ''
		password     	= ''
		
		if otpx==1:
			valid_otp       = ''
			dvv 			= models.Users.objects.filter(email = user_nmae).first()
			user_request 	= dvv.user_type
			userID 			= dvv.user_id	
			gPassword		= models.new_users.objects.filter(user_id = userID).first()

			if user_names=='santosh':	
				username 		= user_names
				password 		= gPassword.change_password		
				#print '----------',userID,'----',user_names,'----',gPassword.change_password			
			elif user_names=='raju':	
				username 		= user_names
				password 		= gPassword.change_password	

			elif user_names=='gsuhail':	
				username 		= user_names
				password 		= gPassword.change_password		

			elif user_names=='tanurag':	
				username 		= user_names
				password 		= gPassword.change_password			

			elif user_names=='ankit':	
				username 		= user_names
				password 		= gPassword.change_password			

			elif user_names=='accounts':	
				username 		= user_names
				password 		= gPassword.change_password			
			else:
				return HttpResponse(json.dumps("account disabled"))

			user = authenticate(username = username, password = password)			
			if user:
				if user.is_active:
					login(request,user)
					ip_detail=get_user_ip(request)
					save_ip_det(ip_detail,user.id,username)
					msgs = 'loggedin'
			
		else:
			valid_otp = 'Invalid'
	except:
		pass

	context={
	'msgs'		: msgs,
	'username' 	: username,
	'otp_msg'   : valid_otp, 
	}

	return HttpResponse(json.dumps(context))


def valid_email(request):
	user_typez  = json.loads(request.GET['userID'])
	check_email = models.Users.objects.filter(email = user_typez).count()	
	if check_email==0:
		msg = 'no'
	else:
		msg = ''
	return HttpResponse(json.dumps(msg))