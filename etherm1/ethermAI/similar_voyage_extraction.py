from hb import models
from sklearn import preprocessing
import math
import pprint
from etherm.ethermAI import helper
from sklearn.neighbors import NearestNeighbors
from sklearn import preprocessing


def find_k_nearest_neighbours(voyage, k):
	
	dist_list = []
	voyages = models.Voyage.objects.all()[300:500]
	print "Similar Voyage Extraction\n"

	for voy in voyages:
		print voy.id
		if find_distance(voyage, voy) == True:
			return None
			break
		
		if find_distance(voyage, voy) == False:
			continue
		
		distance = find_distance(voyage, voy)
		dist_list.append((distance, voy))
	dist_list.sort()
	kNN_list = []

	find_features(voyage)

	for i in range(0,k):
		kNN_list.append(dist_list[i][1])
	print kNN_list

	for k in kNN_list:
		find_features(k)
	print "kNN List"
	pprint.pprint(kNN_list)
	return kNN_list


def find_features(voyage):
	length = voyage.ship.loa
	temp = find_voyage_cargo_temp(voyage)
	quantity = find_voyage_cargo_qty(voyage)
	amb_temp = find_voyage_ambient_temp(voyage)
	if length and temp and quantity:
		features = {
			'temp' : temp,
			'quantity' : quantity,
			'amb_temp' : amb_temp,
		}
		print features
		return features
	else:
		return False

	
def find_total_projected_foc(voyage):
	chpt = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('date', 'cargo_id')
	for cht in chpt:
		if cht.foc is None:
			cht.foc=0
		total_foc += cht.foc				
	
	return total_foc


def find_distance(voyage1, voyage2):
	
	# 1. Ship length (l)
	# 2. avg cargo temp during voyage (T)
	# 3. avg ambient temp dring voyage (t)
	# 4. qty of cargo (q)

	l1 = voyage1.ship.loa
	l2 = voyage2.ship.loa
	T1 = find_voyage_cargo_temp(voyage1)
	T2 = find_voyage_cargo_temp(voyage2)
	t1 = find_voyage_ambient_temp(voyage1)
	t2 = find_voyage_ambient_temp(voyage2)
	q1 = find_voyage_cargo_qty(voyage1)
	q2 = find_voyage_cargo_qty(voyage2)

	if (not l1) or (l1 <= 0) or T1 == False or t1 == False or q1 == False:
		return True
	if (not l2) or (l2 <= 0) or T2 == False or t2 == False or q2 == False:
		return False

	l = (l1 - l2)/l1
	T = (T1 - T2)/T1
	t = (t1 - t2)/t1
	qty = (q1 - q2)/q1

	factors = [ T, t, qty]

	sq_factors = []

	for i in factors:
		sq_factors.append(i**2)

	sum = 0

	for i in sq_factors:
		sum = sum + abs(i)

	dist = math.sqrt(sum)
	return dist



def find_voyage_cargo_temp(voyage):
	all_ir = models.InitialReport.objects.filter(voyage = voyage)
	avg_temp = 0
	grades = 0
	for ir in all_ir:
		if find_cargo_temp(ir) == False:
			continue
		grades += 1
		avg_temp += find_cargo_temp(ir)

	if avg_temp <= 0:
		return False
	else:
		avg_temp = avg_temp/grades
		return avg_temp



def find_cargo_temp(ir):
	load_temp = helper.validate_temp(ir.load_temp)
	discharge_temp = helper.validate_temp(ir.discharge_temp)
	trans_temp = helper.validate_temp(ir.trans_temp)

	if (not load_temp) or (not discharge_temp):
		return False

	avg_temp = (load_temp + discharge_temp)/2

	if (not trans_temp):
		return avg_temp
	
	else:
		avg_temp = (avg_temp + trans_temp)/2
		return avg_temp



def find_voyage_ambient_temp(voyage):
	dht_heads = models.DHT_head.objects.filter(voyage = voyage)
	all_amb_temp = []
	sum_of_amb = 0

	for dh in dht_heads:
		air_temp = dh.air_temp
		sea_temp = dh.sea_temp
		
		if (not air_temp) or air_temp <= 0 or (not sea_temp) or sea_temp <= 0:
			continue

		air_temp = helper.validate_temp(air_temp)
		sea_temp = helper.validate_temp(sea_temp)

		amb_temp = (air_temp + sea_temp)/2
		all_amb_temp.append(amb_temp)

	for i in all_amb_temp:
		sum_of_amb = sum_of_amb + i

	if len(all_amb_temp) == 0:
		return False

	avg_amb = sum_of_amb/len(all_amb_temp)
	return avg_amb



def find_voyage_cargo_qty(voyage):
	dht_heads = models.DHT_head.objects.filter(voyage = voyage)
	qty = 0

	for dh in dht_heads:
		if (not dh):
			continue
		dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = dh)

		for tank in dht_tanks:
			q = tank.quantity
			if (not tank) or (not q) or (q <= 0):
				continue
			qty += q
	
	if qty <= 0:
		return False

	return qty
