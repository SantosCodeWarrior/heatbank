from hb import models
import copy
from datetime import timedelta
import pprint

def plan_voyage_test(self):
	for dht_head in self.dht_head_list:
		dht_head.air_temp = 20.0
		dht_head.sea_temp = 20.0

	for dht_tanks in self.dht_tanks_array:
		for dht_tank in dht_tanks:
			if dht_tank.cargo != None:
				dht_tank.avg_temp = 50.0
				# dht_tank.quantity = XXX

	

# def set_defaults(self):


