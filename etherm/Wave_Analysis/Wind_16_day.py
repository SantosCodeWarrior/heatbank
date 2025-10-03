import warnings
warnings.filterwarnings("ignore")

import os
import numpy as np
from datetime import datetime, timedelta
import h5py
import pprint
from django.conf import settings
import pickle

class Wind_16_day:
	def __init__(self):
		# data_file = open(os.path.join(settings.PYTH_DIR,'Data/WeatherDatav2/{}.p'.format("wind_16_day")))
		# self.data = pickle.load(data_file)
		# data_file.close()
		if os.path.exists(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/{}.hdf5'.format("wind_16_day"))):
			h = h5py.File(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/{}.hdf5'.format("wind_16_day")))
		else:
			h = h5py.File(os.path.join(settings.PYTH_DIR,'Data/WeatherDatav2/{}.hdf5'.format("wind_16_day")))
		# h = h5py.File(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/{}.hdf5'.format("wind_16_day")))
		self.data = {}
		for ds in h.iteritems():
			self.data[ds[0]] = np.array(ds[1])

	def get_date_index(self, date_value):
		base_date = datetime.strptime('Jan 01 0001', '%b %d %Y')
		days = (date_value - base_date).total_seconds() / 60.0 / 60.0 / 24.0
		return (days + 2)


	def get_data(self, latpt, lonpt, date_value):
		date_index = self.get_date_index(date_value)
		time_dist = np.abs(self.data['times'] - date_index)
		closest_time_index = time_dist.argmin()
		base_date = datetime.strptime('Jan 01 0001', '%b %d %Y')
		fetched_date = base_date + timedelta(days = self.data['times'][closest_time_index] - 2)

		lons = self.data['lons']
		lats = self.data['lats']
		lons_non_negative = (lons + 360) % 360
		lonpt_non_negative = (lonpt + 360) % 360
		np_lons, np_lats = np.meshgrid(lons_non_negative, lats)
		pos_dist = (np_lats - latpt)**2 + (np_lons - lonpt_non_negative)**2
		minindex_flattened = pos_dist.argmin()
		lt_index, ln_index = np.unravel_index(minindex_flattened, np_lats.shape)

		"""
		For winds, the u wind is parallel to the x axis. A positive u wind is from the west.
		A negative u wind is from the east. The v wind runs parallel to the y axis.
		A positive v wind is from the south, and a negative v wind is from the north.
		"""
		meta_data = {
			'weather_type' : "forecast_16days",
			'swell_height' : "estimated",
			'wave_height' : "estimated",
			'wave_height_combined' : "estimated",
			'fetched_date' : fetched_date,
			'fetched_lat' : lats[lt_index],
			'fetched_lon' : lons[ln_index],
		}

		wind_speed_ms = self.data['wind_speed'][closest_time_index, lt_index, ln_index]
		wind_u = self.data['wind_u'][closest_time_index, lt_index, ln_index]
		wind_v = self.data['wind_v'][closest_time_index, lt_index, ln_index]
		wind_speed_kts=wind_speed_ms*1.94384

		# wave_height = wind_speed_kts*0.0487910857414+0.5917798244 # constant derived from linear regression
		# swell_height=wind_speed_kts*0.0845068597247+0.92896798352586307	# constant derived from linear regression

		wave_height_combined = 0.02355785 * (wind_speed_kts ** 1.55630254)
		wave_height = ((wave_height_combined ** 2)/5.0) ** 0.5
		swell_height = 2.0 * wave_height

		wind_direction_deg = (180.0 +  np.degrees( np.arctan2(wind_u , wind_v) )) % 360.0

		weather = {
			'wind_speed_kts' : wind_speed_kts,
			'wind_direction_deg' : wind_direction_deg,
			'wave_height_combined' : wave_height_combined,
			'wave_height_combined_dir' : wind_direction_deg,
			'wave_height' : wave_height,
			'swell_height' : swell_height,
			'swell_direction':wind_direction_deg,
			'wave_direction_deg' : wind_direction_deg,
			'meta_data' : meta_data
		}

		return weather

	def visualise(self, attribute, date_value):
		from mpl_toolkits.basemap import Basemap
		import matplotlib.pyplot as plt
		import numpy as np

		lon = self.data['lons']
		lat = self.data['lats']

		date_value = date_value.replace(tzinfo = None)
		date_index = self.get_date_index(date_value)
		time_dist = np.abs(self.data['times'] - date_index)
		closest_time_index = time_dist.argmin()

		m=Basemap(projection='mill',lat_ts=10,llcrnrlon=lon.min(), \
  urcrnrlon=lon.max(),llcrnrlat=lat.min(),urcrnrlat=lat.max(), \
  resolution='c')

		x, y = m(*np.meshgrid(lon, lat))

		data = self.data[attribute][closest_time_index,:,:]
		cs = m.pcolormesh(x,y,data,shading='flat',cmap=plt.cm.jet)
		m.drawcoastlines()
		# m.fillcontinents()
		m.drawmapboundary()

		base_date = datetime.strptime('Jan 01 0001', '%b %d %Y')
		fetched_date = base_date + timedelta(days = self.data['times'][closest_time_index] - 2)

		plt.title(attribute + " " + str(fetched_date))

		plt.show()

def do_it():
	wd = Wind_16_day()
	check_date = datetime.strptime('Jun 22 2017 12:00', '%b %d %Y %H:%M')
	# print wd.get_date_index(check_date)
	print '------------------------------ wind 16 day'
	pprint.pprint(wd.get_data(-88.747337, 38.687842, check_date))
	# wd.visualise('wind_speed',check_date)