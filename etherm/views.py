from django.shortcuts import render,render_to_response,HttpResponse
from etherm import models
from django.template import RequestContext
import json
from hb import models
from etherm import getWeather as gw

from hb import check_user_type

# Create your views here.
def welcome(request):
	if check_user_type.check_valid(request.user):
		return render_to_response('welcome.html')
	else:
		return HttpResponseRedirect('/etherm/user_login')

def select_voyage(request):
	if check_user_type.check_valid(request.user):
		ship_list = models.Ship.objects.all()
		return render_to_response("select_voyage.html",{'ship_list': ship_list})
	else:
		return HttpResponseRedirect('/etherm/user_login')

def comparator(request):
	if check_user_type.check_valid(request.user):
		voyage_id 				= request.GET['voyage_id']
		context 				= {}
		context['voyage_id'] 	= voyage_id
		return render_to_response("Comparator/comparator.html", context)
	else:
		return HttpResponseRedirect('/etherm/user_login')

def route_entry(request):
	if check_user_type.check_valid(request.user):
		voyage_id = request.GET['voyage_id']
		return render_to_response("data_entry/data_entry_map.html",{'voyage_id':voyage_id}, RequestContext(request))
	else:
		return HttpResponseRedirect('/etherm/user_login')


# def view_route(request):
# 	if check_user_type.check_valid(request.user):
# 		voyage_id = request.GET['voyage_id']
# 		print('----cc',voyage_id)

# 		return HttpResponse(json.dumps('done'))
# 	else:
# 		return HttpResponseRedirect('/etherm/user_login')