from django.shortcuts import render,render_to_response,HttpResponse
from etherm import models
from django.template import RequestContext
import json
from hb import models
from etherm import getWeather as gw
from etherm.ethermAI_v2.commons import helper



def get_ir(request):
	voyage_id = request.GET['voyage_id']
	ir_detail = models.InitialReport.objects.filter(voyage=voyage_id).order_by('cargo_grade_no')
	ir_array  = []
	for ir in ir_detail:
		ir_array.append({
			'grade_no'			: ir.cargo_grade_no,
			'cargo_grade' 		: ir.cargo_grade.cargo_grade_name,
			'quantity' 			: ir.quantity,
			'specific_gravity'	: ir.cargo_grade.specific_gravity,
			'load_temp' 		: ir.load_temp,
			'disch_temp' 		: ir.discharge_temp,
			'etb_load_port' 	: str(ir.etb_load_port)[0:11],
			'eta_disch_port' 	: str(ir.eta_discharge_port)[0:11],
			'load_port' 		: ir.loading_port,
			'disch_port'		: ir.discharging_port,
			'transit_temp_from' : ir.ir_transit_temp_lb,
			'transit_temp_to'   : ir.ir_transit_temp_ub,
 			#'max_raise'         : ir.raise_temp,
			})
		print '------',ir.loading_port,

	return HttpResponse(json.dumps(ir_array))


# def get_simulation_format(request):
# 	voyage_id = request.GET['voyage_id']
# 	ir_detail = models.InitialReport.objects.filter(voyage=voyage_id).order_by('cargo_grade_no')
# 	MAX_DHT_ID  	= models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('-date').exclude(lat=None).first()
# 	DHT_tank_wise	 	= 	models.DHT_tank_wise.objects.filter(dht_head_id=MAX_DHT_ID)
# 	cargo_details=helper.get_grade_wise_details(DHT_tank_wise)
# 	print cargo_details
# 	cargo_detail_list=[]
# 	for c in cargo_details:
# 		cargo_detail_list.append({
# 			'cargo_grade':cargo_details[c]['cargo_name'],
# 			'avg_temp':cargo_details[c]['avg_temp']
# 			})
# 	# ir_array  = []
# 	# for ir in ir_detail:
# 	# 	ir_array.append({
# 	# 		'grade_no'			: ir.cargo_grade_no,
# 	# 		'cargo_grade' 		: ir.cargo_grade.cargo_grade_name,
# 	# 		})
# 	return HttpResponse(json.dumps(cargo_detail_list))

# def find_constant(request):
# 	voyage_id=request.GET['voyage_id']
# 	voyage=models.Voyage.objects.filter(id=voyage_id).first()
# 	training.save_constants_for(voyage)
# 	return HttpResponse(json.dumps("done"))

def get_dht(request):
	voyage_id 		= request.GET['voyage_id']
	voyage_route    = models.route.objects.filter(voyage_id=voyage_id).first()
	# MAX_DHT_ID  	= models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('-date').exclude(lat=None).first()
	MAX_DHT_ID  	= models.DHT_head.objects.filter(id=voyage_route.dht_id).first()
	# MAX_DHT_ID  	= models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('-date').exclude(lat=None).first()
	tank_wise  	   	= models.DHT_tank_wise.objects.filter(dht_head_id=MAX_DHT_ID)
	dht_array 		= []
	voyage 			= models.Voyage.objects.filter(id=voyage_id).first()
	tank_dimension 	= models.Tank_Dimension.objects.filter(ship=voyage.ship).order_by('tank')
	if tank_dimension:
		for td  in tank_dimension:
			latest_dht = models.DHT_tank_wise.objects.filter(dht_head=MAX_DHT_ID,tank=td.tank).first()
			if latest_dht:
				dht_array.append({
					'tank'			:	latest_dht.tank.tank_name,
					'quantity'		:	latest_dht.quantity,
					'grade_name'	:	latest_dht.cargo.cargo_grade.cargo_grade_name,
					'grade_no'		:   latest_dht.cargo.cargo_grade_no,
					'avg_temp'		:	round(latest_dht.avg_temp,2),
					'len' 			:	td.length,
					'width'			:	td.breadth,
					'high'			:	td.height,
					'ullage'		:	'',
					'grade_id'		:	latest_dht.cargo.id
					})
			else:
					dht_array.append({
					'tank'			:	td.tank.tank_name,
					'quantity'		:	'',
					'grade_name'	:	'',
					'avg_temp'		:	'',
					'len' 			:	'',
					'width'			:	'',
					'high'			:	'',
					'ullage'		:	'',
					'grade_no'      :   None,
					'grade_id'		:	''
					})
		return HttpResponse(json.dumps(dht_array))
	else:
		return HttpResponse(json.dumps("0"))

	# for dht in tank_wise:
	# 	tank_dimension = models.Tank_Dimension.objects.filter(tank=dht.tank,ship=dht.dht_head.voyage.ship).first()
	# 	dht_array.append({
	# 		'tank'  	 : dht.tank.tank_name,
	# 		'quantity' 	 : dht.quantity,
	# 		'grade_name' : dht.cargo.cargo_grade.cargo_grade_name,
	# 		'avg_temp' 	 : round(dht.avg_temp,2),
	# 		'len'	     : tank_dimension.length,
	# 		'width' 	 : tank_dimension.breadth,
	# 		'high' 		 : tank_dimension.height,
	# 		'ullage' 	 : '',
	# 		})



# def get_weather_details(request):
# 	voyage_id = request.GET['voyage_id']
# 	result 	  = models.route_weather.objects.filter(voyage_id=voyage_id)
# 	details   = []
# 	s_no 	  = 1
# 	for d in result:
# 		amb = ((d.air_temp+d.sea_temp)/2)
# 		details.append({
# 			's_no'			: s_no,
# 			'ambient_temp' 	: round(amb,2),
# 			'wind_force' 	: round(d.wind_force,2),
# 			'speed'			: round(d.speed,1),
# 			'lat'			: round(d.lat,2),
# 			'lon'			: round(d.lon,2),
# 			'sea_temp'		: round(d.sea_temp,2),
# 			'air_temp'		: round(d.air_temp,2),
# 			})
# 		s_no+=1
# 	return HttpResponse(json.dumps(details))

def get_weather_details(request):
	voyage_id = request.GET['voyage_id']
	result 	  = models.route_weather.objects.filter(voyage_id=voyage_id)
	details   = []
	s_no 	  = 1
	for d in result:
		amb = ((d.air_temp+d.sea_temp)/2)
		try:
			prec = round(d.precipitation,2)
		except:
			prec = 0.0
		details.append({
		's_no'			: s_no,
		'ambient_temp' 	: round(amb,2),
		'wind_force' 	: round(d.wind_force,2),
		'speed'			: round(d.speed,1),
		'lat'			: round(d.lat,2),
		'lon'			: round(d.lon,2),
		'sea_temp'		: round(d.sea_temp,2),
		'air_temp'		: round(d.air_temp,2),
		'precipitation' : prec,
		})
		s_no+=1

	return HttpResponse(json.dumps(details))