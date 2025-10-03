import json
import pprint
# import matplotlib.pyplot as plt
from sklearn import linear_model
from sklearn.svm import SVR
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge
from sklearn.tree import DecisionTreeRegressor
from sklearn.externals.six import StringIO  
import pydot 
from IPython.display import Image
from sklearn import tree
import os
from sklearn.externals import joblib
from hb import models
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
	f = open('Data/TempDropTraining/all_voyages_data.json')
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
		for item in filter_options[f]:
			# print item
			if i<len(filter_options[f])-1:
				train_data=filter_data(f,filter_options[f][i],filter_options[f][i+1],good_data)
				if len(train_data)==0:
					continue
				if not train_data:
					continue
				net_f=0
				count=0
				for row in train_data:
					net_f+=row[f]
					count+=1
				mean=net_f/count
				# print train_data
				X = [[row['empirical_loss']] for row in train_data]
				y = [row['actual_loss'] for row in train_data]



				x = np.array(X)
				y = np.array(y)
				# print "Fature",f,"range",item
				regr=linear_model.LinearRegression(fit_intercept=False)

				regr.fit(x,y)
				plt.scatter(x,y)
				plt.plot(x,x*regr.coef_[0],color='black',linewidth=2)
				plt.show()
				# print "coefficient",regr.coef_
				constant[f]['constant'].append(regr.coef_[0])
				constant[f]['count'].append(len(train_data))
				constant[f]['mean'].append(mean)
			i+=1

	X = [[row['empirical_loss']] for row in good_data]
	y = [row['actual_loss'] for row in good_data]



	x = np.array(X)
	y = np.array(y)
	regr=linear_model.LinearRegression()
	regr.fit(x,y)
	constant['over_all_constant']=regr.coef_[0]
	return constant
	# with open('Data/TempDropTraining/'+option+'_ekdum_final_constant.json','w') as out:
	# 	json.dump(constant,out)

			# plt.scatter(X, y)
			# plt.show()
			# regr = DecisionTreeRegressor(max_leaf_nodes = 40, min_samples_leaf = 100, 
			# 	min_weight_fraction_leaf = 0.05)

			# regr.fit(X, y)
			# joblib.dump(regr, 'Data/TempDropTraining/'+feature+'_'+value1+'_temp_drop_decision_tree.pkl')
			# return regr

def get_constant(features):
	regr = joblib.load('Data/TempDropTraining/multiple_grade_crude_temp_drop_decision_tree.pkl')
	X = features
	print features
	return regr.predict(X)[0]

def do_it():
	filter_options_non_veg={
	'quantity' : [0,2000,4000,5000,6000,7000,8000,10000,None],
	'temp_variance':[0,10,12,14,16,18,20,22,24,26,28,30,32,34,None],
	}
	filter_options_veg={
	'quantity' : [0,3000,None],
	'temp_variance':[0,14,17,None]
	}
	constants = {}

	constants['non_veg'] = save_decision_tree('non_veg', filter_options_non_veg)
	constants['veg'] = save_decision_tree('veg', filter_options_veg)
	with open('Data/TempDropTraining/ekdum_final_constant.json','w') as out:
		json.dump(constants,out)


def filter_data(feature,value1,value2,all_data):
	#filter voyages as per feature with the range value-interval to value
	final_data=[]
	for v in all_data:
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
	for vid in all_voyage_data:
		voyage=models.Voyage.objects.filter(id=vid).first()
		grades=[]
		ir=models.InitialReport.objects.filter(voyage=voyage)
		for irr in ir:
			grades.append(irr.cargo_grade.id)
		
		if data_type=='veg':
			if not (any(g in veg_grades for g in grades)):
				print "Non Veg Oil voyage skip "
				continue
		else:
			if (any(g in veg_grades for g in grades)):
				print "Veg Oil voyage skip "
				continue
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
		for row in all_voyage_data[vid]:
			row['temp_variance']=row['avg_temp']-row['ambient']
			volume=row['t_length']*row['t_breadth']*row['t_height']
			if not (row['specific_gravity']>0.88 and row['specific_gravity']<0.92):
				continue
			if row['quantity']>row['specific_gravity']*volume:
				print "skipped Quantity",row['dht_id']
				skipped_rows+=1
				continue
			if row['temp_drop']<0.2:
				continue
			if volume>25000:
				continue
			if row['empirical_loss']<0:
				continue
			if row['avg_temp']<15.0 or row['avg_temp']>80.0:
				skipped_rows+=1
				print "skipped AVG Temp out of range for dht_id",row['dht_id']
				continue

			# if row['dead_weight']<40000 or row['dead_weight']>80000:
			# 	continue
			cleaned_data.append(row)
	# print "ye sb row aur voyage h",skipped_rows,skipped_voyage,len(cleaned_data)
	return cleaned_data


