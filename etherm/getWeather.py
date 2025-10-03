import numpy as np
from scipy.optimize import curve_fit
import math
import scipy
import grequests
from datetime import datetime, timedelta, date, time
import requests
from threading import Thread
from django.utils import timezone
import Queue
import json
from hb import models
from etherm import weather_final as wf
from etherm.Wave_Analysis import Fetch_weather as wn
from etherm import seca_check
from etherm import open_weather_api as open_api

def calculate_initial_compass_bearing(pointA, pointB):
	if (type(pointA) != tuple) or (type(pointB) != tuple):
		raise TypeError("Only tuples are supported as arguments")

	lat1 = math.radians(pointA[0])
	lat2 = math.radians(pointB[0])

	diffLong = math.radians(pointB[1] - pointA[1])

	x = math.sin(diffLong) * math.cos(lat2)
	y = math.cos(lat1) * math.sin(lat2) - (math.sin(lat1) * math.cos(lat2) * math.cos(diffLong))

	initial_bearing = math.atan2(x, y)
	initial_bearing = math.degrees(initial_bearing)
	compass_bearing = (initial_bearing + 360) % 360
	return compass_bearing

class Weather:
	wind_force = None
	sea_temp   =None
	air_temp   =None

	# wind_direction = None
	# wave_height = None
	# wave_direction = None
	# swell_height = None
	# swell_direction = None
	# current_speed=None
	# current_direction=None

