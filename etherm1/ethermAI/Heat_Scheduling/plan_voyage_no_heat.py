from hb import models
import copy
from datetime import timedelta
from etherm.ethermAI import heat_loss_from_walls as hlfw
import pprint
from etherm.ethermAI import cargo_heating_test as cht
# import plan_voyage_MLT, plan_voyage_min_temp, plan_heating_schedule, make_plan_dictionary, make_plan_summary


def plan_voyage_no_heat(self):
	print '\n\nin pln voyage no heat\n\n'
	day_pointer = 0
	print
	while day_pointer < len(self.dht_head_list)-1:
		# print '\n New Day.......', day_pointer
		# print'\n'
		dht_head = self.dht_head_list[day_pointer]
		# print dht_head.date
		dht_head.boiler_cargo_heating_foc = 0.0
		dht_head.air_temp=20.0
		dht_head.sea_temp=20.0
		dht_tanks = self.dht_tanks_array[day_pointer]
		# j=0
		# for i in dht_tanks:
		# 	print j
		# 	print 'i.quantity = ', i.quantity
		# 	print 'i.avg_temp = ', i.avg_temp
		# 	j+=1
		# print 'dht tank array in plan voyage no heat'
		# print 'length of dht tanks', dht_tanks
		j=0
		for i in dht_tanks:
			print "inner loop",i	
			if i.tank:
				# pprint.pprint(i.tank)
				# dht_tank = dht_tanks[tk]
				temp_drop,constant = self.simulate_temp_drop(i, dht_tanks)
				# print 'temp drop = ', temp_drop
				# print 'quantity : ', i.quantity
				# print 'avg temp : ', i.avg_temp
				if temp_drop:
					# i.avg_temp -= temp_drop
					# dht_tanks[j].avg_temp -= temp_drop
					print "temp drop",temp_drop
					self.dht_tanks_array[day_pointer][j].avg_temp -= temp_drop
				# if i.quantity > 0 and temp_drop:
				# 	new_temp = i.avg_temp - temp_drop
				# 	if day_pointer + 1 < len(self.dht_tanks_list):
				# 		self.dht_tanks_list[day_pointer + 1][i.tank.id].avg_temp = new_temp
			else:
				print 'tank not present for ', day_pointer, i
			j=j+1
		j=0
		for i in dht_tanks:
			# print j
			# print 'i.quantity = ', i.quantity
			# print 'i.avg_temp = ', i.avg_temp
			j+=1
		# print 'dht tank array in plan voyage no heat'
		# for i in self.dht_tanks_array[day_pointer]:
		# 	print i.avg_temp
		# for tk in self.dht_tanks_array[day_pointer]:
		# 	print 'tk : ', tk
			# print 'dht_tanks[tk] : ', self.dht_tanks_array[day_pointer][tk]

			# dht_tank = dht_tanks[tk]
			# temp_drop = self.simulate_temp_drop(dht_tank, self.dht_tanks_array)
			# if dht_tank.quantity > 0 and temp_drop:
			# 	new_temp = dht_tank.avg_temp - temp_drop
			# 	if day_pointer + 1 < len(self.dht_tanks_list):
			# 		self.dht_tanks_list[day_pointer + 1][dht_tank.tank.id].avg_temp = new_temp
		day_pointer += 1
		j=0
		while j<len(dht_tanks):
			self.dht_tanks_array[day_pointer][j].avg_temp = self.dht_tanks_array[day_pointer-1][j].avg_temp
			j+=1
			# print j

	print '\n\n out of plan voyage no heat\n\n'

