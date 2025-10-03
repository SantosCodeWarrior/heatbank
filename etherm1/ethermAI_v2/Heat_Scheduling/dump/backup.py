from hb import models
import copy
from datetime import timedelta
import pprint
from etherm.ethermAI_v2.commons import helper

def plan_voyage_optimum(self,options):
	print options
	options['start_day_pointer'] = 0
	options['end_day_pointer'] = len(self.dht_head_list)-1

	for grade in self.IR_grades:
		g=grade.id
		options[g]['last_pointer'] = (grade.etd_discharge_port-self.dht_head_list[0].date).days-1
		options[g]['required_temp'] = self.IR_grades.filter(id=g).first().discharge_temp


	self.plan_voyage_segment(options)
	self.achieve_required_temp(options)
	self.calc_foc()

	# day_pointer = 0
	# heating_continued = False

	# while day_pointer < len(self.dht_head_list)-1:
	# 	heating_flag_dict={}
	# 	dht_head = self.dht_head_list[day_pointer]
	# 	dht_head.boiler_cargo_heating_foc = 0.0
		
	# 	dht_tanks = self.dht_tanks_array[day_pointer]
	# 	grade_wise_temps = helper.get_grade_wise_details( dht_tanks )
	# 	for dht_tank in dht_tanks:
	# 		if dht_tank.quantity > 0:
	# 			drop,_ = self.simulate_temp_drop.simulate_temp_drop(dht_tank, dht_tanks)
	# 			self.dht_tanks_list[day_pointer + 1][dht_tank.tank.id].avg_temp = dht_tank.avg_temp - drop

	# 	grade_wise_temps_next = helper.get_grade_wise_details( self.dht_tanks_array[day_pointer + 1] )

	# 	heating_required = False
		
	# 	max_drop = None
	# 	max_raise_possible = None

	# 	days_to_min = []

	# 	for gd in grade_wise_temps:
	# 		heating_flag_dict[gd]=0
	# 		grade_wise_temps[gd]['to_heat'] = False
	# 		if self.IR_grades.filter(id=gd).first().discharge_temp==0:
	# 			continue
	# 		grade_wise_temps[gd]['temp_drop'] = grade_wise_temps[gd]['avg_temp'] - grade_wise_temps_next[gd]['avg_temp']
	# 		grade_wise_temps[gd]['days_to_min_temp']=99999999
	# 		if grade_wise_temps[gd]['avg_temp'] > options[gd]['min_temp'] and grade_wise_temps[gd]['temp_drop'] > 0:
	# 			grade_wise_temps[gd]['days_to_min_temp'] = (grade_wise_temps[gd]['avg_temp'] - options[gd]['min_temp'])/grade_wise_temps[gd]['temp_drop']

	# 		days_to_min.append(( grade_wise_temps[gd]['days_to_min_temp'], gd))

	# 		if (not max_drop) or grade_wise_temps[gd]['temp_drop'] > max_drop:
	# 			max_drop = grade_wise_temps[gd]['temp_drop']

	# 		if grade_wise_temps_next[gd]['avg_temp'] < options[gd]['min_temp']:

	# 			grade_wise_temps[gd]['to_heat'] = True
	# 			heating_required = True

	# 		grade_wise_temps[gd]['max_possible_raise'] = max(0, (options[gd]['max_temp'] - grade_wise_temps[gd]['avg_temp'] ))

	# 		# check if cargo temp drops too quickly, maintain if this is the case
	# 		grade_wise_temps[gd]['maintain_minimum'] = False

	# 		# if grade_wise_temps[gd]['avg_temp'] >= options[gd]['min_temp']:

	# 		if grade_wise_temps[gd]['temp_drop'] > (options[gd]['max_temp'] - options[gd]['min_temp']):
	# 			disch_temp=self.IR_grades.filter(id=gd).first().discharge_temp
	# 			if disch_temp==0:
	# 				grade_wise_temps[gd]['maintain_minimum'] = False
	# 			else:	
	# 				print "------------------------------------->",gd,grade_wise_temps[gd]['temp_drop'],options[gd]['max_temp'],options[gd]['min_temp']
	# 				grade_wise_temps[gd]['maintain_minimum'] = True

	# 	if day_pointer==0:
	# 		heating_flag_dict_copy=copy.deepcopy(heating_flag_dict)
	# 		self.grade_wise_heating_flag.append(heating_flag_dict_copy)
	# 	days_to_min.sort()

	# 	# print "heating_required",heating_required
	# 	# pprint.pprint(grade_wise_temps)
	# 	if (not heating_required) and (not heating_continued):
	# 		day_pointer += 1
	# 		self.grade_wise_heating_flag.append(heating_flag_dict)
	# 		continue


	# 	max_raise = None
	# 	next_heating_continued = True

	# 	atleast_one_grade_heated = False
	# 	print "-----------"
	# 	for days_to_min, gd in days_to_min:
	# 		if grade_wise_temps[gd]['maintain_minimum']:
	# 			print "maintain minimum..", gd
	# 			if grade_wise_temps_next[gd]['avg_temp'] > options[gd]['min_temp']:
	# 				continue

	# 			for dht_tank in self.dht_tanks_array[day_pointer + 1]:
	# 				temp_raise = min( options[gd]['max_raise_per_day'], (options[gd]['min_temp'] - grade_wise_temps_next[gd]['avg_temp']) )
	# 				print 'isk andar a rha h grade',gd
	# 				next_temp = grade_wise_temps_next[gd]['avg_temp'] + temp_raise
	# 				if dht_tank.cargo and dht_tank.quantity!=0:
	# 					if dht_tank.cargo.id == gd:
	# 						dht_tank.avg_temp = next_temp
	# 						heating_flag_dict[gd]=1
				
	# 			continue

			
	# 		if not max_raise:
	# 			max_raise = min( grade_wise_temps[gd]['max_possible_raise'], options[gd]['max_raise_per_day'])
	# 			max_drop = grade_wise_temps[gd]['temp_drop']
			
	# 		grade_possible_raise=min(grade_wise_temps[gd]['max_possible_raise'],options[gd]['max_raise_per_day'])
	# 		print "heating continued", heating_continued
	# 		print gd, grade_wise_temps[gd]['avg_temp']
	# 		if (not grade_wise_temps[gd]['to_heat']) and (not atleast_one_grade_heated) and (not heating_continued):
	# 			next_heating_continued = heating_continued
	# 			continue

	# 		if grade_wise_temps[gd]['temp_drop']<0 or max_drop<0 or grade_wise_temps[gd]['avg_temp']<options[gd]['min_temp']:
	# 			temp_raise=grade_possible_raise
	# 		else:
	# 			temp_raise = min(grade_wise_temps[gd]['temp_drop']/max_drop * max_raise,grade_possible_raise)
			
	# 		next_temp = grade_wise_temps[gd]['avg_temp'] + temp_raise
	# 		heating_flag_dict[gd]=1
	# 		atleast_one_grade_heated = True

	# 		if abs(next_temp - options[gd]['max_temp']) < 0.1:
	# 			next_heating_continued = False
			
	# 		for dht_tank in self.dht_tanks_array[day_pointer + 1]:
	# 			if dht_tank.cargo and dht_tank.quantity!=0:
	# 				if dht_tank.cargo.id == gd:
	# 					dht_tank.avg_temp = next_temp

	# 	heating_continued = next_heating_continued
	# 	day_pointer+=1

	# 	self.grade_wise_heating_flag.append(heating_flag_dict)
	# 	# if day_pointer>10:
	# 	# 	break
	
	# self.achieve_discharge_temp()
	# self.calc_foc()

















