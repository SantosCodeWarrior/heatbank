import warnings
warnings.filterwarnings("ignore")

import os
import numpy as np
from datetime import datetime, timedelta
import h5py
import pprint
import Wave_Data_7_day,Wind_16_day,Wind_historic
from django.conf import settings
import math

class Fetch_weather:
	def __init__(self):
		self.wave_7_day=Wave_Data_7_day.Wave_Data_7_day()
		self.wind_16_day=Wind_16_day.Wind_16_day()
		self.wind_historic=Wind_historic.Wind_historic()

	def get_data(self, latpt, lonpt, date_value):
		date_value=date_value.replace(tzinfo = None)
		date_aft_7=datetime.now()+timedelta(days=7)
		date_aft_16=datetime.now()+timedelta(days=16)

		if date_value <= date_aft_7:
			weather=self.wave_7_day.get_data(latpt,lonpt,date_value)
			if math.isnan(weather['wind_speed_kts']):
				weather=self.wind_16_day.get_data(latpt,lonpt,date_value)

		elif date_value > date_aft_7 and date_value <= date_aft_16:
			weather=self.wind_16_day.get_data(latpt,lonpt,date_value)
		else:
			weather=self.wind_historic.get_data(latpt,lonpt,date_value)
		
		return weather

	def get_first_date(self):
		self.forecast_wave_time=self.wave_7_day.data['times'][0]
		self.forecast_wave16_time=self.wind_16_day.data['times'][0]
		base_date = datetime.strptime('Jan 01 0001', '%b %d %Y')
		wave_days=self.forecast_wave_time
		wave16_days=self.forecast_wave16_time
		print "+++++++++++++++++",wave_days,wave16_days
		wave_date=base_date + timedelta(days=wave_days - 2)
		wave16_date=base_date + timedelta(days=wave16_days - 2)

		weather_dates={
			'wave_date_3day'	:	wave_date,
			'wave_date_16day'	:	wave16_date,

		}
		return weather_dates

def do_it():
	wd = Fetch_weather()
	check_date = datetime.now() + timedelta(days = 20)
	pprint.pprint( wd.get_data(-48.11, 172.88,check_date) )