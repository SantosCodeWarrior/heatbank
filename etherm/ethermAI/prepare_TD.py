import heat_loss_from_walls as hlfw

def prepare_training_data(dht_tanks):
	for dht_tank in dht_tanks:
		tank_dict = make_training_data(dht_tank)

def make_training_data(dht_tank):
	context = {}
	heat_loss_factors = helper.heat_loss_factors(dht_tank)
	context['air_temp'] = heat_loss_factors['air_temp']
	context['length'] = heat_loss_factors['length']
	context['breadth'] = heat_loss_factors['breadth']
	context['height'] = heat_loss_factors['height']
	context['specific_gravity'] = helper.find_specific_gravity(dht_tank)
	context['avg_temp'] = heat_loss_factors['avg_temp']
	context['empirical_loss'] = hlfw.find_empirical_heatloss(dht_tank)
