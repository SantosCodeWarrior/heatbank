from hb import models
import copy
from datetime import timedelta
from etherm.ethermAI import heat_loss_from_walls as hlfw
import pprint
from etherm.ethermAI import helper
from etherm.ethermAI import cargo_heating_test as cht
from etherm.ethermAI import Heat_Scheduling


def plan_heating_voyage(self):
	heat_flag = False
	day_pointer = 0
	while day_pointer < len(self.dht_head_list) - 1:
		dht_head = self.dht_head_list[day_pointer]
		gwd = helper.get_grade_wise_details(self.dht_tanks_array[day_pointer])
		print "day_pointer -- ", day_pointer
		if day_pointer == 0:
			heat_flag = self.initial_day(day_pointer)

		if heat_flag == True:
			heat_flag = self.heating_process(day_pointer)
		else:
			heat_flag = self.cooling_process(day_pointer)

		dht_tanks = self.dht_tanks_list[day_pointer]
		next_dht_tanks = self.dht_tanks_list[day_pointer + 1]		

		day_pointer += 1



def initial_day(self, day_pointer):
	heat_flag = False
	dht_tanks = self.dht_tanks_list[day_pointer]
	for dt in dht_tanks:
		dht_tank = dht_tanks[dt]
		if dht_tank.quantity < 0 or (not dht_tank.cargo):
			continue
		avg_temp = dht_tank.avg_temp
		print "temp ", avg_temp

		transit_temp_lb = dht_tank.cargo.transit_temp_lb
		if transit_temp_lb == None:
			transit_temp_lb = 40.0
		
		transit_temp_ub = dht_tank.cargo.transit_temp_ub
		if transit_temp_ub == None:
			transit_temp_ub = 60.0

		if avg_temp < transit_temp_lb:
			heat_flag = True

	return heat_flag


def cooling_process(self, day_pointer):
	heat_flag = False
	dht_tanks = self.dht_tanks_array[day_pointer]
	next_dht_tanks = self.dht_tanks_array[day_pointer + 1]
	gwd = helper.get_grade_wise_details(self.dht_tanks_array[day_pointer])
	j=0
	for tk in dht_tanks:
		dht_tank = tk
		next_dht_tank = next_dht_tanks[j]
		if (not next_dht_tank) or next_dht_tank.quantity <= 0:
			continue
		temp_drop,constant = self.simulate_temp_drop(dht_tank, dht_tanks)
		if dht_tank.quantity > 0 and temp_drop:
			new_temp = dht_tank.avg_temp - temp_drop

		transit_temp_lb = next_dht_tank.cargo.transit_temp_lb
		if transit_temp_lb == None:
			transit_temp_lb = 40.0

		print "temp ", new_temp
		if new_temp > transit_temp_lb:
			self.dht_tanks_list[day_pointer + 1][dht_tank.tank.id].avg_temp = new_temp
		else:
			self.dht_tanks_list[day_pointer + 1][dht_tank.tank.id].avg_temp = transit_temp_lb
			heat_flag = True
		j+=1
	return heat_flag


def heating_process(self, day_pointer):
	heat_flag = True
	dht_tanks = self.dht_tanks_array[day_pointer]
	next_dht_tanks = self.dht_tanks_array[day_pointer + 1]
	drop_rate_list = self.temp_drop_rate_ratio(dht_tanks)
	gwd = helper.get_grade_wise_details(self.dht_tanks_array[day_pointer])
	j=0
	for tk in dht_tanks:
		dht_tank = tk
		next_dht_tank = next_dht_tanks[j]
		if (not next_dht_tank) or next_dht_tank.quantity <= 0:
			continue
		
		transit_temp_ub = dht_tank.cargo.transit_temp_ub
		drop_rate = drop_rate_list[j]
		if transit_temp_ub == None:
			transit_temp_ub = 60.0

		avg_temp = dht_tank.avg_temp
		new_temp = avg_temp + (4.0*drop_rate)

		print "temp ", new_temp
		if new_temp < transit_temp_ub:
			self.dht_tanks_list[day_pointer + 1][dht_tank.tank.id].avg_temp = new_temp
		else:
			self.dht_tanks_list[day_pointer + 1][dht_tank.tank.id].avg_temp = transit_temp_ub
			heat_flag = False
		j+=1

	return heat_flag

