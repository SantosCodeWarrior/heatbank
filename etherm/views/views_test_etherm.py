from django.shortcuts import render,render_to_response,HttpResponse
from etherm import models
from django.template import RequestContext
import json
from hb import models
from etherm import getWeather as gw
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
from django.views.decorators.csrf import csrf_exempt
from etherm.ethermAI_v2.commons import helper
from etherm.ethermAI_v2.commons import simulate_hlfw as hlfw
from etherm.ethermAI_v2.FOC import simulate as simul_foc
from etherm.views import views_manual_etherm as vm
import datetime
from datetime import timedelta
import copy
from hb import check_user_type


def get_dht_data_from_hla(request):
	if check_user_type.check_valid(request.user):		
		if 'voyage' in request.GET:
			voyage=request.GET['voyage']
			pool_list=models.Pool.objects.all()
			comparison_data=tester(voyage)
			print comparison_data
			return render_to_response('tester.html',{'pool_list':pool_list,'comparison_data':json.dumps(comparison_data)})
		else:
			pool_list=models.Pool.objects.all()
			return render_to_response('tester.html',{'pool_list':pool_list})
	else:
		return HttpResponseRedirect('/etherm/user_login')
	
	


def tester(voyage):
	dht_list=[]
	dhts=models.DHT_head.objects.filter(voyage_id=voyage)
	j=0
	comparison_data=[]
	daily_grade_data = []
	for d in dhts:
		dt_tanks=models.DHT_tank_wise.objects.filter(dht_head_id=d.id)
		grade_wise_detail=helper.get_grade_wise_details(dt_tanks)
		# print grade_wise_detail
		# dht_list.append()
		prev_date=d.date-timedelta(days=1)
		# print prev_date
		prev_dht=models.DHT_head.objects.filter(date=prev_date,voyage_id=voyage).first()
		etherm_dht_tanks = []
		if prev_dht and prev_dht.air_temp > 0 and prev_dht.sea_temp > 0:
			dht_tanks=models.DHT_tank_wise.objects.filter(dht_head=prev_dht)
			for dht_tank in dht_tanks:
				dim=models.Tank_Dimension.objects.filter(ship=d.voyage.ship,tank=dht_tank.tank).first()
				dht_tank.length=dim.length
				dht_tank.breadth=dim.breadth
				dht_tank.height=dim.height
			for i,dht_tank in enumerate(dht_tanks):
				temp_drop, _=vm.simulate_temp_drop(dht_tank,dht_tanks)
				
				# print temp_drop
				etherm_dht_tank = copy.copy(dht_tank)
				
				if temp_drop:
					etherm_dht_tank.avg_temp -= temp_drop
				else:
					etherm_dht_tank.avg_temp = None
				etherm_dht_tanks.append(etherm_dht_tank)
		if prev_dht and d.heating_hours!=0.0:
			prev_tanks=models.DHT_tank_wise.objects.filter(dht_head=prev_dht)
		# if j!=0:
			foc_sim=simul_foc.Simulate()
			# dht1 = vm.make_dht_tanks(prev_dht_tanks,prev_dht_head.voyage,prev_dht_head.date,prev_dht_head.sea_temp,prev_dht_head.air_temp)
			# dht2 = vm.make_dht_tanks(current_dht_tanks,prev_dht_head.voyage,current_dht_head.date,current_dht_head.sea_temp,current_dht_head.air_temp)
			foc=foc_sim.simulate_foc(prev_tanks,dt_tanks,d.heating_hours)
		else:
			foc=0.0
		
		etherm_gwd = helper.get_grade_wise_details(etherm_dht_tanks)
		
		for gd in grade_wise_detail:
			gwd = grade_wise_detail[gd]
			gwd['etherm_temp'] = None
			gwd['air_temp']=d.air_temp
			if gd in etherm_gwd:
				gwd['etherm_temp'] = etherm_gwd[gd]['avg_temp']
				print '____',etherm_gwd[gd]['avg_temp'] 

		comparison_data.append({
			'gwd' 			: grade_wise_detail,
			'air_temp' 		: d.air_temp,
			'sea_temp'	 	: d.sea_temp,
			'foc'			: d.boiler_cargo_heating_foc,
			'deck_wetness'	: d.deck_wetness,
			'date'			: str(d.date),
			'sim_foc'		: foc
		})
		j+=1
	return comparison_data





