import warnings
warnings.filterwarnings("ignore")

import os
import numpy as np
from datetime import datetime, timedelta
import pickle
import pprint
import wave_netcdf_16day, wave_netcdf_historic
from django.conf import settings
import math
# CURRENT SOURCE : 

class Wave_Data:
	def __init__(self):
		my_dir = os.path.dirname(__file__)
		self.pickle_data = pickle.load(open(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/forecast_wave.p')))
		self.wave_16day = wave_netcdf_16day.Wave_Data_16day()
		self.wave_historic = wave_netcdf_historic.Wave_Data_Historic()
		self.lats = self.pickle_data['lats']
		self.times = self.pickle_data['times']
		self.lons = self.pickle_data['lons']
		self.data = self.pickle_data['data']
		
	def get_date_index(self, date_value):
		base_date = datetime.strptime('Jan 01 0001', '%b %d %Y')
		days = (date_value - base_date).total_seconds() / 60.0 / 60.0 / 24.0
		return (days + 2)

	def get_wave_data(self, latpt, lonpt, date_value):
		date_value = date_value.replace(tzinfo = None)
		date_index = self.get_date_index(date_value)
		if date_index > self.times[-1] and date_value < (datetime.now() + timedelta(days = 18)):
			# print "************************* FETCHING 16 day forecast ************************* "
			return self.wave_16day.get_wave_data(latpt, lonpt, date_value)
		elif date_index > self.times[-1]:
			# print "*************************  FETCHING historic forecast ************************* "
			return self.wave_historic.get_wave_data(latpt, lonpt, date_value)

		# print "*************************  FETCHING 8 day forecast ************************* "
		time_dist = np.abs(self.times - date_index)
		closest_time_index = time_dist.argmin()

		base_date = datetime.strptime('Jan 01 0001', '%b %d %Y')
		fetched_date = base_date + timedelta(days = self.times[closest_time_index] - 2)
		lons = self.lons
		lats = self.lats
		lons_non_negative = (lons + 360) % 360
		lonpt_non_negative = (lonpt + 360) % 360
		np_lons, np_lats = np.meshgrid(lons_non_negative, lats)
		pos_dist = (np_lats - latpt)**2 + (np_lons - lonpt_non_negative)**2
		minindex_flattened = pos_dist.argmin()
		lt_index, ln_index = np.unravel_index(minindex_flattened, np_lats.shape)
		
		wind_speed_ms = self.data['windsfc'][closest_time_index, lt_index, ln_index]
		wind_direction_deg = self.data['wdirsfc'][closest_time_index, lt_index, ln_index]
		wave_height_combined = self.data['htsgwsfc'][closest_time_index, lt_index, ln_index]
		wave_direction_deg = self.data['wvdirsfc'][closest_time_index, lt_index, ln_index]
		wave_height = ((wave_height_combined**2)/5)**0.5
		if math.isnan(wind_speed_ms):
			return self.wave_16day.get_wave_data(latpt, lonpt, date_value)
		weather = {
			'wind_speed_kts' : wind_speed_ms * 1.94384,
			'wind_direction_deg' : (wind_direction_deg) % 360,
			'wave_height_combined' : wave_height_combined,
			'wave_height' : wave_height,
			'swell_height' : 2.0 * wave_height,
			'wave_direction_deg' : (wave_direction_deg) % 360,
			'fetched_date' : fetched_date,
			'fetched_lat' : lats[lt_index],
			'fetched_lon' : lons[ln_index]
		}

		return weather

	def visualise(self, attribute, date_value):
		from mpl_toolkits.basemap import Basemap
		import matplotlib.pyplot as plt
		import numpy as np

		lon = self.lons
		lat = self.lats
		
		date_value = date_value.replace(tzinfo = None)
		date_index = self.get_date_index(date_value)
		time_dist = np.abs(self.times - date_index)
		closest_time_index = time_dist.argmin()

		m=Basemap(projection='mill',lat_ts=10,llcrnrlon=lon.min(), \
  urcrnrlon=lon.max(),llcrnrlat=lat.min(),urcrnrlat=lat.max(), \
  resolution='c')

		x, y = m(*np.meshgrid(lon, lat))

		data = self.data[attribute][closest_time_index,:,:]
		cs = m.pcolormesh(x,y,data,shading='flat',cmap=plt.cm.jet)
		m.drawcoastlines()
		m.fillcontinents()
		m.drawmapboundary()

		plt.show()

def do_it():
	wd = Wave_Data()
	#yahan  lat lon aur dat daalo..
	#format? date uyahi rehmne do
	pprint.pprint(wd.get_wave_data(6.15 , 87.60, datetime.now()))
	#chalo isse..
	wd.visualise('windsfc', datetime.now())
