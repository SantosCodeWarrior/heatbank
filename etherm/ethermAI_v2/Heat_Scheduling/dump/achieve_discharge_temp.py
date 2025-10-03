from hb import models
import copy
from datetime import timedelta
import pprint
from etherm.ethermAI_v2.commons import helper

def achieve_discharge_temp(self):
	voyage_days={}
	for grade in self.IR_grades:
		g=grade.id

		j=(grade.etd_discharge_port-self.dht_head_list[0].date).days-1
		temp_to_drop=0.0
		temp_to_raise=0.0
		discha_temp=self.IR_grades.filter(id=g).first().discharge_temp
		if discha_temp==0:
			continue
		grade_discharge_complete = {}
		while j > 0:
			print 'Date',self.dht_head_list[j].date,g, j, (grade.eta_discharge_port-self.dht_head_list[0].date).days-1
			if j >= (grade.eta_discharge_port-self.dht_head_list[0].date).days-1:#update last date dht temp. to discharge temp
				grade_wise_current=helper.get_grade_wise_details(self.dht_tanks_array[j])
				# for g in grade_wise_current:
				disch_temp=self.IR_grades.filter(id=g).first().discharge_temp

				load_temp=self.IR_grades.filter(id=g).first().load_temp

				for tk in self.dht_tanks_array[j]:
					if tk.cargo and tk.quantity!=0:
						if tk.cargo.id==g:
							self.dht_tanks_list[j][tk.tank.id].avg_temp=disch_temp

			prev_tanks    = self.dht_tanks_array[j-1]
			current_tanks = self.dht_tanks_array[j]
			for t in self.dht_tanks_array[j]:
				print t.avg_temp
			current_tanks_2=copy.deepcopy(current_tanks)
			for tk in current_tanks_2:
				if tk.cargo and tk.quantity!=0:
					tdrop=self.simulate_temp_drop.simulate_temp_drop(tk,current_tanks_2)
					# print '----',tk.avg_temp,tdrop
					tk.avg_temp=tk.avg_temp-tdrop[0]
			grade_wise_current=helper.get_grade_wise_details(current_tanks)
			grade_wise_current_2=helper.get_grade_wise_details(current_tanks_2)
			grade_wise_prev_tank=helper.get_grade_wise_details(prev_tanks)
			# for g in grade_wise_current:
			print 'assasas',g
			if g in grade_discharge_complete:
				break

			grade_wise_current[g]['drop']= grade_wise_current[g]['avg_temp']-grade_wise_current_2[g]['avg_temp']

			if grade_wise_prev_tank[g]['avg_temp'] > grade_wise_current[g]['avg_temp']:
				if grade_wise_prev_tank[g]['avg_temp']-grade_wise_current[g]['avg_temp']>=grade_wise_current[g]['drop']:
					for tk in prev_tanks:
						if tk.cargo and tk.quantity!=0:
							if tk.cargo.id==g:
								self.grade_wise_heating_flag[j][g]=0
								tk.avg_temp=grade_wise_current[g]['avg_temp']+grade_wise_current[g]['drop']
				else:
					self.grade_wise_heating_flag[j][g]=1
					grade_discharge_complete[g] = True

			else:
				for tk in prev_tanks:
					if tk.cargo and tk.quantity!=0:
						if tk.cargo.id==g:
							if grade_wise_current[g]['avg_temp']-grade_wise_prev_tank[g]['avg_temp']>grade_wise_current[g]['max_raise_per_day']:
								self.grade_wise_heating_flag[j][g]=1
								tk.avg_temp=grade_wise_current[g]['avg_temp']-grade_wise_current[g]['max_raise_per_day']
							else:
								self.grade_wise_heating_flag[j][g]=1
								grade_discharge_complete[g] = True

					# grade_wise_currrent[g]['max_raise_per_day']
			# g=helper.get_grade_wise_details(prev_tanks)
			j-=1