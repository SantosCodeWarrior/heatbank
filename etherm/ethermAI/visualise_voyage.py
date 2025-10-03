import load_training_data as lt
import numpy as np
from sklearn.preprocessing import OneHotEncoder
from sklearn.feature_extraction import DictVectorizer
from hb import models
from sklearn.ensemble import RandomForestRegressor
import random
from sklearn.externals import joblib
from datetime import timedelta
import copy

def visualise_voyage(voyage, estimator):

	
	dead_weight = voyage.ship.dead_weight
	length_overall = voyage.ship.loa
	dht_heads = models.DHT_head.objects.filter(voyage = voyage)
	for dh in dht_heads:
		if dh.boiler_cargo_heating_foc > 0:
			continue

		dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = dh)
		if not dht_tanks or len(dht_tanks) == 0:
			continue

		if not dh.date:
			continue
		next_date = dh.date + timedelta(days = 1)
		next_dht = models.DHT_head.objects.filter(voyage = voyage, date = next_date).first()
		if not next_dht:
			continue

		if not compatible(dh, next_dht):
			print 'not compatible', dh.date
			continue

		air_temp = dh.air_temp
		sea_temp = dh.sea_temp
		wind_force = dh.wind_force
		wind_direction = dh.wind_direction

		if not wind_force:
			wind_force = 3
		if not wind_direction:
			wind_direction = 6
		
		if not validate_ambient_temp(air_temp, sea_temp):
			continue

		weather = {
			'air_temp' : air_temp,
			'wind_force' : wind_force,
			'wind_direction' : wind_direction,
			'sea_temp' : sea_temp
		}
		next_dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = next_dht)
		
		actual_today = calculate_grade_temperature(dht_tanks)
		dh_copy = copy.deepcopy(dh)
		dht_tanks_prediction = calculate_temperature_drop(dh_copy, weather, estimator)
		predicted_next = calculate_grade_temperature(dht_tanks_prediction)
		actual_next = calculate_grade_temperature(next_dht_tanks)

		print "--------"
		for key in actual_today:
			print actual_today[key]['avg_temp'], actual_next[key]['avg_temp'], predicted_next[key]['avg_temp']
			actual_drop = actual_today[key]['avg_temp'] - actual_next[key]['avg_temp']
			predicted_drop = actual_today[key]['avg_temp'] - predicted_next[key]['avg_temp']
			print "AD", actual_drop, "     PD", predicted_drop
		

def compatible(dht_head1, dht_head2):
	dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = dht_head1)
	for dt in dht_tanks:
		next_dt = models.DHT_tank_wise.objects.filter(dht_head = dht_head2, tank = dt.tank).first()
		if not next_dt:
			return False
		if next_dt.cargo != dt.cargo or next_dt.quantity != dt.quantity:
			return False
	return True

def calculate_temperature_drop(dht_head, weather, estimator):
	voyage = dht_head.voyage
	dh = dht_head
	dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = dht_head)
	warnings = []
	for dt in dht_tanks:
		
		tank_dimension = models.Tank_Dimension.objects.filter(ship = dh.voyage.ship, tank = dt.tank).first()
		if not tank_dimension:
			# print 'no tank dimensions for dht_tank_id', dt.id, dh.date

			continue

		t_length = tank_dimension.length
		t_breadth = tank_dimension.breadth
		t_height = tank_dimension.height	

		quantity = dt.quantity
		
		if not (t_length > 0 and t_breadth > 0 and t_height > 0):
			continue
		
		if not (quantity > 0):
			continue

		specific_gravity = dt.cargo.cargo_grade.specific_gravity
		
		if specific_gravity > 2:
			specific_gravity = 141.5 / ( specific_gravity + 131.5)

		if not(specific_gravity > 0 and specific_gravity < 2):
			return False
			

		sounding = quantity / specific_gravity / t_length / t_breadth
		ullage = t_height - sounding

		if ullage < 0:
			warnings.append('ullage')
			continue

		ullage_percent = ullage / t_height

		today_avg_temp = dt.avg_temp
		
		
		if today_avg_temp > 75:
			break

		surrounding_tank_temp = get_surr_temp(dt)
		surrounding_gradient = today_avg_temp - surrounding_tank_temp
		# print "surrounding_tank_temp", surrounding_tank_temp
		tank_name = dt.tank.tank_name
		tank_class = 'M'
		tank_front_flag = False
		tank_middle_flag = False
		tank_rear_flag = False
		if dt.tank.row == 0:
			tank_front_flag = True
		elif dt.tank.row == (voyage.ship.num_of_tanks / 2):
			tank_rear_flag = True
		else:
			tank_middle_flag = True
		# print "data", avg_temp, avg_temp_drop, air_temp, sea_temp, quantity, tank_name, tank_class, dh.date
		

		
		ambient_gradient = today_avg_temp - (weather['air_temp'] + weather['sea_temp'])/2
		t_volume = t_length * t_height * t_breadth
		x_dict = {
			'air_temp' : weather['air_temp'],
			'sea_temp' : weather['sea_temp'],
			'ambient_temp' : (weather['sea_temp'] + weather['air_temp'])/2.0,
			'wind_force' : weather['wind_force'],
			'wind_direction' : weather['wind_direction'],
			't_length' : t_length,
			't_height' : t_height,
			't_breadth' : t_breadth,
			'quantity' : quantity,
			'today_avg_temp' : today_avg_temp,
			'tank_front_flag' : tank_front_flag,
			'tank_middle_flag' : tank_middle_flag,
			'tank_rear_flag' : tank_rear_flag,
			'ullage_percent' : ullage_percent,
			'sorrounding_gradient' : surrounding_gradient,
		}
		
		x_row = []
		x_row.append(x_dict['air_temp'])
		x_row.append(x_dict['sea_temp'])
		# x_row.append(x_dict['ambient_temp'])
		x_row.append(x_dict['wind_force'])
		x_row.append(x_dict['wind_direction'])
		# x_row.append(x_dict['t_length'])
		# x_row.append(x_dict['t_height'])
		# x_row.append(x_dict['t_breadth'])
		x_row.append(t_volume)
		x_row.append(x_dict['quantity'])
		x_row.append(ambient_gradient)
		x_row.append(x_dict['tank_front_flag'])
		# x_row.append(x_dict['tank_middle_flag'])
		# x_row.append(x_dict['tank_rear_flag'])
		x_row.append(x_dict['ullage_percent'])
		x_row.append(x_dict['sorrounding_gradient'])
		x_row.append(specific_gravity)

		training_matrix = np.array([x_row])
		prediction = estimator.predict(training_matrix)[0]
		dt.avg_temp -= prediction

	return dht_tanks

