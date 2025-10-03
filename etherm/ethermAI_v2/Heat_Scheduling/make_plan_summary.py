from hb import models
import copy
from datetime import timedelta
import pprint

def make_plan_summary(self, chp_detailed):
	print 'in make plan summary'

	grades = 0
	chp_detailed_2_init=copy.deepcopy(chp_detailed)
	summary = {
		'total_grades' : grades,
		'total_foc' : 0.0,
		'ambient'	: 0.0,
		'air_temp'	: 0.0,
		'sea_temp'	: 0.0,
		'grade_wise_summary' : chp_detailed_2_init[0]['grade_wise_details']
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
	day_count=0
	for day_chp in chp_detailed:
		day_count+=1
		summary['total_foc'] += day_chp['foc']
		summary['ambient']+=(day_chp['air_temp']+day_chp['sea_temp'])/2
		summary['air_temp']+=day_chp['air_temp']
		summary['sea_temp']+=day_chp['sea_temp']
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
	if day_count!=0:
		summary['ambient']=summary['ambient']/day_count
		summary['air_temp']=summary['air_temp']/day_count
		summary['sea_temp']=summary['sea_temp']/day_count
	# print 'summary'

	# pprint.pprint(summary)

	return summary
	