class WeatherPlan:
	keys = ['2e206145540e4b4487952949160510',
	]
	route = []
	ports = []
	key_counter = 0;
	weather = []
	swell_height_avg = 0
	swell_direction_avg = 0
	weather_avg_counter = 0
	voyage = None

	def __init__(self, voyage):
		self.route = []
		self.ports = []
		self.key_counter = 0;
		self.weather = []
		self.swell_height_avg = 0
		self.swell_direction_avg = 0
		self.weather_avg_counter = 0
		self.voyage = voyage
		# models.Route_weather.objects.filter(voyage=self.voyage).delete()
		self.route = models.route.objects.filter(voyage = voyage).order_by('distance')


	def make_weather_table(self, speed, port_stay):
		print("====entered==========")
		wayPts, hours_taken = self.getWayPoints(speed)
		heading = self.getHeadingDirections(wayPts)
		startDate=self.route[0].dht.date
		self.weather, new_date,lat,lon = self.getWeatherAt(wayPts, startDate, 0, port_stay)
		# print wayPts
		print "heading : ",	heading
		for j in range(0, len(heading)):
			self.weather[j].lat=lat[j]
			self.weather[j].lon=lon[j]
		j+=1
		for d in range(0,port_stay):
			self.weather[j].lat=lat[-1]
			self.weather[j].lon=lon[-1]
			j+=1

		self.clean_weather()
		# for w in self.weather:
		# 	print w

		self.save_in_models(speed);
		# distance = ports[i+1].distance - ports[i].distance
		# print weather
		# startDate = new_date + timedelta(days = ports[i+1].port_stay)
		print 'done'

	def save_in_models(self, speed):
		models.route_weather.objects.filter(voyage=self.voyage).delete()
		print(self.weather,"======weather")
		startDate=self.route[0].dht.date
		i=0
		for w in self.weather:
			print w.wind_force,w.wind_direction,w.sea_temp,w.air_temp,w.lat,w.lon,startDate
			if '--' in str(w.wind_force):
				if i!=0:
					w.wind_force=self.weather[i-1].wind_force
					w.wind_direction=self.weather[i-1].wind_direction
				else:
					w.wind_force=0
					w.wind_direction=0
			wmodel = models.route_weather()
			wmodel.voyage = self.voyage
			wmodel.wind_force = w.wind_force
			wmodel.wind_dir=w.wind_direction
			wmodel.sea_temp = w.sea_temp
			wmodel.air_temp = w.air_temp
			try:
				wmodel.precipitation = w.precipitation
			except:
				wmodel.precipitation = 0
			wmodel.speed = speed
			wmodel.lat=w.lat
			wmodel.lon=w.lon
			wmodel.date=startDate
			startDate+=timedelta(hours=24)
			if seca_check.checkSecaEca(w.lat,w.lon):
				wmodel.seca_eca=1
			else:
				wmodel.seca_eca=0
			i+=1
			wmodel.save()

	def getHeadingDirections(self, wayPts):
		heading = []
		for i in xrange(0, len(wayPts) - 1):
			pt1 = (wayPts[i]['lat'], wayPts[i]['lon'])
			pt2 = (wayPts[i+1]['lat'], wayPts[i+1]['lon'])
			heading.append(calculate_initial_compass_bearing(pt1, pt2))
		heading.append(heading[len(heading) - 1])
		return heading

	def clean_weather(self):
		weatherLB = -1
		weatherUB = -1
		indexLB = -1
		indexUB = -1
		i = 0

		if self.weather[0].wind_force == 100: ## handling no upper weather
			i = 0
			while True:
				if self.weather[i] == 100:
					indexUB = i
				else:
					weatherUB = self.weather[i]
					break

				i += 1

		for j in xrange(0, i):
			self.weather[j] = weatherUB

		weatherLB = -1
		weatherUB = -1
		indexLB = -1
		indexUB = -1
		i = 0

		for i, w in enumerate(self.weather):
			if w.wind_force == 100 and indexLB == -1:
				indexLB = i
				indexUB = i

			if w.wind_force == 100 and indexLB != -1:
				indexUB = i

			if w.wind_force != 100 and indexLB == -1:
				weatherLB = w

			if w.wind_force != 100 and indexLB != -1:
				weatherUB = w
				self.interpolate(indexLB, indexUB, weatherLB, weatherUB)
				indexLB = -1
				indexUB = -1
				weatherUB = w
				weatherLB = w

		if indexLB != -1: ## handling no lower weather case
			for k in range(indexLB, len(self.weather)):
				# print weatherLB, k, indexLB
				self.weather[k] = weatherLB

	def interpolate(self, indexLB, indexUB, weatherLB, weatherUB):

		if(weatherLB != -1):
			if(indexLB == indexUB):
				self.weather[indexLB].wind_force = (weatherLB.wind_force + weatherUB.wind_force)/2
				self.weather[indexLB].wind_direction = (weatherLB.wind_direction + weatherUB.wind_direction)/2
				self.weather[indexLB].sea_temp = (weatherLB.sea_temp + weatherUB.sea_temp)/2
				# self.weather[indexLB].wave_direction = (weatherLB.wave_direction + weatherUB.wave_direction)/2
				self.weather[indexLB].air_temp = (weatherLB.air_temp + weatherUB.air_temp)/2
				# self.weather[indexLB].swell_direction = (weatherLB.swell_direction + weatherUB.swell_direction)/2
				return

			for i in range(indexLB, indexUB + 1):
				# print i, weatherLB.sea_temp, weatherUB.sea_temp
				# print i, weatherLB.air_temp, weatherUB.air_temp

				# self.weather[i].wind_force = ((indexUB - i) * weatherLB.wind_force + (i - indexLB) * weatherUB.wind_force)/(indexUB - indexLB)
				self.weather[i].wind_force = weatherLB.wind_force + (i - indexLB + 1)*(weatherUB.wind_force - weatherLB.wind_force) / (indexUB - indexLB + 2)
				self.weather[i].wind_direction = ((indexUB - i) * weatherLB.wind_direction + (i - indexLB) * weatherUB.wind_direction)/(indexUB - indexLB + 1)
				# self.weather[i].sea_temp = ((indexUB - i) * weatherLB.sea_temp + (i - indexLB) * weatherUB.sea_temp)/(indexUB - indexLB)
				self.weather[i].sea_temp = weatherLB.sea_temp + (i - indexLB + 1)*(weatherUB.sea_temp - weatherLB.sea_temp) / (indexUB - indexLB + 2)
				# self.weather[i].wave_direction = ((indexUB - i) * weatherLB.wave_direction + (i - indexLB) * weatherUB.wave_direction)/(indexUB - indexLB + 1)
				# self.weather[i].air_temp = ((indexUB - i) * weatherLB.air_temp + (i - indexLB) * weatherUB.air_temp)/(indexUB - indexLB)
				self.weather[i].air_temp = weatherLB.air_temp + (i - indexLB + 1)*(weatherUB.air_temp - weatherLB.air_temp) / (indexUB - indexLB + 2)

				# print "air_temp", self.weather[i].air_temp
				# print "sea_temp", self.weather[i].sea_temp
				# self.weather[i].swell_direction = ((indexUB - i) * weatherLB.swell_direction + (i - indexLB) * weatherUB.swell_direction)/(indexUB - indexLB + 1)
		else:
			for i in range(indexLB, indexUB + 1):
				self.weather[i] = weatherUB

	def getweather_url(self,lat,lon,date):
		self.key_counter += 1
		self.key_counter = self.key_counter % len(self.keys)
		key = self.keys[self.key_counter]
		date_t = date.today()
		endate = date_t + timedelta(days=5)
		endate = datetime.combine(endate, time(0, 0))
		endate = timezone.make_aware(endate, timezone.get_default_timezone())

		date_t = datetime.combine(date_t, time(0, 0))
		date_t = timezone.make_aware(date_t, timezone.get_default_timezone())

		wt = 0

		if date < endate and date > date_t:
			wt = 0
			url='http://api.worldweatheronline.com/premium/v1/marine.ashx?q='+str(lat)+','+str(lon)+'&format=JSON&tp=6&fx=&key='+str(key)+'&date='+str(date.date())

		else:
			wt = 1
			if date < date_t:
				pass
			else:
				date = date - timedelta(days = 365)
			url='http://api.worldweatheronline.com/premium/v1/past-weather.ashx?q='+str(lat)+','+str(lon)+'&format=JSON&tp=6&fx=&key='+str(key)+'&date='+str(date.date())
			print('---',url)

		return url, wt

	def getWeatherAt(self, way_pts, startDate, startingQuarter, port_stay):
		threads = []
		hosts = []
		queue = Queue.Queue()
		path_weather = []
		formated_weather = None
		weather_type = []
		print 'way pts total : ', len(way_pts)
		curr_date = startDate
		lat=[]
		lon=[]
		temp_d=wf.Weather_data()
		wind=wn.Fetch_weather()
		for pt in way_pts:
			air_temp,sea_temp = temp_d.get_final_weather_data( pt['lat'], pt['lon'], curr_date)
			wind_data=wind.get_data(pt['lat'],pt['lon'],curr_date)
			bft_scale=(wind_data['wind_speed_kts']/1.79)**(1/1.4565)
			wind_dir=wind_data['wind_direction_deg']
			dh_weather = curr_date.strftime("%Y-%m-%d %H:%M")
			# try:
			# 	print "--------------------OPENAPI k andar h"
			# 	get_open_weather = open_api.get_weather_from_open_port(dh_weather,pt['lat'],pt['lon'])
			# except:
			get_open_weather = None
			try:
				total_precipitation  = 	json.loads(get_open_weather)["total_precipitation"]["value"]
			except:
				total_precipitation = 	0.0
			# hosts.append(url)
			weather_type.append(0)
			lat.append(pt['lat'])
			lon.append(pt['lon'])
			weather=Weather()
			weather.wind_force=bft_scale
			weather.wind_direction=wind_dir
			weather.air_temp=air_temp
			weather.sea_temp=sea_temp
			weather.precipitation = total_precipitation
			path_weather.append(weather)
			curr_date += timedelta(hours=24)

		for d in xrange(0,port_stay):
			air_temp,sea_temp = temp_d.get_final_weather_data(lat[-1], lon[-1], curr_date)
			wind_data=wind.get_data(lat[-1],lon[-1],curr_date)
			bft_scale=(wind_data['wind_speed_kts']/1.79)**(1/1.4565)
			wind_dir=wind_data['wind_direction_deg']
			weather_type.append(0)
			lat.append(lat[-1])
			lon.append(lon[-1])
			weather=Weather()
			weather.wind_force = bft_scale
			weather.wind_direction = wind_dir
			weather.air_temp=air_temp
			weather.sea_temp=sea_temp
			path_weather.append(weather)
			curr_date += timedelta(hours=24)

			# weather = requests.get(url).text
			# formated_weather = self.formatWeather(weather, quarter)
			# path_weather.append(formated_weather)

