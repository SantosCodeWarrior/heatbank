from hb import models
from datetime import date, timedelta
from etherm.ethermAI_v2.commons import helper
from etherm.ethermAI_v2.commons import heat_loss_from_walls as hlfw
import json
import config
import random



def make_training_data(voyage):
	dht_head_list= models.DHT_head.objects.filter(voyage_id=voyage)
	training_data=[]
	for dhts in dht_head_list:
		if not check_valid_data(dhts):
			continue
		prev_dht_date=dhts.date-timedelta(days=1)
		prev_dht=models.DHT_head.objects.filter(voyage_id=dhts.voyage,date=prev_dht_date).first()
		#Daily dictionary for datewise
		daily_dict={
			'date'			:		str(dhts.date),
			'voyage_id'		:		dhts.voyage_id,
			'foc'			:		dhts.boiler_cargo_heating_foc,
			'heating_hours'	: 		dhts.heating_hours,
			'air_temp'		:		dhts.air_temp,
			'sea_temp'		: 		dhts.sea_temp,
			'deck_wetness' 	:	 	dhts.deck_wetness,
			'wind_force'	: 		dhts.wind_force,
			}
		dht_tanks=models.DHT_tank_wise.objects.filter(dht_head=dhts)
		prev_dht_tanks=models.DHT_tank_wise.objects.filter(dht_head=prev_dht)
		day_gradewise_detail=helper.get_grade_wise_details(dht_tanks)
		prev_gradewise_detail=helper.get_grade_wise_details(prev_dht_tanks)
		
		for g in day_gradewise_detail:
			day_gradewise_detail[g]['prev_avg_temp']=prev_gradewise_detail[g]['avg_temp']
		

		daily_tank_wise=[]
		valid=True

		total_empirical_loss = 0.0
		for d in dht_tanks:
			prev_tank=models.DHT_tank_wise.objects.filter(dht_head_id=prev_dht.id,tank_id=d.tank_id).first()
			tank_dimension=helper.find_tank_dimensions(prev_tank)
			specific_gravity=helper.find_specific_gravity(prev_tank)
			empirical_loss = hlfw.find_empirical_heatloss(d)
			
			#daily dictionary for tankwise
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
	return training_data
	# print daily_dict



def check_valid_data(dht_head):
	#to check the Fuel Oil consumption is available or not
	if not (dht_head.boiler_cargo_heating_foc >0):
		print "FOC nahi h"
		return False
	# to check the heating hours exist or not
	if not (dht_head.heating_hours >0):
		print "heating hours nahi h"
		return False
	# to check that previous DHT exists or not
	prev_dht_date=dht_head.date-timedelta(days=1)
	prev_dht=models.DHT_head.objects.filter(voyage_id=dht_head.voyage,date=prev_dht_date).first()
	if not prev_dht:
		print "Date nahi h"
		return False
	#to check that air temp., sea temp. exist or not
	if not(dht_head.air_temp>0):
		print "Air temp nahi h"
		return False
	if not (dht_head.sea_temp >0):
		return False

	# to check the quantity of tanks is equal to the quantity of previous tanks
	dht_tanks=models.DHT_tank_wise.objects.filter(dht_head_id=dht_head)
	prev_dht_tanks=models.DHT_tank_wise.objects.filter(dht_head_id=prev_dht.id)
	for d in dht_tanks:
		prev_tank=models.DHT_tank_wise.objects.filter(dht_head_id=prev_dht.id,tank_id=d.tank_id,cargo=d.cargo).first()
		# to check the dimension exist or not 
		dimension=models.Tank_Dimension.objects.filter(ship=dht_head.voyage.ship,tank_id=d.tank_id)
		if not dimension:
			return False
		if prev_tank:
			if d.quantity!=prev_tank.quantity:
				return False
		else:
			return False

	return True


def do_it():
	voyages = list(models.Voyage.objects.all())
	random.shuffle(voyages)
	voyage=voyages[0:900]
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
		






