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
from etherm.views import views_manual_etherm
from etherm.ethermAI.Heat_Scheduling import  plan_voyage_MLT, plan_voyage_min_temp, plan_heating_voyage, make_plan_dictionary, make_plan_summary, plan_voyage_no_heat, Heat_schedule



class heating_schedule:
	def __init__(self, voyage, initial_info):
		self.voyage = voyage
		self.dht_head_list = []
		self.dht_tanks_list = []#list of dictionaries
		self.dht_tanks_array = []  #list of arrays that consists dht_tanks list of per day***************
		self.voyage_initial_info = []
		self.voyage_days=0
		self.grade_temp={}
		
		self.no_of_grades=0 #constant holding no of grades
		self.grade_list=[] #list that holds the grade names
		self.initialize()
		# voyages = sve.find_k_nearest_neighbours(voyage, 3)
		self.coeff = 0.09##training for fuel savings


	def get_grade(self):
		voyage=self.voyage()


	def initialize(self): #copies every detail for each day
		voyage = self.voyage
		# print '-------------------------------------running the program'
		# print 'voyage id = ', voyage.id
		# print 'voyage details : ', voyage
		voyage_route 	= models.route.objects.filter(voyage=voyage).first()#get the route of the voyage
		latest_dht_head = models.DHT_head.objects.filter(id=voyage_route.dht_id).first()#get the DHT Head ID from where etherm gonna roll up
		latest_dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = latest_dht_head) #get the DHTtanks for the DHT head ID mentioned in previous line***************
		#||||||||||to get the no. of cargoes in voyage###
		for i in latest_dht_tanks:
			if i.cargo.cargo_grade_no not in self.grade_list:
				self.grade_list.append(i.cargo.cargo_grade_no)
		self.no_of_grades=len(self.grade_list)#no. of cargoes
		IR_grades = models.InitialReport.objects.filter(voyage = voyage)#get the IR of the selected voyage
		last_eta = IR_grades[0].eta_discharge_port#consider that first row contains the last ETA
		#get the last ETA
		for grade in IR_grades:
			if grade.eta_discharge_port:
				last_eta = max(grade.eta_discharge_port, last_eta)#get the max ETA
		if (not last_eta) or (not latest_dht_head.date):#return None if no ETA or no dht date is there in DB
			print "Voyage is complete"
			return None
		#calculate the voyage days
		voyage_days = (last_eta - latest_dht_head.date).total_seconds() / 24.0 / 60.0 / 60.0
		# if diff. is less than equal to 0
		if voyage_days <= 0:
			print "Voyage is complete"
			return None
		voyage_days = int(voyage_days)
		# print "voyage days", voyage_days
		dht_head_list = []
		dht_tanks_array = []
		dht_tanks_list = []
		#below lines are used to copy the DHT head
		for i in range(voyage_days):
			dht_head = copy.deepcopy(latest_dht_head)
			dht_head.date = dht_head.date + timedelta(days = i)
			dht_head.id = dht_head.id + i
			tank_dimensions = models.Tank_Dimension.objects.filter(ship = voyage.ship)
			if not tank_dimensions:
				print "Tank dimensions not available"
			dht_tanks = {}
			dht_tanks_a = []
			j=0
			for tk in tank_dimensions:
				ldt = models.DHT_tank_wise.objects.filter(dht_head = latest_dht_head, tank = tk.tank).first()
				# print "ldttttttt",ldt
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
				j=j+1
			dht_head_list.append(dht_head)
			dht_tanks_list.append(dht_tanks)
			dht_tanks_array.append(dht_tanks_a)
		self.dht_head_list = dht_head_list
		self.dht_tanks_array = dht_tanks_array #eg. dht_tanks_array[i][j].avg_temp : avg_temp of all jth tanks in ith day***************
		self.dht_tanks_list = dht_tanks_list
		self.IR_grades = IR_grades
		self.last_eta = last_eta
		self.voyage_days = voyage_days

	def calc_fuel_cons(self):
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

	def calc_temp_drop(self):
		print 'calc_temp_drop'
		tem=[]
		for i in self.dht_tanks_array[0]:
			tem.append(i.avg_temp)
		# pprint.pprint(tem)
		temp_drop=[]
		for i in self.dht_tanks_array[0]:
			if i.quantity>0:
				drop = self.simulate_temp_drop(i.avg_temp,tem)
				temp_drop.append(drop)
			else:
				temp_drop.append(0)
		# print '\n\n'
		# pprint.pprint(temp_drop) ## a list containing the temp drop of all the tanks in day 1



	def min_temp_list(self, dht_tanks):
		tank_min_temp = []
		for dt in dht_tanks:
			temp_min=[]
			dht_tank = dht_tanks[dt]
			if (not dht_tank.cargo):
				temp_min.append(None)
				temp_min.append( None)
				continue
			transit_temp_lb = dht_tank.cargo.transit_temp_lb
			if not transit_temp_lb:
				transit_temp_lb = 50.0
				temp_min.append(dht_tank.cargo.cargo_grade_no)
				temp_min.append(transit_temp_lb)
			tank_min_temp.append(temp_min)
			# print temp_min
		return tank_min_temp



	def max_temp_list(self, dht_tanks):
		tank_max_temp = []
		
		for dt in dht_tanks:
			temp_max=[]
			dht_tank = dht_tanks[dt]
			if (not dht_tank.cargo):
				temp_max.append(None)
				temp_max.append(None)
				continue

			transit_temp_ub = dht_tank.cargo.transit_temp_ub
			if not transit_temp_ub:
				transit_temp_ub = 60
				temp_max.append(dht_tank.cargo)
				temp_max.append(transit_temp_ub)
			tank_max_temp.append(temp_max)
		return tank_max_temp


	def temp_drop_rate_ratio(self):
		# pprint.pprint(self.dht_tanks_list[0])
		j=0
		if self.dht_tanks_list[j]:
			min_range=self.min_temp_list(self.dht_tanks_list[j]) #list of the min possible temp for each tank***************
			# print 'min temp list = ',min_range
			max_range=self.max_temp_list(self.dht_tanks_list[j]) #list of the max possible temp for each tank***************
		else:
			print 'empty dht tank'
			j+=1
			return
		min_grade_temp={} #dict that contains the key as grade and value as its min temp***************

		#below code is used to determine the minimum temp. for a grade amongst min_temp_list
		for i in self.grade_list:
			temp_min_list=[]
			for k in min_range:
				if i==k[0]:
					temp_min_list.append(k[1])
			temp_min_var=min(temp_min_list)
			min_grade_temp[i]=temp_min_var
		while j<self.voyage_days-1: #loop for each day***************
			drop_value = [] #list that contains temp drop of the tank in that particular day***************
			drop_rate = [] #list that contains relative temp drop of the tank in that particular day (range 0 to 1)***************
			drop_days = [] #list that contains time of tank to reach to the min from the max***************
			# print "dht tanks arrrrrrrrrrrrrrrrrray",self.dht_tanks_array[j]
			for i in self.dht_tanks_list[j]: #loop for tanks in each day***************
				dht_tank=self.dht_tanks_list[j][i]
				temp_drop = self.simulate_temp_drop(dht_tank, self.dht_tanks_list[j]) #gets the temp drop of a tank***************
				if temp_drop == None: 
					temp_drop = 0.0 #for the empty tanks***************
					temp_days=self.voyage_days
				else:
					temp_days = (max_range[i-1][1]-min_range[i-1][1])/temp_drop#calculate no. of days in which cargo can drop from its max to min temp
				drop_value.append(temp_drop)
				drop_days.append(temp_days)
			n=len(self.dht_tanks_list[0]) #stores the total no of tanks***************
			max_drop = max(drop_value) #temp drop value of tank having max drop***************
			min_days = min(drop_days)
			i=0
			drop=[] #list of indices having max temp drop***************
			while i<n:
				drop_rate.append(drop_value[i]/max_drop)#drop rate with maximum drop
				if drop_value[i]==max_drop:#if the drop value is maximum drop amongst all the tanks
					# print 'max drop at tank no : ',i
					max_drop_index=i
					drop.append(i)
				if drop_days[i]==min_days:#if the drop days == minimum days
					# print 'min days : ',i
					min_days_index=i
					temp_diff=max_range[i][1]-self.dht_tanks_list[j][i+1].avg_temp
				i=i+1
			# print 'max drop = ',max_drop
			# -----------------------------------------------------------------------------
			# IMPLEMENT THE TEMPERATURE DROP IN TANKS ######################################
			next_temp=[] #temp of next day, after temp drop***************
			i=0
			while i<n:
				if drop_value[i]: #if temp drops for the tank the following days, decrease it***************
					new_temp=(self.dht_tanks_list[j][i+1].avg_temp)-(drop_value[i])
				else: #if the tank is empty, keep the temp same. ie 0***************
					new_temp=self.dht_tanks_list[j][i+1].avg_temp
				next_temp.append(new_temp)
				i=i+1
			i=0;
			need_to_heat=0
			min_tom=[] #list of indices of tank that are going to be at their min the next day***************
			# print "DDDDDDDDDDDDDDDDDDDDDDDDDDDDDD", self.dht_tanks_array[j]
			gwd = helper.get_grade_wise_details(self.dht_tanks_array[j])
			for g in gwd:
				if gwd[g]['avg_temp'] < min_grade_temp[gwd[g]['cargo_grade']]: #gwd[g]['min_temp']: #no min temp in gwd 
					if gwd[g]['avg_temp'] != 0:
						print 'heating required, avg temp = ', gwd[g]['avg_temp']
						need_to_heat = 1
						break
				i+=1

			i=0;
			# print min_tom
			temp_recquired=[] #list that stores temp to be increased for next <length of the list> days
			temp_today=[] #list that stores the temp needed to be, for the tanks, in order to be at their min at the same time
			if need_to_heat!=0: #tank reaching its min tomorrow, exists***************
				i=1
				# print 'temp_diff : ', temp_diff
				while((temp_diff-4*i)>0):
					temp_recquired.append(4) 
					i=i+1
				temp_recquired.append(temp_diff-(4*(i-1))) #list containing the amount of temp to be raised each day
				k=0
				# print 'drop_days = ', drop_days[min_days_index]
				while k<n:
					if self.dht_tanks_list[j][k+1].avg_temp:
						# temp_today.append(self.dht_tanks_list[j][k+1].avg_temp+(temp_diff*drop_rate[k])) # min[k]+len(temp_req)*temp_drop[k]
						t=min_range[k][1]+(drop_days[min_days_index]*drop_value[k])
						temp_today.append(t)
					else:
						temp_today.append(self.dht_tanks_list[j][k+1].avg_temp)
					k=k+1
				if temp_recquired==[0.0]:
					temp_recquired=[]
				l=0
				for i in temp_recquired:
					k=0
					while (k<n-1) and (j+l<self.voyage_days-1): #for each tank, for the following len(temp_recquired) days
						if self.dht_tanks_list[j+l][k+1].avg_temp:
							t=self.dht_tanks_list[j+l][k+1].avg_temp+(i*drop_rate[k])
							if t<=temp_today[k]:
								self.dht_tanks_list[j+l+1][k+1].avg_temp=t
							# elif t==temp_today[k]:
							else :
								self.dht_tanks_list[j+l+1][k+1].avg_temp=self.dht_tanks_list[j+l][k+1].avg_temp
						else:
							self.dht_tanks_list[j+l+1][k+1].avg_temp=self.dht_tanks_list[j+l][k+1].avg_temp
						k=k+1
					l=l+1
				if temp_recquired!=[]:
					# print 'not recquiredd'
					j=j+len(temp_recquired)-1
			else:
				i=0
				# print '&--------------------------------no heating recquired'
				while i<n:
					self.dht_tanks_list[j+1][i+1].avg_temp=next_temp[i]
					# print self.dht_tanks_list[j+1][i+1].avg_temp
					i=i+1
			
			j=j+1
			# print j


		j=0
		# while j<self.voyage_days-1:
		# 	print '\n', j
		# 	for i in self.dht_tanks_list[j]:
		# 		print (self.dht_tanks_list[j][i].avg_temp)
		# 	j=j+1




		for d in range(0, len(self.dht_tanks_list)):
			dht_tanks = self.dht_tanks_array[d]

			# print '\n', d
			# print 'dht tanks : e'
			# for f in dht_tanks:
			# 	print f.dht_head.date
			# 	print f.avg_temp
			# pprint.pprint(dht_tanks)
			# print 'output'
			output=helper.get_grade_wise_details(dht_tanks)
			for e in output:
				print output[e]['avg_temp']
				# print output[e]['cargo_name']
				# print output[e]['quantity']
		# emake_plan_dictionary


	make_plan_summary = make_plan_summary.make_plan_summary
	make_plan_dictionary = make_plan_dictionary.make_plan_dictionary
			
		


	def simulate_temp_drop(self, dht_tank, dht_tanks):
		return hlfw.find_temp_drop(dht_tank, dht_tanks)


def do_it(voyage):
	
	voyage_det = models.Voyage.objects.filter(id=voyage).first()
	hs 		   = heating_schedule(voyage_det, {})
	#hs.calc_temp_drop()
	hs.temp_drop_rate_ratio()
	mps 	   = hs.make_plan_dictionary()
	# print 'mps = ', mps
	
	# pprint.pprint(drop_rate)
	# j=0
	# for j in range(hs.voyage_days):
	# for i in hs.dht_tanks_array[0]:
	# 	print i.quantity
	# print '\n\n',hs.dht_tanks_array[0][3].quantity




	