# 		rs = (grequests.get(u) for u in hosts)
# 		responses = grequests.map(rs)
# 		print "response lenght : ", len(responses)
# 		i = 0
# 		for response in responses:
# 			quarter = (startingQuarter + i)
# 			formated_weather = self.formatWeather(response.text, quarter, weather_type[i])
# # 			print "form.. weather",formatted_weather
# 			path_weather.append(formated_weather)
# 			i += 1
# 			# print response.text

# 		print 'done'
		# for i in range(len(lat)):
		# 	print "lat lon", lat[i], lon[i]
		return path_weather, curr_date,lat,lon

	def get_current_speed_direction_at(self, lat, lon, date):
		month = date.month
		# print "DEBUG >>>>>> ", month, lat, lon
		current_object = data_read.Reader(month, int(lat), int(lon));
		return current_object.get_data()

	def getWayPoints(self, speed):

		# ports = self.ports
		# total_distance
		distance_to_go = self.route[len(self.route)-1].distance
		way_pts = [{'lat' : self.route[0].lat, 'lon' :self.route[0].lon}]
		i = 1
		distance_current_port = self.route[0].distance
		while distance_to_go > 0:
			distance_to_go -= speed * 24 * 1852
			if(distance_to_go < 0):
				break
			lat, lon = self.getPointAtDistance(speed * 24 * 1852 * i + distance_current_port)
			way_pts.append({'lat' : lat, 'lon' : lon})
			i += 1
		way_pts.append({'lat' : self.route[len(self.route)-1].lat, 'lon' : self.route[len(self.route)-1].lon})
		print "------------------------"
		hours_taken = (i-1) * 24
		return way_pts, hours_taken


	def getPointAtDistance(self, metres):
		route = self.route
		if metres == 0:
			return route[0]
		if metres < 0:
			return null
		last_indx = len(route) - 1
		if route[last_indx].distance < 2:
			return null

		dist = 0
		olddist = 0

		i = 1
		while i < len(route) and dist < metres:
			olddist = dist
			dist += route[i].distance - route[i-1].distance
			i += 1

		if dist < metres:
			i = len(route)

		p1 = route[i-2]
		p2 = route[i-1]
		p1.lon=(p1.lon+360)%360
		p2.lon=(p2.lon+360)%360

		m = (metres - olddist)/(dist - olddist)

		lat = p1.lat + (p2.lat-p1.lat)*m
		lon = p1.lon + (p2.lon-p1.lon)*m
		if lon>180:
			# lon=lon-360
			lon=(lon-360)

		return [lat, lon]

	def formatWeather(self, weather, quarter, wt):
		json_weather = json.loads(weather)
		# print "------------",json_weather['data']['weather'][0]['hourly']
		try:
			hour_weather = json_weather['data']['weather'][0]['hourly']
		except Exception:
			weather_hourly = Weather()
			weather_hourly.wind_force = 100
			weather_hourly.sea_temp = 0
			weather_hourly.air_temp = 0
			print "error!!!!!!!!"
			return weather_hourly
		# print hour_weather[0]
		wind_speed = float(hour_weather[0]['windspeedMiles']) * 1.15
		wind_direction = float(hour_weather[0]['winddirDegree'])
		wind_force = math.pow( (wind_speed/1.79), 1/1.4565 )
		weather_hourly = Weather()
		weather_hourly.wind_force = wind_force
		weather_hourly.wind_direction=wind_direction
		try:
			weather_hourly.sea_temp = float(hour_weather[0]['waterTemp_C'])
		except:
			weather_hourly.sea_temp = float(hour_weather[0]['tempC'])
		weather_hourly.air_temp = float(hour_weather[0]['tempC'])
		return weather_hourly


def do_it(v_id):
	voyage = models.Voyage.objects.filter(id = v_id)[0]
	vp = WeatherPlan(voyage)
	vp.make_weather_table(12)
