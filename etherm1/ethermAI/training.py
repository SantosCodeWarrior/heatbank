import pprint
import json
import numpy as np
# import matplotlib.pyplot as plt
from sklearn import preprocessing
from sklearn.svm import SVR
from sklearn.externals import joblib
from hb import models
import helper
from sklearn.linear_model import LinearRegression

def read_training_data():
	data_file = open('MLtraining/all_voyages_temp_drop.json')
	data_content = data_file.read()
	training_data = json.loads(data_content)
	return training_data

def prepare_numpy_training_data(training_data):
	X = []
	Y = []
	for v_id in training_data:
		voyage_data = training_data[v_id]
		x, y = get_features(voyage_data)
		X += x
		Y += y
	X = np.array(X)
	Y = np.array(Y)
	# scaler = preprocessing.StandardScaler().fit(X)
	# joblib.dump(scaler,'MLTraining/scaler_temp_drop.pkl' )
	# X = scaler.transform(X)

	return X, Y

def train_on_closest_tanks(training_data, dht_tank):
	all_data_rows = []
	total_training_rows = 0
	for v_id in training_data:
		voyage_data = training_data[v_id]
		for row in voyage_data:
			total_training_rows += 1
			row_tank_volume = row['t_length'] * row['t_breadth'] * row['t_height']
			row_tank_row = row['tank_row']
			row_quantity = row['quantity']
			all_data_rows.append({
				'row_tank_volume' : row_tank_volume,
				'l' : row['t_length'],
				'b' : row['t_breadth'],
				'h' : row['t_height'],
				'row_tank_row' : row_tank_row,
				'row_quantity' : row_quantity,
				'row_avg_temp' : row['avg_temp'],
				'row_empirical_loss' : row['empirical_loss'],
				'row_actual_loss' : row['actual_loss'],
				'row_actual_loss' : row['actual_loss']
			})
				
	X = []
	Y = []
	print "TOTAL EOWWW", total_training_rows

	min_training_length = 50

	limits = 1
	while len(X) < min_training_length:
		for row in all_data_rows:
			dht_dim = helper.find_tank_dimensions(dht_tank)
			dht_tank_volume = dht_dim['length'] * dht_dim['breadth'] * dht_dim['height']
			is_row_close = True
			
			if abs(dht_tank_volume - row['row_tank_volume']) > (3000 * limits):
				is_row_close = False
			if abs((dht_tank.tank.row == 0 and row['row_tank_row'] != 0)):
				is_row_close = False
			if abs((dht_tank.tank.row != 0 and row['row_tank_row'] == 0)):
				is_row_close = False
			if abs(dht_tank.quantity - row['row_quantity']) > (3000 * limits):
				is_row_close = False
			if abs(dht_tank.avg_temp - row['row_avg_temp']) > (5 * limits):
				is_row_close = False
			
			if is_row_close:
				x_row = []
				# print row
				x_row.append(row['row_empirical_loss'])
				Y.append(row['row_actual_loss'])
				X.append(x_row)
		limits += 0.5

	print "dht_tank------------------"
	print dht_tank.quantity, dht_dim
	# scaler = preprocessing.StandardScaler().fit(X)
	# joblib.dump(scaler,'MLTraining/scaler_temp_drop.pkl' )
	# X = scaler.transform(X)

	print len(X), len(Y)
	X = np.array(X)
	Y = np.array(Y)
	reg = LinearRegression(fit_intercept = False)
	reg.fit(X, Y)
	


	return reg.coef_

def get_features(voyage_data):
	x = []
	y = []
	for row in voyage_data:
		x_row = []
		x_row.append(row['empirical_loss'])
		x_row.append(row['quantity'])
		x_row.append(row['empirical_loss'])
		x_row.append(row['ambient'])
		x_row.append(row['wind_force'])
		x.append(x_row)
		y.append(row['actual_loss'])
	return x,y

def fit_data(X, Y):
	estimator = SVR(C=1.0, epsilon=0.2)
	estimator.fit(X, Y)
	joblib.dump(estimator, 'MLTraining/SVM_temp_drop.pkl')
	predicted_Y = estimator.predict(X)

	for i in range(len(predicted_Y)):
		print predicted_Y[i], actual_Y[i]
	return estimator

def test_data(testing_data):
	X = []
	Y = []
	for v_id in testing_data:
		voyage_data = testing_data[v_id]
		x, y = get_features(voyage_data)
		X += x
		Y += y
	X = np.array(X)
	actual_Y = np.array(Y)
	# scaler = joblib.load('MLTraining/scaler_temp_drop.pkl')
	# X = scaler.transform(X)
	estimator = joblib.load('MLTraining/SVM_temp_drop.pkl')
	predicted_Y = estimator.predict(X)
	for i in range(len(predicted_Y)):
		print predicted_Y[i], actual_Y[i]

def save_constants_for(voyage):
	all_data = read_training_data()
	dht_head = models.DHT_head.objects.filter(voyage = 1125).exclude(lat = None).order_by('-date').first()

	dht_tanks = models.DHT_tank_wise.objects.filter(dht_head = dht_head)
	context = {}
	
	tank_dimensions = models.Tank_Dimension.objects.filter(ship = voyage.ship)
	for tk in tank_dimensions:
		context[tk.tank.tank_name] = None

	avg_constant = 0
	total_count = 0
	for dht_tank in dht_tanks:
		if(dht_tank.quantity > 0 and dht_tank.avg_temp > 0):
			print dht_tank.tank.tank_name, "*************"
			coeff = train_on_closest_tanks(all_data, dht_tank)[0]
			context[dht_tank.tank.tank_name] = coeff
			avg_constant += coeff
			total_count += 1.0
		else:
			context[dht_tank.tank.tank_name] = None

	for tk in context:
		if context[tk] == None:
			context[tk] = avg_constant / total_count

	f = open('MLtraining/constants' + str(voyage.id) + '.json','w')
	f.write(json.dumps(context))
	f.close()

def do_it():
	voyage = models.Voyage.objects.filter(id = 14).first()
	save_constants_for(voyage)
	# split = 0.75
	# training_data = all_data
	# testing_data = all_data
	# X,Y = prepare_numpy_training_data(training_data)
	# fit_data(X, Y)
	# test_data(testing_data)
	