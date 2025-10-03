from hb import models
from datetime import timedelta
import random
from etherm.ethermAI_v2.commons import heat_loss_from_walls as hlfw
from etherm.ethermAI_v2.commons import helper
from etherm.ethermAI_v2 import vg
import pprint
import json
import config

def make_training_data(voyage, console_file):
	training_data = []
	messages = []
	my_dict = {}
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
		if next_dht.boiler_cargo_heating_foc>0:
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

		# print dh.date
		dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = dh)
		for dt in dht_tanks:
			heat_loss_factors = helper.heat_loss_factors(dt)
			if not heat_loss_factors:
				# print dh.date
				continue
			
			if not (heat_loss_factors['quantity'] > 0):
				messages.append('no quantity for dht_tank_id' +  str(dt.id) +  str(dh.date))

			next_dt = models.DHT_tank_wise.objects.filter(dht_head = next_dht, tank = dt.tank).first()
			
			if not next_dt or next_dt.cargo != dt.cargo or next_dt.quantity != dt.quantity:
				messages.append('no next dht_tank for dht_tank_id' +  str(dt.id) +  str(dh.date))
				continue
			
			specific_gravity = helper.find_specific_gravity(dt)
			next_hl_factor = helper.heat_loss_factors(next_dt)
			if not next_hl_factor:
				continue

			today_avg_temp = heat_loss_factors['tank_temp']
			tomorrow_avg_temp = next_hl_factor['tank_temp']
			
			
			if tomorrow_avg_temp > today_avg_temp:
				continue
			
			if abs(tomorrow_avg_temp - today_avg_temp) >  7:
				continue

			if (not (tomorrow_avg_temp > 0)) or (not (today_avg_temp > 0)):
				messages.append('invalid temperatures for dht_tank_id' + str(dt.id) +  str(dh.date))
				# print 'invalid temperatures for dht_tank_id', dt.id, dh.date
				continue


			empirical_loss,separate_losses = hlfw.find_empirical_heatloss(dt)
			if not empirical_loss:
				continue
			specific_heat = helper.find_specific_heat_from_sg(specific_gravity, today_avg_temp)
			actual_loss = heat_loss_factors['quantity'] * specific_heat * (today_avg_temp - tomorrow_avg_temp)

			context = {
				'voyage_id' : voyage.id,
				'dht_id' : dh.id,
				'tank_name' : dt.tank.tank_name,
				'tank_row' : dt.tank.row,
				'tank_column' : dt.tank.column,
				't_length' : heat_loss_factors['t_length'],
				't_breadth' : heat_loss_factors['t_breadth'],
				't_height' : heat_loss_factors['t_height'],
				'ambient' : (heat_loss_factors['air_temp'] + heat_loss_factors['sea_temp'])/2.0,
				'air_temp' : heat_loss_factors['air_temp'],
				'sea_temp' : heat_loss_factors['sea_temp'],
				'specific_gravity' : specific_gravity,
				'specific_heat' : specific_heat,
				'wind_force' : heat_loss_factors['wind_force'],
				'quantity' : heat_loss_factors['quantity'],
				'empirical_loss'  : empirical_loss,
				'separate_losses' : separate_losses,
				'actual_loss' : actual_loss,
				'temp_drop' : today_avg_temp - tomorrow_avg_temp,
				'avg_temp' : today_avg_temp,
				'date' : str(dh.date),
				'CONSTANT' : actual_loss/empirical_loss,
				'dead_weight':voyage.ship.dead_weight,
			}

			if not dt.tank.tank_name in my_dict:
				my_dict[dt.tank.tank_name] = [context]
			else:
				my_dict[dt.tank.tank_name].append(context)
			
			training_data.append(context)
	
	# print pprint.pprint(my_dict, width=1)

	for message in messages:
		console_file.write(message + '\n')

	return training_data


def validate_ambient_temp(air_temp, sea_temp):
	valid = False
	if air_temp > 0 and air_temp < 40 and sea_temp > 0 and sea_temp < 40:
		valid = True

	return valid
	

def load_data_for_voyages(voyages):
	training_data = {}
	console_file = open(config.options['load_data_msgs'],'w')
	
	i=0
	veg_grades=vg.veg_grades

	for voyage in voyages:
		# grades=[]
		# ir=models.InitialReport.objects.filter(voyage=voyage)
		# for irr in ir:
		# 	grades.append(irr.cargo_grade.id)
		# if any(g in veg_grades for g in grades):
		# 	print "ye veg vali h" 
		# 	continue

		if not voyage.ship.dead_weight:
			continue

			# continue

		training_data[voyage.id] = make_training_data(voyage, console_file)
		training_data_json = json.dumps(training_data)
		
		data_file = open(config.options['voyages_loaded_data_file'],'w')
		data_file.write(training_data_json)
		data_file.close()
		
		i += 1
		# pprint.pprint(training_data)
		print "voyage id", voyage.id
		print "length", len(training_data[voyage.id]), i, len(voyages)
		
	console_file.close()
	
	return training_data

def main():
	final_voyages=[]
	voyages = models.Voyage.objects.all()
	for v in voyages:
		if v.pv_complete_date:
			if v.pv_complete_date.year>=2015:
				final_voyages.append(v)
	print voyages
	random.shuffle(final_voyages)
	load_data_for_voyages(final_voyages[0:2000])