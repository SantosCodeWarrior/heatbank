from hb import models
from datetime import timedelta
import random


def find_tank_dimensions(dht_tank):
	if hasattr(dht_tank,'length'):#only for xl testing
		length=dht_tank.length
		height=dht_tank.height
		breadth=dht_tank.breadth
	else:
		tank = dht_tank.tank
		ship = dht_tank.dht_head.voyage.ship

		dimension = models.Tank_Dimension.objects.filter(ship = ship, tank = tank).first()
		if not dimension:
			return False
		length=dimension.length
		height=dimension.breadth
		breadth=dimension.height
	tank_dimensions = {
		'length' : length,
		'breadth' : breadth,
		'height' : height,
	}

	return tank_dimensions


def find_specific_gravity(dht_tank):
	if dht_tank.cargo == None or dht_tank.cargo.cargo_grade == None:
		return None

	specific_gravity = dht_tank.cargo.cargo_grade.specific_gravity
	if not specific_gravity or specific_gravity <= 0:
		specific_gravity = 0.90

	if specific_gravity >= 2:
		specific_gravity = 141.5 / ( specific_gravity + 131.5)

	return specific_gravity


def heat_loss_factors(dht_tank):
	if (not dht_tank) or (not dht_tank.dht_head):
		return None

	dht_head = dht_tank.dht_head
	air_temp = dht_head.air_temp
	sea_temp = dht_head.sea_temp
	# print air_temp
	# print sea_temp

	# print '11111111111111111111111111111111111111 dht head voyage', dht_head.voyage
	# print '11111111111111111111111111111111111111 dht_head.date', dht_head.date
	# dht_weather=models.route_weather.objects.filter(voyage=dht_head.voyage,date=dht_head.date).first()
	# if not dht_weather:
	# 	# print '*************************NO DHT WEATHER*************************'
	# 	dht_head.air_temp=20.0
	# 	dht_head.sea_temp=20.0
	# 	dht_head.wind_force=3.0
	# 	dht_head.wind_direction=6.0
	# else:
	# 	dht_head.air_temp=dht_weather.air_temp
	# 	dht_head.sea_temp=dht_weather.sea_temp
	# 	dht_head.wind_force=dht_weather.wind_force
	# 	# print 'wind force = ', dht_head.wind_force
	# 	dht_head.wind_direction=6.0

	air_temp=dht_head.air_temp
	sea_temp=dht_head.sea_temp
	wind_force=dht_head.wind_force
	wind_direction=dht_head.wind_direction
	# if not air_temp:
	# 	air_temp = 20.0
	# if not sea_temp:
	# 	sea_temp = 20.0

	# wind_force = dht_head.wind_force
	# wind_direction = dht_head.wind_direction

	# if not wind_force:
	# print 'DHT date',dht_tank.dht_head.date
	# wind_force = 3
	# # if not wind_direction:
	# # 	print 'wind direction taken by default'
	# wind_direction = 6

	dimensions = find_tank_dimensions(dht_tank)
	if not dimensions:
		return False
	if (not dht_tank.quantity > 0) or (not dht_tank.cargo) or (not dht_tank.cargo.cargo_grade):
		return False

	tank_temp = dht_tank.avg_temp

	if not tank_temp:
		return False

	if tank_temp > 85:
		tank_temp = (tank_temp - 32.0) * 5.0/9.0

	hlf = {
		'air_temp' : air_temp,
		'sea_temp' : sea_temp,
		't_length' : dimensions['length'],
		't_breadth' : dimensions['breadth'],
		't_height' : dimensions['height'],
		'tank_temp' : tank_temp,
		'wind_force' : wind_force,
		'wind_direction' : wind_direction,
		'quantity' : dht_tank.quantity
	}

	return hlf

