from hb import models
import copy
from datetime import timedelta
import heat_loss_from_walls as hlfw
import pprint
import cargo_heating_test as cht


class Heating_Schedule:
	def __init__(self, voyage, intital_info):
		self.voyage = voyage
		self.dht_head_list = []
		self.dht_tanks_list = []
		self.voyage_initial_info = []
		self.initialize_dht_heads()

		
	def initialize_dht_heads(self):
		voyage = self.voyage
		latest_dht_head = models.DHT_head.objects.filter(voyage = voyage).exclude(lat = None).order_by('-date').first()
		print "latest dht id", latest_dht_head.id
		latest_dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = latest_dht_head)
		IR_grades = models.InitialReport.objects.filter(voyage = voyage)
		last_eta = IR_grades[0].eta_discharge_port
		for grade in IR_grades:
			last_eta = max(grade.eta_discharge_port, last_eta)

		voyage_days = (last_eta - latest_dht_head.date).total_seconds() / 24.0 / 60.0 / 60.0
		voyage_days = int(voyage_days)
		print "voyage days", voyage_days


		dht_head_list = []
		dht_tanks_list = []
		for i in range(voyage_days):
			dht_head = copy.deepcopy(latest_dht_head)
			dht_head.date = dht_head.date + timedelta(days = i + 1)
			dht_head.id = dht_head.id + i + 1

			tank_dimensions = models.Tank_Dimension.objects.filter(ship = voyage.ship)
			# print "tnk dimensions", tank_dimensions
			dht_tanks = {}
			for tk in tank_dimensions:
				ldt = models.DHT_tank_wise.objects.filter(dht_head = latest_dht_head, tank = tk.tank).first()
				# print "ldt", tk.tank.tank_name, ldt
				if ldt:
					dht_tank = copy.deepcopy(ldt)
					dht_tank.dht_head = dht_head
				else:
					dht_tank = models.DHT_tank_wise()
					dht_tank.dht_head = dht_head
					dht_tank.tank = tk.tank
					dht_tank.quantity = 0.0

				dht_tanks[tk.tank.id] = dht_tank


			dht_head_list.append(dht_head)
			dht_tanks_list.append(dht_tanks)

		self.dht_head_list = dht_head_list
		self.dht_tanks_list = dht_tanks_list
		self.IR_grades = IR_grades
		self.last_eta = last_eta
		self.voyage_days = voyage_days
		

	def load_manual_stowages(stoeage_plan):
		pass
	
	def plan_voyage_no_heat(self):
		day_pointer = 0
		while day_pointer < len(self.dht_head_list):
			dht_head = self.dht_head_list[day_pointer]
			dht_head.boiler_cargo_heating_foc = 0.0
			dht_tanks = self.dht_tanks_list[day_pointer]
			for tk in dht_tanks:
				dht_tank = dht_tanks[tk]
				temp_drop = self.simulate_temp_drop(dht_tank, dht_tanks)
				if dht_tank.quantity > 0 and temp_drop:
					new_temp = dht_tank.avg_temp - temp_drop
					if day_pointer + 1 < len(self.dht_tanks_list):
						self.dht_tanks_list[day_pointer + 1][dht_tank.tank.id].avg_temp = new_temp

			day_pointer += 1


	def make_plan_dictionary(self):
		day_pointer = 0
		chp = {
			'detailed' : [],
			'summary' : {}
		}
		

		while day_pointer < len(self.dht_head_list):
			dht_head = self.dht_head_list[day_pointer]
			daily_dictionary = {
				'date' : dht_head.date,
				'foc' : dht_head.boiler_cargo_heating_foc,
				'air_temp' : dht_head.air_temp,
				'sea_temp' : dht_head.sea_temp
			}
			grade_wise_details = self.get_grade_wise_details(self.dht_tanks_list[day_pointer])
			daily_dictionary['grade_wise_details'] = grade_wise_details
			chp['detailed'].append(daily_dictionary)
			day_pointer += 1

		# print chp['detailed']

		chp['summary'] = self.make_plan_summary(chp['detailed'])

		pp = pprint.PrettyPrinter(indent=1)
		pp.pprint(chp)

	def make_plan_summary(self, chp_detailed):
		summary = {
			'total_foc' : 0.0,
			'grade_wise_summary' : chp_detailed[0]['grade_wise_details']
		}
		avg_counter = {}
		for grade in summary['grade_wise_summary']:
			summary['grade_wise_summary'][grade]['avg_temp'] = 0.0
			summary['grade_wise_summary'][grade]['min_temp'] = 500
			summary['grade_wise_summary'][grade]['max_temp'] = -500
			avg_counter[grade] = 0.0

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


		for grade in summary['grade_wise_summary']:
			if avg_counter[grade]:
				summary['grade_wise_summary'][grade]['avg_temp'] /= avg_counter[grade]

		return summary

	def get_grade_wise_details(self, dht_tanks):
		grade_wise_details = {}
		for tk in dht_tanks:
			dht_tank = dht_tanks[tk]
			if not dht_tank.cargo:
				continue
			if dht_tank.cargo.id not in grade_wise_details:
				grade_wise_details[dht_tank.cargo.id] = {
					'temp_quantity' : dht_tank.quantity * dht_tank.avg_temp,
					'quantity' : dht_tank.quantity
				}
			else:
				grade_wise_details[dht_tank.cargo.id]['temp_quantity'] += dht_tank.quantity * dht_tank.avg_temp
				grade_wise_details[dht_tank.cargo.id]['quantity'] += dht_tank.quantity

		for cargo_id in grade_wise_details:
			if grade_wise_details[cargo_id]['quantity'] > 0:
				grade_wise_details[cargo_id]['avg_temp'] = grade_wise_details[cargo_id]['temp_quantity'] / grade_wise_details[cargo_id]['quantity']

		return grade_wise_details

	def simulate_temp_drop(self, dht_tank, dht_tanks):
		if not (dht_tank.quantity > 0):
			return None
		dht_list = []
		for tk in dht_tanks:
			dht_list.append(dht_tanks[tk])
		emperical_heat_loss = 0.4 * hlfw.find_empirical_heatloss(dht_tank, dht_list)
		temp_drop = emperical_heat_loss / dht_tank.quantity / 2.0
		
		return temp_drop


	def calc_fuel_consumption(self, dht_tanks1, dht_tanks2):
		tanks_features = {}
		dht_tanks_list = []
		fuel_consumption_list = {}
		fuel_consumed = 0
		for tank in dht_tanks1:
			dht_tanks_list.append(dht_tanks1[tank])

		for tank in dht_tanks1:
			dht_tank = dht_tanks1[tank]
			next_dht_tank = dht_tanks2[tank]
			tank_feature = cht.find_features(dht_tank, next_dht_tank, dht_tanks_list)
			sg = tank_feature['spec_gravity']
			heat_absorbed = cht.tank_heat_absorbed(tank_feature)
			tank_feature['heat_gain'] = heat_absorbed
			tanks_features[dht_tank.id] = tank_feature
			if tank_feature['heat_loss'] == None:
				tank_feature['heat_loss'] = 0.0
			fuel_used_per_tank = 0.5 * heat_absorbed + tank_feature['heat_loss']
			tank_feature['fuel_used'] = fuel_used_per_tank
			if (fuel_used_per_tank == None) or (fuel_used_per_tank < 0.0) or sg == 0.0:
				fuel_used_per_tank = 0.0
			fuel_consumed += fuel_used_per_tank

		return fuel_consumed



	def plan_voyage_MLT(self):
		dht_tanks_temp_list = {}

		day_pointer = 0
		while day_pointer < len(self.dht_head_list):
			dht_head = self.dht_head_list[day_pointer]
			dht_head.boiler_cargo_heating_foc = 0.0
			dht_tanks = self.dht_tanks_list[day_pointer]
			previous_dht_tanks = self.dht_tanks_list[day_pointer - 1]
			if day_pointer < 1:
				day_pointer += 1
				continue
			day_pointer += 1
			cargo_list = self.IR_grades
			
			for tk in dht_tanks:
				dht_tank = dht_tanks[tk]
				previous_dht_tank = previous_dht_tanks[tk]
				if previous_dht_tank == None:
					continue
				if not dht_tank.cargo or dht_tank.quantity <= 0.0:
					avg_temp = 0.0
					if day_pointer < len(self.dht_tanks_list):
						self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = avg_temp
					continue

				load_temp = dht_tank.cargo.load_temp
				avg_temp = dht_tank.avg_temp

				if load_temp >= avg_temp:
					if (load_temp - avg_temp) > 4.0:
						avg_temp += 4.0
					else:
						avg_temp = load_temp

				if load_temp < avg_temp:
					drop = simulate_temp_drop(self, dht_tank, dht_tanks)
					if drop > 4.0:
						avg_temp -= 4.0
					else:
						avg_temp = load_temp

				if day_pointer < len(self.dht_tanks_list):
					self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = avg_temp

		day_pointer = len(self.dht_head_list)
		while day_pointer > 0:
			dht_head = self.dht_head_list[day_pointer-1]
			dht_head.boiler_cargo_heating_foc = 0.0
			dht_tanks = self.dht_tanks_list[day_pointer-1]
			previous_dht_tanks = self.dht_tanks_list[day_pointer - 2]
			day_pointer -= 1
			if day_pointer <= 1:
				day_pointer -= 1
				break
			cargo_list = self.IR_grades
			
			for tk in dht_tanks:
				dht_tank = dht_tanks[tk]
				previous_dht_tank = previous_dht_tanks[tk]
				if previous_dht_tank == None:
					continue
				if not dht_tank.cargo or dht_tank.quantity <= 0.0:
					dis_temp = 0.0
					if day_pointer > 0:
						self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = dis_temp
					continue

				dis_temp = dht_tank.cargo.discharge_temp
				avg_temp = dht_tank.avg_temp

				if day_pointer == len(self.dht_head_list) - 1:
					self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = dis_temp
					continue

				if avg_temp <= dis_temp:
					if (avg_temp - dis_temp) > 4.0:
						dis_temp += 4.0
					else:
						dis_temp = avg_temp

				if avg_temp > dis_temp:
					drop = self.simulate_temp_drop(dht_tank, dht_tanks)
					if drop > 4.0:
						dis_temp -= 4.0
					else:
						dis_temp = avg_temp

				if day_pointer > 0 and day_pointer < len(self.dht_head_list) - 1:
					self.dht_tanks_list[day_pointer][dht_tank.tank.id].avg_temp = dis_temp

				if dis_temp == avg_temp:
					break

		day_pointer = 0
		while day_pointer < len(self.dht_head_list):
			dht_head = self.dht_head_list[day_pointer]
			dht_head.boiler_cargo_heating_foc = 0.0
			dht_tanks = self.dht_tanks_list[day_pointer]
			previous_dht_tanks = self.dht_tanks_list[day_pointer - 1]
			
			if day_pointer < 1:
				day_pointer += 1
				continue
			day_pointer += 1
			cargo_list = self.IR_grades
			
			print self.calc_fuel_consumption(previous_dht_tanks, dht_tanks)


	def plan_heating_schedule():
		pass



def do_it():
	voyage = models.Voyage.objects.filter(id = 1129).first()
	print voyage.id
	hs = Heating_Schedule(voyage, {})
	# hs.plan_voyage_no_heat()
	hs.make_plan_dictionary()
	dht_tanks_list = hs.dht_tanks_list
	hs.calc_fuel_consumption(dht_tanks_list[0], dht_tanks_list[1])
	hs.plan_voyage_MLT()
