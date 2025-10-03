import warnings
warnings.filterwarnings("ignore")

import os
import numpy as np
from datetime import datetime, timedelta
import h5py
import pprint
from django.conf import settings
import pickle
import math

class Wave_Data_7_day:
	def __init__(self):
		variables_to_fetch = ['windsfc', 'wdirsfc', 'htsgwsfc', 'dirpwsfc', 'perpwsfc',
		'swell_1', 'swdir_1' , 'wvhgtsfc', 'wvdirsfc']
		# self.data = None
		# for vr in variables_to_fetch:
		# 	print "Loading", vr
		# 	file_name = "wave_7_day" + "_" + vr
		# 	data_file = open(os.path.join(settings.PYTH_DIR,'Data/WeatherDatav2/{}.p'.format(file_name)))
		# 	if not self.data:
		# 		self.data = pickle.load(data_file)
		# 	else:
		# 		self.data[vr] = pickle.load(data_file)[vr]
		# 	self.data[vr][self.data[vr] > 10000] = float('NaN')
		# 	data_file.close()

		# # self.data = pickle.loads(data_file)
		# # data_file.close()
		if os.path.exists(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/{}.hdf5'.format("wave_7_day_set1"))):
			h = h5py.File(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/{}.hdf5'.format("wave_7_day_set1")))
		else:
			h = h5py.File(os.path.join(settings.PYTH_DIR,'Data/WeatherDatav2/{}.hdf5'.format("wave_7_day_set1")))

		self.data = {}
		for ds in h.iteritems():
			self.data[ds[0]] = np.array(ds[1])
			if ds[0] in variables_to_fetch:
				self.data[ds[0]][self.data[ds[0]] > 10000] = float('NaN')

		if os.path.exists(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/{}.hdf5'.format("wave_7_day_set2"))):
			h = h5py.File(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/{}.hdf5'.format("wave_7_day_set2")))
		else:
			h = h5py.File(os.path.join(settings.PYTH_DIR,'Data/WeatherDatav2/{}.hdf5'.format("wave_7_day_set2")))
		for ds in h.iteritems():
			self.data[ds[0]] = np.array(ds[1])
			if ds[0] in variables_to_fetch:
				self.data[ds[0]][self.data[ds[0]] > 10000] = float('NaN')


		if os.path.exists(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/{}.hdf5'.format("wave_7_day_set3"))):
			h = h5py.File(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/{}.hdf5'.format("wave_7_day_set3")))
		else:
			h = h5py.File(os.path.join(settings.PYTH_DIR,'Data/WeatherDatav2/{}.hdf5'.format("wave_7_day_set3")))
		for ds in h.iteritems():
			self.data[ds[0]] = np.array(ds[1])
			if ds[0] in variables_to_fetch:
				self.data[ds[0]][self.data[ds[0]] > 10000] = float('NaN')

		for key in self.data:
			print "KEYS", key, len(self.data[key])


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

		# windsfc = self.data['windsfc'][closest_time_index, lt_index, ln_index]
		meta_data = {
			'weather_type' : "forecast_7days",
			'swell_height' : "actual",
			'wave_height' : "actual",
			'wave_height_combined' : "actual",
			'fetched_date' : fetched_date,
			'fetched_lat' : lats[lt_index],
			'fetched_lon' : lons[ln_index],
		}

		wind_speed_ms = self.data['windsfc'][closest_time_index, lt_index, ln_index]
		wind_direction_deg=self.data['wdirsfc'][closest_time_index, lt_index, ln_index]
		wave_height_combined=self.data['htsgwsfc'][closest_time_index, lt_index, ln_index]
		wave_height_combined_dir=self.data['dirpwsfc'][closest_time_index, lt_index, ln_index]

		# CHANGE THIS
		wave_combined_period = self.data['perpwsfc'][closest_time_index, lt_index, ln_index]

		wave_height=self.data['wvhgtsfc'][closest_time_index, lt_index, ln_index]
		wave_direction_deg=self.data['wvdirsfc'][closest_time_index, lt_index, ln_index]
		swell_height=self.data['swell_1'][closest_time_index, lt_index, ln_index]
		swell_direction=self.data['swdir_1'][closest_time_index, lt_index, ln_index]
		wind_speed_kts=wind_speed_ms*1.94384

		if (math.isnan(wave_height) or wave_height <= 0.001) and not(math.isnan(swell_height)):
			wave_height = (wave_height_combined ** 2 - swell_height ** 2)**0.5
			wave_direction_deg = wave_height_combined_dir
			meta_data["wave_height"] = "estimated"

		elif (math.isnan(swell_height) or swell_height <= 0.001) and not(math.isnan(wave_height)):
			swell_height = (wave_height_combined ** 2 - wave_height ** 2)**0.5
			swell_direction = wave_height_combined_dir
			meta_data["swell_height"] = "estimated"

		elif math.isnan(swell_height) and math.isnan(wave_height):
			wave_height = ((wave_height_combined ** 2)/5.0)**0.5
			swell_height = 2.0 * wave_height
			swell_direction = wave_height_combined_dir
			wave_direction_deg = wave_height_combined_dir
			meta_data["wave_height"] = "estimated"
			meta_data["swell_height"] = "estimated"


		# if (wave_height > 1000 and swell_height < 1000) and wave_height_combined < 1000:
		# 	print "1"
		# 	wave_height = (wave_height_combined ** 2 - swell_height ** 2)**0.5
		# 	wave_direction_deg = wave_height_combined_dir
		# 	meta_data["wave_height"] = "estimated"

		# elif (swell_height > 1000 and wave_height < 1000) and wave_height_combined < 1000:
		# 	print "2"
		# 	swell_height = (wave_height_combined ** 2 - wave_height ** 2)**0.5
		# 	swell_direction = wave_height_combined_dir
		# 	meta_data["swell_height"] = "estimated"

		# elif (swell_height > 1000 and wave_height > 1000) and wave_height_combined < 1000:
		# 	print "3"
		# 	wave_height = ((wave_height_combined ** 2)/5.0)**0.5
		# 	swell_height = 2 * wave_height
		# 	swell_direction = wave_height_combined_dir
		# 	wave_direction_deg = wave_height_combined_dir
		# 	meta_data["wave_height"] = "estimated"
		# 	meta_data["swell_height"] = "estimated"

		# elif (swell_height > 1000 and wave_height > 1000 and wave_height_combined > 1000):
		# 	wave_height = float('NaN')
		# 	swell_height = float('NaN')
		# 	wave_height_combined = float('NaN')
		# 	wave_direction_deg = float('NaN')
		# 	swell_direction_deg = float('NaN')
		# 	wave_height_combined_dir = float('NaN')


		weather = {
			'wind_speed_kts' : wind_speed_kts,
			'wind_direction_deg' : (wind_direction_deg) % 360,
			'wave_combined_period' : wave_combined_period,
			'wave_height_combined' : wave_height_combined,
			'wave_height_combined_dir' : wave_height_combined_dir,
			'wave_height' : wave_height,
			'swell_height' : swell_height,
			'swell_direction':(swell_direction) % 360,
			'wave_direction_deg' : (wave_direction_deg) % 360,
			'meta_data' : meta_data
		}

		# invalid_keys = ['meta_data']
		# for key in weather:
		# 	if (key not in invalid_keys) and weather[key] > 999999:
		# 		weather[key] = float('NaN')
		# pprint.pprint(weather)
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
		# print data > 10000
		# data[data > 10000] = 0.0
		# print sum()
		cs = m.pcolormesh(x,y,data,shading='flat',cmap=plt.cm.jet)
		m.drawcoastlines()
		m.fillcontinents()
		m.drawmapboundary()

		base_date = datetime.strptime('Jan 01 0001', '%b %d %Y')
		fetched_date = base_date + timedelta(days = self.data['times'][closest_time_index] - 2)

		plt.title(attribute + " " + str(fetched_date))

		plt.show()



	def get_date_index(self, date_value):
		base_date = datetime.strptime('Jan 01 0001', '%b %d %Y')
		days = (date_value - base_date).total_seconds() / 60.0 / 60.0 / 24.0
		return (days + 2)

def do_it():
	wd = Wave_Data_7_day()
	# check_date = datetime.strptime('Jun 22 2017 12:00', '%b %d %Y %H:%M')
	check_date = datetime.now()
	# print wd.get_date_index(check_date2
	pprint.pprint(wd.get_data(36.042765, 17.907288, check_date))
	pprint.pprint(wd.get_data(2.810938, 73.046247, check_date))

	# wd.visualise('windsfc', check_date)
	# wd.visualise('swdir_1', check_date)