def heat_loss_factors_fast(dht_tank):
	if (not dht_tank) or (not dht_tank.dht_head):
		return None

	dht_head = dht_tank.dht_head
	air_temp = dht_head.air_temp
	sea_temp = dht_head.sea_temp
	wind_force=dht_head.wind_force
	wind_direction=dht_head.wind_direction
	if (not dht_tank.quantity > 0) or (not dht_tank.cargo) or (not dht_tank.cargo.cargo_grade):
		return False

	tank_temp = dht_tank.avg_temp

	if not tank_temp:
		return False

	if tank_temp > 85:
		tank_temp = (tank_temp - 32.0) * 5.0/9.0

	hlf = {
		'air_temp' : air_temp,
		'sea_temp' : sea_temp,
		't_length' : dht_tank.length,
		't_breadth' : dht_tank.breadth,
		't_height' : dht_tank.height,
		'tank_temp' : tank_temp,
		'wind_force' : wind_force,
		'wind_direction' : wind_direction,
		'quantity' : dht_tank.quantity
	}

	return hlf

#take input as dht_tanks_array

def get_grade_wise_details(dht_tanks):
	grade_wise_details = {}

	for dht_tank in dht_tanks:
		if not dht_tank:
			continue
		if not dht_tank.cargo:
			continue
		if (dht_tank.quantity > 0):
			qty = dht_tank.quantity
		else:
			qty = 0

		if (dht_tank.avg_temp > 0):
			temp = dht_tank.avg_temp
		else:
			temp = 0

		if (dht_tank.cargo.cargo_grade.specific_gravity > 0):
			sg = dht_tank.cargo.cargo_grade.specific_gravity
		else:
			sg = 0

		if dht_tank.cargo.id not in grade_wise_details:
			# print "-----------------------------blank nahin ha"
			grade_wise_details[dht_tank.cargo.id] = {
				'cargo_grade' : dht_tank.cargo.cargo_grade_no,
				'cargo_name' : dht_tank.cargo.cargo_grade.cargo_grade_name,
				'temp_quantity' : qty * temp,
				'quantity' : qty,
				'specific_gravity' : sg,
				'max_raise_per_day' : 4.0
			}
		else:
			grade_wise_details[dht_tank.cargo.id]['temp_quantity'] += qty * temp
			grade_wise_details[dht_tank.cargo.id]['quantity'] += qty
		# print 'in grade : ', grade_wise_details[dht_tank.cargo.id]['quantity'], grade_wise_details[dht_tank.cargo.id]['cargo_name']

	for cargo_id in grade_wise_details:
		cargo_details = grade_wise_details[cargo_id]
		if cargo_details['quantity'] > 0:
			ir_grade = models.InitialReport.objects.filter(id = cargo_id).first()
			cargo_details['avg_temp'] = cargo_details['temp_quantity'] / cargo_details['quantity']
			#print('----->>',cargo_details['quantity'],'----->>',cargo_details['temp_quantity'],'---->>',cargo_details['avg_temp'])
			# if ir_grade.transit_temp_lb:
			# 	cargo_details['min_temp']=ir_grade.transit_temp_lb
			# else:
			# 	cargo_details['min_temp']=50.0
			# if ir_grade.transit_temp_ub:
			# 	cargo_details['max_temp']=ir_grade.transit_temp_ub
			# else:
			# 	cargo_details['max_temp']=60.0
		else:
			cargo_details['avg_temp'] = 0

	return grade_wise_details



def find_specific_heat_from_sg(sg, tank_temp):
	
	if sg == None or tank_temp == None:
		return None

	if sg > 2:
		sg = 141.5 / ( sg + 131.5)

	sh = ((tank_temp + 32) * 1.8 + 671) * (2.1- sg)/2030 * 1/0.2388
	#print '----------',sh,'----',sg,'---',tank_temp
	return sh


def validate_temp(temp):
	if temp == None:
		return None

	if temp > 85:
		temp = (temp-32)*5.0/9.0

	return temp


def classify_weather(dht_head):
	if dht_head.air_temp < 20:
		return "adverse"
	else:
		return "fair"
