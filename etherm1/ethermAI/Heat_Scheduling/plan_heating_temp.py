from hb import models
import copy
from datetime import timedelta
from etherm.ethermAI import heat_loss_from_walls as hlfw
import pprint
from etherm.ethermAI import cargo_heating_test as cht

def plan_heating_voyage(self):

	day_pointer = 0
	while day_pointer != None:
		cooling_process(day_pointer)
		heating_process(day_pointer)
	
	day_pointer = 0
	while day_pointer < len(self.dht_head_list):
		dht_head = self.dht_head_list[day_pointer]
		dht_head.boiler_cargo_heating_foc = 0.0
		dht_tanks = self.dht_tanks_list[day_pointer]
		previous_dht_tanks = self.dht_tanks_list[day_pointer - 1]
		
		if day_pointer < 1:
			day_pointer += 1
			continue
		day_pointer += 1
		cargo_list = self.IR_grades
		
		print self.calc_fuel_consumption(previous_dht_tanks, dht_tanks)



def cooling_process(self, day_pointer):
	
	while day_pointer < len(self.dht_head_list):
		dht_head = self.dht_head_list[day_pointer]
		dht_head.boiler_cargo_heating_foc = 0.0
		dht_tanks = self.dht_tanks_list[day_pointer]
		previous_dht_tanks = self.dht_tanks_list[day_pointer - 1]
		if day_pointer < 1:
			day_pointer += 1
			continue
		day_pointer += 1
		cargo_list = self.IR_grades
		min_temp = self.min_temp_list(dht_tanks)
		avg_temp_list = []
		
		for tk in dht_tanks:
			dht_tank = dht_tanks[tk]
			previous_dht_tank = previous_dht_tanks[tk]
			if previous_dht_tank == None:
				continue
			if not dht_tank.cargo or dht_tank.quantity <= 0.0:
				avg_temp = 0.0
				if day_pointer < len(self.dht_tanks_list):
					self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = avg_temp
				continue

			transit_temp_lb = dht_tank.cargo.transit_temp_lb
			if transit_temp_lb == None:
				transit_temp_lb = 40.0
			avg_temp = dht_tank.avg_temp

			if transit_temp_lb >= avg_temp:	
				avg_temp = transit_temp_lb

			if transit_temp_lb < avg_temp:
				drop = self.simulate_temp_drop(dht_tank, dht_tanks)
				if drop < avg_temp - transit_temp_lb:
					avg_temp = avg_temp - drop
				else:
					avg_temp = transit_temp_lb

			avg_temp_list.append(avg_temp)

			if day_pointer < len(self.dht_tanks_list):
				self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = avg_temp

		
		if cmp(min_temp, avg_temp_list) == 0:
			return day_pointer
			break
		else:
			return None


def heating_process(self, day_pointer):
	if day_pointer == None:
		return None

	while day_pointer < len(self.dht_head_list):
		dht_head = self.dht_head_list[day_pointer]
		dht_head.boiler_cargo_heating_foc = 0.0
		dht_tanks = self.dht_tanks_list[day_pointer]
		previous_dht_tanks = self.dht_tanks_list[day_pointer - 1]
		if day_pointer < 1:
			day_pointer += 1
			continue
		day_pointer += 1
		cargo_list = self.IR_grades
		max_temp = self.max_temp_list(dht_tanks)
		avg_temp_list = []
		
		for tk in dht_tanks:
			dht_tank = dht_tanks[tk]
			previous_dht_tank = previous_dht_tanks[tk]
			if previous_dht_tank == None:
				continue
			if not dht_tank.cargo or dht_tank.quantity <= 0.0:
				avg_temp = 0.0
				if day_pointer < len(self.dht_tanks_list):
					self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = avg_temp
				continue

			transit_temp_lb = dht_tank.cargo.transit_temp_lb
			if transit_temp_lb == None:
				transit_temp_lb = 40.0
			avg_temp = dht_tank.avg_temp

			if transit_temp_lb >= avg_temp:	
				avg_temp = transit_temp_lb

			if transit_temp_lb < avg_temp:
				drop = self.simulate_temp_drop(dht_tank, dht_tanks)
				if drop < avg_temp - transit_temp_lb:
					avg_temp = avg_temp - drop
				else:
					avg_temp = transit_temp_lb

			avg_temp_list.append(avg_temp)

			if day_pointer < len(self.dht_tanks_list):
				self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = avg_temp

		if cmp(max_temp, avg_temp_list) == 0:
			return day_pointer
			break
		else:
			return None