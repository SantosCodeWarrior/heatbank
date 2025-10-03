from random import shuffle
import tensorflow as tf
import model
import config
import json
from hb import models

batch_size=124
learning_rate=0.0001
beta_1=0.5
def main():
	data_file = open(config.options['voyages_loaded_data_file'])
	all_voyage_data = json.loads( data_file.read() )
	all_data=clean_data(all_voyage_data)
	# all_data=[]

	# for vid in all_voyage_data:
	# 	for row in all_voyage_data[vid]:
	# 		if row['tank_row']>9:
	# 			continue
	# 		# volume = row['t_length'] * row['t_breadth'] * row['t_height']
	# 		# if volume>20000:
	# 		# 	continue
	# 		if row['empirical_loss']<0:
	# 			continue
	# 		if row['CONSTANT'] < 0 or row['CONSTANT'] > 2.0:
	# 			continue
	# 		all_data.append(row)
	shuffle(all_data)
	num_batches=len(all_data)/batch_size
	options={
		'hidden_layers':[20,10],
		'tank_embedding_dim':3,
		'tank_col_dim':3,
	}

	temp_drop_model=model.Temp_drop_Model(options)
	place_holders,loss,predicted=temp_drop_model.build_model()
	optim=tf.train.AdamOptimizer(learning_rate,beta1=beta_1).minimize(loss,var_list=tf.trainable_variables())
	sess=tf.Session()
	sess.run(tf.initialize_all_variables())
	saver=tf.train.Saver()
	# saver.restore(sess,"Data/TempDropTraining/model670.ckpt")
	epoc=0
	while True:
		for bn in range(0,num_batches):
			batch=all_data[bn*batch_size:(bn+1)*(batch_size)]
			loss_val,_,predicted_val = sess.run([loss,optim,predicted],feed_dict={
				place_holders['actual_loss']:[row['actual_loss'] for row in batch],
				place_holders['top_loss']:[row['separate_losses']['top'] for row in batch],
				place_holders['bottom_loss']:[row['separate_losses']['bottom'] for row in batch],
				place_holders['side1_loss']:[row['separate_losses']['side1'] for row in batch],
				place_holders['side2_loss']:[row['separate_losses']['side2'] for row in batch],
				place_holders['front_loss']:[row['separate_losses']['front'] for row in batch],
				place_holders['back_loss']:[row['separate_losses']['back'] for row in batch],
				place_holders['tank_temp']:[row['avg_temp'] /40.0for row in batch],
				# place_holders['length']:[row['t_length']/10.0 for row in batch],
				# place_holders['breadth']:[row['t_breadth']/10.0 for row in batch],
				# place_holders['height']:[row['t_height']/10.0 for row in batch],
				place_holders['volume']:[(row['t_height']*row['t_height']*row['t_breadth']) for row in batch],
				place_holders['ambient']:[row['ambient'] for row in batch],
				place_holders['specific_gravity']:[row['specific_gravity'] for row in batch],
				place_holders['quantity']:[row['quantity'] for row in batch],
				place_holders['tank_row']:[row['tank_row'] for row in batch],
				# place_holders['tank_col']:[row['tank_column'] for row in batch],
				# place_holders['wind_force']:[row['wind_force'] for row in batch],
				})
			if bn % 10 == 0:
				# precited_temp_drop=predicted_val[0][0]/batch[0]['quantity']/batch[0]['specific_heat']
				# print "precited",precited_temp_drop,"actual",batch[0]['temp_drop']
				print "Loss",loss_val,bn,num_batches,predicted_val[0][0],batch[0]['actual_loss'],epoc
			if epoc % 10 == 0 and bn % 500 ==0:
				print "saving model"
				saver.save(sess,config.options['model_path']+str(epoc)+'.ckpt')
		epoc+=1

def clean_data(all_voyage_data):
	cleaned_data=[]
	skipped_voyage=0
	skipped_rows=0
	for vid in all_voyage_data:
		voyage=models.Voyage.objects.filter(id=vid).first()
		if not voyage.pv_complete_date:
			skipped_voyage+=1
			continue
		if voyage.pv_complete_date.year<2015:
			skipped_voyage+=1
			continue
		for row in all_voyage_data[vid]:
			volume=row['t_length']*row['t_breadth']*row['t_height']
			if row['quantity']>row['specific_gravity']*volume:
				print "skipped Quantity",row['dht_id']
				skipped_rows+=1
				continue
			if row['temp_drop']>4.0 or row['temp_drop']<0.2:
				skipped_rows+=1
				print "skipped temp for dht_id",row['dht_id']
				continue
			if row['avg_temp']<20.0 or row['avg_temp']>80.0:
				skipped_rows+=1
				print "skipped AVG Temp out of range for dht_id",row['dht_id']
				continue
			cleaned_data.append(row)
	print "ye sb row aur voyage h",skipped_rows,skipped_voyage,len(cleaned_data)
	return cleaned_data

main()