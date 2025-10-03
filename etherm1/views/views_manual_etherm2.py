from django.shortcuts import render,render_to_response,HttpResponse
from etherm import models
from django.template import RequestContext
import json
from hb import models
from etherm import getWeather as gw
from etherm.ethermAI.common import helper
from etherm.ethermAI.Temp_Drop import heat_loss_from_walls as hlfw
from django.views.decorators.csrf import csrf_exempt
import pprint
import etherm.ethermAI.Temp_Drop.regression_tree as rgt
import datetime

def manual_etherm(request):
	voyage_id 				= request.GET['voyage_id']
	context 				= {}
	context['voyage_id'] 	= voyage_id
	return render_to_response("Comparator/manual_etherm.html", context)

@csrf_exempt
def simulate_plan(request): #edited by SHARDUL
	dht_handson = json.loads(request.GET['dht_handson'])
	sim_tab = json.loads(request.GET['sim_tab'])
	id_index = json.loads(request.GET['id_index'])
	voyage_id = request.GET['voyage_id']
	voyage = models.Voyage.objects.filter(id = voyage_id).first()
	sim_row_index = int(request.GET['sim_row_index'])
	
	#me after this point
	
	dht_date = str(sim_tab[sim_row_index]['date'])[0:10]

	voyage_route=models.route.objects.filter(voyage_id=voyage_id).first()
	MAX_DHT_ID  	= models.DHT_head.objects.filter(id=voyage_route.dht_id).first()
	MAX_DHT_ID_date = MAX_DHT_ID.date
	'''not required, done while sending handson to front end
	if sim_row['air_temp']:
		air_temp = sim_row['air_temp']
	else:
		air_temp=27.0
	if sim_row['sea_temp']:
		sea_temp = sim_row['sea_temp']
	else:
		sea_temp=30.0
	'''
	air_temp = sim_tab[sim_row_index]['air_temp']
	sea_temp = sim_tab[sim_row_index]['sea_temp']

	#me
	sim_row={}
	# print "aaaaaaaaaaaaaaaaaa",dht_date
	dht_date=datetime.datetime.strptime(dht_date, "%Y-%m-%d")
	
	dht_tanks = make_dht_tanks(dht_handson, voyage, dht_date,sea_temp,air_temp)
	# pprint.pprint(dht_tanks)
	sim_row={}
	for i, dht_tank in enumerate(dht_tanks):
		#print "&&&&&&&", dht_tank.dht_head.air_temp
		temp_drop = simulate_temp_drop(dht_tank, dht_tanks)
		#print "--------", dht_tank.dht_head.air_temp
		if temp_drop:
			dht_tank.avg_temp -= temp_drop
			dht_handson[i]['avg_temp'] = round(dht_tank.avg_temp,1)
	sim_row['temp']={}
	gwd = helper.get_grade_wise_details(dht_tanks)
	for c in gwd:
		# columns.append({
		# 	'data':'temp.'+str(c)
		# })
		# col_headers.append(cargo_details[i][c]['cargo_name'])
		sim_row['temp'][c]=round(gwd[c]['avg_temp'],5)

	# for ir in sim_tab[sim_row_index]['temp']:
	# 	sim_row['temp'][ir] = round(gwd[int(ir)]['avg_temp'],1)



	# sim_row['id']=id_index

	# sim_row['date']=str(dht_date+ datetime.timedelta(days=1))[0:10]
	# print "sim_row['date'] = ",sim_row['date']
	# date_weather=models.route_weather.objects.filter(date=sim_row['date'],voyage=voyage).first()
	# if date_weather:
	# 	sim_row['air_temp']=round(date_weather.air_temp,1)
	# 	sim_row['sea_temp']=round(date_weather.sea_temp,1)
	# else:
	# 	sim_row['air_temp']=25.0
	# 	sim_row['sea_temp']=25.0
	print "before update_handson"
	print "sim_row_index = ",sim_row_index
	col_headers, columns, dates = update_handson(request.GET['voyage_id'], (sim_row_index+1), sim_row, MAX_DHT_ID_date)
	print "after update_handson"
	print "*"*30
	# print "*"*30
	# print "before::::::::::::::::::::::::::::::::"
	# pprint.pprint(sim_tab)
	sim_tab[(sim_row_index+1)]['temp'] = sim_row['temp']
	# print "after::::::::::::::::::::::::::::::::"
	# pprint.pprint(sim_tab)
	# print "*"*30

	# context = {
	# 	'dht_handson' : dht_handson,
	# 	'sim_row' : sim_row
	# }
	# date_weather=models.route_weather.objects.filter(date=sim_row['date'],voyage=voyage).first()
	hands_on={
		'sim_data':sim_tab,
		'col_headers':col_headers,
		'columns':columns,
		'dates':dates,
	}
	# print "*"*30
	# print "id_index = ",id_index
	# print hands_on
	# print "*"*30	
	context={
	'sim_data':hands_on,
	'dht_handson' : dht_handson,
	}
	return HttpResponse(json.dumps(context))

