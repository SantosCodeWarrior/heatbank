from hb import models
from datetime import timedelta
import random
import heat_loss_from_walls as hlfw


def make_training_data(voyage, console_file):
	training_data = []
	messages = []
	dead_weight = voyage.ship.dead_weight
	length_overall = voyage.ship.loa
	console_file.write('----------- VOYAGE ID ' + str(voyage.id) + ' ----------------')
	dht_heads = models.DHT_head.objects.filter(voyage = voyage)
	for dh in dht_heads:
		if dh.boiler_cargo_heating_foc > 0:
			messages.append('heating day ' +  str(dh.id) +  str(dh.date))
			continue
		
		if not dh.date:
			continue

		next_date = dh.date + timedelta(days = 1)
		next_dht = models.DHT_head.objects.filter(voyage = voyage, date = next_date).first()

		if not next_dht:
			messages.append('no next dht ' +  str(dh.id) + str(dh.date))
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

		dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = dh)
		
		for dt in dht_tanks:
			
			tank_dimension = models.Tank_Dimension.objects.filter(ship = dh.voyage.ship, tank = dt.tank).first()
			if not tank_dimension:
				messages.append('no tank dimensions for dht_tank_id' +  str(dt.id) +  str(dh.date))
				continue

			t_length = tank_dimension.length
			t_breadth = tank_dimension.breadth
			t_height = tank_dimension.height	

			quantity = dt.quantity
			
			if not (t_length > 0 and t_breadth > 0 and t_height > 0):
				messages.append('invalid dimensions'+ str(dt.id) +  str(dh.date))
				
				continue
			
			if not (quantity > 0):
				
				messages.append('invalid quantitu' + str(dt.id) + str(dh.date))
				continue

			specific_gravity = dt.cargo.cargo_grade.specific_gravity
			next_dt = models.DHT_tank_wise.objects.filter(dht_head = next_dht, tank = dt.tank).first()
			
			if not next_dt:
				messages.append('no next dht_tank for dht_tank_id' +  str(dt.id) +  str(dh.date))
				continue
			
			if next_dt.cargo != dt.cargo or next_dt.quantity != dt.quantity:
				messages.append('next dht_tank does not match for dht_tank_id' +  str(dt.id) +  str(dh.date))
				continue
			
			if specific_gravity > 2:
				specific_gravity = 141.5 / ( specific_gravity + 131.5)

			if not(specific_gravity > 0 and specific_gravity < 2):
				continue

			sounding = quantity / specific_gravity / t_length / t_breadth
			ullage = t_height - sounding

			if ullage < 0:
				continue
			ullage_percent = ullage / t_height

			today_avg_temp = dt.avg_temp
			tomorrow_avg_temp = next_dt.avg_temp
			
			if today_avg_temp > 75:
				break

			if (not (tomorrow_avg_temp > 0)) or (not (today_avg_temp > 0)):
				messages.append('invalid temperatures for dht_tank_id' + str(dt.id) +  str(dh.date))
				# print 'invalid temperatures for dht_tank_id', dt.id, dh.date
				continue

			avg_temp = (today_avg_temp + tomorrow_avg_temp) / 2.0
			avg_temp_drop = today_avg_temp - tomorrow_avg_temp


			surrounding_tank_temp = get_surr_temp(dt)
			surrounding_gradient = avg_temp - surrounding_tank_temp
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
			
			heat_loss_factors = {
				't_length' : t_length,
				't_breadth' : t_breadth,
				't_height' : t_height,
				'air_temp' : air_temp,
				'sea_temp' : sea_temp,
				'wind_force' : wind_force,
				'wind_direction' : wind_direction,
				'tank_temp'  : today_avg_temp
			}
			
			hlfw.find_empirical_heatloss(dt)

			# ambient_gradient = today_avg_temp - (air_temp + sea_temp)/2
			# t_volume = t_length * t_height * t_breadth
			# training_data.append({
			# 	'air_temp' : air_temp,
			# 	'sea_temp' : sea_temp,
			# 	'ambient_temp' : (air_temp + sea_temp)/2.0,
			# 	'wind_force' : wind_force,
			# 	'wind_direction' : wind_direction,
			# 	't_length' : t_length,
			# 	't_height' : t_height,
			# 	't_breadth' : t_breadth,
			# 	'quantity'  : quantity,
			# 	'today_avg_temp' : today_avg_temp,
			# 	'ambient_gradient'  : ambient_gradient,
			# 	'avg_temp_drop' : avg_temp_drop,
			# 	'tank_front_flag' : tank_front_flag,
			# 	'tank_middle_flag' : tank_middle_flag,
			# 	'tank_rear_flag' : tank_rear_flag,
			# 	'ullage_percent' : ullage_percent,
			# 	'sorrounding_gradient' : surrounding_gradient,
			# 	'specific_gravity' : specific_gravity,
			# 	'volume' : t_volume
			# })

	for message in messages:
		console_file.write(message + '\n')

	return training_data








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

def load_data_for_voyages(voyages):
	training_data = []
	console_file = open('consoleMessages','w')
	for voyage in voyages:
		training_data += make_training_data(voyage, console_file)

		print "voyage id", voyage.id
	console_file.close()
	random.shuffle(training_data)
	return training_data

def do_it():
	voyage = models.Voyage.objects.filter(id = 544).first()
	console_file = open('consoleMessages','w')
	make_training_data(voyage, console_file)
