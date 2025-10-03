from hb import models
import pprint
from etherm.ethermAI import cargo_fuel_consumption as cfc



def plan_dp_chp(self, coeff):

		grades = len(self.IR_grades)
		dp = np.ndarray((len(self.dht_head_list),), buffer=np.array([1,2,3]), offset=np.int_().itemsize, dtype=int)
		temp_mapping =  np.arange(45, 55, 2)

		for i in range(len(self.dht_head_list)):
			dp.append([])
			for t in temp_mapping:
				dp[i].append(9999999)

		initial_gwd = helper.get_grade_wise_details(self.dht_tanks_array[0])
		dp[0] = 0.0

		dhl = self.dht_head_list
		dhttl = self.dht_tanks_array

		for d in range(1, len(self.dht_head_list)):
			print "Day ----  ", d
			amb_temp = 20.0
			dht_tanks = self.dht_tanks_array[d]
			gwd = helper.get_grade_wise_details(dht_tanks)
			pre_gwd = helper.get_grade_wise_details(self.dht_tanks_array[d-1])
			min_foc = []
			max_foc = []
			for cargo_id in gwd:
				foc_details = dp_per_cargo(self, d, cargo_id, pre_gwd[cargo_id], gwd[cargo_id], amb_temp, dht_tanks, terms)
				min_foc.append(foc_details['min_foc'])
				max_foc.append(foc_details['max_foc'])
			
			max_of_min_foc = max(min_foc)
			max_cargo = min_foc.index(max_of_min_foc)
			max_foc[]

			dp[d] = min( dp[d], (dp[d-1]) + cfc.cargo_fuel_consumption(dhl[d-1], dhl[d], dhttl[d-1], dhttl[d], coeff) )
				# print dp[d][t1]


def dp_per_cargo(self, day, cargo_id, pre_grade_details, cargo_details, amb_temp, dht_tanks, terms):
	temp_mapping =  np.arange(45, 55, 2)
	for i in range(len(self.dht_head_list)):
			dp.append([])
			for t in temp_mapping:
				dp[i].append(9999999)
	for i in range(len(self.dht_head_list)):
			max_dp.append([])
			for t in temp_mapping:
				max_dp[i].append(0)
	foc_details = {}
	st = 0
	for i in range(0, len(temp_mapping)):
		if temp_mapping[i] > initial_gwd[self.IR_grades[0].id]['avg_temp']:
			st = i
			break
	min_dp[0][st] = 0.0
	max_dp[0][st] = 0.0
	for d in range(1, day + 1):
		for t1 in range(0, len(temp_mapping)):
			for t2 in range(0, len(temp_mapping)):
				max_dp[d][t1] = max( max_dp[d][t1], (max_dp[d-1][t2]) + cfc.cargo_wise_fuel_consumption(cargo_id, pre_gwd, gwd, amb_temp, dht_tanks, terms) )
				foc_details['max_foc'] = max_dp[d][t1]
				min_dp[d][t1] = min( min_dp[d][t1], (min_dp[d-1][t2]) + cfc.cargo_wise_fuel_consumption(cargo_id, pre_gwd, gwd, amb_temp, dht_tanks, terms) )
				foc_details['min_foc'] = min_dp[d][t1]
	print dp[day][t1]
	print foc_details
	return foc_details


