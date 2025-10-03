import json
from etherm.ethermAI_v2.commons import heat_loss_from_walls as hlfw
from etherm.ethermAI_v2.commons import helper
from etherm.ethermAI_v2 import vg
from hb import models

class Simulate:
	def __init__(self):
		with open('Data/TempDropTraining/ekdum_final_constant.json') as constant:
			self.constants=json.load(constant)

		self.veg_grades = vg.veg_grades

	def simulate_temp_drop(self, dht_tank, dht_tanks, man_constant = 1.0):
		
		if not(dht_tank.quantity > 0):
			return None,None
		hl = hlfw.find_empirical_heatloss(dht_tank, dht_tanks)
		
		if not hl:
			return  None,None
		
		hl = hl[0]

		if not hl:
			return  None,None
			
		air_temp = dht_tank.dht_head.air_temp
		sea_temp = dht_tank.dht_head.sea_temp
		ambient = (air_temp + sea_temp) / 2.0
		if not dht_tank.cargo.cargo_grade.specific_gravity:
			dht_tank.cargo.cargo_grade.specific_gravity=0.9

		veg_grades = self.veg_grades
		if dht_tank.cargo.cargo_grade.id in veg_grades:
			grade_type="veg"
		else:
			grade_type="non_veg"
		
		constant=self.get_constant(dht_tank.avg_temp-ambient,dht_tank.quantity,grade_type)
		empirical_heat_loss = constant * hl

		sg = helper.find_specific_gravity(dht_tank)
		sh = helper.find_specific_heat_from_sg(sg, dht_tank.avg_temp)
		
		if sh == None:
			sh = 2.0

		temp_drop = empirical_heat_loss / dht_tank.quantity / sh
		
		return temp_drop,constant

	def get_constant(self,temp_ambient_variance,quantity,grade_type):
		qty_constant=self.interpolate_constant(quantity,'quantity',self.constants[grade_type])
		temp_variance_constant=self.interpolate_constant(temp_ambient_variance,'temp_variance',self.constants[grade_type])
		over_all_constant=self.constants[grade_type]['over_all_constant']
		final_constant_1=(qty_constant*temp_variance_constant)/over_all_constant
		final_constant_2=(temp_variance_constant+qty_constant)/2
		# print 'fffffffffffff',final_constant_2
		return final_constant_2


	def interpolate_constant(self,value, key, constants):
		mean_array=constants[key]['mean']
		constant_array=constants[key]['constant']

		next_index=None
		constant=None
		
		for i in range(len(mean_array)):
			# if i<len(mean_array)-1:
			if value<mean_array[i]:
				next_index=i
				break;
		# print '-NNN--',next_index
		if next_index==0:
			constant=constant_array[0]
		elif not next_index:
			constant=constant_array[-1]
		else:
			prev_constant=constant_array[next_index-1]
			next_constant=constant_array[next_index]
			prev_mean=mean_array[next_index-1]
			next_mean=mean_array[next_index]
			key_prev=value-prev_mean
			key_next=next_mean-value
			constant=(key_next*prev_constant+key_prev*next_constant)/(key_next+key_prev)
		# print '-------------CCCCCCCCCCCC',constant
		return constant


def do_it():
	sim = Simulate()
	dht_head = models.DHT_head.objects.filter(id = 48331)
	dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = dht_head)
	dht_tank = dht_tanks[0]
	print sim.simulate_temp_drop(dht_tank, dht_tanks)
