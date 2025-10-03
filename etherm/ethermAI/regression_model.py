import load_training_data as lt
import numpy as np
from sklearn.preprocessing import OneHotEncoder
from sklearn.feature_extraction import DictVectorizer
from hb import models
from sklearn.ensemble import RandomForestRegressor
import random
from sklearn.externals import joblib
import visualise_voyage as VY

def random_forest_training(voyages):
	X, Y = make_training_matrix(voyages)
	estimator = RandomForestRegressor(random_state=0, n_estimators=100)
	
	estimator.fit(X, Y)
	joblib.dump(estimator, 'MLTraining/randomforest.pkl')
	predition = estimator.predict(X)
	# for i in xrange(0, len(Y)):
	# 	print Y[i], predition[i]

def make_training_matrix(voyages):
	raw_data = lt.load_data_for_voyages(voyages)
	# print raw_data
	training_matrix = []
	Y = []

	for row in raw_data:
		x_row = []
		# x_row.append(row['air_temp'])
		x_row.append(row['ambient_temp'])
		# x_row.append(row['wind_force'])
		x_row.append(row['wind_direction'])
		# x_row.append(row['t_length'])
		# x_row.append(row['t_height'])
		# x_row.append(row['t_breadth'])
		x_row.append(row['volume'])
		x_row.append(row['quantity'])
		x_row.append(row['ambient_gradient'])
		x_row.append(row['tank_front_flag'])
		# x_row.append(row['tank_middle_flag'])
		# x_row.append(row['tank_rear_flag'])
		x_row.append(row['ullage_percent'])
		x_row.append(row['sorrounding_gradient'])
		x_row.append(row['specific_gravity'])

		
		Y.append(row['avg_temp_drop'])
		training_matrix.append(x_row)

	training_matrix = np.array(training_matrix)
	Y = np.array(Y)
	
	print len(training_matrix)
	return training_matrix, Y


# def test_voyages(voyages, estimator):
# 	X, Y = make_training_matrix(voyages)
# 	# estimator = joblib.load('randomforest.pkl')
# 	# for voyage in voyages:

# 	predition = estimator.predict(X)
# 	for i in xrange(0, len(Y)):
# 		print Y[i], predition[i]

def do_it():
	# voyages = list(models.Voyage.objects.all())
	# random.shuffle(voyages)
	# valid_voyages = []
	# for voyage in voyages:
	# 	if len(models.Tank_Dimension.objects.filter(ship = voyage.ship)) > 0:
	# 		valid_voyages.append(voyage)

	# voyages = valid_voyages
	# training_voyages = voyages[0:len(voyages)/2]
	# testing_voyages = voyages[len(voyages)/2 + 1: len(voyages)]

	# voyage_ids = [430]
	# voyages = []
	# for v_id in voyage_ids:
	# 	voyages.append(models.Voyage.objects.filter(id = v_id).first())

	# random_forest_training(training_voyages[0:300])
	# test_voyages(testing_voyages[0:5], joblib.load('MLTraining/randomforest.pkl'))
	voyage = models.Voyage.objects.filter(id = 430).first()
	# test_voyages([voyage], joblib.load('MLTraining/randomforest.pkl'))
	VY.visualise_voyage(voyage, joblib.load('MLTraining/randomforest.pkl'))

