import warnings
warnings.filterwarnings("ignore")

import numpy as np
import netCDF4
import pickle
from datetime import datetime, timedelta
import os
from netCDF4 import Dataset
import pickle
import math
from django.conf import settings

#wind speed in m/s

class Wave_Data_Historic:
	def __init__(self):
		my_dir=os.path.dirname(__file__)
		f = open(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/past_data_wave.p'),"rb")
		self.hind_data=pickle.load(f)
		self.get_wave_data(-3.859548, -9.806847, datetime.now() + timedelta(days = 11))

	def get_date_index(self,date):
		year = date.year
		base_date_str = '1/1/' + str(year)
		base_date = datetime.strptime(base_date_str, '%d/%m/%Y')
		date_index = int( (date - base_date).total_seconds() / (60.0 * 60.0 * 24.0) )

		t1 = 0
		t2 = 0
		for i in range(0, len(self.hind_data['time'])):
			if date_index < self.hind_data['time'][i]:
				t2 = i
				break
			t1 = i

		if t1 == 11: t2 = 11

		return t1, t2, date_index

	def get_lat_lon_index(self, latpt, lonpt):
		lons = self.hind_data['lons']
		lats = self.hind_data['lats']
		lons_non_negative = (lons + 360) % 360
		lonpt_non_negative = (lonpt + 360) % 360

		np_lons, np_lats = np.meshgrid(lons_non_negative, lats)
		
		pos_dist = (np_lats - latpt)**2 + (np_lons - lonpt_non_negative)**2
		minindex_flattened = pos_dist.argmin()
		lt_index, ln_index = np.unravel_index(minindex_flattened, np_lats.shape)
		return lt_index, ln_index

	def get_wave_data(self,lat,lon,date):
		t1, t2, date_index 	= 	self.get_date_index(date)
		
		lat_i, lon_i 	= 	self.get_lat_lon_index(lat, lon)

		w = [None, None]
		u = [None, None]
		v = [None, None]
		
		for i, t in enumerate([t1, t2]):
			w[i] = self.hind_data['w'][t, 0, lat_i, lon_i]
			u[i] = self.hind_data['u'][t, 0, lat_i, lon_i]
			v[i] = self.hind_data['v'][t, 0, lat_i, lon_i]

		if t1 == t2:
			wt1 = 0.5
			wt2 = 0.5
		else:
			dist1 = date_index - self.hind_data['time'][t1]
			dist2 = self.hind_data['time'][t2] - date_index
			wt1 = 1.0 * dist2 / (dist1 + dist2)
			wt2 = 1.0 * dist1 / (dist1 + dist2)
		
		
		
		""" 
		For winds, the u wind is parallel to the x axis. A positive u wind is from the west. 
		A negative u wind is from the east. The v wind runs parallel to the y axis. 
		A positive v wind is from the south, and a negative v wind is from the north.
		"""
		
		w = wt1 * w[0] + wt2 * w[1]
		u = wt1 * u[0] + wt2 * u[1]
		v = wt1 * v[0] + wt2 * v[1]

		wind_direction 	= 	np.degrees(np.arctan2(u,v)) + 180.0
		wind_direction 	= 	(wind_direction+360)%360.0
		wave_height		=	0.01972842 * np.power( (w * 1.94384), 1.5499358)
		wave_direction	=	wind_direction
		
		
		
		weather_data = {
			'wind_speed_kts' : w * 1.94384,
			'wind_direction_deg' : wind_direction,
			'wave_height_combined' :  wave_height * 1.2,
			'wave_height' : wave_height,
			'swell_height' : wave_height * 2.0,
			'wave_direction_deg' : wave_direction,
			'weather_type' : "historic",
			't1' : t1,
			't2' : t2,
			'w1' : wt1,
			'w2' : wt2,
			'fetched_lat' : self.hind_data['lats'][lat_i],
			'fetched_lon' : self.hind_data['lons'][lon_i],
		}

		return weather_data

def do_it():
	wv = Wave_Data_Historic()


