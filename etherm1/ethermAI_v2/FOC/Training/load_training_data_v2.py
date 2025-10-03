from hb import models
from datetime import date, timedelta
from etherm.ethermAI_v2.commons import helper
from etherm.ethermAI_v2.commons import heat_loss_from_walls as hlfw
import json
import config
import random

def make_training_data(voyage):
	dhts_voyage=models.DHT_head.objects.filter(voyage_id=voyage).order_by('date')
	training_data=[]
	for dht in dhts_voyage:
		if not check_valid_dht(dht):
			continue
		pichli_dht_date=dht.date-timedelta(days=1) 
		pichli_dht=models.DHT_head.objects.filter(voyage_id=voyage,date=pichli_dht_date).first()
		daily_dict={
			'date':str(dht.date),
			'voyage_id'		:	dht.voyage_id,
			'foc'			:	dht.boiler_cargo_heating_foc,
			'heating_hours'	:	dht.heating_hours,
			'air_temp'		:	dht.air_temp,
			'sea_temp'		:	dht.sea_temp,
			'deck_wetness'	:	dht.deck_wetness,
			'wind_force'	:	dht.wind_force
		}
		dht_tanks=models.DHT_tank_wise.objects.filter(dht_head=dht)
		prev_dht_tanks=models.DHT_tank_wise.objects.filter(dht_head=pichli_dht)
		day_gradewise_detail=helper.get_grade_wise_details(dht_tanks)
		prev_gradewise_detail=helper.get_grade_wise_details(prev_dht_tanks)
		for g in day_gradewise_detail:
			day_gradewise_detail[g]['prev_avg_temp']=prev_gradewise_detail[g]['avg_temp']
		daily_tank_wise=[]
		valid=True
		total_empirical_loss=0.0
		for d in dht_tanks:
			prev_tank=models.DHT_tank_wise.objects.filter(dht_head_id=pichli_dht.id,tank_id=d.tank_id).first()
			tank_dimension=helper.find_tank_dimensions(prev_tank)
			specific_gravity=helper.find_specific_gravity(prev_tank)
			empirical_loss = hlfw.find_empirical_heatloss(d)
			if (not d.cargo) or (not empirical_loss):
				valid=False
				break

			empirical_loss = empirical_loss[0]
			if not empirical_loss:
				valid = False
				break
			total_empirical_loss += empirical_loss
			# print "++++++++++++++++++++++++++++++++++++++++++++++++",d.tank.id
			daily_tank_wise.append({
				'id'                :       d.id,
				'tank_id'			:		d.tank.id,
				'cargo'				:		d.cargo.id,
				'quantity'			:		d.quantity,
				'avg_temp'			:		d.avg_temp,
				'prev_avg_temp'		: 		prev_tank.avg_temp,
				'breadth'			:		tank_dimension['breadth'],
				'length'			: 		tank_dimension['length'],
				'height'			:		tank_dimension['height'],
				'specific_gravity'	:		specific_gravity,
				'specific_heat'		: 		helper.find_specific_heat_from_sg(specific_gravity, d.avg_temp),
				'empirical_loss'	: 		empirical_loss,
				'constant' : 0.32	
				})
			
		if not valid:
			continue

		daily_dict['tank_wise']=daily_tank_wise
		daily_dict['day_gradewise_detail']=day_gradewise_detail
		daily_dict['total_empirical_loss']=total_empirical_loss
		training_data.append(
		daily_dict
			)
	print training_data
	return training_data










def check_valid_dht(dht_head):
	if not (dht_head.boiler_cargo_heating_foc)>0:
		print "FOC nahin h"
		return False
	if not (dht_head.heating_hours)>0:
		print "Heating hours nahin h"
		return False
	pichli_dht_date=dht_head.date-timedelta(days=1)
	pichli_dht=models.DHT_head.objects.filter(date=pichli_dht_date,voyage=dht_head.voyage).first()
	if not pichli_dht:
		print "Pichli DHT nahi h"
		return False
	if not (dht_head.air_temp>0):
		return False
	if not (dht_head.sea_temp>0):
		return False
	dht_tanks=models.DHT_tank_wise.objects.filter(dht_head_id=dht_head)
	pichli_dht_tanks=models.DHT_tank_wise.objects.filter(dht_head=pichli_dht)
	for d in dht_tanks:
		pichle_tank=models.DHT_tank_wise.objects.filter(dht_head=pichli_dht,tank_id=d.tank.id,cargo=d.cargo).first()
		dimension = models.Tank_Dimension.objects.filter(ship=dht_head.voyage.ship,tank=d.tank)
		if not dimension:
			print "Dimension not available"
			return False
		if pichle_tank:
			if d.quantity!=pichle_tank.quantity:
				return False
		else:
			return False
	return True

def do_it():
	voyages = list(models.Voyage.objects.all())
	random.shuffle(voyages)
	# voyages=voyages
	console_file = open(config.options['load_data_msgs'],'w')
	training_data = []
	for v in voyages:
		training_data += make_training_data(v.id)
		training_data_json=json.dumps(training_data)
		data_file = open(config.options['voyages_loaded_data_file'],'w')
		data_file.write(training_data_json)
		data_file.close()
		print "writter"
		print "------------------------------------------------------------------------------voyage id", v.id
		


