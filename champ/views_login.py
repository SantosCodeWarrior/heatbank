import django.middleware.csrf
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login, logout
from hb import models
import json
# from vast.scrappers import bunkerscrapping
from datetime import datetime
from django.contrib import messages
from django.template import RequestContext
from django.core import serializers
from django.contrib.auth.models import User
from ipware.ip import get_ip
import grequests
import requests
from champ.login import pysendpulse

def user_login(request):
	print "kbjasjasbjbfsdj"
	if request.method == 'POST':
		username = json.loads(request.POST['username'])
		password = json.loads(request.POST['password'])
		#print 	username
	#	e_date    = datetime.now()[0:16]
		user = authenticate(username = username, password = password)
		if user:
			print "usr hein"
			if user.is_active:
				login(request, user)
				#ip_detail=get_user_ip(request)
				#save_ip_det(ip_detail,user.id,username)
				#if ip_detail['address']=='202.91.91.101' or ip_detail['address']=='59.89.23.220' or ip_detail['address']=='139.167.6.122' or ip_detail['address']=='117.201.83.188':
				    #print '_______Stop'
				#else:
				#send_simple_message(ip_detail['address'],user,ip_detail['city'],ip_detail['country'],ip_detail['stateprov'],str(datetime.now())[0:16])
				#print "is is_active"
				return HttpResponse(json.dumps('loggedin'))
				# return HttpResponse("here")
			else:
				return HttpResponse(json.dumps("account disabled"))
		else:
			return HttpResponse(json.dumps("invalid"))
	else:
		if request.user.is_authenticated():
			ip_detail=get_user_ip(request)
			save_ip_det(ip_detail,user.id)
			return HttpResponseRedirect('/champ/current_voyage')
		return render_to_response('champ/data_display/auth.html',  RequestContext(request, {}))

# def my_view(request):
#     username = request.POST['username']
#     password = request.POST['password']
#     user = authenticate(username=username, password=password)
#     if user is not None:
#         if user.is_active:
#             login(request, user)
#             # Redirect to a success page.
#         else:
#             # Return a 'disabled account' error message
#     else:
#         # Return an 'invalid login' error message.

def user_entry(request):
	# print '_________'
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		if request.method == 'POST':
			user_data = (request.POST)
			if True:
				un = user_data['username']
				ps = user_data['password']
				email = user_data['email']

				user = User.objects.create_user(username=un,email=email,password=ps)
				# user.save()
				user_model = models.Users()
				user_model.user = user
				user_model.user_type = user_data['user_type']
				if user_data['user_type'] == 'ship':
					ship = models.Ship.objects.filter(id = user_data['obj_id'])[0]
					user_model.ship = ship

				elif user_data['user_type'] == 'charterer':
					charterer = models.Charterer.objects.filter(id = user_data['obj_id'])[0]
					user_model.charterer = charterer

				elif user_data['user_type'] == 'receiver':
					receiver = models.Receiver.objects.filter(id = user_data['obj_id'])[0]
					user_model.receiver = receiver

				elif user_data['user_type'] == 'client':
					client = models.Client.objects.filter(id = user_data['obj_id'])[0]
					user_model.client = client
				elif user_data['user_type']=='pool':
					pool=models.Pool.objects.filter(id=user_data['obj_id'])[0]
					user_model.pool=pool
				elif user_data['user_type']=='super_admin':
					print "sdads"
				elif user_data['user_type']=='account':
					print "madam"
				else:
					voyage_manager = models.Voyage_Manager.objects.filter(id = user_data['obj_id'])[0]
					user_model.voyage_manager = voyage_manager
				user_model.save()
				return HttpResponse(json.dumps('done'))
			else:
				return HttpResponse(errors)
		else:
			return render(request,'champ/data_entry_forms/data_entry_users.html', {})
	else:
		return HttpResponseRedirect('/champ/user_login')

def user_logout(request):
	logout(request)
	return HttpResponseRedirect('/champ/user_login')


def submit_feedback(request):
	name 			= request.GET['name']
	email 			= request.GET['email']
	detail 			= request.GET['detail']
	if name=="":
		return HttpResponse(json.dumps('name'))
	elif email=="":
		return HttpResponse(json.dumps('mail'))

	elif detail=='':
		return HttpResponse(json.dumps('detail'))

	feedback 		= models.Feedback()
	feedback.name 	= name
	feedback.email 	= email
	feedback.detail = detail
	feedback.save()
	return HttpResponse(json.dumps("done"))

def get_user_ip(request):
	ip = get_ip(request)
	print "------------"
	hosts=[]
	if ip is not None:
	    print "we have an IP address for user",ip
	    hosts.append('http://api.db-ip.com/addrinfo?addr='+str(ip)+'&api_key=fa871e8abacd62600db9f57aa5746f2e15cd0d40')
	    print "---------------------",hosts
	    rs=(grequests.get(u) for u in hosts)
	    response=grequests.map(rs)
	    for r in response:
	    	# try:
    		ip_detail=json.loads(r.text)
			# except:
			# 	ip_detail=0
	    # print rs.text
	    # responses=grequests.map(rs)
	    # for r in  responses:
	    # 	try:
	    # 		ip_detail=json.loads(r.text)
	    # 	except:
	    # ip_detail=0
	    return ip_detail
	else:
	    return 0

