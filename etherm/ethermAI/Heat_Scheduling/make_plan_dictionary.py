from hb import models
import copy
from datetime import timedelta
from etherm.ethermAI import heat_loss_from_walls as hlfw
import pprint
from etherm.ethermAI import cargo_fuel_consumption as cfc
from etherm.ethermAI import helper
import plan_voyage_no_heat, plan_voyage_MLT, plan_voyage_min_temp, plan_heating_schedule, make_plan_summary


def make_plan_dictionary(self):
	day_pointer = 0
	# terms = self.coeff
	chp = {
		'detailed' : [],
		'summary' : {}
	}
	

	while day_pointer < len(self.dht_head_list):
		dht_head = self.dht_head_list[day_pointer]
		dht_tanks = self.dht_tanks_array[day_pointer]
		total_cargo_mt = 0.0
		daily_dictionary = {
			'date' : dht_head.date,
			'foc' : 0.0,
			'air_temp' : dht_head.air_temp,
			'sea_temp' : dht_head.sea_temp,
			'total_cargo_mt' : total_cargo_mt,
			'total_heating_hours' : 0.0,
		}
		# print "DHT tanks.................."
		# for i in dht_tanks:
		# 	print i.quantity, i.avg_temp
		grade_wise_details = helper.get_grade_wise_details(dht_tanks)
		# print grade_wise_details
		amb_temp = (daily_dictionary['air_temp'] + daily_dictionary['sea_temp'])/2

		for cargo_id in grade_wise_details:
			if day_pointer <= 0:
				continue 
			previous_grade_wise_details = helper.get_grade_wise_details(self.dht_tanks_array[day_pointer-1])
			previous_grade_wise_details.setdefault(cargo_id, None)
			if (not previous_grade_wise_details) or (not previous_grade_wise_details[cargo_id]):
				continue

			cargo_det = grade_wise_details[cargo_id]
			pre_cargo_det = previous_grade_wise_details[cargo_id]
			# cargo_det['foc_per_cargo'] = cfc.cargo_wise_fuel_consumption(cargo_id, pre_cargo_det, cargo_det, amb_temp, dht_tanks, terms)
			cargo_det['foc_per_cargo']=0.0
			daily_dictionary['foc'] += cargo_det['foc_per_cargo']
			grade_wise_details[cargo_id]['foc_per_cargo'] = cargo_det['foc_per_cargo']
			# print "grade_wise_details[cargo_id]['foc_per_cargo']  ----   ", cargo_det['foc_per_cargo']
		dht_head.boiler_cargo_heating_foc = daily_dictionary['foc']

		for cargo_id in grade_wise_details:
			cargo_det = grade_wise_details[cargo_id]
			total_cargo_mt += float(cargo_det['quantity'])

		daily_dictionary['grade_wise_details'] = grade_wise_details
		daily_dictionary['total_cargo_mt'] = total_cargo_mt
		# if dht_head.boiler_cargo_heating_foc > 0.0:
		# 	daily_dictionary['total_heating_hours'] = 24
		# print daily_dictionary
		chp['detailed'].append(daily_dictionary)
		day_pointer += 1

	# print chp['detailed']
	chp['summary'] = self.make_plan_summary(chp['detailed'])
	# print "Summary k bad",chp['detailed']
	# pp = pprint.PrettyPrinter(indent=1)
	# pp.pprint(chp)
	return chp
