import MySQLdb
import connection
import json
from hb import models
from datetime import date,timedelta,datetime

conn = connection.get_connection()
cursor = conn.cursor(MySQLdb.cursors.DictCursor)

#from hb.copyOldData import copydata


def VoyageEntry(chp_id):
	Qry   		= "SELECT vm.vess_name,ch.voy_no,ch.total_grade,ch.heating_system,ch.voy_id from heatsolc.chp_head ch, heatsolc.vessel_master vm,heatsolc.eeoi ee,heatsolc.chp_trans ct where (vm.vess_id=ch.vess_id) and (ch.chp_id=ee.chp_id) and (ee.vess_name=vm.vess_name) and (ch.voy_no=ee.voyage_no) and (ch.chp_id=ct.chp_id) and (ee.chp_id=ct.chp_id) and ch.chp_id='"+str(chp_id)+"' order by ch.chp_id ASC"
	cursor.execute(Qry)
	kht   		= cursor.fetchone()
	vess_name 	= kht['vess_name']
	voy_no 		= kht['voy_no']
	tg    		= kht['total_grade']
	hsy 		= kht['heating_system']
	vm 			= kht['voy_id']	
	ship 		= models.Ship.objects.filter(ship_name=vess_name)[0]
	ship_id 	= ship.id	
	vg 					= models.Voyage()
	vg.ship_id 			= ship_id
	vg.total_grades 	= tg
	vg.voyage_no 		= voy_no
	vg.heating_system 	= hsy
	try:
		vmid 					= models.Voyage_Manager.objects.filter(vm_name=vm)[0]	
		vg.voyage_manager_id  	= vmid.id
		print '__________',vg.voyage_manager_id		
	except:
		pass	
	vg.save()
	
def copyVoyageData(chp_id,voy_id):	
	query = "SELECT * from chp_trans where chp_id ='"+str(chp_id)+"' order by grade_no"	
	cursor.execute(query)
	cht   = cursor.fetchall()	
	for dt in cht:	
		ir 							= models.InitialReport()						
		ir.voyage_id 				= voy_id				
		ir.cargo_grade 				= models.Cargo_Grade.objects.filter(cargo_grade_name=dt['cargo_grade_name'])[0]
		ir.etb_load_port 			= dt['etb_load_port']
		ir.etd_load_port 			= dt['etd_load_port']
		ir.eta_discharge_port 		= dt['eta_discharge_port']
		ir.etd_discharge_port 		= dt['etd_discharge_port']
		ir.laden_leg_distance 		= dt['loden_leg_dist']		
		ir.loading_port  			= dt['loading_port']
		ir.discharging_port 		= dt['discharge_port']			
		ir.quantity 				= dt['qty']
		ir.cargo_grade_no 			= dt['grade_no']
		
		try:
			ir.load_temp 	 = float(dt['ext_load_temp'])
		except:
			#ir.load_temp_txt = dt['ext_load_temp']
			ir.load_temp = 0
			
		try:
			ir.discharge_temp 	  = float(dt['temp_dispatch_port'])
		except:
			#ir.discharge_temp_txt = dt['temp_dispatch_port']
			ir.discharge_temp = 0
		try:
			ir.trans_temp = (dt['ext_load_temp'])
		except:
			ir.trans_temp = 0
		
		ir.blue_date = dt['blue_date']
		try:
			ir.cargo_grade.specific_gravity 	= float(dt['api_sp_gravity'])
		except:
			ir.cargo_grade.specific_gravity_txt = dt['api_sp_gravity']
			pass
		try:
			ir.cargo_grade.pour_point 		= float(dt['pour_point'])
		except:
			ir.cargo_grade.pour_point_txt 	= dt['pour_point']
			pass
		try:
			ir.cargo_grade.cloud_point 		= float(dt['cloud_point'])
		except:
			ir.cargo_grade.cloud_point_txt 	= dt['cloud_point']
			pass
		
		ir.cargo_grade.save()
		ir.save()
		print '_____Done'
		
			

	query = "SELECT * FROM heatsolc.dht_head where chp_id ='" + str(chp_id)+ "' order by dht_date"

	cursor.execute(query)
	dhtheads = cursor.fetchall()
	for dh in dhtheads:				
		dhead 								= models.DHT_head()
		dhead.voyage_id 					= voy_id				
		dhead.date 							= dh['dht_date']
		dhead.air_temp 						= dh['air_temp']
		dhead.sea_temp 						= dh['sw_temp']
		dhead.wind_force 					= dh['wind_force']
		dhead.deck_wetness 					= dh['deck_wetness']
		dhead.wind_direction 				= dh['rel_wind_dir']		
		dhead.vessel_speed 					= dh['vessel_speed']
		dhead.boiler_cargo_heating_foc 		= dh['bc_cargo_heating']
		dhead.boiler_non_cargo_heating_foc 	= dh['bc_non_cargo_heating']
		dhead.foc_me_aux 					= dh['foc_meaux']
		dhead.fo_rob 						= dh['fo_rob']
		
		try:
			dhead.lat = (dh['lat'])
		except:
			pass
		try:
			dhead.lon = (dh['lng'])
		except:
			pass
		try:
			dhead.steam_pressure_dm = float(dh['dm_steam_pressure'])
		except:
			pass
		try:
			dhead.condensate_temp_dm = float(dh['dm_cond_temp'])
		except:
			pass
		try:
			dhead.steam_temp_dm = float(dh['dm_steam_temp'])
		except:
			pass
		dhead.ch_FO 					= dh['cargo_heating_FO']
		dhead.ch_MGO 					= dh['cargo_heating_MGO']
		dhead.ch_LSFO 					= dh['cargo_heating_LSFO']
		dhead.ch_LSMGO 					= dh['cargo_heating_LSMGO']
		dhead.ch_total_consumption 		= dh['cargo_heating_total_fo']
		dhead.power_FO 					= dh['power_FO']
		dhead.power_MGO 				= dh['power_MGO']
		dhead.power_LSFO 				= dh['power_LSFO']
		dhead.power_LSMGO 				= dh['power_LSMGO']
		dhead.power_total_consumption 	= dh['power_total_fo']
		dhead.port_next 				= dh['next_port']				
		try:
			date_object 				= datetime.strptime(dh['eta_next_dispatch_port'],'%d/%m/%Y')
		except:
			date_object 				= dh['eta_next_dispatch_port']		
		dhead.eta_next_port 			= date_object
		dhead.port_next     			= dh['next_port']
		dhead.heating_hours 			= dh['ch_hrs_to_noon']
		dhead.save()
		
	#from hb.copyOldData import copydata

	query = "SELECT dt.*, dh.dht_date FROM dht_trans dt, dht_head dh WHERE dt.dht_id = dh.dht_id and dt.chp_id = '"+str(chp_id)+"'"
	cursor.execute(query)
	print query
	tankdht = cursor.fetchall()
	for td in tankdht:
		dtank = models.DHT_tank_wise()
		voyage = voy_id	
		try:
			dh = models.DHT_head.objects.filter(date = td['dht_date'],voyage_id=voyage).order_by('date')[0]					
			dtank.dht_head = dh						
		except:
			pass					
		try:
			tnk = models.Tank.objects.filter(tank_name = td['tank'])[0]
		except:
			tnk = models.Tank.objects.filter(tank_name = "sl")[0]
		dtank.tank = tnk
		if(td['cargo_grade'] > 0):
			try:					
				dtank.cargo = models.InitialReport.objects.filter(voyage_id = voyage, cargo_grade_no = td['cargo_grade'])[0]
			except:
				pass

		dtank.quantity 			= td['qty']
		dtank.rt_top 			= td['rt_top']
		dtank.rt_middle 		= td['rt_medium']
		dtank.rt_bottom 		= td['rt_bottom']
		dtank.mn_top			= td['mt_top']
		dtank.mn_middle 		= td['mt_medium']
		dtank.mn_bottom 		= td['mt_bottom']
		dtank.condensate_temp 	= td['steam_cond_temp']
		dtank.avg_temp 			= td['avg_temp']
		if td['remote_temp']:
			dtank.remote 		= td['remote_temp']
		else:
			dtank.remote 		=	0
		if td['menual_temp']:
			dtank.manual 		= td['menual_temp']
		else:
			dtank.manual 		= 	0		
 		dtank.save()

