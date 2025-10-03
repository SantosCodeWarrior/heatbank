import warnings
warnings.filterwarnings("ignore")

import os
import numpy as np
from datetime import datetime, timedelta
import pickle
import pprint
from django.conf import settings
# CURRENT SOURCE : 

class Wave_Data_16day:
	def __init__(self):
		my_dir = os.path.dirname(__file__)
		self.pickle_data = pickle.load(open(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/forecast_wave_16day.p')))
		self.lats = self.pickle_data['lats']
		self.times = self.pickle_data['times']
		self.lons = self.pickle_data['lons']
		self.data = self.pickle_data['data']
		# print self.times

	def get_date_index(self, date_value):
		base_date = datetime.strptime('Jan 01 0001', '%b %d %Y')
		days = (date_value - base_date).total_seconds() / 60.0 / 60.0 / 24.0
		return (days + 2)

	def get_wave_data(self, latpt, lonpt, date_value):

		date_index = self.get_date_index(date_value)
		time_dist = np.abs(self.times - date_index)
		closest_time_index = time_dist.argmin()

		# print "date_index", date_index
		# print "closest_time_index", closest_time_index
		# print "Closest Time", self.times[closest_time_index]

		base_date = datetime.strptime('Jan 01 0001', '%b %d %Y')
		fetched_date = base_date + timedelta(days = self.times[closest_time_index] - 2)
		# print "fetched_date 16 day", fetched_date

		lons = self.lons
		lats = self.lats
		lons_non_negative = (lons + 360) % 360
		lonpt_non_negative = (lonpt + 360) % 360
		np_lons, np_lats = np.meshgrid(lons_non_negative, lats)
		pos_dist = (np_lats - latpt)**2 + (np_lons - lonpt_non_negative)**2
		minindex_flattened = pos_dist.argmin()
		lt_index, ln_index = np.unravel_index(minindex_flattened, np_lats.shape)
		
		
		# print "LAT", lats[lt_index]
		# print "LON", lons[ln_index]

		""" 
		For winds, the u wind is parallel to the x axis. A positive u wind is from the west. 
		A negative u wind is from the east. The v wind runs parallel to the y axis. 
		A positive v wind is from the south, and a negative v wind is from the north.
		"""

		wind_speed_ms = self.data['wind_speed'][closest_time_index, lt_index, ln_index]
		wind_u = self.data['wind_u'][closest_time_index, lt_index, ln_index]
		wind_v = self.data['wind_v'][closest_time_index, lt_index, ln_index]
		
		wave_height = 0.01972842 * np.power( (wind_speed_ms * 1.94384), 1.5499358)

		wind_direction_deg = (180.0 +  np.degrees( np.arctan2(wind_u , wind_v) )) % 360.0

		weather = {
			'wind_speed_kts' : wind_speed_ms * 1.94384,
			'wind_direction_deg' : (wind_direction_deg) % 360,
			'wave_height_combined' : wave_height * 1.2,
			'wave_height' : wave_height,
			'swell_height' : wave_height * 2.0,
			'wave_direction_deg' : (wind_direction_deg) % 360,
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

		base_date = datetime.strptime('Jan 01 0001', '%b %d %Y')
		fetched_date = base_date + timedelta(days = self.times[closest_time_index] - 2)

		plt.title(attribute + " " + str(fetched_date))

		plt.show()

def do_it():
	wd = Wave_Data_16day()
	# print wd.get_date_index(datetime.now())
	# print "Current Date", str(datetime.now())
	# pprint.pprint(wd.get_wave_data(30, 180, datetime.now() + timedelta(days = 1) ))	
	wd.visualise('wind_speed', datetime.now())

# sc = Surface_Currents()	
# weather_date = datetime.strptime('Apr 02 2016', '%b %d %Y')
	
