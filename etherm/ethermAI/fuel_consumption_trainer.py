from hb import models
import pprint
import json
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from etherm.ethermAI import cargo_heating_test 
from sklearn import preprocessing
from sklearn.svm import SVR
from sklearn.linear_model import LinearRegression
from sklearn import cross_validation
from sklearn.externals import joblib
import matplotlib.pyplot as plt
import numpy as np




def prepare_numpy_training_data(training_data):

	X = []
	Y = []

	for v_id in training_data:
		voyage_data = training_data[v_id]
		x, y = get_features(voyage_data)
		X += x
		Y += y

	# scaler = preprocessing.StandardScaler().fit(X)
	# joblib.dump(scaler, 'MLTraining/scalar_fuel_consumption.pkl')
	# X = scaler.transform(X)
	
	return np.array(X), np.array(Y)



def get_features(voyage_data):

	x = []
	y = []

	for row in voyage_data:
		x_row = []
		x_row.append(row['changing_heat'])
		x_row.append(row['maintaining_heat'])
		x.append(x_row)
		y.append(row['fuel_consumed'])

	return x,y

# def make_graph(x,y):
# 	# t = np.arange(0.0, 2.0, 0.01)
# 	# s = np.sin(2*np.pi*t)
# 	plt.plot(x, y)

# 	plt.xlabel('time (s)')
# 	plt.ylabel('voltage (mV)')
# 	plt.title('About as simple as it gets, folks')
# 	plt.grid(True)
# 	plt.savefig("test.png")
# 	plt.show()


def fit_data(X, Y):

	estimator = LinearRegression(fit_intercept=False, normalize=False, copy_X=True)
	estimator.fit(X, Y)
	joblib.dump(estimator, 'MLtraining/SVM_fuel_consumption.pkl')

	return estimator



def cross_validation(X_test, Y_test, estimator):

	performance =  estimator.score(X_test, Y_test)
	return performance
	


def do_it(training_data):

	# print "\n Fuel Consumption Trainer \n"
	
	X,Y = prepare_numpy_training_data(training_data)
	estimator = fit_data(X, Y)
	# make_graph(X,Y)
	coeff = estimator.coef_
	const = estimator.intercept_
	# print "\nprint my coeff    ..............................\n"
	return coeff
	