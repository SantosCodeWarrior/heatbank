from hb import models
import copy
from datetime import timedelta
import pprint
from etherm.ethermAI_v2.commons import helper

def make_plan_dictionary(self, options):
	day_pointer = 0
	# terms = self.coeff
	chp = {
		'detailed' : [],
		'summary' : {}
	}
	
	previous_day_heating = False
	while day_pointer < len(self.dht_head_list):
		dht_head = self.dht_head_list[day_pointer]
		dht_tanks = self.dht_tanks_array[day_pointer]
		total_cargo_mt = 0.0
		daily_dictionary = {
			'date' : dht_head.date,
			'foc' : 0.0,
			'air_temp' : dht_head.air_temp,
			'sea_temp' : dht_head.sea_temp,
			'wind_force' : dht_head.wind_force,
			'wind_dir' : dht_head.wind_dir,
			'total_cargo_mt' : total_cargo_mt,
			'total_heating_hours' : 0.0,
		}
		# print "DHT tanks.................."
		# for i in dht_tanks:
		# 	print i.quantity, i.avg_temp
		grade_wise_details = helper.get_grade_wise_details(dht_tanks)
		# print grade_wise_details
		amb_temp = (daily_dictionary['air_temp'] + daily_dictionary['sea_temp'])/2

		heating_hours = 0
		for cargo_id in grade_wise_details:
			if day_pointer <= 0:
				grade_wise_details[cargo_id]['foc_per_cargo']=0.0
				continue 
			previous_grade_wise_details = helper.get_grade_wise_details(self.dht_tanks_array[day_pointer-1])
			previous_grade_wise_details.setdefault(cargo_id, None)
			if (not previous_grade_wise_details) or (not previous_grade_wise_details[cargo_id]):
				continue

			cargo_det = grade_wise_details[cargo_id]
			pre_cargo_det = previous_grade_wise_details[cargo_id]
			# cargo_det['foc_per_cargo'] = cfc.cargo_wise_fuel_consumption(cargo_id, pre_cargo_det, cargo_det, amb_temp, dht_tanks, terms)
			# print self.grade_wise_foc[day_pointer][cargo_id]

			cargo_det['foc_per_cargo']=self.grade_wise_foc[day_pointer][cargo_id]
			grade_heating_hours = 0
			
			if cargo_det['foc_per_cargo'] > 0.0:
				# if grade has been raised by max_raise_per_day
				if abs( (cargo_det['avg_temp'] - pre_cargo_det['avg_temp']) - options[cargo_id]['max_raise_per_day'] ) < 0.1:
					grade_heating_hours = 24
				else:
					grade_heating_hours = round(cargo_det['avg_temp'] - pre_cargo_det['avg_temp'])/options[cargo_id]['max_raise_per_day'] * 24.0
				if grade_heating_hours > heating_hours:
					heating_hours = grade_heating_hours



			daily_dictionary['foc'] += cargo_det['foc_per_cargo']
			grade_wise_details[cargo_id]['foc_per_cargo'] = cargo_det['foc_per_cargo']
			# print "grade_wise_details[cargo_id]['foc_per_cargo']  ----   ", cargo_det['foc_per_cargo']
		dht_head.boiler_cargo_heating_foc = daily_dictionary['foc']
		
		
		daily_dictionary['heating_hours'] = heating_hours
		daily_dictionary['starting_time'] = None
		daily_dictionary['ending_time'] = None
		daily_dictionary['starting_date'] = None
		daily_dictionary['ending_date'] = None
		if heating_hours == 0 or day_pointer==0:
			previous_day_heating = False
		else:
			if (not previous_day_heating) and heating_hours == 24:
				heating_hours = 28
				daily_dictionary['heating_hours'] = heating_hours
				daily_dictionary['starting_time'] = '08:00'# 8 baje
				
				# daily_dictionary['starting_date']=
				chp['detailed'][day_pointer-1]['starting_date']=chp['detailed'][day_pointer-1]['date']
				chp['detailed'][day_pointer-1]['starting_time'] = '08:00'# 8 baje
				

			else:
				# daily_dictionary['starting_date']=chp['detailed'][day_pointer-1]['date']
				
				if previous_day_heating:
					chp['detailed'][day_pointer-1]['starting_date']=chp['detailed'][day_pointer-1]['date']
					chp['detailed'][day_pointer-1]['starting_time'] ='12:00' # 12 baje
				else:
					if heating_hours == 24:
						chp['detailed'][day_pointer-1]['starting_date']=chp['detailed'][day_pointer-1]['date']
						chp['detailed'][day_pointer-1]['starting_date'] ='12:00' # 12 baje
	
					elif heating_hours < 12:
						daily_dictionary['starting_date']=daily_dictionary['date']
						# daily_dictionary['starting_date'] ='08:00' # 12 baje
						daily_dictionary['starting_time'] = '08:00'# in the morining
	
					else:
						chp['detailed'][day_pointer-1]['starting_date']=daily_dictionary['date']
						chp['detailed'][day_pointer-1]['starting_date'] ='20:00' # 12 baje
						# daily_dictionary['starting_time'] = '20:00'# in the evening
				previous_day_heating = True

			daily_dictionary['ending_time'] = '22:00'#starting time + heating hours
	



		



		for cargo_id in grade_wise_details:
			cargo_det = grade_wise_details[cargo_id]
			total_cargo_mt += float(cargo_det['quantity'])
		# print grade_wise_details
		daily_dictionary['grade_wise_details'] = grade_wise_details
		daily_dictionary['total_cargo_mt'] = total_cargo_mt
		# if dht_head.boiler_cargo_heating_foc > 0.0:
		# 	daily_dictionary['total_heating_hours'] = 24
		# print daily_dictionary
		chp['detailed'].append(daily_dictionary)

		day_pointer += 1
	# for c in chp['detailed']:
	# 	print c['date'],'----',c['foc']

	chp['summary'] = self.make_plan_summary(chp['detailed'])
	# print "Summary k bad",chp['detailed']
	# pp = pprint.PrettyPrinter(indent=1)
	# pprint.pprint(chp)
	return chp
