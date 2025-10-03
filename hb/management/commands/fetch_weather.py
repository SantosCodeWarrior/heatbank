from django.core.management.base import BaseCommand, CommandError
from etherm import getWeather as gw
from hb import models
class Command(BaseCommand):
	help = 'Fetch weather for any of the Voyage'

	def add_arguments(self,parser):
		parser.add_argument('voyage_id')
		parser.add_argument('--speed')
		parser.add_argument('--port_stay')

	def handle(self, *args,**options):
		voyage_id 	= 	options['voyage_id']
		speed     	= 	float(options['speed'])
		port_stay 	= 	int(options['port_stay'])
		voyage 	  	=	models.Voyage.objects.filter(id=voyage_id).first()
		vp			=	gw.WeatherPlan(voyage)
		status 		= 	vp.make_weather_table(speed,port_stay)
		# sst_file=os.path.join(settings.PYTH_DIR,'Data/WeatherData/Temp_Data/historical_air_temp.nc')
		# self.historic_data=Dataset(sst_file,mode='r')
		# print self.historic_data