from hb import models
from datetime import timedelta
import random
import helper


def find_temp_drop(dht_tank, dht_tanks):
	if not (dht_tank.quantity > 0):
		return None
	dht_list = []
	for tk in dht_tanks:
		dht_list.append(dht_tanks[tk])
	emperical_heat_loss = 0.4 * find_empirical_heatloss(dht_tank, dht_list)
	temp_drop = emperical_heat_loss / dht_tank.quantity / 2.0
	
	return temp_drop


def find_empirical_heatloss(dht_tank, dht_tanks = []):
	# for i in dht_tanks:
	# 	print 'dht tanks input: ', i.avg_temp, i.quantity
	if not dht_tank:
		print "no tank"
		return None
	heat_loss_factors = helper.heat_loss_factors(dht_tank)
	if not heat_loss_factors:
		print "-------------------------no loss factors"
		return None
	# print 'heat loss factor : ', heat_loss_factors
	if dht_tank.quantity == 0 or (not dht_tank.cargo) or (not dht_tank.cargo.cargo_grade):
		print "no quantity or cargo or grade"
		return 0.0
	# print '\n***********************heat loss factor : \n', heat_loss_factors
	top_bottom = find_top_and_bottom_losses(dht_tank, heat_loss_factors)
	neighbouring = find_neighbouring_losses(dht_tank, heat_loss_factors, dht_tanks)
	# print top_bottom,'---------------------------------------------------------------top bottom = '
	# print neighbouring,'NNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNeighboring '
	empirical_loss = top_bottom + neighbouring

	# print 'empirical heatloss for dht = ', dht_tank.avg_temp, 'is : ', empirical_loss
	
	return empirical_loss

def find_top_and_bottom_losses(dht_tank, heat_loss_factors):
	tank_dimensions = helper.find_tank_dimensions(dht_tank)

	tank_properties = find_tank_properties(dht_tank, heat_loss_factors)
	specific_gravity = helper.find_specific_gravity(dht_tank)
	# print "TANK PROPERTIES"
	# print "TANK", dht_tank.tank.tank_name
	# print tank_properties
	# print tank_dimensions
	sounding = tank_properties['sounding']
	ullage = tank_properties['ullage']

	avg_temp = dht_tank.avg_temp
	if avg_temp > 85:
		avg_temp = (avg_temp - 32) * 5.0/9.0

	L = tank_dimensions['length']
	B = tank_dimensions['breadth']
	air_temp = heat_loss_factors['air_temp']
	sea_temp = heat_loss_factors['sea_temp']
	tank_air_temp = tank_properties['air_temp']

	top = B * L * (tank_air_temp - air_temp)
	bottom = B * L * (avg_temp - sea_temp)
	top_bottom = top + bottom

	# print "top bottom", top, bottom
	return top_bottom


def find_neighbouring_losses(dht_tank, heat_loss_factors, dht_tanks):
	tank = dht_tank.tank
	ship = dht_tank.dht_head.voyage.ship

	side_tank = models.Tank.objects.filter(row = tank.row, column = 1 - tank.column).first()
	
	if len(dht_tanks) == 0:
		side1 = models.DHT_tank_wise.objects.filter(dht_head = dht_tank.dht_head, tank = side_tank).first()
	else:
		side1 = find_dht_tank_for_tank(dht_tanks, side_tank)

	side2 = 'SEA'
	if dht_tank.tank.row == 0:
		front = 'SEA'
		back_tank = models.Tank.objects.filter(row = tank.row + 1, column = tank.column).first()
		
		if len(dht_tanks) == 0:
			back = models.DHT_tank_wise.objects.filter(dht_head = dht_tank.dht_head, tank = back_tank).first()
		else:
			back = find_dht_tank_for_tank(dht_tanks, back_tank)

	elif dht_tank.tank.row == (ship.num_of_tanks/2 -1) or dht_tank.tank.tank_name == 'sl':
		back = 'SEA'
		front_row = ship.num_of_tanks/2 - 2
		front_tank = models.Tank.objects.filter(row = front_row, column = tank.column).first()
		
		if len(dht_tanks) == 0:
			front = models.DHT_tank_wise.objects.filter(dht_head = dht_tank.dht_head, tank = front_tank).first()
		else:
			front = find_dht_tank_for_tank(dht_tanks, front_tank)

	else:
		back_tank = models.Tank.objects.filter(row = tank.row + 1, column = tank.column).first()
		front_tank = models.Tank.objects.filter(row = tank.row - 1, column = tank.column).first()
		if len(dht_tanks) == 0:
			back = models.DHT_tank_wise.objects.filter(dht_head = dht_tank.dht_head, tank = back_tank).first()
			front = models.DHT_tank_wise.objects.filter(dht_head = dht_tank.dht_head, tank = front_tank).first()
		else:
			back = find_dht_tank_for_tank(dht_tanks, back_tank)
			front = find_dht_tank_for_tank(dht_tanks, front_tank)

	# print "INTERFCES of ", dht_tank
	# print side1, side2, front, back
	side1_loss = find_wall_loss(dht_tank, side1, heat_loss_factors, 'long')
	side2_loss = find_wall_loss(dht_tank, side2, heat_loss_factors, 'long')
	front_loss = find_wall_loss(dht_tank, front, heat_loss_factors, 'cross')
	back_loss = find_wall_loss(dht_tank, back, heat_loss_factors, 'cross')
	neighbouring = side1_loss + side2_loss + front_loss + back_loss

	# print "SIDE1 SIDE 2 FRONT BACK"
	# print side1_loss , side2_loss , front_loss , back_loss
	return neighbouring

