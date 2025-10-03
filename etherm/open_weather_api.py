# importing the requests library 
import requests 
from datetime import datetime,timedelta
import json

#accept date in format YYYY-MM-DD HH:mm , lat : -90 to 90, lon: -180 to 360
def get_weather_from_open_port(weather_date,lat,lon):
	# api-endpoint 
	#print '=======',required_data
	URL = "https://weather.openportguide.org/cgi-bin/weather_json.pl/weather.txt"
	# defining a params dict for the parameters to be sent to the API 
	PARAMS = {"var":"json_meteogram","lat":lat,"lon":lon,"unit":"metric","duration":81}
	# sending get request and saving the response as response object 
	r = requests.get(url = URL, params = PARAMS) 
	# extracting data in json format	
	data = r.json()
	start_date  = data["meta_data"]["datetime_forecast_start"]
	# start_date = "2019-12-31 06:00 UTC"
	weather_date = datetime.strptime(weather_date,"%Y-%m-%d %H:%M")
	#converted string date into python datetime object
	start_date  = datetime.strptime(start_date,"%Y-%m-%d %H:%M UTC")
	if weather_date<start_date:
		return None
	hours_gap = ((weather_date-start_date).total_seconds())/3600.0
	#print hours_gap
	hour_index = int(hours_gap/3)*3
	req_index = int(hour_index/3)
	if req_index > 80:
		req_index = 80
	# extract data 
	required_data = {}
	required_data["fetch_date"] = {"value":(start_date+timedelta(hours=3*req_index)).isoformat(),"unit":"UTC"}
	total_precipitation=0
	for key,value in data["data"].items():
		required_data[key]={"value":value[key+"_value"][req_index],"unit":value[key+"_unit"]}		
		# if required_data[key]['unit']=='Bft':
		# 	if required_data[key]['value']: 
		# 		total_precipitation+=required_data[key]['value']
	# print '=====',total_precipitation,'=-',voyage
		#print '===========',required_data[key]
	return json.dumps(required_data)
# print get_weather_from_open_port("2020-01-01 13:00",1.206,103.6)