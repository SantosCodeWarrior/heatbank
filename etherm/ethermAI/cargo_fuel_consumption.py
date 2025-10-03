import math
from etherm.ethermAI import helper
from hb import models
from datetime import timedelta
import pprint
import json



def cargo_fuel_consumption(dht_head, next_dht_head, dht_tanks, next_dht_tanks, terms):
	
	gwd 	 = helper.get_grade_wise_details(dht_tanks)
	next_gwd = helper.get_grade_wise_details(next_dht_tanks)
	air_temp = helper.validate_temp(dht_head.air_temp)
	sea_temp = helper.validate_temp(dht_head.sea_temp)
	if air_temp == None or sea_temp == None:
		return None
	else:
		amb_temp = (air_temp + sea_temp)/2

	fuel_consumption = 0.0

	maintaining_foc = 0.0
	heating_foc = 0.0
	for cargo_id in gwd:
		next_gwd.setdefault(cargo_id, None)
		if (not next_gwd) or (not next_gwd[cargo_id]):
			continue
		
		fuel_per_cargo = cargo_wise_fuel_consumption(cargo_id, gwd[cargo_id], next_gwd[cargo_id], amb_temp, dht_tanks, terms)
		fuel_consumption += fuel_per_cargo

	return fuel_consumption


def cargo_wise_fuel_consumption(cargo_id, grade_details, next_grade_details, amb_temp, dht_tanks, terms):
	qty = grade_details['quantity']
	sg = grade_details['specific_gravity']
	avg_temp = helper.validate_temp(grade_details['avg_temp'])

	if (not next_grade_details['quantity']) or (next_grade_details['quantity'] <= 0):
		return 0.0
	if (not next_grade_details['specific_gravity']) or (next_grade_details['specific_gravity'] <= 0):
		return 0.0
	# if (next_grade_details['avg_temp'] or (next_grade_details['avg_temp'] <= 0):
	# 	return 0.0

	next_qty = next_grade_details['quantity']
	next_sg = next_grade_details['specific_gravity']
	next_avg_temp = helper.validate_temp(next_grade_details['avg_temp'])

	if (not next_qty) or (not next_sg) or (not next_avg_temp):
		next_grade_details['foc'] = 0.0
		return 0.0

	if (next_avg_temp <= 0) or (next_sg != sg) or (next_qty != qty) or (qty <= 0) or (sg <= 0):
		next_grade_details['foc'] = 0.0
		return 0.0

	k1 = terms[0]
	k2 = terms[1]

	delta_temp = next_avg_temp - avg_temp
	cargo_temp = (avg_temp + next_avg_temp)/2
	sh = helper.find_specific_heat_from_sg(sg, cargo_temp)
	changing_heat = qty * sh * (delta_temp)
	maintaining_heat = math.sqrt(qty) * (avg_temp - amb_temp)
	fuel_per_cargo = (k1*changing_heat) + (k2*maintaining_heat)

	if (changing_heat == 0) and (maintaining_heat == 0):
		fuel_per_cargo = 0.0
	if fuel_per_cargo < 0.0 and k1 != 0 and k2 != 0:
		fuel_per_cargo = 0.0
	if check_infinite_drop(cargo_id, delta_temp, dht_tanks) == True:
		fuel_per_cargo = 9999999

	return fuel_per_cargo



def check_infinite_drop(cargo_id, delta_temp, dht_tanks):
	check = False
	for dht_tank in dht_tanks:
		if dht_tank.cargo == cargo_id:
			if abs(delta_temp) > helper.find_temp_drop(dht_tank, dht_tanks):
				check = True
	return check



def ship_fuel_used(dht_head):
	fuel_for_cargo = dht_head.boiler_cargo_heating_foc

	return fuel_for_cargo



def train_on_voyages(voyages):
	training_data = {}
	for voyage in voyages:
		# print "voyage_id  ---  ", voyage
		dht_heads = models.DHT_head.objects.filter(voyage = voyage)
		# print '_________',dht_heads
		training_voyage = []
		heating_hours = True
		for dht_head in dht_heads:
			if not dht_head.date:
				continue
			
			next_date = dht_head.date + timedelta(days = 1)
			next_dht_head = models.DHT_head.objects.filter(voyage = voyage, date = next_date).first()
			
			if (not next_date) or (not next_dht_head):
				continue

			if (not next_dht_head.boiler_cargo_heating_foc):
				continue

			if next_dht_head.boiler_cargo_heating_foc <= 0:
				continue

			if (not next_dht_head.heating_hours) or (next_dht_head.heating_hours > 24) or (next_dht_head.heating_hours < 0):
				heating_hours = False
				break
			if (next_dht_head.heating_hours == 0):
				continue
			
			dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = dht_head)
			next_dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = next_dht_head)
			maintain_terms = [0,1]
			change_terms = [1,0]

			maintaining_heat =  cargo_fuel_consumption(dht_head, next_dht_head, dht_tanks, next_dht_tanks, maintain_terms)
			changing_heat =  cargo_fuel_consumption(dht_head, next_dht_head, dht_tanks, next_dht_tanks, change_terms)
			fuel_consumed = ship_fuel_used(next_dht_head)


			if (not maintaining_heat) or (not changing_heat):
				continue

			tr_row = {
				'v_id' : dht_head.voyage.id,
				'date' : str(next_dht_head.date),
				'maintaining_heat' : maintaining_heat,
				'changing_heat' : changing_heat,
				'fuel_consumed' : fuel_consumed
			}

			if not tr_row:
				continue

			training_voyage.append(tr_row)
		if heating_hours == False:
			continue
		
		if not training_voyage:
			continue

		training_data[voyage.id] = training_voyage

	return training_data
