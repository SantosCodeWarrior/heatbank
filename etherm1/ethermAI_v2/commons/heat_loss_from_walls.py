from hb import models
from datetime import timedelta
import random
import helper
import openpyxl

def find_temp_drop(dht_tank, dht_tanks):
	if not (dht_tank.quantity > 0):
		return None
	dht_list = []
	for tk in dht_tanks:
		dht_list.append(dht_tanks[tk])
	emperical_heat_loss = 0.4 * find_empirical_heatloss(dht_tank, dht_list)
	temp_drop = emperical_heat_loss / dht_tank.quantity / 2.0
	
	return temp_drop


def find_empirical_heatloss(dht_tank, dht_tanks = [], options = {}):
	
	if not dht_tank:
		# print "no tank"
		return None
	heat_loss_factors = helper.heat_loss_factors(dht_tank)
	if not heat_loss_factors:
		# print "------no loss factors"
		return None
	
	if dht_tank.quantity == 0 or (not dht_tank.cargo) or (not dht_tank.cargo.cargo_grade):
		# print "no quantity or cargo or grade"
		return 0.0
	
	top_bottom, top, bottom = find_top_and_bottom_losses(dht_tank, heat_loss_factors, options)
	neighbouring, side1, side2, front, back = find_neighbouring_losses(dht_tank, heat_loss_factors, dht_tanks, options)
	if not neighbouring or not top_bottom:
		return None,None
	empirical_loss = top_bottom + neighbouring
	
	separate_losses = {
		'top' : top,
		'bottom' : bottom,
		'side1' : side1,
		'side2' : side2,
		'front' : front,
		'back' : back,
	}
	
	return empirical_loss, separate_losses


def find_top_and_bottom_losses(dht_tank, heat_loss_factors, options = {}):
	tank_dimensions = helper.find_tank_dimensions(dht_tank)

	tank_properties = find_tank_properties(dht_tank, heat_loss_factors)
	if not tank_properties:
		return None,None,None
	specific_gravity = helper.find_specific_gravity(dht_tank)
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
	# print "B",B,"L",L,"Tank air",tank_air_temp
	top = B * L * (tank_air_temp - air_temp)
	bottom = B * L * (avg_temp - sea_temp)
	top_bottom = top + bottom

	
	return top_bottom, top, bottom


def find_neighbouring_losses(dht_tank, heat_loss_factors, dht_tanks, options = {}):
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

	side1_loss = find_wall_loss(dht_tank, side1, heat_loss_factors, 'long')
	side2_loss = find_wall_loss(dht_tank, side2, heat_loss_factors, 'long')
	# print "FRONT",type(front)
	front_loss = find_wall_loss(dht_tank, front, heat_loss_factors, 'cross')
	back_loss = find_wall_loss(dht_tank, back, heat_loss_factors, 'cross')
	if not side1_loss or not side2_loss or not front_loss or not back_loss:
		return None,None,None,None,None
	neighbouring = side1_loss + side2_loss + front_loss + back_loss

	return neighbouring, side1_loss, side2_loss, front_loss, back_loss

