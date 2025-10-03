import config
import json
import numpy as np
import matplotlib.pyplot as plt
from hb import models
from sklearn.externals import joblib
from sklearn import linear_model


def main():
	data_file = open(config.options['voyages_loaded_data_file'])
	all_voyage_data = json.loads( data_file.read() )
	all_voyage_data=clean_data(all_voyage_data)
	x = []
	constants = []
	avg_temp=0
	avg_temp_kam=0
	count=0
	count_kam=0
	sounding=0.0
	quantity=0.0
	sounding_kam=0.0
	quantity_kam=0.0
	# for vid in all_voyage_data:
	for row in all_voyage_data:
		# if row['CONSTANT'] < 0 or row['CONSTANT'] > 2.0:
		# 	continue

		volume = row['t_length'] * row['t_breadth'] * row['t_height']

		if row['actual_loss']<5000 and row['empirical_loss']>50000:
				print "-----",row['voyage_id'],'DHT',row['dht_id'],'tank name',row['tank_name'],'empiricallosss',row['empirical_loss'],row['separate_losses'],'Actual Loss',row['actual_loss'],'quanityt',row['quantity'],'Specific gravity',row['specific_gravity']
				print "t_length",row['t_length'],"t_breadth",row['t_breadth'],"height",row['t_height']
		# if row['CONSTANT']>0.37:
		# 	avg_temp+=(row['avg_temp']-row['ambient'])
		# 	sounding+=row['quantity']/row['specific_gravity']/row['t_length']/row['t_breadth']/row['t_height']
		# 	quantity+=row['quantity']
		# 	count+=1
		# if row['CONSTANT']<0.25:
		# 	avg_temp_kam+=(row['avg_temp']-row['ambient'])
		# 	sounding_kam+=row['quantity']/row['specific_gravity']/row['t_length']/row['t_breadth']/row['t_height']
		# 	quantity_kam+=row['quantity']
		# 	count_kam+=1
		# if row['empirical_loss']<0:
		# 	continue
		# if row['voyage_id']==1617:
		# 	print "empirical loss",row['empirical_loss'],"actual_loss",row['actual_loss'],row['CONSTANT'],row['dht_id'],row['tank_name'],row['ambient']
		# # if 37000<row['empirical_loss']<40000 and row['actual_loss']>20000:
		# 	print "ye ha voyag >20000",row['voyage_id'],row['dht_id']
		# if 37000<row['empirical_loss']<40000 and row['actual_loss']<5000:
		# 	print "ye h voyage <5000",row['voyage_id'],row['dht_id']
		# count+=1
		x.append(row['empirical_loss'])
		constants.append(row['actual_loss'])
	# avg_temp=avg_temp/count
	# avg_temp_kam=avg_temp_kam/count_kam
	# sounding=sounding/count
	# sounding_kam=sounding_kam/count_kam
	# quantity=quantity/count
	# quantity_kam=quantity_kam/count_kam
	# print "AVG Temp",avg_temp,"AVg TEMP KAM",avg_temp_kam
	# print "Sounding",sounding,"Sounding KAM",sounding_kam
	# print "quantity",quantity,"Quanityt KAM",quantity_kam
	# regr=linear_model.LinearRegression()
	# x=[[x[i]] for i in range(len(x)) ]
	# constants=[[constants[i]] for i in range(len(constants)) ]
	# regr.fit(x,constants)
	x = np.array(x)
	constants = np.array(constants)
	plt.scatter(x, constants)
	plt.plot(constants, regr.predict(constants), color='blue',linewidth=3)
	# print "coefficient",regr.coef_
	plt.show()

def clean_data(all_voyage_data):
	cleaned_data=[]
	skipped_voyage=0
	skipped_rows=0
	for vid in all_voyage_data:
		voyage=models.Voyage.objects.filter(id=vid).first()
		ir=models.InitialReport.objects.filter(voyage=voyage).count()
		if ir >1:
			print '--------------'
			continue
		if not voyage.pv_complete_date:
			skipped_voyage+=1
			continue
		if voyage.pv_complete_date.year<2015:
			skipped_voyage+=1
			continue
		for row in all_voyage_data[vid]:
			# row['dead_weight']=voyage.ship.
			volume=row['t_length']*row['t_breadth']*row['t_height']
			if not (row['specific_gravity']>0.88 and row['specific_gravity']<0.92):
				continue
			if row['quantity']>row['specific_gravity']*volume:
				print "skipped Quantity",row['dht_id']
				skipped_rows+=1
				continue
			# if row['quantity']>5000 or row['quantity']<2000:
			# 	continue
			if volume>25000:
				continue
			# if not (row['tank_row']>=1 and row['tank_row']<=5):
			# 	continue
			# if row['temp_drop']>4.0 or row['temp_drop']<0.2:
			# 	skipped_rows+=1
			# 	print "skipped temp for dht_id",row['dht_id']
			# 	continue
			if row['avg_temp']<20.0 or row['avg_temp']>80.0:
				skipped_rows+=1
				print "skipped AVG Temp out of range for dht_id",row['dht_id']
				continue
			# if row['dead_weight']<40000 or row['dead_weight']>80000:
			# 	continue
			cleaned_data.append(row)
	print "ye sb row aur voyage h",skipped_rows,skipped_voyage,len(cleaned_data)
	return cleaned_data

if __name__ == '__main__':
	main()


# Corelation high b/w constant and ambient, avg temp