# def make_dht_handson(dht_tanks):
# 	dht_handson = []
# 	for dht_tank in dht_tanks:
# 		dht_handson.append({
# 			'tank' : dht_tank.tank.tank_name,
# 			'quantity' : dht_tank.quantity,
# 			'grade_name' : dht_tank.cargo.cargo_grade_name,
# 			'grade_no' : dht_tank.cargo.cargo_grade_no,
# 			'avg_temp' : dht_tank.avg_temp,
# 			'len' : 
# 			})

# dht_tanks is list not dictionary
# def simulate_temp_drop(dht_tank, dht_tanks):
# 	if not(dht_tank.quantity > 0):
# 		return None
# 	hl = hlfw.find_empirical_heatloss(dht_tank, dht_tanks)
# 	if not hl:
# 		return  None
# 	f=open('MLtraining/constants'+str(dht_tank.dht_head.voyage.id)+'.json')
# 	constants=json.loads(f.read())

# 	empirical_heat_loss = constants[dht_tank.tank.tank_name] * hl
# 	temp_drop = empirical_heat_loss / dht_tank.quantity / 2.0
# 	return temp_drop



def update_handson(voyage_id, index, sim_row_calculated, MAX_DHT_ID_date): #me
	print "in update handson"
	day=0
	dates=[]
	cargo_details=[]
	dht_heads = models.DHT_head.objects.filter(voyage_id=voyage_id, date__gte = MAX_DHT_ID_date).order_by('date')
	for head in dht_heads:
		dates.append(str(head.date)[0:10])
		if day==0:
			print "got the day. day = ",day,". index = ",index,". date = ",head.date
			DHT_tank_wise = models.DHT_tank_wise.objects.filter(dht_head_id=head.id)
			cargo_details.append(helper.get_grade_wise_details(DHT_tank_wise))
		day+=1
	print "new index = ",index
	print "cargo_details = ",cargo_details
	col_headers=['id','date','Air Temp','Sea Temp']
	columns=[
	 {'data':'id'},
	 {'data':'date'},
	 {'data':'air_temp'},
	 {'data':'sea_temp'}
	]
	for c in cargo_details[0]:
		columns.append({
			'data':'temp.'+str(c)
		})
		col_headers.append(cargo_details[0][c]['cargo_name'])
	print "col_headers = ",col_headers
	return col_headers, columns, dates


def simulate_temp_drop(dht_tank, dht_tanks, man_constant = 1.0):
	if not(dht_tank.quantity > 0):
		return None
	hl = hlfw.find_empirical_heatloss(dht_tank, dht_tanks)
	if not hl:
		return  None
	hl = hl[0]
	air_temp = dht_tank.dht_head.air_temp
	sea_temp = dht_tank.dht_head.sea_temp
	ambient = (air_temp + sea_temp) / 2.0
	features = [dht_tank.avg_temp, dht_tank.quantity, ambient]
	constant = rgt.get_constant(features) * man_constant

	# print "------------------------------------------------------------"
	# print "Tank", dht_tank.tank.tank_name
	# print "Constant", constant
	# print "************************************************************"
	empirical_heat_loss = constant * hl
	sg = helper.find_specific_gravity(dht_tank)
	sh = helper.find_specific_heat_from_sg(sg, dht_tank.avg_temp)
	# sh=2.0
	# print sh,"specific heat",sg,"specific gravity"
	if sh == None:
		sh = 2.0

	temp_drop = empirical_heat_loss / dht_tank.quantity / sh
	
	return temp_drop