def find_wall_loss(dht_tank1, dht_tank2, heat_loss_factors, wall_type):
	t1p = find_tank_properties(dht_tank1, heat_loss_factors)
	if not t1p:
		return None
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
		# print t2p
		if not t2p:
			return None
		heat_loss = (t1p['avg_temp'] - t2p['avg_temp']) * min(t1p['sounding'], t2p['sounding']) * wall_length
		# print heat_loss
		heat_loss += (t1p['air_temp'] - t2p['air_temp']) * min(t1p['ullage'], t2p['ullage']) * wall_length
		# print heat_loss
		if t1p['sounding'] > t2p['sounding']:
			heat_loss += (t1p['avg_temp'] - t2p['air_temp']) * (t1p['sounding'] - t2p['sounding']) * wall_length
			# print "1",heat_loss
		else:
			heat_loss += (t1p['air_temp'] - t2p['avg_temp']) * (t2p['sounding'] - t1p['sounding']) * wall_length
			# print "2",heat_loss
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
	
	else:
		L = tank_dimensions['length']
		B = tank_dimensions['breadth']
		H = tank_dimensions['height']
	

	specific_gravity = helper.find_specific_gravity(dht_tank)
	if specific_gravity!=0 and L!=0 and B!=0:
		sounding = dht_tank.quantity / specific_gravity / L / B
	else:
		return None
	ullage = H - sounding
	avg_temp = dht_tank.avg_temp
	
	if avg_temp > 85:
		avg_temp = (avg_temp - 32) * 5.0/9.0

	tank_properties['sounding'] = sounding
	tank_properties['ullage'] = ullage
	tank_properties['avg_temp'] = avg_temp
	tank_properties['air_temp'] = (sounding * avg_temp + ullage * air_temp )/H
	if ullage<0:
		return None
	return tank_properties


def find_dht_tank_for_tank(dht_tanks, tank):
	for dt in dht_tanks:
		# print dt
		if dt.tank == tank:
			return dt

	return None

def main():
	dt=models.DHT_tank_wise.objects.filter(dht_head_id=68321,tank_id=16).first()
	print find_empirical_heatloss(dt)

def test_from_xl():
	wb=openpyxl.load_workbook('shiva2.xlsx')
	sheet=wb.get_sheet_by_name('Sheet1')
	ship=models.Ship()
	num_of_tanks=sheet['B26'].value
	ship.num_of_tanks=sheet['B26'].value
	ship.ship_name='none'
	voyage=models.Voyage()
	voyage.ship=ship
	dht_head=models.DHT_head()
	dht_head.voyage=voyage
	dht_head.air_temp=sheet['B24'].value
	dht_head.sea_temp=sheet['B25'].value
	grades=[]
	for i in range(28,40):
		if sheet['A'+str(i)].value:
			grade=models.Cargo_Grade()
			grade.cargo_grade_name=sheet['A'+str(i)].value
			grade.specific_gravity=sheet['B'+str(i)].value
			ir=models.InitialReport()
			ir.cargo_grade=grade
			grades.append(ir)

	dht_tanks=[]
	for i in range(3,3+num_of_tanks):
		tank_name=sheet['A'+str(i)].value
		tank_name=tank_name[0]+str(tank_name[len(tank_name)-1])
		tank=models.Tank.objects.filter(tank_name=tank_name).first()
		dht_tank=models.DHT_tank_wise()
		dht_tank.tank=tank
		dht_tank.dht_head=dht_head
		dht_tank.cargo=grades[int(sheet['G'+str(i)].value)-1]
		dht_tank.quantity=sheet['J'+str(i)].value
		dht_tank.avg_temp=sheet['K'+str(i)].value
		dht_tank.length=sheet['B'+str(i)].value
		dht_tank.height=sheet['C'+str(i)].value
		dht_tank.breadth=sheet['D'+str(i)].value
		dht_tanks.append(dht_tank)
	i=3
	for d in dht_tanks:
		loss= find_empirical_heatloss(d,dht_tanks)
		# for l in loss:
		sheet['AI'+str(i)].value=loss[1]['top']
		sheet['AJ'+str(i)].value=loss[1]['bottom']
		sheet['AK'+str(i)].value=loss[1]['side2']
		sheet['AL'+str(i)].value=loss[1]['side1']
		sheet['AM'+str(i)].value=loss[1]['front']
		sheet['AN'+str(i)].value=loss[1]['back']
		i+=1
	wb.save("shiva11.xlsx")
		# ship=models.Ship()
		# ship.ship_name='None'
		# tank_dim=models.Tank_Dimension()
		# tank_dim.ship=ship
		# tank_dim.tank=tank
		# tank_dim.length=sheet['K'+str(i)].value


