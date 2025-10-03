import tensorflow as tf
import math

class Temp_drop_Model:
	def init_weight(self,dim_in,dim_out,name=None,stddev=1.0):
		return tf.Variable(tf.truncated_normal([dim_in, dim_out], stddev=stddev/math.sqrt(float(dim_in))), name=name)

	def init_bias(self, dim_out, name=None):
		return tf.Variable(tf.zeros([dim_out]), name=name)

	def __init__(self,options=None):
		self.options=options
		#used for capturing the meaning of tank row only for categorical variable
		self.tank_row_embedding=self.init_weight(10,self.options['tank_embedding_dim'],"tank_row_embedding") 
		self.tank_col_embedding=self.init_weight(2,self.options['tank_col_dim'],"tank_col_embedding") 

		pass

	def build_model(self):
		input_placeholders=[]
		actual_loss=tf.placeholder('float32',[None,],name='actual_loss')
		top_loss=tf.placeholder('float32',[None,],name='top_loss')
		bottom_loss=tf.placeholder('float32',[None,],name='bottom_loss')
		side1_loss=tf.placeholder('float32',[None,],name='side1_loss')
		side2_loss=tf.placeholder('float32',[None,],name='side2_loss')
		front_loss=tf.placeholder('float32',[None,],name='front_loss')
		back_loss=tf.placeholder('float32',[None,],name='back_loss')
		tank_temp=tf.placeholder('float32',[None,],name='tank_temp')
		volume=tf.placeholder('float32',[None,],name='volume')
		ambient=tf.placeholder('float32',[None,],name='ambient')
		specific_gravity=tf.placeholder('float32',[None,],name='specific_gravity')
		quantity=tf.placeholder('float32',[None,],name='quantity')
		tank_row=tf.placeholder('int32',[None,],name='tank_row')
		#lookup the embedding for the categorical varibale i.e. tank_row
		tank_embedding=tf.nn.embedding_lookup(self.tank_row_embedding,tank_row)

		input_placeholders=[top_loss,bottom_loss,side1_loss,side2_loss,front_loss,back_loss]
		input_placeholders+=[tank_temp,volume,ambient,specific_gravity,quantity]
		input_layer=tf.concat(1,[tf.expand_dims(t,1) for t in input_placeholders])
		input_layer=tf.concat(1,[input_layer,tank_embedding])
		prev_nodes=int(input_layer.get_shape()[1])
		# print type(prev_nodes)
		self.W=[]
		self.B=[]
		self.options['hidden_layers']+=[1]
		prev_output=input_layer
		# print 
		for i in range(0,len(self.options['hidden_layers'])):
			self.W.append(self.init_weight(prev_nodes,self.options['hidden_layers'][i],name="W"+str(i)))
			self.B.append(self.init_bias(self.options['hidden_layers'][i],name="B"+str(i)))
			prev_nodes=self.options['hidden_layers'][i]

		layer_outputs = []
		for i in range(0,len(self.options['hidden_layers'])):
			#matrix multiplication with weights and add Bias
			output=tf.matmul(prev_output,self.W[i])+self.B[i]
			# Non Linearity to fit non linear relations between data and output
			output=tf.nn.relu(output,name="Layer_"+str(i)+"output")
			layer_outputs.append(output)
			prev_output=output

		loss=tf.sqrt(tf.reduce_mean(tf.square(tf.sub(layer_outputs[-1],actual_loss))))
		print "Loss",loss
		place_holders={
			'actual_loss'			:	actual_loss,
			'top_loss'				:	top_loss,
			'bottom_loss'			:	bottom_loss,
			'side1_loss'			:	side1_loss,
			'side2_loss'			:	side2_loss,
			'front_loss'			:	front_loss,
			'back_loss'				:	back_loss,
			'tank_temp'				:	tank_temp,
			'volume'				:	volume,
			'ambient'				:	ambient,
			'specific_gravity'		:	specific_gravity,
			'quantity'				:	quantity,
			'tank_row'				:	tank_row,
		}
		return place_holders,loss,layer_outputs[-1]


	def build_model2(self):
		input_placeholders=[]
		actual_output=tf.placeholder('float32',[None,],name='actual_ouptut')#temp_drop
		# top_loss=tf.placeholder('float32',[None,],name='top_loss')
		# bottom_loss=tf.placeholder('float32',[None,],name='bottom_loss')
		# side1_loss=tf.placeholder('float32',[None,],name='side1_loss')
		# side2_loss=tf.placeholder('float32',[None,],name='side2_loss')
		# front_loss=tf.placeholder('float32',[None,],name='front_loss')
		wind_force=tf.placeholder('float32',[None,],name='wind_force')
		tank_temp=tf.placeholder('float32',[None,],name='tank_temp')
		length=tf.placeholder('float32',[None,],name='length')
		breadth=tf.placeholder('float32',[None,],name='breadt')
		height=tf.placeholder('float32',[None,],name='height')
		ambient=tf.placeholder('float32',[None,],name='ambient')
		specific_gravity=tf.placeholder('float32',[None,],name='specific_gravity')
		quantity=tf.placeholder('float32',[None,],name='quantity')
		tank_row=tf.placeholder('int32',[None,],name='tank_row')
		tank_col=tf.placeholder('int32',[None,],name='tank_col')
		#lookup the embedding for the categorical varibale i.e. tank_row
		tank_embedding=tf.nn.embedding_lookup(self.tank_row_embedding,tank_row)
		tank_col_embedding=tf.nn.embedding_lookup(self.tank_col_embedding,tank_col)
		input_placeholders=[length,breadth,height]
		input_placeholders+=[wind_force,tank_temp,ambient,specific_gravity,quantity]
		input_layer=tf.concat(1,[tf.expand_dims(t,1) for t in input_placeholders])
		input_layer=tf.concat(1,[input_layer,tank_embedding])
		input_layer=tf.concat(1,[input_layer,tank_col_embedding])
		prev_nodes=int(input_layer.get_shape()[1])
		# print type(prev_nodes)
		self.W=[]
		self.B=[]
		self.options['hidden_layers']+=[1]
		prev_output=input_layer
		# print 
		for i in range(0,len(self.options['hidden_layers'])):
			self.W.append(self.init_weight(prev_nodes,self.options['hidden_layers'][i],name="W"+str(i)))
			self.B.append(self.init_bias(self.options['hidden_layers'][i],name="B"+str(i)))
			prev_nodes=self.options['hidden_layers'][i]

		layer_outputs = []
		for i in range(0,len(self.options['hidden_layers'])):
			#matrix multiplication with weights and add Bias
			output=tf.matmul(prev_output,self.W[i])+self.B[i]
			# Non Linearity to fit non linear relations between data and output
			output=tf.nn.relu(output,name="Layer_"+str(i)+"output")
			layer_outputs.append(output)
			prev_output=output

		loss=tf.sqrt(tf.reduce_mean(tf.square(tf.sub(layer_outputs[-1],actual_output))))
		print "Loss",loss
		place_holders={
			'actual_output'			:	actual_output,
			'tank_temp'				:	tank_temp,
			'length'				:	length,
			'breadth'				:	breadth,
			'height'				:	height,
			'ambient'				:	ambient,
			'specific_gravity'		:	specific_gravity,
			'quantity'				:	quantity,
			'tank_row'				:	tank_row,
			'tank_col'				:	tank_col,
			'wind_force'			:	wind_force
		}
		return place_holders,loss,layer_outputs[-1]








if __name__=='__main__':
	options={
	'hidden_layers':[20,10],
	'tank_embedding_dim':3,
	'tank_col_dim':3,
	}
	temp=Temp_drop_Model(options)
	temp.build_model()


