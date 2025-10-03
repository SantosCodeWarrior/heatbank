from hb import views
from hb import models

#ir_details = models.InitialReport.objects.filter(voyage_id=5465)
vg_details = models.DHT_head.objects.filter(voyage_id=5465)

for x in vg_details:
	#tank_wise_temp = models.DHT_tank_wise.objects.filter(dht_head_id=x.id)
	#for c in tank_wise_temp:
	# chk = models.DHT_head.objects.filter(voyage_id=5575).count()
	# if chk>1:
	# 	db = models.DHT_head.objects.filter(voyage_id=5575).first()
	# else:
	db 	= models.DHT_head()	
	db.date 							= x.date	
	db.voyage_id 						= 5575
	db.air_temp 					 	= x.air_temp 					
	db.sea_temp 					 	= x.sea_temp 						
	db.wind_force 					 	= x.wind_force 						
	db.deck_wetness 				 	= x.deck_wetness 					
	db.wind_direction 				 	= x.wind_direction 					
	db.lat 							 	= x.lat 							
	db.lon 							 	= x.lon 							
	db.vessel_speed 				 	= x.vessel_speed 					
	db.boiler_cargo_heating_foc 	 	= x.boiler_cargo_heating_foc 		
	db.boiler_non_cargo_heating_foc 	= x.boiler_non_cargo_heating_foc
	db.foc_me_aux 						= x.foc_me_aux 						
	db.fo_rob 							= x.fo_rob 							
	db.steam_pressure_dm 				= x.steam_pressure_dm 				
	db.condensate_temp_dm 				= x.condensate_temp_dm 				
	db.steam_temp_dm 					= x.steam_temp_dm 					
	db.next_port 						= x.next_port 						
	db.eta_next_port 					= x.eta_next_port 					
	db.heating_hours 					= x.heating_hours 					
	db.ch_FO  							= x.ch_FO  							
	db.ch_MDO 							= x.ch_MDO 							
	db.ch_MGO 							= x.ch_MGO 							
	db.ch_LSFO  						= x.ch_LSFO  						
	db.ch_LSMGO  						= x.ch_LSMGO  						
	db.ch_total_consumption  			= x.ch_total_consumption  			
	db.power_FO  						= x.power_FO  						
	db.power_MGO  						= x.power_MGO  						
	db.power_LSFO  					 	= x.power_LSFO  					
	db.power_LSMGO  					= x.power_LSMGO  					
	db.power_total_consumption  		= x.power_total_consumption  		
	db.next_port_txt 					= x.next_port_txt 					
	db.eta_next_port_txt 				= x.eta_next_port_txt 				
	db.port_next 						= x.port_next 						
	db.remark 							= x.remark 							
	db.idl 							 	= x.idl 							
	db.ch_ulsfo  						= x.ch_ulsfo  						
	db.ch_vlsfo						 	= x.ch_vlsfo						
	db.power_ulsfo  					= x.power_ulsfo  					
	db.power_vlsfo						= x.power_vlsfo						
	db.power_LSMDO 					 	= x.power_LSMDO 					
	db.power_MDO                    	= x.power_MDO                   
	db.save()
	
		# db_tk = models.DHT_tank_wise()
		# db_tk.dht_head_id  					= c.id
		# db_tk.tank 			 				= c.tank	
		# db_tk.cargo  			 			= c.cargo 
		# db_tk.quantity 			 			= c.quantity
		# db_tk.rt_top 			 			= c.rt_top
		# db_tk.rt_middle  			 		= c.rt_middle 
		# db_tk.rt_bottom 			 		= c.rt_bottom
		# db_tk.mn_top 			 			= c.mn_top
		# db_tk.mn_middle 			 		= c.mn_middle
		# db_tk.mn_bottom 			 		= c.mn_bottom
		# db_tk.condensate_temp 			 	= c.condensate_temp
		# db_tk.avg_temp 			 			= c.avg_temp
		# db_tk.remote 			 			= c.remote
		# db_tk.manual 			 			= c.manual
		# db_tk.raise_temp 			 		= c.raise_temp
		# db_tk.apportionment 			 	= c.apportionment
		# db_tk.save()
		
	print '----DHT HEAD done'

	