def find_wall_loss(dht_tank1, dht_tank2, heat_loss_factors, wall_type):
	t1p = find_tank_properties(dht_tank1, heat_loss_factors)
	
	air_temp = heat_loss_factors['air_temp']
	sea_temp = heat_loss_factors['sea_temp']
	L = heat_loss_factors['t_length']
	B = heat_loss_factors['t_breadth']
	H = heat_loss_factors['t_height']

	heat_loss = 0.0

	if wall_type == 'cross':
		wall_length = B
	elif wall_type == 'long':
		wall_length = L

	if dht_tank2 == 'SEA':
		heat_loss = (t1p['air_temp'] - sea_temp) * t1p['ullage'] * wall_length
		heat_loss += (t1p['avg_temp'] - sea_temp) * t1p['sounding'] * wall_length
	else:
		t2p = find_tank_properties(dht_tank2, heat_loss_factors)
		heat_loss = (t1p['avg_temp'] - t2p['avg_temp']) * min(t1p['sounding'], t2p['sounding']) * wall_length
		heat_loss += (t1p['air_temp'] - t2p['air_temp']) * min(t1p['ullage'], t2p['ullage']) * wall_length
		if t1p['sounding'] > t2p['sounding']:
			heat_loss += (t1p['avg_temp'] - t2p['air_temp']) * (t1p['sounding'] - t2p['sounding']) * wall_length
		else:
			heat_loss += (t1p['air_temp'] - t2p['avg_temp']) * (t2p['sounding'] - t1p['sounding']) * wall_length
	return heat_loss



def find_tank_properties(dht_tank, heat_loss_factors):
	air_temp = heat_loss_factors['air_temp']
	sea_temp = heat_loss_factors['sea_temp']
	tank_temperature = heat_loss_factors['tank_temp']	
	H = heat_loss_factors['t_height']

	tank_properties = {
		'sounding' : 0,
		'avg_temp' : (air_temp + tank_temperature)/2,
		'ullage' : H,
		'air_temp' : (air_temp + tank_temperature)/2
	}
	
	
	if (not dht_tank) or dht_tank.quantity == 0 or (not dht_tank.cargo) or (not dht_tank.cargo.cargo_grade):
		return tank_properties

	tank_dimensions = helper.find_tank_dimensions(dht_tank)
	if not tank_dimensions:
		L = heat_loss_factors['t_length']
		B = heat_loss_factors['t_breadth']
		H = heat_loss_factors['t_height']
		# print 'NO TANK DIMENSIONS FOUND, DEFAULT TAKEN'
	else:
		L = tank_dimensions['length']
		B = tank_dimensions['breadth']
		H = tank_dimensions['height']
	

	specific_gravity = helper.find_specific_gravity(dht_tank)
	
	sounding = dht_tank.quantity / specific_gravity / L / B
	ullage = H - sounding
	avg_temp = dht_tank.avg_temp
	
	if avg_temp > 85:
		avg_temp = (avg_temp - 32) * 5.0/9.0

	tank_properties['sounding'] = sounding
	tank_properties['ullage'] = ullage
	tank_properties['avg_temp'] = avg_temp
	tank_properties['air_temp'] = (sounding * avg_temp + ullage * air_temp )/H
	return tank_properties


def find_dht_tank_for_tank(dht_tanks, tank):
	for dt in dht_tanks:
		if dt.tank == tank:
			return dt

	return None

	