for u in range(600,601):
	lp = u
	QryVyD = "SELECT id from heatbank.hb_voyage where id='"+str(lp)+"' order by id ASC"
	
	cursor.execute(QryVyD)
	VyID   = cursor.fetchall()
	for x in VyID:
		voy_ID = x['id']
		QryCnt = "SELECT sh.ship_name,vg.voyage_no,vg.id FROM heatbank.hb_ship sh,heatbank.hb_voyage vg WHERE (sh.id=vg.ship_id) and vg.id='"+str(voy_ID)+"' order by vg.id"		
		cursor.execute(QryCnt)
		chk    = cursor.fetchall()			
		for c in chk:
			ship_name = c['ship_name']
			voy_no    = c['voyage_no']	
			QryD 	  = "SELECT ch.chp_id,vm.vess_name,ch.voy_no FROM chp_head ch,vessel_master vm where (vm.vess_id=ch.vess_id) and vm.vess_name='"+str(ship_name)+"' and ch.voy_no='"+str(voy_no)+"' order by ch.chp_id"
			cursor.execute(QryD)
			VoyID     = cursor.fetchall()
			chp_id    = VoyID[0]['chp_id']
			voy_id 	  = lp
			copyVoyageData(chp_id,voy_id)
			print '____________Done till',chp_id
			print '____________Done till',voy_id

# query = "SELECT distinct(ch.chp_id) from heatsolc.chp_head ch, heatsolc.vessel_master vm,heatsolc.eeoi ee,heatsolc.chp_trans ct where ee.pv_complete_date>='2014-12-01' and ee.pv_complete_date<='2014-12-31' and (vm.vess_id=ch.vess_id) and (ch.chp_id=ee.chp_id) and (ee.vess_name=vm.vess_name) and (ch.voy_no=ee.voyage_no) and (ch.chp_id=ct.chp_id) and (ee.chp_id=ct.chp_id) order by ch.chp_id ASC;"
# cursor.execute(query)
# chpids = cursor.fetchall()
# for chp in chpids:
# 	try:	
# 	 	VoyageEntry(chp['chp_id'])
# 	except:
# 		pass

#from hb.copyOldData import copydata

#delete from 566 to  569
#for repairing 579 (No heat), 589,600