from django.shortcuts import render,render_to_response
from django.http import HttpResponse,HttpResponseRedirect, HttpRequest
from etherm import models
from django.template import RequestContext
import json
from hb import models
from etherm import getWeather as gw
from etherm.forms import WeatherForm
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from os.path import isfile, join
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
from etherm import seca_check
from datetime import datetime,timedelta

from hb import check_user_type
import os

def voyage_handler(request):
	ship_id 	= request.GET['id']
	ship 		= models.Ship.objects.filter(id=ship_id)
	voyage_list = models.Voyage.objects.filter(ship=ship)
	voyage 		= []
	for v in voyage_list:
		voyage.append({
			'id':v.id,
			'voyage_no':v.voyage_no,
			})

	return HttpResponse(json.dumps(voyage))

def submit_json_route(request):
	if check_user_type.check_valid(request.user):
		way_pts 	=	json.loads(request.POST['way_pts'])
		voy_id 		=	request.POST['voy_id']
		start_date	=	request.POST['start_date']
		models.route.objects.filter(voyage_id=voy_id).delete()
		lates_dht 	=	models.DHT_head.objects.filter(voyage_id=voy_id,date=start_date).order_by('-date').first()
		if lates_dht:
			for w in way_pts:
				route=models.route()
				route.voyage_id 	= 	voy_id
				route.lat 			= 	w['lat']
				route.lon 			= 	w['lon']
				route.distance 		= 	w['distance']
				route.dht_id 		= 	lates_dht.id
				route.save()
			return HttpResponse(json.dumps("Route Submitted succesfully"));
		else:
			return HttpResponse(json.dumps("0"))
	else:
		return HttpResponseRedirect('/etherm/user_login')

@csrf_exempt
def submit_route_through_api(request):
	api_key     =   request.POST['api_key']
	if api_key!="6q8SE5gSblYVfM3yJhNLCdBd7AknfZkR":
		return HttpResponse(json.dumps("Unauthrorized access.."));
	way_pts 	=	json.loads(request.POST['way_pts'])
	voy_id 		=	request.POST['voy_id']
	start_date	=	request.POST['start_date']
	models.route.objects.filter(voyage_id=voy_id).delete()
	lates_dht 	=	models.DHT_head.objects.filter(voyage_id=voy_id,date=start_date).order_by('-date').first()
	if lates_dht:
		for w in way_pts:
			route=models.route()
			route.voyage_id 	= 	voy_id
			route.lat 			= 	w['lat']
			route.lon 			= 	w['lon']
			route.distance 		= 	w['distance']
			route.dht_id 		= 	lates_dht.id
			route.save()
		return HttpResponse(json.dumps("Route Submitted succesfully"));
	else:
		return HttpResponse(json.dumps("0"));

@csrf_exempt
def submit_weather_through_api(request):
	api_key     =   request.POST['api_key']
	print(api_key)
	if api_key!="6q8SE5gSblYVfM3yJhNLCdBd7AknfZkR":
		return HttpResponse(json.dumps("Unauthrorized access.."));
	print "=====================================================1"
	voyage_id     =   json.loads(request.POST['voyage'])
	weather     =   json.loads(request.POST['weather'])
	startDate       =   request.POST['route']
	speed           =   request.POST['speed']
	voyage      = models.Voyage.objects.filter(id=voyage_id).first()
	models.route_weather.objects.filter(voyage=voyage).delete()
	startDate   =   startDate[0:19]
	startDate = datetime.strptime(startDate,"%Y-%m-%d %H:%M:%S")
	print "=====================================================1"
# 	startDate=route[0].dht.date
	print "=====================================================2",weather
	i=0
	for w in weather:
# 		print w.wind_force,w.wind_direction,w.sea_temp,w.air_temp,w.lat,w.lon,startDate
		print "=====================================================3"
		wmodel = models.route_weather()
		wmodel.voyage = voyage
		wmodel.wind_force = w['wind_force']
		wmodel.wind_dir=w['wind_direction']
		wmodel.sea_temp = w['sea_temp']
		wmodel.air_temp = w['air_temp']
		wmodel.speed = speed
		wmodel.lat=w['lat']
		wmodel.lon=w['lon']
		wmodel.date=startDate
		startDate+=timedelta(hours=24)
		if seca_check.checkSecaEca(w['lat'],w['lon']):
			wmodel.seca_eca=1
		else:
			wmodel.seca_eca=0
		i+=1
		wmodel.save()
	return HttpResponse(json.dumps("All good!!!.. simulate online"));



