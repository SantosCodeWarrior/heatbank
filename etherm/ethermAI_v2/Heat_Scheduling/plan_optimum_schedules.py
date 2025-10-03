from hb import models
import copy
from datetime import timedelta
import pprint
from etherm.ethermAI_v2.commons import helper

def plan_voyage_optimum(self,options):
	# return self.plan_voyage_weather_optimum(options)
	print options
	options['start_day_pointer'] = 0
	options['end_day_pointer'] = len(self.dht_head_list)-1

	for grade in self.IR_grades:
		g=grade.id
		options[g]['achieve_temp_by'] = (grade.eta_discharge_port-self.dht_head_list[0].date).days-1
		options[g]['last_pointer'] = (grade.etd_discharge_port-self.dht_head_list[0].date).days-1
		options[g]['required_temp'] = self.IR_grades.filter(id=g).first().discharge_temp
	self.plan_voyage_segment(options)
	self.calc_foc()

def plan_voyage_weather_optimum(self, options):
	# BUILDING BAD WEATHER SLOTS = [ (bad_weather_start, bad_weather_end), ... ]
	# return self.plan_voyage_optimum(options)

	bad_weather_slots = []
	previous_weather_type = helper.classify_weather(self.dht_head_list[0])
	day_pt = 1
	for dht_head in self.dht_head_list[1:]:
		weather_type = helper.classify_weather(dht_head)
		print weather_type
		if weather_type == "adverse" and previous_weather_type == "fair":
			bad_weather_slots.append([day_pt, None])
		if weather_type == "fair" and previous_weather_type == "adverse":
			if len(bad_weather_slots) > 0:
				bad_weather_slots[-1][1] = day_pt
		day_pt += 1
		previous_weather_type = weather_type
	# CHECK IF THE FIRST SLOT IS TOO CLOSE TO THE START TO ACHIEVE
	grade_wise_temps_initial = helper.get_grade_wise_details( self.dht_tanks_array[0])
	min_heating_days_required = None
	for g in grade_wise_temps_initial:
		grade_days_required = (options[g]['max_temp'] - grade_wise_temps_initial[g]['avg_temp']) / options[g]['max_raise_per_day']
		grade_days_required = max(grade_days_required, 0)
		if (not min_heating_days_required):
			min_heating_days_required = grade_days_required
		if grade_days_required > min_heating_days_required:
			min_heating_days_required = grade_days_required

	bd_slot_start = 0
	for bad_weather_slot in bad_weather_slots:
		if bad_weather_slot[0] > min_heating_days_required:
			break
		bd_slot_start += 1

	# REMOVING UNATTAINABLE INITIAL SLOTS
	bad_weather_slots = bad_weather_slots[bd_slot_start:]
	# Voyage Planning in slots
	last_plan_pointer = None
	for i, bad_weather_slot in enumerate(bad_weather_slots):
		if i == 0:
			options['start_day_pointer'] = 0
		else:
			options['start_day_pointer'] = bad_weather_slots[i-1][0]

		options['end_day_pointer'] = bad_weather_slot[0]
		for grade in self.IR_grades:
			g=grade.id
			options[g]['achieve_temp_by'] = options['end_day_pointer']
			options[g]['last_pointer'] = options['end_day_pointer']
			options[g]['required_temp'] = options[g]['max_temp']
		self.plan_voyage_segment(options)

	# print dsfsd
	options['start_day_pointer'] = options['end_day_pointer']
	options['end_day_pointer'] = len(self.dht_head_list)-1
	print "Last options", options
	for grade in self.IR_grades:
		g=grade.id
		options[g]['achieve_temp_by'] = (grade.eta_discharge_port-self.dht_head_list[0].date).days-1
		options[g]['last_pointer'] = (grade.etd_discharge_port-self.dht_head_list[0].date).days-1
		options[g]['required_temp'] = self.IR_grades.filter(id=g).first().discharge_temp

	self.plan_voyage_segment(options)
	# self.achieve_required_temp(options)
	self.calc_foc()