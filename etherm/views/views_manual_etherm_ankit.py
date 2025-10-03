from django.shortcuts import render,render_to_response,HttpResponse
from etherm import models
from django.template import RequestContext
import json
from hb import models
from etherm import getWeather as gw
from etherm.ethermAI_v2.commons import helper
from etherm.ethermAI_v2.commons import simulate_hlfw as hlfw
from django.views.decorators.csrf import csrf_exempt
import pprint
import etherm.ethermAI_v2.Temp_Drop.Training.train  as rgt
import datetime
from collections import OrderedDict
from etherm.ethermAI_v2.Temp_Drop import simulate
from etherm.ethermAI_v2.FOC import simulate as simul_foc
import time

sim=simulate.Simulate()

def manual_etherm(request):
	voyage_id 				= request.GET['voyage_id']
	context 				= {}
	context['voyage_id'] 	= voyage_id
	return render_to_response("Comparator/manual_etherm.html", context)


@csrf_exempt
def simulate_plan(request):
	start_time = time.time()
	dht_handson = json.loads(request.GET['dht_handson'])
	# print dht_handson
	sim_row = json.loads(request.GET['sim_row'])
	full_table=json.loads(request.GET['full_table'])
	id_index = json.loads(request.GET['id_index'])
	voyage = models.Voyage.objects.filter(id = request.GET['voyage_id']).first()
	sim_row_index = int(request.GET['sim_row_index'])
	dht_date = str(sim_row['date'])[0:10]
	if sim_row['air_temp']:
		air_temp = sim_row['air_temp']
	else:
		air_temp=27.0
	if sim_row['sea_temp']:
		sea_temp = sim_row['sea_temp']
	else:
		sea_temp=30.0
	print sim_row
	inc=0
	manual_alter={}
	altered_rows={}
	for f in full_table:
		# print f
		
		if 'temp' in f:
			for key in f['temp'].keys():
				print '------------------',f['temp'][key]
				if f['temp'][key]==0 or 'm' in str(f['temp'][key]):
					altered_rows[inc]=f['temp']	
					# inc-=1
					# for k in f['temp'].keys():
					# 	if 'm' in f['temp'][k]:
					# 		f['temp'][k]=str(f['temp'][k])[:-1]
					# 	manual_alter[k.encode('UTF8')]=f['temp'][k]
					# break

					
		inc+=1
		# else:
		# 	break
	if sim_row_index in altered_rows:
		grade_temps = altered_rows[sim_row_index]

		for dhth in dht_handson:
			if str(dhth['grade_id']) in grade_temps:
				if grade_temps[ str(dhth['grade_id']) ] != 0:
					raw_temp = grade_temps[ str(dhth['grade_id']) ]
					if 'm' in str(raw_temp):
						temp=float(str(raw_temp)[:-1])
						full_table[sim_row_index]['temp'][str(dhth['grade_id'])]=temp
					else:
						temp=float(raw_temp)
					dhth['avg_temp'] = temp

	# print "aaaaaaaaaaaaaaaaaa",dht_date
	dht_date=datetime.datetime.strptime(dht_date, "%Y-%m-%d")
	dht_tanks = make_dht_tanks(dht_handson, voyage, dht_date,sea_temp,air_temp)
	for i, dht_tank in enumerate(dht_tanks):
		#print "&&&&&&&", dht_tank.dht_head.air_temp
		temp_drop,constant = simulate_temp_drop(dht_tank, dht_tanks)
		# print "--------", dht_tank.cargo
		dht_handson[i]['constant']=constant
		if temp_drop:
			if sim_row_index+1 in altered_rows:
				grade_temps=altered_rows[sim_row_index+1]
				if str(dht_tank.cargo.id) in grade_temps:
					if grade_temps[str(dht_tank.cargo.id)]==0:
						dht_tank.avg_temp -= temp_drop
					else:
						raw_temp=str(grade_temps[str(dht_tank.cargo.id)])
						if 'm' in raw_temp:
							temp=raw_temp[:-1]
						else:
							temp=raw_temp
						dht_tank.avg_temp=float(temp)
			else:
				dht_tank.avg_temp -= temp_drop
			dht_handson[i]['avg_temp'] = round(float(dht_tank.avg_temp),1)
	gwd = helper.get_grade_wise_details(dht_tanks)
	full_table[sim_row_index+1]['temp']={}
	for ir in sim_row['temp']:
		print '----',inc
		# if ir not in manual_alter:
		full_table[sim_row_index+1]['temp'][ir] = round(gwd[int(ir)]['avg_temp'],1)
		# else:
		# 	full_table[inc]['temp'][ir]=manual_alter[ir]
	sim_row['id']=id_index

	sim_row['date']=str(dht_date+ datetime.timedelta(days=1))[0:10]
	date_weather=models.route_weather.objects.filter(date=sim_row['date'],voyage=voyage).first()
	if date_weather:
		sim_row['air_temp']=round(date_weather.air_temp,1)
		sim_row['sea_temp']=round(date_weather.sea_temp,1)
	else:
		sim_row['air_temp']=25.0
		sim_row['sea_temp']=25.0
	context = {
		'dht_handson' : dht_handson,
		'sim_row' : sim_row,
		'full_table':full_table
	}
	# print simulation_handson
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
@csrf_exempt
def get_foc(request):
	simul_full_table=json.loads(request.POST['simul_full_table'])
	dhts_list=json.loads(request.POST['dhts_list'])
	print dhts_list[1]
	voyage_id=request.POST['voyage_id']
	voyage=models.Voyage.objects.filter(id=voyage_id).first()
	# for d in dhts_list:
	# 	print d
	# 	break
	for i in xrange(0,len(simul_full_table)):
		if i!=0:
			print '-------------------',i,type(simul_full_table[i]['heating_hours'])
			if float(simul_full_table[i]['heating_hours'])!=0.0:
				print "i--------------------------",i
				foc_sim=simul_foc.Simulate()
				dht1 = make_dht_tanks(dhts_list[i-1],voyage,simul_full_table[i]['date'],simul_full_table[i]['sea_temp'],simul_full_table[i]['air_temp'])
				dht2 = make_dht_tanks(dhts_list[i],voyage,simul_full_table[i-1]['date'],simul_full_table[i-1]['sea_temp'],simul_full_table[i-1]['air_temp'])
				# print dht1,dht2
				foc=foc_sim.simulate_foc(dht1,dht2,simul_full_table[i]['heating_hours'])
				foc=foc[0]
				print "============",foc
				if foc:
					simul_full_table[i]['foc']=round(foc,2)
				else:
					simul_full_table[i]['foc']=0.0
	return HttpResponse(json.dumps(simul_full_table))
				
			# if simul_full_table[i]['heating_hours']!=0:
			# 	print dhts_list[i-1],dhts_list[i]
	# print dhts_list