def get_weather(request):
	print(request.GET,"=======request")
	speed	=	json.loads(request.GET['speed'])
	voy_id 	=	json.loads(request.GET['voy_id'])
	port_stay = json.loads(request.GET['port_stay'])
	voyage 	=	models.Voyage.objects.filter(id=voy_id).first()
	if "normal" in request.GET:
		vp		=	gw.WeatherPlan(voyage)
		status = vp.make_weather_table(speed,port_stay)
	elif "local_manage" in request.GET:
		cmd = "python manage.py fetch_weather "+str(voy_id)+" --speed "+str(speed)+" --port_stay "+str(port_stay)
		os.system(cmd)
		status = json.dumps("Done")
	else:
		# cmd = "python manage.py fetch_weather "+str(voy_id)+" --speed "+str(speed)+" --port_stay "+str(port_stay)
		print("====weather is fetching====")
		vp			=	gw.WeatherPlan(voyage)
		print("=====weather is fetched========")
		status 		= 	vp.make_weather_table(speed,port_stay)
		print("=======all done ========")
		# cmd = "/bin/python /home/bossbwtw/manage.py fetch_weather "+str(voy_id)+" --speed "+str(speed)+" --port_stay "+str(port_stay)
		# os.system(cmd)
		status= json.dumps("Done")
	return HttpResponse(status);

def press_train_data(request):
	return render_to_response('data_train.html',RequestContext(request))

def heat_foc_train(request):
	from etherm.ethermAI_v2.Temp_Drop.Training import load_training_data as sim, train as tr
	from etherm.ethermAI_v2.FOC.Training import load_training_data_v2 as ltd, train as tn
	type_sched=request.GET['sched_type']
	if type_sched =='heat':
		heat_sch = sim.main()
		if heat_sch == "Done":
			trained = tr.do_it()
			if trained == "Done":
				return HttpResponse(json.dumps('trained'))

	else:
		foc_sched =ltd.do_it()
		if foc_sched == "Done":
			trained = tn.do_it()
			if trained == "Done":
				return HttpResponse(json.dumps('trained'))


@csrf_exempt
def weather_doc(request):
	if check_user_type.check_valid(request.user):
		PYTH_DIR = os.path.dirname(os.path.dirname(__file__))
		print "weather uploaded",PYTH_DIR,settings.BASE_DIR
		if request.method == 'POST':
			print "POST"
			form = WeatherForm(request.POST, request.FILES)
			if form.is_valid():
				print "valid form"
				filename=str(request.FILES['docfile'])
				filename=filename.split("_")
				instance = models.Weather_doc()
				instance.file=request.FILES['docfile']
				p=os.path.join(os.path.join("/home/bossbwtw/Data/WeatherDatav2/",str(instance.file))) #path
				print "p = ",p
				# p=p.replace(" ","_")
				if os.path.isfile(p):
					print "file already exist."
					os.remove(p)
					dele = models.Weather_doc.objects.filter(file=p)
					dele.delete()
				instance.save()
			return HttpResponseRedirect("upload")
		else:
			form = WeatherForm()
		return render_to_response('upload_weather.html',{ 'form': form},context_instance=RequestContext(request))
	else:
		return HttpResponseRedirect('/etherm/user_login')


def delete_ullage_log(request):
	voyage = request.GET['voyage_id']
	models.ullage_log.objects.all().delete()
	return HttpResponse(json.dumps('done'))


# @csrf_exempt
# def weather_doc(request):
# 	PYTH_DIR 		= os.path.dirname(os.path.dirname(__file__))
# 	diverted_path   = str(PYTH_DIR).split("/chm/")
# 	modified_path   = (diverted_path)[0]
# 	final_path      = str(modified_path)+'/chm/Data/WeatherData/WaveData/'
# 	if request.method == 'POST':
# 		form = WeatherForm(request.POST, request.FILES)
# 		if form.is_valid():
# 			filename 		= str(request.FILES['docfile'])
# 			filename 		= filename.split("_")
# 			instance 		= models.Weather_doc()
# 			instance.file 	= request.FILES['docfile']
# 			p 				= os.path.join(os.path.join(final_path,str(instance.file))) #path was wrong
# 			p 				= p.replace(" ","_")
# 			if os.path.isfile(p):
# 				os.remove(p)
# 				dele = models.Weather_doc.objects.filter(file=p)
# 				dele.delete()
# 			instance.save()
# 		return HttpResponseRedirect("upload")
# 	else:
# 		form = WeatherForm()
# 	return render_to_response('upload_weather.html',{ 'form': form},context_instance=RequestContext(request))
