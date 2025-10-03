import warnings
warnings.filterwarnings("ignore")

import os
from netCDF4 import Dataset
import numpy as np
import pickle
from datetime import datetime, timedelta
import urllib
import gzip
from django.conf import settings
import h5py

class Weather_data:
	"""docstring for Weather_data"""
	def __init__(self):

		if os.path.exists(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/{}.hdf5'.format("wind_16_day"))):
			h = h5py.File(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/{}.hdf5'.format("wind_16_day")))
		else:
			h = h5py.File(os.path.join(settings.PYTH_DIR,'Data/WeatherDatav2/{}.hdf5'.format("wind_16_day")))

		#print('------------',settings.PYTH_DIR)

		self.data = {}
		for ds in h.iteritems():
			self.data[ds[0]] = np.array(ds[1])
		#print datetime.strptime('Jan 01 0001','%b %d %Y')+timedelta(days=min(self.data['times']))
		# self.pickle_data=pickle.load(open(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/forecast_wave_16day.p')))
		# # pickle.load(open(os.path.join(settings.PYTH_DIR,'Data/WeatherData/WaveData/forecast_wave.p')))
		# self.lats = self.pickle_data['lats']
		# self.times = self.pickle_data['times']
		# self.lons = self.pickle_data['lons']
		# self.data = self.pickle_data['data']
		sst_file=os.path.join(settings.PYTH_DIR,'Data/WeatherData/Temp_Data/historical_air_temp.nc')
		self.historic_data=Dataset(sst_file,mode='r')
		self.lons = self.historic_data['longitude'][:]
		self.lats = self.historic_data['latitude'][:]
		self.dates = self.historic_data['time'][:]

		at_file=os.path.join(settings.PYTH_DIR,'Data/WeatherData/Temp_Data/sst.nc')
		self.historic_sea_data=Dataset(at_file,mode='r')
		# print max(self.historic_air_data.variables['lon'][:])
		# print "%.2f" % min(self.historic_air_data.variables['lon'][:])
		# print "%.2f" % max(self.historic_air_data.variables['lon'][:])
		# print "%.2f" % min(self.historic_air_data.variables['time'][:])
		# print "%.2f" % max(self.historic_air_data.variables['time'][:])
		# print "min", min(self.historic_air_data.variables['air'][:])
		# print "max", max(self.historic_air_data.variables['air'][:])


	def get_date_index_forecast(self, date_value):
		base_date=datetime.strptime('Jan 01 0001','%b %d %Y')
		days=(date_value-base_date).days
		# print '----',days
		return days

	def get_date_index_historic(self, date_value):
		base_date=datetime.strptime('Jan 01 1970','%b %d %Y')
		seconds=(date_value-base_date).total_seconds()
		print "airrrrrrrrrrrrrrrrr",seconds
		return seconds

	def get_date_index_historic_sea(self, date_value):
		base_date=datetime.strptime('Dec 31 1989','%b %d %Y')
		days=(date_value-base_date).days
		print "Seaaaaaaaaaaaaaa",days*24
		return days*24

	def get_final_weather_data(self,latpt,lonpt,date_value):
		date_value=date_value.replace(tzinfo=None)
		sd_forecast=self.data
		sd_historic=self.historic_data
		# sd_historic_air=self.historic_air_data

		date_index=self.get_date_index_forecast(date_value)
		date_current=sd_forecast['times'][:]
		max_date = datetime.strptime('Jan 01 0001','%b %d %Y')+timedelta(days=max(date_current))
		min_date = datetime.strptime('Jan 01 0001','%b %d %Y')+timedelta(days=min(date_current))
		print max_date,min_date


		date_value = date_value.replace(year = 2016)
		date_index_sea = self.get_date_index_historic_sea(date_value)
		date_index_air = self.get_date_index_historic(date_value)
		sd_file_sea = self.historic_sea_data
		if date_index > max(date_current) or date_index < min(date_current):
			sd_file = sd_historic
			print "date_value_historic",date_value
			# print "***********************air",date_index_air,"sea",date_index_sea
			air_temp = self.get_data_indexes('latitude','longitude','time',date_index_air,sd_file,'tmpsfc',latpt,lonpt)
			sea_temp = self.get_data_indexes('lat','lon','time',date_index_sea,sd_file_sea,'sst',latpt,lonpt)
			print "sea_temp: %.1f" % sea_temp,"air_temp: %.1f" % float(air_temp-273.0)
			sea_temp=sea_temp
			air_temp = air_temp-273.0
		else:
			sd_file=sd_forecast
			lons=sd_file['lons'][:]
			lats=sd_file['lats'][:]
			dates=sd_file['times'][:]
			print "date_value_forecast",date_value
			# print "\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\"

			lons_non_negative=(lons+360)%360
			lonpt_non_negative=(lonpt+360)%360

			np_lons, np_lats=np.meshgrid(lons_non_negative,lats)

			pos_dist=(np_lats-latpt)**2 + (np_lons-lonpt_non_negative)**2
			time_dist=np.abs(dates-date_index)

			closest_time_index=time_dist.argmin()

			minindex_flattened=pos_dist.argmin()
			lt_index, ln_index=np.unravel_index(minindex_flattened, np_lats.shape)

			base_date=datetime.strptime('Jan 01 0001','%b %d %Y')
			# print "forecasttttttttttttt",date_index,"--------",date_index_sea

			sea_temp=self.get_data_indexes('lat','lon','time',date_index_sea,sd_file_sea,'sst',latpt,lonpt)
			print "============",closest_time_index
			air_temp=self.data['sea_temp'][closest_time_index,lt_index,ln_index]
			# air_temp=self.data['air_temp'][closest_time_index,lt_index,ln_index]
			# air_temp=self.data['air_temp'][closest_time_index,lt_index,ln_index]
			# test_temp=self.data['test_temp'][closest_time_index,lt_index,ln_index]
			# max_temp=self.data['max_temp'][closest_time_index,lt_index,ln_index]
			# min_temp=self.data['min_temp'][closest_time_index,lt_index,ln_index]
			# air_temp=(max_temp+min_temp)/2
			# sea_temp=sea_temp
			air_temp=air_temp-273.0
			print "sea_temp_forecast",sea_temp,"air_temp_forecast",air_temp
		return air_temp,sea_temp
			# print "sea_temp: %.1f" % float(sea_temp-273.0),"air_temp: %.1f",float(air_temp-273)
	def get_data_indexes(self,lat_var,lon_var,time_var,date_index,file_name,value_var,latpt,lonpt):
		lats=file_name.variables[lat_var][:]
		lons=file_name.variables[lon_var][:]
		dates=file_name.variables[time_var][:]

		lons_non_negative=(lons+360)%360
		lonpt_non_negative=(lonpt+360)%360

		np_lons, np_lats=np.meshgrid(lons_non_negative,lats)

		pos_dist=(np_lats-latpt)**2 + (np_lons-lonpt_non_negative)**2
		time_dist=np.abs(dates-date_index)

		closest_time_index=time_dist.argmin()

		minindex_flattened=pos_dist.argmin()
		lt_index,ln_index=np.unravel_index(minindex_flattened, np_lats.shape)
		value=file_name.variables[value_var][closest_time_index,lt_index,ln_index]
		return value


def do_it():
	wd=Weather_data()
	print datetime.now() + timedelta(days = 5)
	print wd.get_final_weather_data(53.5,0.4, datetime.now() + timedelta(days = 1) )

