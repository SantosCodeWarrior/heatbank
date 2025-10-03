from django.shortcuts import render,render_to_response,HttpResponse
from etherm import models
from django.template import RequestContext
import json
from hb import models
from etherm import getWeather as gw
from etherm.route import fast_route
import os
from datetime import date,timedelta,datetime
import os.path
import dircache
from etherm.ethermAI_v2.render_chp import render_plans
from etherm.ethermAI_v2.render_chp import render_header
from etherm.ethermAI_v2.render_chp import render_detail_plan
from django.views.decorators.csrf import csrf_exempt
from etherm import json_serializer
from django.http import HttpResponseRedirect
from hb import check_user_type
import os.path,time



def welcome(request):
	if check_user_type.check_valid(request.user):
		return render_to_response('welcome.html')
	else:
		return HttpResponseRedirect('/hb/user_login')


def select_voyage(request):
	if check_user_type.check_valid(request.user):
		ship_list       = models.Ship.objects.all()	
		

		last_modify     = time.strftime('%d/%b/%Y', time.gmtime(os.path.getmtime("/home/bwtw022/Documents/heatbank/Data/WeatherData/WaveData/wind_16_day.hdf5")))
		return render_to_response("select_voyage.html",{'ship_list': ship_list,'last_modify': last_modify})
	else:
		return HttpResponseRedirect('/hb/user_login')


def comparator(request):
	if check_user_type.check_valid(request.user):
		voyage_id 				= request.GET['voyage_id']
		context 				= {}
		context['voyage_id'] 	= voyage_id
		return render_to_response("Comparator/comparator.html", context)
	else:
		return HttpResponseRedirect('/hb/user_login')


def validate_voyage(request):
	if check_user_type.check_valid(request.user):
		ship_list  = models.Ship.objects.all()
		voyage_id  = request.GET['voyage_id']
		ship 	   = models.Voyage.objects.filter(id=voyage_id)[0]

		CHK_DIM    = models.Tank_Dimension.objects.filter(ship=ship.ship_id).count()
		filename   = 'constants'+(str(voyage_id))+'.json'

		try:
			f=open('MLtraining/'+filename)
			check_constant='1'
		except:
			check_constant='0'

		if CHK_DIM>0:
			check_dim = '1'
		else:
			check_dim = '0'

		#DHT_ID  	= models.DHT_head.objects.filter(voyage_id=voyage_id).exclude(lat=None)[0]
		DHT_ID  	= models.DHT_head.objects.filter(voyage_id=voyage_id,idl=0).order_by('-date').first()
		CHK_DHT     = models.DHT_tank_wise.objects.filter(dht_head=DHT_ID).count()
		if CHK_DHT>0:
			check_dht = '1'
		else:
			check_dht = '0'

		CHK_Route   = models.route.objects.filter(voyage_id=voyage_id).count()
		if CHK_Route>0:
			check_route = '1'
		else:
			check_route = '0'

		CHK_WEATHER = models.route_weather.objects.filter(voyage_id=voyage_id).count()
		if CHK_WEATHER>0:
			check_weather = '1'
		else:
			check_weather = '0'

		CHK_ETA  = models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('-eta_discharge_port')[0]
		try:
			DHT_Date = CHK_ETA.eta_discharge_port
		except:
			check_last_port = '0'



		try:
			#CHK_Date = models.DHT_head.objects.filter(voyage_id=voyage_id,date__gte=DHT_Date).count()
			CHK_Date = models.Voyage.objects.filter(voyage_id=voyage_id,cancel_voyage=None,pv_complete_date=None).count()
		except:
			CHK_Date = ''

		if CHK_Date!=0:
			check_last_port  = '1'
		else:
			check_last_port  = '0'

		context={
		'check_dht'  	  : check_dht,
		'check_dim' 	  : check_dim,
		'check_route' 	  : check_route,
		'check_weather'	  : check_weather,
		'check_last_port' : check_last_port,
		'check_constant'  : check_constant,
		}

		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')


def view_comparator(request):
	if check_user_type.check_valid(request.user):
		voyage=request.GET['voyage_id']
		return render_to_response("Comparator/view_comparator.html",{'voyage':voyage})
	else:
		return HttpResponseRedirect('/hb/user_login')

def view_route(request):
	voyage_id    = request.GET['voyage_id']
	get_route    = models.route_weather.objects.filter(voyage=voyage_id)
	route_array  = []
	s_no=0
	for c in get_route:
		amb_temp = (c.sea_temp+c.air_temp)/2
		route_array.append({
			's_no'			: int(s_no)+1,
			'lat' 			: c.lat,
			'lon' 			: c.lon,
			'sea_temp' 		: round(c.sea_temp,1),
			'air_temp' 		: round(c.air_temp,1),
			'ambient_temp' 	: round(amb_temp,1),
			'wind_force' 	: round(c.wind_force,1),
			'precipitation' : round(c.precipitation,1),
			})
		s_no+=1

	context={
		'route_array' : route_array
	}

	return HttpResponse(json.dumps(route_array))

