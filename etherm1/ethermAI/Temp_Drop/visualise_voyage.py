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
from sklearn import cross_validation

f = open('MLtraining/all_voyages_temp_drop_all_try.json')
data = json.loads(f.read())
f.close()

all_data = []
print len(data)
for v in data: all_data += data[v]

print len(all_data)




def noisy_constant(constant):
	if constant > 5:
		return True
	return False

def valid_data(row):
	constant = row['CONSTANT']

	if constant > 0 and constant < 5 and row['empirical_loss'] < 100000 and row['actual_loss'] < 60000 and row['empirical_loss'] > 1000:
		return True
	
	return False



good_data = [row for row in all_data if valid_data(row)]

def get_training_features(row):
	features = []
	# features.append(row['wind_force'])
	features.append(row['avg_temp'])
	features.append(row['quantity'])
	features.append(row['ambient'])
	return features

X = [get_training_features(row) for row in good_data]
y = [row['CONSTANT'] for row in good_data]

X, test_x, y, test_y = cross_validation.train_test_split(X, y)
print X[100], y[100]

X = np.array(X)
y = np.array(y)

tank_row = [row['tank_row'] for row in good_data]



regr = DecisionTreeRegressor(max_leaf_nodes = 30, min_samples_leaf = 50, min_weight_fraction_leaf = 0.05)
regr.fit(X, y)

print "Accuracy", regr.score(test_x, test_y)

# with open("sample.dot", 'w') as f:
#     f = tree.export_graphviz(regr, out_file=f)

# os.system("dot -Tpdf sample.dot -o sample.pdf")