def make_dht_tanks(dht_handson, voyage, dht_date,manual_sea_temp,manual_air_temp):
	dht_head = models.DHT_head()
	dht_head.voyage = voyage
	dht_head.date = dht_date
	# print dht_date
	date_weather=models.route_weather.objects.filter(date=dht_date,voyage=voyage).first()
	
	# if date_weather:
	# 	air_temp=date_weather.air_temp
	# 	sea_temp=date_weather.sea_temp
	# else:
	air_temp=float(manual_air_temp)
	sea_temp=float(manual_sea_temp)
	# print "Air_temp.............",air_temp
	# print "Sea_temp.............",sea_temp
	dht_head.air_temp=air_temp
	dht_head.sea_temp=sea_temp

	dht_tanks = []
	
	for dth in dht_handson:
		# print "------------------",dth
		dht_tank = models.DHT_tank_wise()
		dht_tank.dht_head = dht_head
		ir = models.InitialReport.objects.filter(cargo_grade_no = dth['grade_no'], voyage = voyage).first()
		tk = models.Tank.objects.filter(tank_name = dth['tank']).first()
		# print "TANKKKKKK", tk.tank_name
		dht_tank.cargo = ir
		if dth['quantity'] != '':
			dht_tank.quantity = float(dth['quantity'])
		if dth['avg_temp'] != '':
			dht_tank.avg_temp = round(float(dth['avg_temp']),1)
		dht_tank.tank = tk
		dht_tanks.append( dht_tank )

	return dht_tanks

def get_simulation_format(request): #edited by SHARDUL
	# print "*"*30
	# print "in get_simulation_format"
	voyage_id = request.GET['voyage_id']
	ir_detail = models.InitialReport.objects.filter(voyage=voyage_id).order_by('cargo_grade_no')
	voyage_route=models.route.objects.filter(voyage_id=voyage_id).first()
	MAX_DHT_ID  	= models.DHT_head.objects.filter(id=voyage_route.dht_id).first()

	#me beyond this point
	dates=[] 
	air_temp=[]
	sea_temp=[]
	cargo_details=[]
	day=0
	dht_heads = models.DHT_head.objects.filter(voyage_id=voyage_id, date__gte = MAX_DHT_ID.date).order_by('date')
	for head in dht_heads:
		print head.id
		print head.date
		dates.append(str(head.date)[0:10])
		if head.air_temp:
			air_temp.append(head.air_temp)
		else:
			air_temp.append(27.0)
		if head.sea_temp:
			sea_temp.append(head.sea_temp)
		else:
			sea_temp.append(30.0)
		if day==0:
			DHT_tank_wise	 	= 	models.DHT_tank_wise.objects.filter(dht_head_id=head.id)
			cargo_details.append(helper.get_grade_wise_details(DHT_tank_wise))
		day+=1
	#me upto this point


	# MAX_DHT_ID  	= models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('-date').exclude(lat=None).first()
	# MAX_DHT_ID  	= models.DHT_head.objects.filter(id=voyage_route.dht_id).first()
	col_headers=['id','date','Air Temp','Sea Temp']
	columns=[
	 {'data':'id'},
	 {'data':'date'},
	 {'data':'air_temp'},
	 {'data':'sea_temp'}
	]
	'''
	sim_row={}
	sim_row['id']=1
	sim_row['date']=str(MAX_DHT_ID.date)[0:11]
	if MAX_DHT_ID.air_temp:
		sim_row['air_temp']=MAX_DHT_ID.air_temp
	else:
		sim_row['air_temp']=27.0
	if MAX_DHT_ID.sea_temp:
		sim_row['sea_temp']=MAX_DHT_ID.sea_temp
	else:
		sim_row['sea_temp']=30.0
	sim_row['temp']={}
	cargo_detail_list=[]
	for c in cargo_details:
		columns.append({
			'data':'temp.'+str(c)
			})
		col_headers.append(cargo_details[c]['cargo_name'])
		sim_row['temp'][c]=round(cargo_details[c]['avg_temp'],1)
	print sim_row
	context={
	'sim_data':[sim_row],
	'col_headers':col_headers,
	'columns':columns,

	}
	'''
	#me beyond this point
	pprint.pprint(dates)
	sim_row_list=[]
	for i in range(0,len(dates)):
		sim_row={}
		sim_row['id']=(i+1)
		sim_row['date']=dates[i]
		sim_row['air_temp']=air_temp[i]
		sim_row['sea_temp']=sea_temp[i]
		sim_row['temp']={}
		for c in cargo_details[0]:
			if i==0:
				columns.append({
					'data':'temp.'+str(c)
				})
				col_headers.append(cargo_details[i][c]['cargo_name'])
				sim_row['temp'][c]=round(cargo_details[i][c]['avg_temp'],5)
			else:
				sim_row['temp'][c]=''
		sim_row_list.append(sim_row)
	pprint.pprint(sim_row_list)
	context={
	'sim_data':sim_row_list,
	'col_headers':col_headers,
	'columns':columns,
	'dates':dates,
	}
	# print "*"*30

	#me upto this point



				# ir_array  = []
	# for ir in ir_detail:
	# 	ir_array.append({
	# 		'grade_no'			: ir.cargo_grade_no,
	# 		'cargo_grade' 		: ir.cargo_grade.cargo_grade_name,			
	# 		})
	return HttpResponse(json.dumps(context))