def route_entry(request):
	if check_user_type.check_valid(request.user):
		voyage_id   = request.GET['voyage_id']



		#last_modify = ("Weather uploaded on: %s" % time.ctime(os.path.getmtime("/home/bossbwtw/Data/WeatherData/WaveData/wind_16_day.hdf5")))
		#last_modify  = time.strftime('%d/%b/%Y', time.gmtime(os.path.getmtime("/home/bossbwtw/Data/WeatherData/WaveData/wind_16_day.hdf5")))
		#print("Created: %s" % time.ctime(os.path.getctime("/home/bossbwtw/Data/WeatherData/WaveData/wind_16_day.hdf5")))
# 		dht_details = models.DHT_head.objects.filter(voyage_id=voyage_id).exclude(idl=None).order_by('-date').first()
# 		try:
# 			convert_lat = dht_details.lat
# 			convert_lon = dht_details.lon
# 		except:
# 			convert_lat = 0.0
# 			convert_lon = 0.0
		format_dht_date = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('-date').exclude(lat=None).first()
		if format_dht_date.vessel_speed:
			latest_speed  = format_dht_date.vessel_speed
		else:
			latest_speed  = ''
		latest_dht_date = datetime.strptime(str(format_dht_date.date.date()), "%Y-%m-%d").strftime('%Y-%m-%d')
		#return render_to_response("data_entry/data_entry_map.html",{'voyage_id':voyage_id}, RequestContext(request))
		return render_to_response("data_entry/data_entry_map.html",{'voyage_id':voyage_id,'latest_dht_date' : latest_dht_date,'curr_speed' : latest_speed}, RequestContext(request))
	else:
		return HttpResponseRedirect('/hb/user_login')


def get_auto_route(request):
	if check_user_type.check_valid(request.user):
		waypts 			= json.loads(request.POST['way_pts'])
		complete_route 	= []
		wp_counter 		= 0;
		for i in range(0, len(waypts) - 1):
			pt1 = [float(waypts[i]['lat']), float(waypts[i]['lon'])]
			pt2 = [float(waypts[i+1]['lat']), float(waypts[i+1]['lon'])]
			complete_route.append({
				'lat'	:	waypts[i]['lat'],
				'lon' 	: 	waypts[i]['lon'],
				})
			way_pts = fast_route.make_route(pt1, pt2)
			for wp in way_pts:
				complete_route.append({
					'lat' : wp['lat'],
					'lon' : wp['lon'],
					})
				wp_counter += 1
			complete_route.append({
				'lat'	:	waypts[i+1]['lat'],
				'lon' 	: 	waypts[i+1]['lon']
				})

		return HttpResponse(json.dumps(complete_route))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_stowage_data(request):
	if check_user_type.check_valid(request.user):
		voyage_id 		= request.GET['voyage_id']
		stowage_details = json.loads(request.GET['stowage'])
		for st_date in stowage_details:
			st_plan  			= stowage_details[st_date]
			DHT_ID 	 			= models.etherm_DHT_head()
			DHT_ID.voyage_id 	= voyage_id
			DHT_ID.date 		= st_date
			DHT_ID.save()

			for st_tank in st_plan:
				dt 		 = models.etherm_DHT_tank_wise()
				tank_id  = models.Tank.objects.filter(tank_name = st_tank['tank']).first()
				if 'grade_no' in st_tank:
					IR 		 = models.InitialReport.objects.filter(voyage_id = voyage_id, cargo_grade_no=st_tank['grade_no']).first()
					dt.cargo = IR
				try:
					dt.quantity = float(st_tank['quantity'])
				except:
					dt.quantity = 0

				dt.tank 	= tank_id
				dt.dht_head = DHT_ID
				dt.save()
		return HttpResponse(json.dumps('Done'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def thermorator(request,num):
	voyage=models.Voyage.objects.filter(id=num).first()
	header=render_header.prepare_plan_header(voyage.id)
	plans=render_plans.prepare_plans_summary(voyage.id)
	return render_to_response("run1.html",{'plans':plans,'header':header,'ship_name':voyage.ship.ship_name,'voyage':voyage})

@csrf_exempt
def get_user_defined_chp(request):
	voyage_id=request.POST['voyage_id']
	temp_grades=json.loads(request.POST['temp_grades'])
	voyage=models.Voyage.objects.filter(id=voyage_id).first()
	cargo_grades=models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('cargo_grade_no')
	grades_options={}
	for key,values in temp_grades.items():
		grades_options[int(key)]=values
	#print grades_options
	plans=render_plans.plan_voyage_user_defined(cargo_grades,voyage,grades_options)
	plans_ready={
	'user_define_chp'		: 		plans.content
	}
	return HttpResponse(json.dumps(plans_ready,default=json_serializer.json_serial))

def detail_plan(request,num,plan_type):
	voyage=models.Voyage.objects.filter(id=num).first()
	header=render_header.prepare_plan_header(voyage.id)
	if 'options' in request.GET:
		options=json.loads(request.GET['options'])
		detail=render_detail_plan.prepare_detail_plan(voyage.id,plan_type,options)
	else:
		detail=render_detail_plan.prepare_detail_plan(voyage.id,plan_type)
	return render_to_response("detail_plan/detail_plan_base.html",{'header':header,'detail':detail})
