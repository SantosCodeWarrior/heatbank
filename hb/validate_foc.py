from hb import models


def validate_foc(prev_dht_head_id,dht_head_id,voyage_id):
	prev_dht_robs = models.DHT_ROBS.objects.filter(dht_id=prev_dht_head_id).first()
	now_dht_robs  = models.DHT_ROBS.objects.filter(dht_id=dht_head_id).first()
	# previous day ROB
	if prev_dht_robs and now_dht_robs:
		hsfo_rob_prev    = prev_dht_robs.rob_hsfo
		lsfo_rob_prev    = prev_dht_robs.rob_lsfo
		lsmgo_rob_prev   = prev_dht_robs.rob_lsmgo
		mgo_rob_prev     = prev_dht_robs.rob_mgo
		mdo_rob_prev     = prev_dht_robs.rob_mdo
		vlsfo_rob_prev   = prev_dht_robs.rob_vlsfo
		ulsfo_rob_prev   = prev_dht_robs.rob_ulsfo
		#today's ROB
		hsfo_rob_now     = now_dht_robs.rob_hsfo
		lsfo_rob_now   	 = now_dht_robs.rob_lsfo
		lsmgo_rob_now  	 = now_dht_robs.rob_lsmgo
		mgo_rob_now    	 = now_dht_robs.rob_mgo
		mdo_rob_now      = now_dht_robs.rob_mdo
		vlsfo_rob_now    = now_dht_robs.rob_vlsfo
		ulsfo_rob_now    = now_dht_robs.rob_ulsfo

		#check the validation for HSFO
		hsfo_total_now   = now_dht_robs.me_hsfo+now_dht_robs.ae_hsfo+now_dht_robs.tank_hsfo+now_dht_robs.cargo_hsfo+now_dht_robs.boiler_other_hsfo+now_dht_robs.other_hsfo+now_dht_robs.power_hsfo
		#print '_________',hsfo_total_now
		predict_hsfo_now = hsfo_rob_prev-hsfo_total_now
		diff_hsfo 		 = predict_hsfo_now-hsfo_rob_now
		#print "=======================================",round(diff_hsfo,2)
		if diff_hsfo < 0.01 and diff_hsfo > -0.01:
			#print "dsnjhbduihvshab" <0.5 and >-0.5
			hsfo_valid=1
		else:
			hsfo_valid=0
		#validation end HSFO
		#check the validation for LSFO
		lsfo_total_now=now_dht_robs.me_lsfo+now_dht_robs.ae_lsfo+now_dht_robs.tank_lsfo+now_dht_robs.cargo_lsfo+now_dht_robs.boiler_other_lsfo+now_dht_robs.other_lsfo+now_dht_robs.power_lsfo
		predict_lsfo_now=lsfo_rob_prev-lsfo_total_now
		diff_lsfo=predict_lsfo_now-lsfo_rob_now
		if diff_lsfo< 0.01 and diff_lsfo> -0.01:
			lsfo_valid=1
		else:
			lsfo_valid=0
		#validation end LSFO
		#check the validation for LSMGO
		lsmgo_total_now=now_dht_robs.me_lsmgo+now_dht_robs.ae_lsmgo+now_dht_robs.tank_lsmgo+now_dht_robs.cargo_lsmgo+now_dht_robs.boiler_other_lsmgo+now_dht_robs.other_lsmgo+now_dht_robs.power_lsmgo
		predict_lsmgo_now=lsmgo_rob_prev-lsmgo_total_now
		diff_lsmgo=predict_lsmgo_now-lsmgo_rob_now
		if diff_lsmgo< 0.01 and diff_lsmgo> -0.01:
			lsmgo_valid=1
		else:
			lsmgo_valid=0
		#validation end LSMGO
		#check the validation for mgO
		mgo_total_now=now_dht_robs.me_mgo+now_dht_robs.ae_mgo+now_dht_robs.tank_mgo+now_dht_robs.cargo_mgo+now_dht_robs.boiler_other_mgo+now_dht_robs.other_mgo+now_dht_robs.power_mgo
		predict_mgo_now=mgo_rob_prev-mgo_total_now
		diff_mgo=predict_mgo_now-mgo_rob_now
		if diff_mgo< 0.01 and diff_mgo> -0.01:
			mgo_valid=1
		else:
			mgo_valid=0
		#validation end MGO
		#check the validation for  MDO
		mdo_total_now=now_dht_robs.me_mdo+now_dht_robs.ae_mdo+now_dht_robs.tank_mdo+now_dht_robs.cargo_mdo+now_dht_robs.boiler_other_mdo+now_dht_robs.other_mdo+now_dht_robs.power_mdo
		predict_mdo_now=mdo_rob_prev-mdo_total_now
		diff_mdo=predict_mdo_now-mdo_rob_now
		if diff_mdo< 0.01 and diff_mdo> -0.01:
			mdo_valid=1
		else:
			mdo_valid=0



		vlsfo_total_now=now_dht_robs.me_vlsfo+now_dht_robs.ae_vlsfo+now_dht_robs.tank_vlsfo+now_dht_robs.cargo_vlsfo+now_dht_robs.boiler_other_vlsfo+now_dht_robs.other_vlsfo+now_dht_robs.power_vlsfo
		predict_vlsfo_now=vlsfo_rob_prev-vlsfo_total_now
		diff_vlsfo=predict_vlsfo_now-vlsfo_rob_now
		if diff_vlsfo< 0.01 and diff_vlsfo> -0.01:
			vlsfo_valid=1
		else:
			vlsfo_valid=0



		ulsfo_total_now=now_dht_robs.me_ulsfo+now_dht_robs.ae_ulsfo+now_dht_robs.tank_ulsfo+now_dht_robs.cargo_ulsfo+now_dht_robs.boiler_other_ulsfo+now_dht_robs.other_ulsfo+now_dht_robs.power_ulsfo
		predict_ulsfo_now=ulsfo_rob_prev-ulsfo_total_now
		diff_ulsfo=predict_ulsfo_now-ulsfo_rob_now
		if diff_ulsfo< 0.01 and diff_ulsfo> -0.01:
			ulsfo_valid=1
		else:
			ulsfo_valid=0

			#validation end MDO
		#print hsfo_valid
		#print lsfo_valid
		#print lsmgo_valid
		#print mgo_valid
		#print mdo_valid
		# if hsfo_rob_now!=0:
		# 	if hsfo_valid==1 and lsfo_valid==1 and lsmgo_valid==1 and mgo_valid==1 and mdo_valid==1:
		# 		final_valid = 1 #green
		# 	else:
		# 		final_valid = 0 #red
		# else:
		# 	final_valid = '2'
		# #print final_valid
		#if hsfo_rob_now!=0:
		if hsfo_rob_now!=0 or lsfo_rob_now!=0 or mgo_rob_now!=0 or lsmgo_rob_now!=0 or mdo_rob_now!=0 or vlsfo_rob_now!=0 or ulsfo_rob_now!=0:
			if hsfo_valid==1 and lsfo_valid==1 and lsmgo_valid==1 and mgo_valid==1 and mdo_valid==1 and vlsfo_valid==1 and ulsfo_valid==1:
				final_valid = 1 #green
			else:
				final_valid = 0 #red
		else:
			final_valid = '2'

		#print '__________fffff',final_valid
		return {
			'me_hsfo'	 		: round(now_dht_robs.me_hsfo,1),
			'ae_hsfo'	 		: round(now_dht_robs.ae_hsfo,1),
			'tank_hsfo'	 		: round(now_dht_robs.tank_hsfo,1),
		#	'blst_hsfo'	 		: round(now_dht_robs.blst_hsfo,1),
			'cargo_hsfo' 		: round(now_dht_robs.cargo_hsfo,1),
			'boiler_other_hsfo' : round(now_dht_robs.boiler_other_hsfo,1),

			#'blst_vlsfo'		: round(now_dht_robs.blst_vlsfo,1),
		#	'blst_ulsfo'		: round(now_dht_robs.blst_ulsfo,1),
			'ae_vlsfo'			: round(now_dht_robs.ae_vlsfo,1),
			'ae_ulsfo'			: round(now_dht_robs.ae_ulsfo,1),
			'tank_vlsfo'		: round(now_dht_robs.tank_vlsfo,1),
			'tank_ulsfo'		: round(now_dht_robs.tank_ulsfo,1),
			'cargo_vlsfo'		: round(now_dht_robs.cargo_vlsfo,1),
			'cargo_ulsfo'		: round(now_dht_robs.cargo_ulsfo,1),
			'boiler_other_vlsfo': round(now_dht_robs.boiler_other_vlsfo,1),
			'boiler_other_ulsfo': round(now_dht_robs.boiler_other_ulsfo,1),

			'power_hsfo'		: round(now_dht_robs.power_hsfo,1),
			'power_lsfo'		: round(now_dht_robs.power_lsfo,1),
			'power_vlsfo'		: round(now_dht_robs.power_vlsfo,1),
			'power_ulsfo'		: round(now_dht_robs.power_ulsfo,1),
			'power_mgo'			: round(now_dht_robs.power_mgo,1),
			'power_lsmgo'		: round(now_dht_robs.power_lsmgo,1),
			'power_mdo'			: round(now_dht_robs.power_mdo,1),


			'other_hsfo'       : round(now_dht_robs.other_hsfo,1),
			'other_lsfo'       : round(now_dht_robs.other_lsfo,1),
			'other_vlsfo'      : round(now_dht_robs.other_vlsfo,1),
			'other_ulsfo'      : round(now_dht_robs.other_ulsfo,1),
			'other_mgo'        : round(now_dht_robs.other_mgo,1),
			'other_lsmgo'      : round(now_dht_robs.other_lsmgo,1),
			'other_mdo'        : round(now_dht_robs.other_mdo,1),


			'me_vlsfo'          : round(now_dht_robs.me_vlsfo,1),
			'me_ulsfo'          : round(now_dht_robs.me_ulsfo,1),

			'me_lsfo'	 		: round(now_dht_robs.me_lsfo,1),
			'ae_lsfo'	 		: round(now_dht_robs.ae_lsfo,1),
			'tank_lsfo'	 		: round(now_dht_robs.tank_lsfo,1),
		#	'blst_lsfo'	 		: round(now_dht_robs.blst_lsfo,1),
			'cargo_lsfo' 		: round(now_dht_robs.cargo_lsfo,1),
			'boiler_other_lsfo' : round(now_dht_robs.boiler_other_lsfo,1),

			'me_lsmgo'	 		: round(now_dht_robs.me_lsmgo,1),
			'ae_lsmgo'	 		: round(now_dht_robs.ae_lsmgo,1),
			'tank_lsmgo' 		: round(now_dht_robs.tank_lsmgo,1),
			#'blst_lsmgo' 		: round(now_dht_robs.blst_lsmgo,1),
			'cargo_lsmgo'		: round(now_dht_robs.cargo_lsmgo,1),
			'boiler_other_lsmgo' : round(now_dht_robs.boiler_other_lsmgo,1),

			'me_mgo'	 		: round(now_dht_robs.me_mgo,1),
			'ae_mgo'	 		: round(now_dht_robs.ae_mgo,1),
			'tank_mgo'	 		: round(now_dht_robs.tank_mgo,1),
		#	'blst_mgo'	 		: round(now_dht_robs.blst_mgo,1),
			'cargo_mgo'	 		: round(now_dht_robs.cargo_mgo,1),
			# 'cargo_vlsfo' 		: round(now_dht_robs.cargo_vlsfo,1),
			# 'cargo_ulsfo' 		: round(now_dht_robs.cargo_ulsfo,1),
			'boiler_other_mgo'  : round(now_dht_robs.boiler_other_mgo,1),

			'me_mdo'	 		: round(now_dht_robs.me_mdo,1),
			'ae_mdo'	 		: round(now_dht_robs.ae_mdo,1),
			'tank_mdo'	 		: round(now_dht_robs.tank_mdo,1),
		#	'blst_mdo'	 		: round(now_dht_robs.blst_mdo,1),
			'cargo_mdo'	 		: round(now_dht_robs.cargo_mdo,1),
			'boiler_other_mdo'  : round(now_dht_robs.boiler_other_mdo,1),

			'hsfo_valid'  		: round(hsfo_valid,1),
			'lsfo_valid'  		: round(lsfo_valid,1),
			'lsmgo_valid' 		: round(lsmgo_valid,1),
			'mgo_valid'   		: round(mgo_valid,1),
			'mdo_valid'   		: round(mdo_valid,1),
			'vlsfo_valid'   	: round(vlsfo_valid,1),
			'ulsfo_valid'   	: round(ulsfo_valid,1),
			'final_valid' 		: final_valid,

			'hsfo_total_now'  	: round(hsfo_total_now,1),
			'lsfo_total_now'  	: round(lsfo_total_now,1),
			'lsmgo_total_now' 	: round(lsmgo_total_now,1),
			'mgo_total_now'   	: round(mgo_total_now,1),
			'mdo_total_now'   	: round(mdo_total_now,1),
			'vlsfo_total_now'   : round(vlsfo_total_now,1),
			'ulsfo_total_now'   : round(ulsfo_total_now,1),

			'hsfo_rob_prev'	  	: round(hsfo_rob_prev,1),
			'lsfo_rob_prev'   	: round(lsfo_rob_prev,1),
			'lsmgo_rob_prev'  	: round(lsmgo_rob_prev,1),
			'mgo_rob_prev'    	: round(mgo_rob_prev,1),
			'mdo_rob_prev'    	: round(mdo_rob_prev,1),
			'vlsfo_rob_prev'   	: round(vlsfo_rob_prev,1),
			'ulsfo_rob_prev'   	: round(ulsfo_rob_prev,1),


			'predict_hsfo_now'  : round(predict_hsfo_now,1),
			'predict_lsfo_now'  : round(predict_lsfo_now,1),
			'predict_lsmgo_now' : round(predict_lsmgo_now,1),
			'predict_mgo_now'   : round(predict_mgo_now,1),
			'predict_mdo_now'   : round(predict_mdo_now,1),
			'predict_vlsfo_now' : round(predict_vlsfo_now,1),
			'predict_ulsfo_now' : round(predict_ulsfo_now,1),

			'hsfo_rob_now' 		: round(hsfo_rob_now,1),
			'lsfo_rob_now' 		: round(lsfo_rob_now,1),
			'mgo_rob_now' 		: round(mgo_rob_now,1),
			'lsmgo_rob_now' 	: round(lsmgo_rob_now,1),
			'mdo_rob_now' 		: round(mdo_rob_now,1),
			'vlsfo_rob_now' 	: round(vlsfo_rob_now,1),
			'ulsfo_rob_now' 	: round(ulsfo_rob_now,1),

			'diff_hsfo' 		: round(diff_hsfo,1),
			'diff_lsfo' 		: round(diff_lsfo,1),
			'diff_lsmgo' 		: round(diff_lsmgo,1),
			'diff_mgo' 			: round(diff_mgo,1),
			'diff_mdo' 			: round(diff_mdo,1),
			'diff_vlsfo' 		: round(diff_vlsfo,1),
			'diff_ulsfo' 		: round(diff_ulsfo,1),
		}
	else:

		return 0
