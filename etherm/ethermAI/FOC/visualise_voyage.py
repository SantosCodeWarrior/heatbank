from hb import models
from datetime import date, timedelta
from etherm.ethermAI.common import helper
import json
import math
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from sklearn import linear_model
from sklearn import cross_validation

def get_grade_wise_features(row):

	mst = 0.0
	hlts = 0.0
	amb_temp = (row['air_temp'] + row['sea_temp']) / 2.0
	for gd in row['day_gradewise_detail']:
		gwd = row['day_gradewise_detail'][gd]
		mst += gwd['quantity']*gwd['specific_gravity']*(gwd['avg_temp']-gwd['prev_avg_temp'])
		hlts += math.pow( (gwd['quantity']/gwd['specific_gravity']), 0.667) * (gwd['avg_temp']-amb_temp)

	return [mst, hlts]

def get_tank_wise_features(row):
	mst = 0.0
	hlfw = 0.0
	
	for tk in row['tank_wise']:
		sh = helper.find_specific_heat_from_sg(tk['specific_gravity'], tk['avg_temp'])
		if not sh:
			sh = 1.9
		mst += (tk['avg_temp'] - tk['prev_avg_temp']) * tk['quantity'] * sh
		hlfw += tk['constant'] * tk['empirical_loss']

	total_loss = mst + hlfw
	
	if row['foc'] > 40.0:
		return None
	
	if total_loss > 1000000 or total_loss < 0:
		return None

	return [ (mst + hlfw), mst, hlfw, row['foc'] ]


def tank_wise_training(daily_data):
	good_data = [row for row in daily_data if valid_data(row) ]
	
	all_attributes = [ get_tank_wise_features(row) for row in good_data]
	all_attributes = [ row for row in all_attributes if row ]
	print all_attributes[0]
	X = [[row[0]] for row in all_attributes]
	y = [row[3] for row in all_attributes]
	
	
	

	lr = linear_model.LinearRegression(fit_intercept = False)
	X, test_X, y, test_y = cross_validation.train_test_split(X, y)
	lr.fit(X, y)
	
	y_plot = [ lr.coef_[0] * x[0] for x in test_X ]
	print lr.coef_
	print lr.score(test_X, test_y)
	
	plt.plot(test_X,test_y,'.')
	plt.plot(test_X, y_plot,'-')
	plt.show()


def grade_wise_training(daily_data):
	good_data = [row for row in daily_data if valid_data(row) ]
	print len(good_data)
	y = [ row['foc'] for row in good_data ]
	X = [ get_grade_wise_features(row) for row in good_data ]
	X_mst = [ row[0] for row in X]
	X_hlts = [ row[1] for row in X]
	
	lr = linear_model.Ridge(normalize = True, fit_intercept = True)
	X, test_X, y, test_y = cross_validation.train_test_split(X, y)
	lr.fit(X, y)
	
	print lr.coef_
	print lr.score(test_X, test_y)

	plt.show()

def read_training_data():
	f=open('MLTraining/foc_training_data_update.json')
	daily_data=json.loads(f.read())
	print len(daily_data)
	tank_wise_training(daily_data)

# def find_cons_for(dht_tank1):
	

def valid_data(row):
	for gd in row['day_gradewise_detail']:
		gwd = row['day_gradewise_detail'][gd]
		if not (gwd['specific_gravity'] > 0):
			return False

	fts = get_grade_wise_features(row)
	if fts[0] <= 0 or fts[1] <= 0:
		return False

	if row['heating_hours'] > 20:
		return True

	return False

