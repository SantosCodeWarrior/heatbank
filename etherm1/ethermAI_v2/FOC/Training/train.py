import json
import pprint
import matplotlib.pyplot as plt
from sklearn import linear_model
import numpy as np
import os
from hb import models
from etherm.ethermAI_v2.Temp_Drop import simulate as sa
from etherm.ethermAI_v2 import vg

def get_training_features(row):
	features = []
	features.append(row['avg_temp'])
	features.append(row['quantity'])
	features.append(row['ambient'])
	features.append(row['tank_row'])
	features.append(row['specific_gravity'])
	return features

def save_decision_tree(option,filter_options):
	f = open('Data/FOCTraining/all_voyages_data.json')
	data = json.loads(f.read())
	f.close()
	
	good_data=clean_data(data,option)
	constant={}
	# if option:
	# else:
	# 	option="non_veg"
	# 	constant[option]={}
	for f in filter_options.keys():
		i=0
		constant[f]={}
		constant[f]['interval']=filter_options[f]
		constant[f]['constant']=[]
		constant[f]['count']=[]
		constant[f]['mean']=[]
		constant[f]['foc_average']=[]
		foc=0
		net_energy=0
		for item in filter_options[f]:
			if i<len(filter_options[f])-1:
				train_data=filter_data(f,filter_options[f][i],filter_options[f][i+1],good_data)
				if not train_data:
					print "No training data", train_data
					continue
				
				net_f=0
				count=0
				for row in train_data:
					net_f+=row[f]
					count+=1
				mean=net_f/count

				X = [[row['net_energy']] for row in train_data]
				y = [row['foc'] for row in train_data]
				x = np.array(X)
				y = np.array(y)
				plt.scatter(x, y)
				plt.show()
				print "Fature",f,"range",item
				regr=linear_model.LinearRegression()
				regr.fit(x,y)
				print "coefficient",regr.coef_
				# print "FOC",foc,len(y)
				constant[f]['constant'].append(regr.coef_[0])
				constant[f]['count'].append(len(train_data))
				constant[f]['mean'].append(mean)
				# constant[f]['foc_average'].append(foc/len(y))
			i+=1

	return constant




def filter_data(feature,value1,value2,all_data):
	#filter voyages as per feature with the range value-interval to value
	print feature, value1, value2, len(all_data)
	final_data=[]
	for v in all_data:
		# for v in d['tank_wise']:
		if not value2:
			if v[feature]>value1:
				final_data.append(v)
		else:	
			if v[feature]>value1 and v[feature]<value2:
				final_data.append(v)
	return final_data



def clean_data(all_voyage_data,data_type):
	cleaned_data=[]
	skipped_voyage=0
	skipped_rows=0
	veg_grades=vg.veg_grades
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

		if data_type=='veg':
			if not (any(g in veg_grades for g in grades)):
				print "Non Veg Oil voyage skip "
				continue
		else:
			if (any(g in veg_grades for g in grades)):
				print "Veg Oil voyage skip "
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
				# continue
			sim=sa.Simulate()
			constant=sim.get_constant(tank['temp_variance'],tank['quantity'],data_type)
			tank['actual_loss']=tank['empirical_loss']*constant

			tank['temp_drop']=tank['actual_loss']/(tank['quantity']*tank['specific_heat'])
			print '----------',tank['temp_drop']			
			tank['temp_drop'] = tank['temp_drop'] * row['heating_hours']/24.0

			tank['temp_raise']=tank['avg_temp']-tank['prev_avg_temp']
			row['net_energy']+=(tank['quantity']*tank['specific_heat'])*(tank['temp_drop']+tank['temp_raise'])
			# if row['avg_temp']<15.0 or row['avg_temp']>80.0:
			# 	skipped_rows+=1
			# 	print "skipped AVG Temp out of range for dht_id",row['dht_id']
			# 	continue
		print "Energy",row['net_energy'],row['foc']
		if valid==False:
			continue
		if row['sum_qty']!=0:
			row['avg_temp']=row['temp_qty']/row['sum_qty']
			row['temp_variance']=row['avg_temp']-((row['sea_temp']+row['air_temp'])/2)
			row['ambient']=(row['sea_temp']+row['air_temp'])/2
			row['quantity']=row['sum_qty']
		else:
			continue
		# if row['dead_weight']<40000 or row['dead_weight']>80000:
		# 	continue
		cleaned_data.append(row)
	# print "ye sb row aur voyage h",skipped_rows,skipped_voyage,len(cleaned_data)
	return cleaned_data


def do_it():
	filter_options_non_veg={
		# qty filetrs
		'quantity' : [0,50000,70000,90000,None],
		'ambient'	:[0,8,12,16,20,24,28,30,None],
		'avg_temp'	:[0,36,38,40,42,44,46,48,50,52,54,58,60,None],
		'temp_variance':[0,13,16,18,20,22,24,26,28,30,32,34,38,40,44,None],
	}
	filter_options_veg={
		'quantity' : [0,38000,None],
		'ambient'	:[0,8,12,16,20,24,28,30,None],
		'avg_temp'	:[0,36,38,40,42,44,46,48,50,52,54,58,60,None],
		'temp_variance':[0,14,17,22,None]
	}
	constants = {}

	constants['non_veg'] = save_decision_tree('non_veg', filter_options_non_veg)
	constants['veg'] = save_decision_tree('veg', filter_options_veg)
	with open('Data/FOCTraining/ekdum_final_constant.json','w') as out:
		json.dump(constants,out)
