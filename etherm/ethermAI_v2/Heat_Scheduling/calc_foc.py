import copy
from datetime import timedelta
import pprint
from etherm.ethermAI_v2.commons import helper

def calc_foc(self):
	for i,g_foc in enumerate(self.grade_wise_heating_flag):
		grade_foc={}
		for g in g_foc:
			grade_foc[g]=0.0
			if g_foc[g]==1:
				self.dht_head_list[i].boiler_cargo_heating_foc,grade_wise= self.simulate_FOC.simulate_foc(self.dht_tanks_array[i-1],self.dht_tanks_array[i])
				if g in grade_wise:
					grade_foc[g]=grade_wise[g]['foc']
				else:
					grade_foc[g]=0
			else:
				grade_foc[g]=0
		print grade_foc
		self.grade_wise_foc.append(grade_foc)