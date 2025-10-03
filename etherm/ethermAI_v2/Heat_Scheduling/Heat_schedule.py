from hb import models
import copy
from datetime import timedelta
from etherm.ethermAI_v2.commons import heat_loss_from_walls as hlfw
import pprint
import numpy as np
from etherm.ethermAI_v2.commons import helper
from etherm.ethermAI_v2.Temp_Drop import simulate as simulate_temp_drop
from etherm.ethermAI_v2.FOC import simulate as simulate_FOC
import make_plan_dictionary, make_plan_summary
import calc_foc, plan_optimum_schedules
import plan_voyage_segment
import achieve_required_temp

class Heating_Schedule:
	def __init__(self, voyage, initial_info):
		self.voyage 			 	= voyage
		self.dht_head_list 		 	= []
		self.dht_tanks_list 	 	= []
		self.dht_tanks_array	 	= []
		self.voyage_initial_info 	= []
		self.initialize_dht_heads()
		self.grade_wise_heating_flag=[]
		for dht_head in self.dht_head_list:
			self.grade_wise_heating_flag.append(None)
		self.simulate_temp_drop = simulate_temp_drop.Simulate()
		self.simulate_FOC = simulate_FOC.Simulate()
		self.grade_wise_foc=[]

	def initialize_dht_heads(self):
		voyage  		= self.voyage
		voyage_route 	= models.route.objects.filter(voyage=voyage).first()
		latest_dht_head = models.DHT_head.objects.filter(id=voyage_route.dht_id).first()
		latest_dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = latest_dht_head)
		IR_grades = models.InitialReport.objects.filter(voyage = voyage)
		last_eta = IR_grades[0].eta_discharge_port

		for grade in IR_grades:
			last_eta = max(grade.etd_discharge_port, last_eta)

		if (not last_eta) or (not latest_dht_head.date):
			print "Voyage is complete"

			return None
		voyage_days = (last_eta - latest_dht_head.date).total_seconds() / 24.0 / 60.0 / 60.0
		if voyage_days <= 0:
			print "Voyage is completeeeeeeeeee"
			return None
		voyage_days = int(voyage_days)


		dht_head_list = []
		dht_tanks_array = []
		dht_tanks_list = []
		
		for i in range(voyage_days):
			dht_head = copy.deepcopy(latest_dht_head)
			dht_head.date = dht_head.date + timedelta(days = i)# i+1
			dht_head.id = dht_head.id + i + 1
			route_weather=models.route_weather.objects.filter(voyage=voyage,date=dht_head.date).first()
			if route_weather:
				dht_head.air_temp=route_weather.air_temp
				dht_head.sea_temp=route_weather.sea_temp
				if route_weather.wind_force:
					dht_head.wind_force=route_weather.wind_force
				else:
					dht_head.wind_force=0
				if route_weather.wind_dir:
					dht_head.wind_dir=route_weather.wind_dir
				else:
					dht_head.wind_dir=0
					

			else:
				dht_head.air_temp=25.0
				dht_head.sea_temp=24.0
				dht_head.wind_force=0
				dht_head.wind_dir=0
			tank_dimensions = models.Tank_Dimension.objects.filter(ship = voyage.ship).order_by('tank')
			if not tank_dimensions:
				print "Tank dimensions not available"
			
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

	plan_voyage_optimum = plan_optimum_schedules.plan_voyage_optimum ##############
	plan_voyage_weather_optimum = plan_optimum_schedules.plan_voyage_weather_optimum
	plan_voyage_segment = plan_voyage_segment.plan_voyage_segment
	achieve_required_temp = achieve_required_temp.achieve_required_temp
	calc_foc=calc_foc.calc_foc
	make_plan_dictionary = make_plan_dictionary.make_plan_dictionary
	make_plan_summary = make_plan_summary.make_plan_summary


def do_it():
	print "Heat Scheduling\n"
	voyage = models.Voyage.objects.filter(id  = 2020).first()
	hs = Heating_Schedule(voyage, {})
	
	options={}
	cargo_grade=models.InitialReport.objects.filter(voyage=voyage)
	for c in cargo_grade:
		options[c.id]={}
		if c.discharge_temp==0:
			options[c.id]['min_temp']=0.0
			options[c.id]['max_temp']=0.0
			options[c.id]['max_raise_per_day']=0.0
			continue
		if c.transit_temp_lb or c.transit_temp_lb==0:
			options[c.id]['min_temp']=c.transit_temp_lb
		else:
			options[c.id]['min_temp']=c.load_temp
		if c.transit_temp_ub or c.transit_temp_ub==0:
			options[c.id]['max_temp']=c.transit_temp_ub
		else:
			options[c.id]['max_temp']=c.load_temp
		options[c.id]['max_raise_per_day']=4.0
	
	hs.plan_voyage_weather_optimum(options)
	
	# plan = hs.make_plan_dictionary(options)
	