def simulate_temp_drop(dht_tank, dht_tanks, man_constant = 1.0):
	start_time = time.time()
	if not(dht_tank.quantity > 0):
		return None,None
	hl = hlfw.find_empirical_heatloss(dht_tank, dht_tanks)
	# print("--- %s hlfw chal chuka h ---" % (time.time() - start_time))
	print "hllll",hl
	if not hl:
		return  None,None
	hl = hl[0]
	air_temp = dht_tank.dht_head.air_temp
	sea_temp = dht_tank.dht_head.sea_temp
	ambient = (air_temp + sea_temp) / 2.0
	if not dht_tank.cargo.cargo_grade.specific_gravity:
		dht_tank.cargo.cargo_grade.specific_gravity=0.9

	veg_grades=[59,60,61,67,68,69,73,81,92,166,190,191,193,202,203,204,205,206,207,208,232,242,269,270,329,345,348,349,358]
	if dht_tank.cargo.cargo_grade.id in veg_grades:
		grade_type="veg"
	else:
		grade_type="non_veg"
	# print("--- %s constant nikalana chalu hua ---" % (time.time() - start_time))
	constant=sim.get_constant(dht_tank.avg_temp-ambient,dht_tank.quantity,grade_type)
	# print("--- %s constant nikal chuka h ---" % (time.time() - start_time))
	# features = [dht_tank.avg_temp, dht_tank.quantity, ambient,dht_tank.tank.row,dht_tank.cargo.cargo_grade.specific_gravity]
	# constant = rgt.get_constant(features) * man_constant
	# constant=0.319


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
	# print("--- %s sb khtm ---" % (time.time() - start_time))
	print temp_drop,constant
	return temp_drop,constant










def make_dht_tanks(dht_handson, voyage, dht_date,manual_sea_temp,manual_air_temp):
	dht_head = models.DHT_head()
	dht_head.voyage = voyage
	dht_head.date = dht_date
	print dht_date
	# date_weather=models.route_weather.objects.filter(date=dht_date,voyage=voyage).first()
	
	# if date_weather:
	# 	air_temp=date_weather.air_temp
	# 	sea_temp=date_weather.sea_temp
	# else:
	air_temp=float(manual_air_temp)
	sea_temp=float(manual_sea_temp)
	dht_head.air_temp=air_temp
	dht_head.sea_temp=sea_temp

	dht_tanks = []
	
	for dth in dht_handson:
		dht_tank = models.DHT_tank_wise()
		dht_tank.dht_head = dht_head
		ir = models.InitialReport.objects.filter(cargo_grade_no = dth['grade_no'], voyage = voyage).first()
		tk = models.Tank.objects.filter(tank_name = dth['tank']).first()
		dht_tank.cargo = ir
		if dth['quantity'] != '':
			dht_tank.quantity = float(dth['quantity'])
		if dth['avg_temp'] != '':
			dht_tank.avg_temp = round(float(dth['avg_temp']),1)
		dht_tank.tank = tk
		dht_tank.length=dth['len']
		dht_tank.breadth=dth['width']
		dht_tank.height=dth['high']
		dht_tanks.append( dht_tank )

	return dht_tanks

