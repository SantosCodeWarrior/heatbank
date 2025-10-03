import json
import pprint
import matplotlib.pyplot as plt
from sklearn import linear_model
from sklearn.svm import SVR
import numpy as np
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


def get_training_features(row):
	features = []
	features.append(row['avg_temp'])
	features.append(row['quantity'])
	features.append(row['ambient'])
	features.append(row['tank_row'])
	features.append(row['specific_gravity'])
	return features

def save_decision_tree(option):
	f = open('Data/TempDropTraining/all_voyages_data.json')
	data = json.loads(f.read())
	f.close()

	good_data=clean_data(data,option)
	X = [get_training_features(row) for row in good_data]
	y = [row['CONSTANT'] for row in good_data]



	X = np.array(X)
	y = np.array(y)


	regr = DecisionTreeRegressor(max_leaf_nodes = 40, min_samples_leaf = 100, 
		min_weight_fraction_leaf = 0.05)

	regr.fit(X, y)
	joblib.dump(regr, 'Data/TempDropTraining/temp_drop_decision_tree.pkl')
	return regr

def get_constant(features):
	regr = joblib.load('Data/TempDropTraining/'+option+'_ekdum_final_constant.json')
	X = features
	return regr.predict(X)[0]

def do_it():
	save_decision_tree()


def clean_data(all_voyage_data,data_type):
	cleaned_data=[]
	skipped_voyage=0
	skipped_rows=0
	veg_grades=[59,60,61,67,68,69,73,81,92,166,190,191,193,202,203,204,205,206,207,208,232,242,269,270,329,345,348,349,358]
	for vid in all_voyage_data:
		voyage=models.Voyage.objects.filter(id=vid).first()
		grades=[]
		ir=models.InitialReport.objects.filter(voyage=voyage)
		for irr in ir:
			grades.append(irr.cargo_grade.id)
		
		ir_count=ir.count()
		if data_type=='single_grade_crude':
			if ir_count >1:
				print '--------------'
				continue
			if any(g in veg_grades for g in grades):
				print "ye veg vali h" 
				continue
		elif data_type=='multiple_grade_crude':
			if ir_count <=1:
				print '--------------'
				continue
			if any(g in veg_grades for g in grades):
				print "ye veg vali h" 
				continue
		elif data_type=='veg':
			if not (any(g in veg_grades for g in grades)):
				print "ye veg vali h" 
				continue
		for row in all_voyage_data[vid]:
			volume=row['t_length']*row['t_breadth']*row['t_height']
			if not (row['specific_gravity']>0.88 and row['specific_gravity']<0.92):
				continue
			if row['quantity']>row['specific_gravity']*volume:
				print "skipped Quantity",row['dht_id']
				skipped_rows+=1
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
	print "ye sb row aur voyage h",skipped_rows,skipped_voyage,len(cleaned_data)
	return cleaned_data


