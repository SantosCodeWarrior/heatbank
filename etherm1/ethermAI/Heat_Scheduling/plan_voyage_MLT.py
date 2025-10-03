from hb import models
import copy
from datetime import timedelta
from etherm.ethermAI import heat_loss_from_walls as hlfw
import pprint
import plan_voyage_no_heat, plan_voyage_min_temp, plan_heating_schedule, make_plan_dictionary, make_plan_summary


def plan_voyage_MLT(self):
	print '\n\nin plan voyage mlt\n\n'
	dht_tanks_temp_list = {}
	# print "len(self.dht_head_list)",len(self.dht_head_list)
	day_pointer = 0
	while day_pointer < len(self.dht_head_list):
		dht_head = self.dht_head_list[day_pointer]
		# print '***************date : ', dht_head.date
		dht_head.boiler_cargo_heating_foc = 0.0
		dht_tanks = self.dht_tanks_array[day_pointer]
		previous_dht_tanks = self.dht_tanks_array[day_pointer - 1]
		
		if day_pointer < 1:
			day_pointer += 1
			continue
		
		i = -1
		j=0
		# print "dddd0",dht_tanks
		for tk in dht_tanks:
			dht_tank = tk
			previous_dht_tank = previous_dht_tanks[j-1]
			i += 1
			if previous_dht_tank == None:
				print "previous_dht_tank == None:"
				continue
			if (not dht_tank.cargo) or dht_tank.quantity <= 0.0:
				print "not dht_tank.cargo) or dht_tank.quantity <= 0.0:"
				# print dht_tank.cargo,"========================================" 
				avg_temp = 0.0
				if day_pointer < len(self.dht_tanks_list):
					self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = avg_temp
					self.dht_tanks_array[day_pointer][i].avg_temp = avg_temp
				continue

			load_temp = dht_tank.cargo.load_temp
			avg_temp = dht_tank.avg_temp
			
			if load_temp >= avg_temp:
				if (load_temp - avg_temp) > 4.0:
					avg_temp += 4.0
				else:
					avg_temp = load_temp

			if load_temp < avg_temp:
				drop = self.simulate_temp_drop(dht_tank, dht_tanks)
				if drop < avg_temp - load_temp:
					avg_temp = avg_temp - drop
				else:
					avg_temp = load_temp

			if day_pointer < len(self.dht_tanks_list):
				self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = avg_temp
				self.dht_tanks_array[day_pointer][i].avg_temp = avg_temp
		day_pointer += 1
		j+=1
	# for i in self.dht_tanks_list:
	# 	for j in i:
	# 		print type(i[j])
	day_pointer = len(self.dht_head_list)
	# print "len(self.dht_head_list)",len(self.dht_head_list)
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
		i = -1
		
		for tk in dht_tanks:
			dht_tank = dht_tanks[tk]
			previous_dht_tank = previous_dht_tanks[tk]
			i += 1
			if previous_dht_tank == None:
				continue
			if not dht_tank.cargo or dht_tank.quantity <= 0.0:
				dis_temp = 0.0
				if day_pointer > 0:
					self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = dis_temp
				continue

			dis_temp = dht_tank.cargo.discharge_temp
			load_temp = dht_tank.cargo.load_temp
			if (not load_temp) or (load_temp <= 0.0):
				load_temp = previous_dht_tank.cargo.load_temp
			pre_temp = previous_dht_tank.avg_temp
			
			if day_pointer == len(self.dht_head_list) - 1:
				self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = dis_temp
				self.dht_tanks_array[day_pointer][i].avg_temp = dis_temp

			pre_temp = previous_dht_tank.avg_temp
			dis_temp = dht_tank.avg_temp
			
			if pre_temp <= dis_temp:
				if (dis_temp - pre_temp) > 4.0 and (dis_temp >= load_temp + 4.0):
					dis_temp -= 4.0
				else:
					dis_temp = pre_temp

			if pre_temp > dis_temp:
				if previous_dht_tank:
					pdts=[]
					# print 'previous dht tank : ', previous_dht_tank
					# print 'previous dht tanks'
					for index in previous_dht_tanks:
						pdts.append(previous_dht_tanks[index])
					drop = self.simulate_temp_drop(previous_dht_tank, pdts)
					# print 'temp drop = ', drop
					if (drop < pre_temp - dis_temp) and (dis_temp <= load_temp + 4.0):
						dis_temp += drop
				else:
					dis_temp = pre_temp
			print day_pointer,"--------------------------------------"
			if day_pointer > 0:
				self.dht_tanks_list[day_pointer-1][dht_tank.tank.id].avg_temp = dis_temp
				self.dht_tanks_array[day_pointer][i].avg_temp = dis_temp

				# print "dht_tank", dht_tank.tank.tank_name
				# print dis_temp, pre_temp
			

	day_pointer = 0
	while day_pointer < len(self.dht_head_list):
		dht_head = self.dht_head_list[day_pointer]
		dht_head.boiler_cargo_heating_foc = 0.0
		dht_tanks = self.dht_tanks_list[day_pointer]
		previous_dht_tanks = self.dht_tanks_list[day_pointer - 1]
		# print "day_pointer", day_pointer
		if day_pointer < 1:
			day_pointer += 1
			continue
		day_pointer += 1
		cargo_list = self.IR_grades
		
		# print self.voyage_fuel_consumption(previous_dht_tanks, dht_tanks)

		