from hb import models
import copy
from datetime import timedelta
from etherm.ethermAI import heat_loss_from_walls as hlfw
import pprint
import numpy as np
from etherm.ethermAI import helper
from etherm.ethermAI import heat_loss_from_walls as hlfw
from etherm.ethermAI import cargo_heating_test as cht
from etherm.ethermAI import cargo_fuel_consumption as cfc
from etherm.ethermAI import fuel_consumption_trainer as fct
from etherm.views import views_manual_etherm as vem
from etherm.ethermAI.Heat_Scheduling import  plan_voyage_MLT, plan_voyage_min_temp, plan_heating_voyage, make_plan_dictionary, make_plan_summary
from etherm.ethermAI.Heat_Scheduling import  plan_voyage_no_heat
from etherm.ethermAI.Heat_Scheduling import plan_optimum_voyage as optimum


class Heating_Schedule:
	def __init__(self, voyage, initial_info):
		self.voyage 			 = voyage
		self.dht_head_list 		 = []
		self.dht_tanks_list 	 = []
		self.dht_tanks_array	 = []
		self.voyage_initial_info = []
		self.initialize_dht_heads()

		#voyages 	  = sve.find_k_nearest_neighbours(voyage, 3)
		# voyages 	  = models.Voyage.objects.all()[400:405]
		# training_data = cfc.train_on_voyages(voyages)
		# self.coeff    = fct.do_it(training_data)
		# self.coeff=0.0


	def initialize_dht_heads(self):
		voyage  		= self.voyage
		# latest_dht_head = models.DHT_head.objects.filter(voyage = voyage).exclude(lat = None).order_by('-date').first()
		voyage_route 	= models.route.objects.filter(voyage=voyage).first()
		latest_dht_head = models.DHT_head.objects.filter(id=voyage_route.dht_id).first()

		# print '------------------------------------------------------------------------'
		# print "latest dht id", latest_dht_head.id
		# print 'latest dht date: ', latest_dht_head.date

		latest_dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = latest_dht_head)
		IR_grades = models.InitialReport.objects.filter(voyage = voyage)
		last_eta = IR_grades[0].eta_discharge_port

		for grade in IR_grades:
			last_eta = max(grade.eta_discharge_port, last_eta)

		if (not last_eta) or (not latest_dht_head.date):
			print "Voyage is complete"

			return None
		print "last ETA",last_eta
		print "latest DHT date",latest_dht_head.date
		voyage_days = (last_eta - latest_dht_head.date).total_seconds() / 24.0 / 60.0 / 60.0
		if voyage_days <= 0:
			print "Voyage is completeeeeeeeeee"
			return None
		voyage_days = int(voyage_days)
		print "voyage days", voyage_days


		dht_head_list = []
		dht_tanks_array = []
		dht_tanks_list = []
		# dht_head = copy.deepcopy(latest_dht_head)
		# dht_head_list.append(dht_head)
		for i in range(voyage_days):
			dht_head = copy.deepcopy(latest_dht_head)
			dht_head.date = dht_head.date + timedelta(days = i)# i+1
			dht_head.id = dht_head.id + i + 1
			route_weather=models.route_weather.objects.filter(voyage=voyage,date=dht_head.date).first()
			print "-------",route_weather
			if route_weather:
				dht_head.air_temp=route_weather.air_temp
				dht_head.sea_temp=route_weather.sea_temp
			else:
				dht_head.air_temp=25.0
				dht_head.sea_temp=24.0
			tank_dimensions = models.Tank_Dimension.objects.filter(ship = voyage.ship).order_by('tank')
			if not tank_dimensions:
				print "Tank dimensions not available"
			# print 'tank dimensions @ starting : ',tank_dimensions
			dht_tanks = {}
			dht_tanks_a = []
			for tk in tank_dimensions:
				ldt = models.DHT_tank_wise.objects.filter(dht_head = latest_dht_head, tank = tk.tank).first()
				if ldt:
					dht_tank = copy.deepcopy(ldt)
					dht_tank.dht_head = dht_head
					dht_tank.length=tk.length
					dht_tank.breadth=tk.breadth
					dht_tank.height=tk.height

				else:
					dht_tank = models.DHT_tank_wise()
					dht_tank.dht_head = dht_head
					dht_tank.tank = tk.tank
					dht_tank.quantity = 0.0
					dht_tank.length=tk.length
					dht_tank.breadth=tk.breadth
					dht_tank.height=tk.height
				# print'dht ank befor appending to the array', dht_tank
				dht_tanks[tk.tank.id] = dht_tank
				dht_tanks_a.append(dht_tank)

			dht_head_list.append(dht_head)
			dht_tanks_list.append(dht_tanks)
			dht_tanks_array.append(dht_tanks_a)

		self.dht_head_list = dht_head_list
		self.dht_tanks_array = dht_tanks_array
		self.dht_tanks_list = dht_tanks_list
		self.IR_grades = IR_grades
		self.last_eta = last_eta
		self.voyage_days = voyage_days
		# print 'dht_tanks_array before passing to plan voyage no heat'
		
		# for i in self.dht_tanks_array:
		# 	print '\n@ i :\n'
		# 	for j in i:
		# 		pprint.pprint(j)



	def load_manual_stowages(stowage_plan):
		pass
	


	plan_voyage_no_heat = plan_voyage_no_heat.plan_voyage_no_heat ##############


	plan_voyage_MLT = plan_voyage_MLT.plan_voyage_MLT ##############

	plan_voyage_min_temp = plan_voyage_min_temp.plan_voyage_min_temp ##############
	# print '\n\n ******************************out of plan voyage min temp\n\n'

	initial_day = plan_heating_voyage.initial_day
	cooling_process = plan_heating_voyage.cooling_process
	heating_process = plan_heating_voyage.heating_process
	plan_heating_voyage = plan_heating_voyage.plan_heating_voyage
	#optimum plan
	plan_optimum_voyage = optimum.plan_optimum_voyage
	make_plan_dictionary = make_plan_dictionary.make_plan_dictionary

	make_plan_summary = make_plan_summary.make_plan_summary


	
	def simulate_temp_drop(self, dht_tank, dht_tanks):
		# print 'dht tanks @ heat schedule'
		# pprint.pprint(dht_tanks)
		return vem.simulate_temp_drop(dht_tank, dht_tanks)



	def voyage_fuel_consumption(self, coeff):
		print "************************************************"
		print "\n Voyage Fuel Consumption]\n"
		total_fuel = 0
		count = 0
		while count < len(self.dht_head_list) - 1:
			dht_head = self.dht_head_list[count]
			dht_tanks = self.dht_tanks_array[count]
			next_dht_head = self.dht_head_list[count + 1]
			next_dht_tanks = self.dht_tanks_array[count + 1]
			fuel_per_day = cfc.cargo_fuel_consumption(dht_head, next_dht_head, dht_tanks, next_dht_tanks, coeff)
			# print "Day -- ", count+1
			# print "Fuel used:  ", fuel_per_day
			count += 1



	def plan_dp_chp(self, coeff):
		grades = len(self.IR_grades)
		dp = []
		temp_mapping =  np.arange(45, 65, 0.1)

		for i in range(0, len(self.dht_head_list)):
			dp.append([])
			for grade in range(grades):
				dp[i].append([])
				for t in temp_mapping:
					dp[i][grade].append(9999999)
					if i == 0:
						dp[i][grade].append(0.0)

		gwd = helper.get_grade_wise_details(self.dht_tanks_array[0])
		st = 0
		for i in range(0, len(temp_mapping)):
			if temp_mapping[i] > gwd[self.IR_grades[0].id]['avg_temp']:
				st = i
				break
		
		for grade in range(grades):
			for st in range(0, len(temp_mapping)):
				dp[0][grade][st] = 0.0

		dhl = self.dht_head_list
		dhttl = self.dht_tanks_array

		for d in range(1, len(self.dht_head_list)):
			# print "Day ----  ", d
			dht_head = self.dht_head_list[d]
			amb_temp = (helper.validate_temp(dht_head.air_temp) + helper.validate_temp(dht_head.sea_temp))/2
			dht_tanks = self.dht_tanks_array[d]
			gwd = helper.get_grade_wise_details(dht_tanks)
			pre_gwd = helper.get_grade_wise_details(self.dht_tanks_array[d-1])
			grade = 0
			for cargo_id in gwd:
				load_temp = self.IR_grades[grade].load_temp
				dis_temp = self.IR_grades[grade].discharge_temp
				pre_temp = 0
				temp = 0
				for t1 in range(0, len(temp_mapping)):
					if d != (len(self.dht_head_list) - 1):
						gwd[cargo_id]['avg_temp'] = temp_mapping[t1]
					if d == (len(self.dht_head_list) - 1):
						gwd[cargo_id]['avg_temp'] = dis_temp
					
					for t2 in range(0, len(temp_mapping)):
						if (not pre_gwd) or (pre_gwd[cargo_id] == None):
							dp[d][grade][t1] = 0.0
							continue
						if d != 1:
							pre_gwd[cargo_id]['avg_temp'] = temp_mapping[t2]
						if d == 1:
							pre_gwd[cargo_id]['avg_temp'] = load_temp
						if temp_mapping[t1] > temp_mapping[t2] + 4.0:
							continue
						if temp_mapping[t1] < temp_mapping[t2] - 4.0:
							continue

						dp[d][grade][t1] = min( dp[d][grade][t1], (dp[d-1][grade][t2]) + cfc.cargo_wise_fuel_consumption(cargo_id, pre_gwd[cargo_id], gwd[cargo_id], amb_temp, dht_tanks, coeff) )

						pre_temp = temp_mapping[dp[d-1][grade].index(min(dp[d-1][grade]))]
						temp = temp_mapping[dp[d][grade].index(min(dp[d][grade]))]
				
				# print "t2--------------------", pre_temp
				# print "t1 -------------------", temp
				# print dp[d][grade]
				dp[d] += dp[d][grade]
				grade += 1

		dp_total = []
		for d in range(0, len(self.dht_head_list)):
			dp_day = []
			grade = 0
			for cargo_id in gwd:
				dp_day.append(dp[d][grade][-1]) 
			dp_total.append(dp_day)

			# pprint.pprint(dp_total[d])





	def temp_drop_rate_ratio(self, dht_tanks):
		drop_rate = []
		
		for dt in dht_tanks:
			dht_tank = dt
			# print dt[0]
			# continue
			temp_drop = self.simulate_temp_drop(dht_tank, dht_tanks)
			# print "--------------------------------------Temp. Drop",temp_drop
			if temp_drop == None:
				temp_drop = 0.0
			drop_rate.append(temp_drop/24)

		max_drop = max(drop_rate)
		for i in range(len(drop_rate)):
			drop_rate[i] = drop_rate[i]/max_drop

		return drop_rate



	def min_temp_list(self, dht_tanks):
		tank_min_temp = []
		for dt in dht_tanks:
			dht_tank = dht_tanks[dt]
			if (not dht_tank.cargo):
				continue

			transit_temp_lb = dht_tank.cargo.transit_temp_lb
			if not transit_temp_lb:
				transit_temp_lb = 40.0
			tank_min_temp.append(transit_temp_lb)

		return tank_min_temp



	def max_temp_list(self, dht_tanks):
		tank_max_temp = []
		
		for dt in dht_tanks:
			dht_tank = dht_tanks[dt]
			if (not dht_tank.cargo):
				continue

			transit_temp_ub = dht_tank.cargo.transit_temp_ub
			if not transit_temp_ub:
				transit_temp_ub = 60.0
			tank_max_temp.append(transit_temp_ub)

		return tank_max_temp




	def plan_heating_schedule():
		pass



def do_it(voyage, coeff):
	print "Heat Scheduling\n"
	print voyage.id
	hs = Heating_Schedule(voyage, {})
	# hs.plan_voyage_no_heat()
	dht_tanks_list = hs.dht_tanks_list
	
	print "\nPlan Heating Voyage\n"
	# hs.calc_fuel_consumption(dht_tanks_list[0], dht_tanks_list[1])
	
	print "\n................MLT........................."
	# hs.plan_voyage_MLT()
	print "\n................dictionary........................."
	# hs.make_plan_dictionary(coeff)

	print "\n....................start my dp........................."
	# hs.plan_heating_voyage()
	# hs.plan_dp_chp(coeff)
	