# def save_ip_det(ip_detail,user_id,username):
# 	if ip_detail!=0:
# 		log 			=	 	models.login_log()
# 		log.user_id_id	=	 	user_id
# 		print '_______________________',ip_detail['address']
# 		log.ip_adress	=	 	ip_detail['address']
# 		log.country 	= 	 	ip_detail['country']
# 		log.state 		= 		ip_detail['stateprov']
# 		log.city 		= 		ip_detail['city']
# 		log.save()
# 		send_simple_message(ip_detail['address'],username,ip_detail['city'],ip_detail['country'],ip_detail['stateprov'],str(datetime.now())[0:16])
# 	else:
# 		log 			= 		models.login_log()
# 		log.user_id_id	=		user_id
# 		log.ip_adress	=		0
# 		log.country		=		"-"
# 		log.state 		= 		"-"
# 		log.city 		= 		"-"
# 		log.save()

# def send_simple_message(ip_address,username,city,country,state,e_date):
#     return requests.post(
#         "https://api.mailgun.net/v3/sandbox2ad3d3991d84460d933770ab104578e6.mailgun.org/messages",
#         #"https://api.mailgun.net/v3/sandboxc4422784546649aaa91415b679b8506c.mailgun.org/messages",
#         auth=("api", "key-7c2fa786889f5899d71d725e501ddac2"),
#         #auth = ("api","key-0b194243124472cbf17c56c54886ce1e"),
#         # champbwes
#         data={"from": "santoshmessage14@gmail.com",
#             "to": "Santosh <santoshmessage14@gmail.com>",
#             "subject": "Login Alert from CHAMP ",

#           	"html": "Good day <b><font color='orange'>CHAMP</font></b>, <br/><br/> <b>"+str(username)+"</b> logged in to <b><font color='orange'>CHAMP</font></b> from <b>"+str(country)+"</b> , <b>"+str(state)+"</b>, <b>"+str(city)+"</b> using IP Address <b>"+str(ip_address)+"</b> on <b>"+str(e_date)+" GMT</b><br/><br/> <b>Thanks & Best Regards</b><br/>CHAMP Team"})


# def send_simple_message(ip_address,username,city,country,state,e_date):
#     import smtplib
#     import pprint
#     from email.mime.multipart import MIMEMultipart
#     from email.mime.text import MIMEText
#     from django.core.mail import EmailMultiAlternatives
#     from email.MIMEImage import MIMEImage

#     if ip_address!='202.91.91.101' and ip_address!='59.89.23.220' and ip_address!='139.167.6.122' and ip_address!='117.201.83.188' and ip_address!='127.0.0.1':
#         html_content   = "Good day <b><font color='orange'>CHAMP</font></b>, <br/><br/> <b>"+str(username)+"</b> logged in to <b><font color='orange'>CHAMP</font></b> from <b>"+str(country)+"</b> , <b>"+str(state)+"</b>, <b>"+str(city)+"</b> using IP Address <b>"+str(ip_address)+"</b> on <b>"+str(e_date)+" GMT</b><br/><br/> <b>Thanks & Best Regards</b><br/>CHAMP Team"
#         mailto 		   = 'champ@bwesglobal.com'
#         cc_email 	   = 'santoshmessage14@gmail.com'
#         mailsubject    = 'Login Alert from CHAMP'
#         text_content   = 'This is an important message.'
#         msg 		   = EmailMultiAlternatives(mailsubject,text_content,'santosh@bwesglobal.com',[mailto],bcc=[cc_email])
#         msg.attach_alternative(html_content, "text/html")
#         msg.send()


	#if ip_address!='202.91.91.101' or ip_address!='59.89.23.220' or ip_address!='139.167.6.122' or ip_address!='117.201.83.188' or ip_address!='127.0.0.1':
#     REST_API_ID 	= '923a4f1c15ec6f456394e94df021766d'
#     REST_API_SECRET = '79d54417ac757d1c5d33dbea71d2ac69'
#     TOKEN_STORAGE 	= 'memcached'
#     SPApiProxy 		= pysendpulse.PySendPulse(REST_API_ID, REST_API_SECRET, TOKEN_STORAGE)

#     email = {
# 	    'subject': 'Login Alert from CHAMP',
# 	    'html': "Good day <b>CHAMP</b>, <br/> <b>"+username+"</b> logged in to CHAMP from <b>"+country+"</b> , <b>"+state+"</b>, <b>"+city+"</b> using IP Address <b>"+ip_address+"</b> on <b>"+e_date+" GMT</b><br/><br/> <b>Thanks & Best Regards</b><br/>CHAMP Team",
# 	    'text': 'Login alert',
# 	    'from': {'name': 'Santosh Tiwari', 'email': 'santosh@bwesglobal.com'},
# 	    'to': [
# 	        {'name': 'CHAMP', 'email': 'champ@bwesglobal.com'}
# 	    ],
# 	    'bcc': [
# 	        {'name': 'Santosh Tiwari', 'email': 'santoshmessage14@gmail.com'}
# 	    ]
# 	}

#     SPApiProxy.smtp_send_mail(email)