def get_simulation_format(request):
	voyage_id = request.GET['voyage_id']
	ir_detail = models.InitialReport.objects.filter(voyage=voyage_id).order_by('cargo_grade_no')
	eta_last_port=models.InitialReport.objects.filter(voyage=voyage_id).order_by('-eta_discharge_port').first()
	if eta_last_port.eta_discharge_port:
		eta_last_port=eta_last_port.eta_discharge_port

	voyage_route=models.route.objects.filter(voyage_id=voyage_id).first()
	# MAX_DHT_ID  	= models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('-date').exclude(lat=None).first()
	MAX_DHT_ID  	= models.DHT_head.objects.filter(id=voyage_route.dht_id).first()
	total_days=(eta_last_port-MAX_DHT_ID.date).days+1
	DHT_tank_wise	 	= 	models.DHT_tank_wise.objects.filter(dht_head_id=MAX_DHT_ID).order_by('cargo__cargo_grade_no')
	cargo_details=helper.get_grade_wise_details(DHT_tank_wise)
	col_headers=['id','date','Air Temp','Sea Temp']
	columns=[
	 {'data':'id'},
	 {'data':'date'},
	 {'data':'air_temp'},
	 {'data':'sea_temp'},
	 
	]
	sim_main_arr=[]
	cargo_det={}
	for i in xrange(0,total_days):
		sim_row={}
		sim_row['id']=i+1
		if i==0:
			sim_row['date']=str(MAX_DHT_ID.date)[0:11]
			if MAX_DHT_ID.air_temp:
				sim_row['air_temp']=MAX_DHT_ID.air_temp
			else:
				sim_row['air_temp']=27.0
			if MAX_DHT_ID.sea_temp:
				sim_row['sea_temp']=MAX_DHT_ID.sea_temp
			else:
				sim_row['sea_temp']=30.0
			sim_row['heating_hours']=0.0
			sim_row['foc']=0.0
			sim_row['temp']={}
			cargo_detail_list=[]
			OrderedDict(sorted(cargo_details.items(), key=lambda t: t[0]))
			# for key in sorted(cargo_details):
				
			# 	cargo_det[key]=cargo_details[key]
			# 	print "%s: %s" % (key, cargo_details[key])
			# print cargo_det
			for key in sorted(cargo_details):
				columns.append({
					'data':'temp.'+str(key)
					})
				col_headers.append(cargo_details[key]['cargo_name'])
				sim_row['temp'][key]=round(cargo_details[key]['avg_temp'],1)
		else:
			sim_row['date']= str(MAX_DHT_ID.date+datetime.timedelta(days=i))[0:10]
			weather_date=models.route_weather.objects.filter(voyage_id=voyage_id,date=sim_row['date'])
			weather_all=models.route_weather.objects.filter(voyage_id=voyage_id)
			print len(weather_all)
			sim_row['heating_hours']=0.0
			sim_row['foc']=0.0
			if weather_date:
				sim_row['air_temp']=weather_date.first().air_temp
				sim_row['sea_temp']=weather_date.first().sea_temp
				sim_row['weather_type']='O'

				if weather_date.first().wind_force:
					wind_force=int(round( weather_date.first().wind_force))
				else:
					wind_force= weather_date.first().wind_force
				if weather_date.first().wind_dir:
					wind_dir=int(round( weather_date.first().wind_dir))
				else:
					wind_dir= weather_date.first().wind_dir
				sim_row['wind_force']=wind_force
				sim_row['wind_dir']=wind_dir
			else:
				sim_row['air_temp']=weather_all[len(weather_all)-1].air_temp
				sim_row['sea_temp']=weather_all[len(weather_all)-1].sea_temp
				sim_row['weather_type']='C'
				if weather_all[len(weather_all)-1].wind_force:
					wind_force=int(round( weather_all[len(weather_all)-1].wind_force))
				else:
					wind_force= weather_all[len(weather_all)-1].wind_force
				if weather_all[len(weather_all)-1].wind_dir:
					wind_dir=int(round( weather_all[len(weather_all)-1].wind_dir))
				else:
					wind_dir= weather_all[len(weather_all)-1].wind_dir
				sim_row['wind_force']=wind_force
				sim_row['wind_dir']=wind_dir

		sim_main_arr.append(sim_row)
	columns.extend([
		{'data':'wind_force'},
	 	{'data':'wind_dir'},
	 	{'data':'heating_hours'},
	 	{'data':'foc'},
	 	{'data':'weather_type'}]
		)
	col_headers.extend([
		'BFT','Dir.','Heating Hrs.','FOC','Weather type']
		)
	# col_headers.append('BFT')
	# col_headers.append('Dir.')
	# col_headers.append('Weather Type')
	
	context={
	'sim_data':sim_main_arr,
	'col_headers':col_headers,
	'columns':columns
	}
				# ir_array  = []
	# for ir in ir_detail:
	# 	ir_array.append({
	# 		'grade_no'			: ir.cargo_grade_no,
	# 		'cargo_grade' 		: ir.cargo_grade.cargo_grade_name,			
	# 		})
	return HttpResponse(json.dumps(context))

