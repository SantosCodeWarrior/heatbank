from hb import models
import copy
from datetime import timedelta
from etherm.ethermAI import heat_loss_from_walls as hlfw
import pprint
from etherm.ethermAI import cargo_heating_test as cht
import plan_voyage_no_heat, plan_voyage_MLT, plan_voyage_min_temp, plan_heating_schedule, make_plan_dictionary


def make_plan_summary(self, chp_detailed):
	print 'in make plan summary'

	grades = 0
	summary = {
		'total_grades' : grades,
		'total_foc' : 0.0,
		'grade_wise_summary' : chp_detailed[0]['grade_wise_details']
	}
	avg_counter = {}
	# pprint.pprint(chp_detailed)
	for grade in summary['grade_wise_summary']:
		summary['grade_wise_summary'][grade]['avg_temp'] = 0.0
		summary['grade_wise_summary'][grade]['min_temp'] = 500
		summary['grade_wise_summary'][grade]['max_temp'] = -500
		summary['grade_wise_summary'][grade]['foc_per_cargo'] = 0.0
		grades += 1
		avg_counter[grade] = 0.0

	# print 'first for k bad',chp_detailed
	for day_chp in chp_detailed:

		summary['total_foc'] += day_chp['foc']
		for grade in summary['grade_wise_summary']:
			if day_chp['grade_wise_details'][grade]['avg_temp'] > 0:
				summary['grade_wise_summary'][grade]['avg_temp'] += day_chp['grade_wise_details'][grade]['avg_temp']
				avg_counter[grade] += 1.0
			if day_chp['grade_wise_details'][grade]['avg_temp'] < summary['grade_wise_summary'][grade]['min_temp']:
				summary['grade_wise_summary'][grade]['min_temp'] = day_chp['grade_wise_details'][grade]['avg_temp']
			if day_chp['grade_wise_details'][grade]['avg_temp'] > summary['grade_wise_summary'][grade]['max_temp']:
				summary['grade_wise_summary'][grade]['max_temp'] = day_chp['grade_wise_details'][grade]['avg_temp']
			# print 'second for k bad',day_chp['grade_wise_details']
		for grade in summary['grade_wise_summary']:
			summary['grade_wise_summary'][grade]['foc_per_cargo'] += day_chp['grade_wise_details'][grade]['foc_per_cargo']

	for grade in summary['grade_wise_summary']:
		if avg_counter[grade]:
			summary['grade_wise_summary'][grade]['avg_temp'] /= avg_counter[grade]

	summary['total_grades'] = grades+1
	# print 'summary'

	# pprint.pprint(summary)

	return summary
	