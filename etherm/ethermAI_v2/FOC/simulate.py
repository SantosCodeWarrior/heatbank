import json
from etherm.ethermAI_v2.commons import heat_loss_from_walls as hlfw
from etherm.ethermAI_v2.commons import helper
from etherm.ethermAI_v2.Temp_Drop import simulate as td_simulator
from hb import models
import pprint
from etherm.ethermAI_v2 import vg

class Simulate:
	def __init__(self):
		with open('Data/FOCTraining/ekdum_final_constant.json') as constant:
			self.constants=json.load(constant)
			#pprint.pprint(self.constants)

		self.veg_grades = vg.veg_grades
		self.td_sim = td_simulator.Simulate()

	def simulate_foc(self, dht_tanks1, dht_tanks2, heating_hours = 24.0, man_constant = 1.0):
		heating_hours = float( heating_hours )
		dht_tank_pairs = []
		total_energy=0.0
		dht_head = dht_tanks1[0].dht_head
		ambient_temp = (dht_head.air_temp + dht_head.sea_temp)/2.0
		for dht_tank1 in dht_tanks1:
			tank1 = dht_tank1.tank.tank_name
			for dht_tank2 in dht_tanks2:
				if dht_tank2.tank.tank_name == tank1:
					dht_tank_pairs.append( (dht_tank1, dht_tank2) )
					break
		# print "DHT Tanks pairs"
		# print dht_tank_pairs
		total_foc = 0.0
		avg_variance=0.0
		i=0
		grade_wise_foc={}
		for tank_pair in dht_tank_pairs:
			dt1, dt2 = tank_pair
			
			if not(dt1.quantity > 0):
				continue
			if not(dt1.avg_temp > 0):
				continue

			if abs(dt1.quantity - dt2.quantity) > 2.0:
				continue

			if dt1.cargo.id != dt2.cargo.id:
				continue
			
			sg = helper.find_specific_gravity(dt1)
			sh = helper.find_specific_heat_from_sg(sg, dt1.avg_temp)

			temp_drop,_ = self.td_sim.simulate_temp_drop(dt1, dht_tanks1)
			if not temp_drop:
				continue

			temp_drop = temp_drop * heating_hours/24.0
			temp_raise = dt2.avg_temp - dt1.avg_temp
			#print '--------',temp_raise		
			if temp_raise < 0:
				continue
			net_energy = dt1.quantity * sh * (temp_drop + temp_raise)
			
			if dt1.cargo.cargo_grade.id in self.veg_grades:
				grade_type="veg"
			else:
				grade_type="non_veg"
			avg_variance+=dt1.avg_temp-ambient_temp
			constant = self.get_constant(dt1.avg_temp-ambient_temp, dt1.quantity, grade_type)
			
			total_energy+=net_energy
			if dt1.cargo:
				if dt1.cargo.id not in grade_wise_foc:
					grade_wise_foc[dt1.cargo.id]={}

				if 'net_energy' in grade_wise_foc[dt1.cargo.id]: 
					grade_wise_foc[dt1.cargo.id]['net_energy']+=net_energy
				else:
					grade_wise_foc[dt1.cargo.id]['net_energy']=net_energy
			i+=1
		# next_constant = self.get_constant(avg_variance/i, 59798.0, grade_type)
		total_foc = (2.83024125e-05 * total_energy)+(1.20019479e-01*heating_hours)
		# print total_energy
		for g in grade_wise_foc:
			# print grade_wise_foc[g]['net_energy']
			grade_wise_foc[g]['foc']=grade_wise_foc[g]['net_energy']*2.83024125e-05+((1.20019479e-01*heating_hours)/len(grade_wise_foc))
		
		return total_foc,grade_wise_foc

	def get_constant(self,temp_ambient_variance,quantity,grade_type):
		qty_constant=self.interpolate_constant(quantity,'quantity',self.constants[grade_type])
		temp_variance_constant=self.interpolate_constant(temp_ambient_variance,'temp_variance',self.constants[grade_type])
		# over_all_constant=self.constants[grade_type]['over_all_constant']
		# final_constant_1=(qty_constant*temp_variance_constant)/over_all_constant
		final_constant_2=(temp_variance_constant+qty_constant)/2
		# print 'fffffffffffff',qty_constant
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
	dht_head1 = models.DHT_head.objects.filter(id = 48331)
	dht_tanks1 = models.DHT_tank_wise.objects.filter(dht_head = dht_head1)

	dht_head2 = models.DHT_head.objects.filter(id = 48332)
	dht_tanks2 = models.DHT_tank_wise.objects.filter(dht_head = dht_head2)
	
	print sim.simulate_foc(dht_tanks1, dht_tanks2)
