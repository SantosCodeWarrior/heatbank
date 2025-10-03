from hb import models
from datetime import timedelta
from etherm.ethermAI import heat_loss_from_walls as hlfw
from etherm.ethermAI import similar_voyage_extraction
from etherm.ethermAI import cargo_fuel_consumption as cfc
from etherm.ethermAI import helper
import pprint
import random
import json


def make_training_data(voyage):
	dht_head = models.DHT_head.objects.filter(voyage = voyage)
	training_data = []

	for dh in dht_head:
		if not dh.date:
			continue
		
		next_date = dh.date + timedelta(days = 1)
		next_dh = models.DHT_head.objects.filter(voyage = voyage, date = next_date).first()
		
		if (not next_date) or (not next_dh):
			continue

		if (not next_dh.boiler_cargo_heating_foc):
			continue

		if next_dh.boiler_cargo_heating_foc <= 0:
			continue

		tr_row = make_training_row(dh, next_dh)
		
		if not tr_row:
			continue

		training_data.append(tr_row)

	return training_data



def make_training_row(dht_head, next_dht_head):
	dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = dht_head)
	next_dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = next_dht_head)
	maintain_terms = [0,0,1]
	change_terms = [0,1,0]

	maintaining_heat =  cfc.cargo_fuel_consumption(dht_head, next_dht_head, dht_tanks, next_dht_tanks, maintain_terms)
	changing_heat =  cfc.cargo_fuel_consumption(dht_head, next_dht_head, dht_tanks, next_dht_tanks, change_terms)
	fuel_consumed = ship_fuel_used(next_dht_head)

	
	if (not maintaining_heat) or (not changing_heat):
		return False

	return {
		'v_id' : dht_head.voyage.id,
		'date' : str(next_dht_head.date),
		'maintaining_heat' : maintaining_heat,
		'changing_heat' : changing_heat,
		'fuel_consumed' : fuel_consumed
	}



def ship_fuel_used(dht_head):
	fuel_for_cargo = dht_head.boiler_cargo_heating_foc

	return fuel_for_cargo



def load_data_for_voyages(voyages):
	training_data = {}
	data_file = open('MLTraining/fuel_consumption_test','w')
	
	k = 0
	for voyage in voyages:
		k = k + 1
		print k
		print "voyage id", voyage.id
		
		training_data[voyage.id] = make_training_data(voyage)

	training_data_json = json.dumps(training_data)
	data_file.write(training_data_json)
	data_file.close()
	return training_data



def do_it(voyage, k):
	# voyages = similar_voyage_extraction.find_k_nearest_neighbours(voyage, k)
	voyages = models.Voyage.objects.all()[100:300]
	# if voyages == None:
	# 	print "No such voyage exist"
	# 	return None
	# else:
	# 	voyages.append(voyage)
	return load_data_for_voyages(voyages)