def calculate_grade_temperature(dht_tanks):
	grade_wise_temp = {}
	for dt in dht_tanks:
		if not validate_tank_dimensions(dt):
			continue

		if not dt.cargo.cargo_grade_no in grade_wise_temp:

			grade_wise_temp[dt.cargo.cargo_grade_no] = {
				'temp_quantity' : dt.avg_temp * dt.quantity,
				'quantity'  : dt.quantity
			}
		else:
			grade_wise_temp[dt.cargo.cargo_grade_no]['temp_quantity'] += dt.avg_temp * dt.quantity
			grade_wise_temp[dt.cargo.cargo_grade_no]['quantity'] += dt.quantity

	for key in grade_wise_temp:
		grade_wise_temp[key]['avg_temp'] = grade_wise_temp[key]['temp_quantity'] / grade_wise_temp[key]['quantity']

	return grade_wise_temp


def validate_tank_dimensions(dht_tank):
	dh = dht_tank.dht_head
	dt = dht_tank
	tank_dimension = models.Tank_Dimension.objects.filter(ship = dh.voyage.ship, tank = dt.tank).first()
	if not tank_dimension:
		return False

	t_length = tank_dimension.length
	t_breadth = tank_dimension.breadth
	t_height = tank_dimension.height	

	quantity = dt.quantity
	
	if not (t_length > 0 and t_breadth > 0 and t_height > 0):
		return False
	
	if not (quantity > 0):
		return False

	specific_gravity = dt.cargo.cargo_grade.specific_gravity
	
	if specific_gravity > 2:
		specific_gravity = 141.5 / ( specific_gravity + 131.5)

	if not(specific_gravity > 0 and specific_gravity < 2):
		return False
		

	sounding = quantity / specific_gravity / t_length / t_breadth
	ullage = t_height - sounding

	if ullage < 0:
		return False

	return True

def validate_ambient_temp(air_temp, sea_temp):
	valid = False
	if air_temp > 0 and air_temp < 40 and sea_temp > 0 and sea_temp < 40:
		valid = True

	return valid

def get_surr_temp(dht_tank):
	# print "curr_tank", dht_tank.tank.tank_name
	dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = dht_tank.dht_head)
	qty_temp = 0
	qty = 0
	# print "nighbours"
	for dt in dht_tanks:
		if is_neighbour(dht_tank.tank, dt.tank):
			# print dt.tank.tank_name
			qty_temp += (dt.quantity * dt.avg_temp)
			qty += dt.quantity

	if qty > 0:
		return qty_temp/qty
	return dt.avg_temp


def is_neighbour(tank1, tank2):
	if tank1 == tank2:
		return False
	if tank1.row == tank2.row:
		return True
	else:
		if ((tank1.row == tank2.row + 1) or (tank1.row == tank2.row - 1)) and tank1.column == tank2.column:
			return True
	return False