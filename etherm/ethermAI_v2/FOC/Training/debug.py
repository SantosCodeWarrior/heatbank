import json
import pprint
import matplotlib.pyplot as plt
from sklearn import linear_model
import numpy as np
import os
from hb import models
from etherm.ethermAI_v2.Temp_Drop import simulate as sa
from scipy.optimize import curve_fit

def clean_data(all_voyage_data):
	cleaned_data=[]
	skipped_voyage=0
	skipped_rows=0
	veg_grades=[59,60,61,67,68,69,73,81,92,166,190,191,193,202,203,204,205,206,207,208,232,242,269,270,329,345,348,349,358]
	# for vid in all_voyage_data:
	# 	print '------------------',vid
		# ir_count=ir.count()
		# if data_type=='single_grade_crude':
		# 	if ir_count >1:
		# 		print "single crude"
		# 		continue
		# 	if any(g in veg_grades for g in grades):
		# 		print "ye veg vali h" 
		# 		continue
		# elif data_type=='multiple_grade_crude':
		# 	if ir_count <=1:
		# 		print 'multiple grade'
		# 		continue
		# 	if any(g in veg_grades for g in grades):
		# 		print "ye veg vali h" 
		# 		continue
	for row in all_voyage_data:
		voyage=models.Voyage.objects.filter(id=row['voyage_id']).first()
		grades=[]
		ir=models.InitialReport.objects.filter(voyage=voyage)
		valid=True
		for irr in ir:
			grades.append(irr.cargo_grade.id)
		
		if not( row['heating_hours'] > 0 ):
			continue

		row['net_energy']=0.0
		row['temp_qty']=0.0
		row['sum_qty']=0.0
		for tank in row['tank_wise']:
			tank['ambient']=(row['sea_temp']+row['air_temp'])/2
			tank['temp_variance']=tank['avg_temp']-tank['ambient']
			volume=tank['length']*tank['breadth']*tank['height']
			row['temp_qty']+=tank['quantity']*tank['avg_temp']
			row['sum_qty']+=tank['quantity']
			# if not (tank['specific_gravity']>0.88 and tank['specific_gravity']<0.92):
			# 	valid=False
			# 	break
			if tank['quantity']>tank['specific_gravity']*volume:
				print "skipped Quantity",row['dht_id']
				valid=False
				# skipped_rows+=1
				break
				# continue
			if volume>25000:
				valid=False
				break
				# continue
			if tank['empirical_loss'] < -1000:
				valid=False
				break

			if tank['specific_heat'] < 1.6 or tank['specific_heat'] > 2.4:
				print tank['specific_heat'], "skipped sh"
				valid = False
				break

			if tank['quantity'] <= 1 or tank['quantity'] > 15000:
				print tank['quantity'], "skipped qty"
				valid = False
				break



				# continue
			sim=sa.Simulate()
			constant=sim.get_constant(tank['temp_variance'],tank['quantity'],'non_veg')
			tank['actual_loss']=tank['empirical_loss']*constant
			tank['temp_drop']=tank['actual_loss']/(tank['quantity']*tank['specific_heat'])
			
			tank['temp_drop'] = tank['temp_drop'] * row['heating_hours']/24.0

			tank['temp_raise']=tank['avg_temp']-tank['prev_avg_temp']
			row['net_energy']+=(tank['quantity']*tank['specific_heat'])*(tank['temp_drop']+tank['temp_raise'])
			
			if abs(tank['temp_raise']) > 5:
				valid = False
				print tank['temp_raise'], tank['temp_raise']
				break

		if row['net_energy'] > 1500000 or row['net_energy'] < 0:
			valid = False
			print "invalid net energy", row['net_energy']
			# if row['avg_temp']<15.0 or row['avg_temp']>80.0:
			# 	skipped_rows+=1
			# 	print "skipped AVG Temp out of range for dht_id",row['dht_id']
			# 	continue

		if valid==False:
			continue
		if row['sum_qty']!=0:
			row['avg_temp']=row['temp_qty']/row['sum_qty']
			row['temp_variance']=row['avg_temp']-((row['sea_temp']+row['air_temp'])/2)
			row['ambient']=(row['sea_temp']+row['air_temp'])/2
			row['quantity']=row['sum_qty']
			cleaned_data.append(row)
		else:
			continue
		# if row['dead_weight']<40000 or row['dead_weight']>80000:
		# 	continue
		
	# print "ye sb row aur voyage h",skipped_rows,skipped_voyage,len(cleaned_data)
	return cleaned_data

def fit_fun(x, a):
	return a * x[0]

def do_it():
	f = open('Data/FOCTraining/all_voyages_data.json')
	data = json.loads(f.read())
	f.close()
	
	train_data=clean_data(data)
	
	X = np.array( [ [row['net_energy'],row['heating_hours']] for row in train_data ] )
	print X.shape
	y = np.array( [[row['foc']] for row in train_data] )
	print y.shape
	print len(X),len(y)
	# plt.scatter(X, y)
	
	# coeff, _ = curve_fit(fit_fun, X, y)
	# print "Coeff", coeff
	# pred2 = X[:,0] * coeff


	regr=linear_model.LinearRegression(fit_intercept = False)
	regr.fit(X,y)
	pred_foc = regr.predict(X)
	# plt.plot(X, pred_foc)
	constant=regr.coef_
	print constant
	# plt.show()

