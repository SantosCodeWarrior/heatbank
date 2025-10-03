from hb import models
import copy
from datetime import timedelta
from etherm.ethermAI import heat_loss_from_walls as hlfw
import pprint
# import plan_voyage_no_heat, plan_voyage_MLT, plan_heating_schedule, make_plan_dictionary, make_plan_summary


def plan_voyage_min_temp(self):
	print 'in plan voyage min temp'
	day_pointer = 0
	while day_pointer < len(self.dht_head_list):
		dht_head = self.dht_head_list[day_pointer]
		dht_head.boiler_cargo_heating_foc = 0.0
		dht_tanks = self.dht_tanks_array[day_pointer]
		previous_dht_tanks = self.dht_tanks_array[day_pointer - 1]
		if day_pointer < 1:
			day_pointer += 1
			continue
		
		cargo_list = self.IR_grades
		j=0
		for tk in dht_tanks:
			dht_tank = tk
			previous_dht_tank = previous_dht_tanks[j-1]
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

			if day_pointer < len(self.dht_tanks_list):
				self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = avg_temp
		day_pointer += 1
	day_pointer = len(self.dht_head_list)
	while day_pointer > 0:
		dht_head = self.dht_head_list[day_pointer-1]
		dht_head.boiler_cargo_heating_foc = 0.0
		dht_tanks = self.dht_tanks_list[day_pointer-1]
		previous_dht_tanks = self.dht_tanks_list[day_pointer - 2]
		day_pointer -= 1
		if day_pointer <= 1:
			day_pointer -= 1
			break
		cargo_list = self.IR_grades
		
		for tk in dht_tanks:
			dht_tank = dht_tanks[tk]
			previous_dht_tank = previous_dht_tanks[tk]
			if previous_dht_tank == None:
				continue
			if not dht_tank.cargo or dht_tank.quantity <= 0.0:
				dis_temp = 0.0
				if day_pointer > 0:
					self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = dis_temp
				continue

			dis_temp = dht_tank.cargo.discharge_temp
			load_temp = dht_tank.cargo.load_temp
			transit_temp_lb = dht_tank.cargo.transit_temp_lb
			if transit_temp_lb == None:
				transit_temp_lb = 40.0

			if (not transit_temp_lb) or (transit_temp_lb <= 0.0):
				transit_temp_lb = previous_dht_tank.cargo.transit_temp_lb
			pre_temp = previous_dht_tank.avg_temp
			
			if day_pointer == len(self.dht_head_list) - 1:
				self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = dis_temp

			pre_temp = previous_dht_tank.avg_temp
			dis_temp = dht_tank.avg_temp

			if pre_temp <= dis_temp:
				if (dis_temp - pre_temp) > 4.0 and (dis_temp >= transit_temp_lb + 4.0):
					dis_temp -= 4.0
				else:
					dis_temp = pre_temp

			if pre_temp > dis_temp:
					dis_temp = pre_temp

			if day_pointer > 0:
				self.dht_tanks_list[day_pointer-1][dht_tank.tank.id].avg_temp = dis_temp
				print "dht_tank", dht_tank.tank.tank_name
				print dis_temp, pre_temp
		day_pointer -= 1
	print 'out of plan voyage min temp'
			