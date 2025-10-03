import django.middleware.csrf
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login, logout
from champ import models
import json
from datetime import datetime
from django.contrib import messages
from django.template import RequestContext
from django.core import serializers
from django.contrib.auth.models import User

# def do_it():
# 	chp_log = models.uploader.objects.all()
# 	for c in chp_log:
# 		static_folder = str(c.docQ88).split("/documents/")
# 		pdf 		  = static_folder[0]
# 		last_link     = static_folder[1]
# 		update_pdf    = 'chm/hb/static'+'/documents/'+str(last_link)
# 		c.docQ88  = update_pdf
# 		c.save()





# def do_it():
# 	chp_log = models.chp_uploader.objects.all()
# 	for c in chp_log:
# 		static_folder = str(c.docQ88).split("/documents/")
# 		pdf 		  = static_folder[0]
# 		last_link     = static_folder[1]
# 		update_pdf    = 'chm/hb/static/champ_static'+'/documents/'+str(last_link)
# 		c.docQ88  = c.docQ88
# 		print '________',
# 		#c.save()


