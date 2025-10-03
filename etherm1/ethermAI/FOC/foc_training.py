from hb import models
from datetime import date, timedelta
from etherm.ethermAI import helper
import json
import matplotlib.pyplot as plt
import pprint 
import numpy as np
from sklearn.preprocessing import OneHotEncoder
from sklearn.feature_extraction import DictVectorizer
from sklearn.ensemble import RandomForestRegressor
import random
from sklearn.externals import joblib
import math
from scipy.optimize import curve_fit
from matplotlib import pyplot as plt
import etherm.views.views_manual_etherm as vme

def func(x,a,b):
	return a+(b*x)

def training_data():
	f=open('MLTraining/foc_training_data_update.json')
	daily_data=json.loads(f.read())
	grade_focs=[]
	grade_heat_loss_arr=[]
	grade_amb_temp=[]
	grade_ms_d_temp_arr=[]
	tank_focs=[]
	tank_heat_loss_arr=[]
	tank_amb_temp=[]
	tank_ms_d_temp_arr=[]
	grade_focs,grade_heat_loss_arr,grade_amb_temp,grade_ms_d_temp_arr,total=get_grade_wise_data(daily_data)
	#tank_focs,tank_heat_loss_arr,tank_amb_temp,tank_ms_d_temp_arr,total=get_tank_wise_data(daily_data)
	print len(total)
	params=curve_fit(func,total,grade_focs)
	print params[0]
	# z=np.polyfit(total,grade_focs,1)
	# p=np.poly1d(z)
	# print p
	plt.plot(total,grade_focs,'ro')
	plt.show()
	

def get_tank_wise_data(daily_data):
	focs=[]
	ms_d_temp_arr=[]
	heat_loss_arr=[]
	amb_temp_arr=[]
	now_array=[]
	temp_drop_arr=[]
	temp_drop=0.0
	i=1
	for d in daily_data:
		temp_drop=0.0
		voyage = models.Voyage.objects.filter(id = d['voyage_id'])
		for v in voyage:
				dht_head=models.DHT_head.objects.filter(voyage_id=v.id)
				for dt in dht_head:
					dht_tanks=models.DHT_tank_wise.objects.filter(dht_head_id=dt.id)
		pprint.pprint(d['tank_wise'])
		for tk in d['tank_wise']:
			ms_d_temp=0
			heat_loss=0
			now_loss=0
			for tank in dht_tanks:
				#print tank.tank_id
				if tank.id==tk['id']:
					print "-----------------------",tk['id']
					temp_drop=vme.simulate_temp_drop(tank,dht_tanks)	
					if temp_drop:
						heat_loss+=tk['quantity']*tk['specific_gravity']* temp_drop
			#print "hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh"


						
			ms_d_temp+=tk['quantity']*tk['specific_gravity']*(tk['avg_temp']-tk['prev_avg_temp'])
				
			now_loss+=ms_d_temp+heat_loss
		if ms_d_temp<0:
			continue
		amb_temp=(d['air_temp']+d['sea_temp'])/2
		focs.append(d['foc'])
		heat_loss_arr.append(heat_loss)
		amb_temp_arr.append(amb_temp)
		ms_d_temp_arr.append(ms_d_temp)
		now_array.append(now_loss)
				#i+=1
		# voy_arr.append(d['voyage_id'])
		#print heat_loss_arr
	return focs,heat_loss_arr,amb_temp_arr,ms_d_temp_arr,now_array


def get_grade_wise_data(daily_data):
	focs=[]
	ms_d_temp_arr=[]
	heat_loss_arr=[]
	amb_temp_arr=[]
	voy_arr=[]
	now_array=[]
	for d in daily_data:
		temp_drop=0.0
		voyage = models.Voyage.objects.filter(id = d['voyage_id']).first()
		# for v in voyage:
		# dht_head=models.DHT_head.objects.filter(voyage_id=v.id)
		# for dt in dht_head:
		# 	dht_tanks=models.DHT_tank_wise.objects.filter(dht_head_id=dt.id)
		#pprint.pprint(d['day_gradewise_detail'])
		for gd in d['day_gradewise_detail']:
			ms_d_temp=0	# print d['foc']
			heat_loss=0	
			now_loss=0
			grd={}
			for tk in d['tank_wise']:
				dht_tank=models.DHT_tank_wise.objects.filter(id=tk['id']).first()
				dht_tanks=models.DHT_head.objects.filter(id=dht_tank.dht_head_id)
				# pprint.pprint(tk)
				# if tk['cargo'] in  d['day_gradewise_detail']:
				# 	print "grd taken"
				# 	grd=d['day_gradewise_detail'][gd]
				# else:
				# 	continue
				# for tank in dht_tanks:
				#print tank.tank_id
					# if tank.id==tk['id']:
				temp_drop=vme.simulate_temp_drop(dht_tank,dht_tanks)	
				print temp_drop
				# heat_loss+=tk['quantity']*tk['specific_gravity']* temp_drop
		# 	if grd:
		# 		print "calculated"
		# 		ms_d_temp+=grd['quantity']*grd['specific_gravity']*(grd['avg_temp']-grd['prev_avg_temp'])
		# 	now_loss+=ms_d_temp+heat_loss
		# if ms_d_temp<0:
		# 		continue
		amb_temp=(d['air_temp']+d['sea_temp'])/2

		# if ms_d_temp>0.1:
		# 		continue	
		focs.append(d['foc'])
		heat_loss_arr.append(heat_loss)
		amb_temp_arr.append(amb_temp)
		ms_d_temp_arr.append(ms_d_temp)
		now_array.append(now_loss)
		# voy_arr.append(d['voyage_id'])
	return focs,heat_loss_arr,amb_temp_arr,ms_d_temp_arr,now_array




def do_it():
	training_data()


