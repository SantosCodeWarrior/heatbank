from hb import models
import copy
from datetime import timedelta
import pprint
from etherm.ethermAI_v2.commons import helper

def plan_voyage_MLT(self):
	i=1
	heat_flag_dict={}
	for dht_head in self.dht_head_list:#loop for each day
		if i==1:
			first_grade_wise=helper.get_grade_wise_details(self.dht_tanks_array[i-1])
			for fg in first_grade_wise:
				heat_flag_dict[fg]=0
			self.grade_wise_heating_flag.append(heat_flag_dict)
		if i <len(self.dht_head_list):
			prev_dht_tanks=self.dht_tanks_array[i-1]
			current_dht_tanks=self.dht_tanks_array[i]
			for d,tk in enumerate(prev_dht_tanks):#Loop for each tank
				if tk.cargo and tk.quantity!=0:
					tdrop=self.simulate_temp_drop.simulate_temp_drop(tk,prev_dht_tanks)
					self.dht_tanks_list[i][tk.tank.id].avg_temp=tk.avg_temp-tdrop[0]
			grade_wise_det=helper.get_grade_wise_details(current_dht_tanks)
			prev_grade_wise_det=helper.get_grade_wise_details(prev_dht_tanks)
			print '11111111',grade_wise_det
			# print grade_wise_det# avg_temp=0.0
			heat_flag_dict={}
			for g in grade_wise_det:
				heat_flag_dict[g]=0
				load_temp_tup = self.IR_grades.filter(id=g).first()
				avg_temp=grade_wise_det[g]['avg_temp']
				raise_per_day=grade_wise_det[g]['max_raise_per_day']
				if load_temp_tup and avg_temp:
					
					load_temp=load_temp_tup.load_temp
					# print load_temp
					# print load_temp,avg_temp
					if load_temp>=avg_temp:
						# print 'isme',dht_head.date
						heat_flag_dict[g]=1
						heat_flag=1
						if (load_temp-avg_temp)>raise_per_day:
							print 'AAAAAA',grade_wise_det[g]['avg_temp'],avg_temp,raise_per_day
							avg_temp=prev_grade_wise_det[g]['avg_temp']+raise_per_day
						else:
							avg_temp=load_temp
				if heat_flag==1:
					for dt in current_dht_tanks:
						if dt.cargo and dt.quantity!=0:
							if dt.cargo.id==g:
								dt.avg_temp=avg_temp
			print '222222',helper.get_grade_wise_details(current_dht_tanks)
			if heat_flag==1:
				# dht_head.boiler_cargo_heating_foc= self.simulate_FOC.simulate_foc(prev_dht_tanks,current_dht_tanks)
				dht_head.boiler_cargo_heating_foc= 0.0
				self.grade_wise_heating_flag.append(heat_flag_dict)
		i+=1
	#code to achieve discharge temp
	# self.achieve_discharge_temp()
	# self.calc_foc()
	


