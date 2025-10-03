from hb import models
import copy
from datetime import timedelta
import warnings
warnings.filterwarnings("ignore")

class Heat_schedule:
	def __init__(self, voyage, initial_info = {}):
		self.voyage = voyage
		self.dht_head_list = []
		self.dht_tank_lists = []
		self.dht_tank_dictionaries = {}
		self.voyage_initial_info = []
		self.initialize_dht_heads()

	def initialize_dht_heads(self):
		voyage  		= self.voyage
		voyage_route 	= models.route.objects.filter(voyage = voyage).first()
		latest_dht_head = models.DHT_head.objects.filter(id = voyage_route.dht_id).first()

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
		dht_tank_dictionaries = {}
		dht_tank_lists = []
		
		day_weather = {
			'air_temp' : 20,
			'sea_temp' : 20
		}

		for i in range(voyage_days):
			dht_head = copy.deepcopy(latest_dht_head)
			dht_head.date = dht_head.date + timedelta(days = i)# i+1
			dht_head.id = dht_head.id + i + 1
			weather = models.route_weather.objects.filter(voyage = voyage, date = str(dht_head.date)[0:10]).first()

			if weather:
				day_weather['air_temp'] = weather.air_temp
				day_weather['sea_temp'] = weather.sea_temp
			else:
				print "No Weather ", dht_head.date

			dht_head.air_temp = day_weather['air_temp']
			dht_head.sea_temp = day_weather['sea_temp']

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
				else:
					dht_tank = models.DHT_tank_wise()
					dht_tank.dht_head = dht_head
					dht_tank.tank = tk.tank
					dht_tank.quantity = 0.0
				
				dht_tanks[tk.tank.id] = dht_tank
				dht_tanks_a.append(dht_tank)

			dht_head_list.append(dht_head)
			dht_tank_lists.append(dht_tanks)
			dht_tank_dictionaries.append(dht_tanks_a)

		self.dht_head_list = dht_head_list
		self.dht_tank_dictionaries = dht_tank_dictionaries
		self.dht_tank_lists = dht_tank_lists
		self.IR_grades = IR_grades
		self.last_eta = last_eta
		self.voyage_days = voyage_days

def do_it():
	voyage = models.Voyage.objects.filter(id = 461).first()
	hs = Heat_schedule(voyage)
		