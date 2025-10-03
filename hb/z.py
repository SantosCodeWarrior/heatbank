# from hb import views
# from hb import models

# voyages_list=models.Voyage.objects.filter(id__gte=2326)
# for v in voyages_list:

# 	if v.ship.pool.client.id!=1:
# 		continue
# 	initial_report_all=models.InitialReport.objects.filter(voyage=v)
# 	chp_end_date = models.InitialReport.objects.filter(voyage = v).order_by('-chp_end_date').first()
# 	if chp_end_date is None:
# 		chp_end_date=None
# 	else:
# 		chp_end_date=chp_end_date.chp_end_date

# 	heated_quantity=0
# 	for ir_d in initial_report_all:
# 		if ir_d.trans_temp!=0.0 and ir_d.trans_temp!="":
# 			heated_quantity+=ir_d.quantity

# 	chp_data=models.CargoHeatingPlan.objects.filter(voyage=v)
# 	for c in chp_data:
# 		if chp_end_date is not None:
# 			if c.date>chp_end_date:
# 				c_foc=c.foc
# 				total_foc=c.total_foc
# 			else:
# 				if c.heating_hours is None or c.heating_hours==0:
# 					if c.total_foc is not None and c.total_foc!=0:
# 						dht=models.DHT_head.objects.filter(voyage=v,date=c.date).first()
# 						if dht is not None:
# 							foc=dht.boiler_cargo_heating_foc
# 						else:
# 							foc=0.0
# 						if heated_quantity!=0:
# 							c_foc=foc/heated_quantity*c.cargo.quantity
# 							total_foc=foc
# 						else:
# 							c_foc=0.0
# 							total_foc=0.0
# 					else:
# 						c_foc=c.foc
# 						total_foc=c.total_foc
# 				else:
# 					c_foc=c.foc
# 					total_foc=c.total_foc
# 		check_exist=models.api_chp.objects.filter(voyage=v,cargo=c.cargo,date=c.date)
# 		if len(check_exist)>0:
# 			check_exist.delete()
# 		save_chp = models.api_chp()
# 		save_chp.date 				= c.date
# 		save_chp.temperature 		= c.temperature
# 		save_chp.foc 				= c_foc
# 		save_chp.condensate_temp 	= c.condensate_temp
# 		save_chp.cargo_qty 			= c.cargo_qty
# 		save_chp.heating_hours 		= c.heating_hours
# 		save_chp.update_date 		= c.update_date
# 		save_chp.heat_from 			= c.heat_from
# 		save_chp.heat_to 			= c.heat_to
# 		save_chp.boiler_load 		= c.boiler_load
# 		save_chp.boiler_eff 		= c.boiler_eff
# 		save_chp.cargo_id 			= c.cargo_id
# 		save_chp.voyage_id 			= c.voyage_id
# 		save_chp.total_foc 			= total_foc
# 		save_chp.power_pack 		= c.power_pack
# 		save_chp.idl 				= c.idl
# 		save_chp.rec_heating_hours 	= c.rec_heating_hours
# 		save_chp.air_temp 			= c.air_temp
# 		save_chp.sea_temp 			= c.sea_temp
# 		save_chp.wind_dir 			= c.wind_dir
# 		save_chp.wind_force 		= c.wind_force
# 		save_chp.chk_veg 			= c.chk_veg
# 		save_chp.view_part			= c.view_part
# 		print( '_______Saving')
# 		#save_chp.save()

# def do_it():
# 	chp_details = models.CargoHeatingPlan.objects.filter(voyage_id=1)
# 	for x in chp_details:
# 		save_chp = models.api_chp()
# 		save_chp.date 				= x.date
# 		save_chp.temperature 		= x.temperature
# 		save_chp.foc 				= x.foc
# 		save_chp.condensate_temp 	= x.condensate_temp
# 		save_chp.cargo_qty 			= x.cargo_qty
# 		save_chp.heating_hours 		= x.heating_hours
# 		save_chp.update_date 		= x.update_date
# 		save_chp.heat_from 			= x.heat_from
# 		save_chp.heat_to 			= x.heat_to
# 		save_chp.boiler_load 		= x.boiler_load
# 		save_chp.boiler_eff 		= x.boiler_eff
# 		save_chp.cargo_id 			= x.cargo_id
# 		save_chp.voyage_id 			= x.voyage_id
# 		save_chp.total_foc 			= x.total_foc
# 		save_chp.power_pack 		= x.power_pack
# 		save_chp.idl 				= x.idl
# 		save_chp.rec_heating_hours 	= x.rec_heating_hours
# 		save_chp.air_temp 			= x.air_temp
# 		save_chp.sea_temp 			= x.sea_temp
# 		save_chp.wind_dir 			= x.wind_dir
# 		save_chp.wind_force 		= x.wind_force
# 		save_chp.chk_veg 			= x.chk_veg
# 		save_chp.view_part			= x.view_part
# 		print '_______Saving'
# 		save_chp.save()
from hb import views
from hb import models


# vessel_details = models.Ship.objects.all()
# for x in vessel_details:
# 	ship = models.insert_address.objects.filter(ship_name=x.ship_name).first()
# 	try:
# 		ship_entry = models.account_tab_entry.objects.filter(account_tab=ship.account_name).first()
# 		x.account_id = ship_entry
# 	except:
# 		x.account_id  = None
# 	x.save()
# 	print '=========Saving',x

vg_details = models.Ship.objects.all()
for x in vg_details:
	if x.dead_weight>=10000 and x.dead_weight<=45000:
		ship_class = 'Handysize'

	if x.dead_weight>=45001 and x.dead_weight<=75000:
		ship_class = 'Panamax'

	if x.dead_weight>=75001 and x.dead_weight<=120000:
		ship_class = 'Aframax'

	if x.dead_weight>=120001 and x.dead_weight<=200000:
		ship_class = 'Suezmax'

	if x.dead_weight>=200001 and x.dead_weight<=320000:
		ship_class = 'VLCC'

	if x.dead_weight>=320001:
		ship_class = 'ULCC'

	x.ship_class = ship_class
	x.save()
	print '-----Saving'

	# Handysize: 10,000 to 45,000 DWT
	# Panamax: 45,001 to 75,000 DWT
	# Aframax: 75,001 to 120,000 DWT
	# Suezmax: 120,001 to 200,000 DWT
	# Very Large Crude Carrier (VLCC): 200,001 to 320,000 DWT
	# Ultra Large Crude Carrier (ULCC): 320,001 DWT and above
