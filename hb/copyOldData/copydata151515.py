import MySQLdb
import connection
import json
from hb import models
from datetime import date,timedelta,datetime

conn = connection.get_connection()
cursor = conn.cursor(MySQLdb.cursors.DictCursor)

def VoyageEntry(chp_id):
	Qry   			 	= "SELECT vm.vess_name,ch.voy_no,ch.total_grade,ch.heating_system,ch.voy_id from heatsolc.chp_head ch, heatsolc.vessel_master vm,heatsolc.eeoi ee,heatsolc.chp_trans ct where (vm.vess_id=ch.vess_id) and (ch.chp_id=ee.chp_id) and (ee.vess_name=vm.vess_name) and (ch.voy_no=ee.voyage_no) and (ch.chp_id=ct.chp_id) and (ee.chp_id=ct.chp_id) and ch.chp_id='"+str(chp_id)+"' order by ch.chp_id ASC"
	cursor.execute(Qry)   	  		
	kht   			 	= cursor.fetchone()
	vess_name 		 	= kht['vess_name']
	voy_no 			 	= kht['voy_no']
	tg    			 	= kht['total_grade']
	hsy 			 	= kht['heating_system']
	vm 				 	= kht['voy_id']
	ship 			 	= models.Ship.objects.filter(ship_name=vess_name)[0]
	ship_id 		 	= ship.id
	vg 				 	= models.Voyage()
	vg.ship_id 		 	= ship_id
	vg.total_grades  	= tg
	vg.voyage_no 	 	= voy_no
	vg.heating_system  	= hsy
	try:
		vmid 					= models.Voyage_Manager.objects.filter(vm_name=vm)[0]
		vg.voyage_manager_id  	= vmid.id
		print '__________Voyage Manager ID',vg.voyage_manager_id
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
		try:
			ir.cargo_grade 			= models.Cargo_Grade.objects.filter(cargo_grade_name=dt['cargo_grade_name'])[0]
		except:
			pass
		ir.etb_load_port 			= dt['etb_load_port']
		ir.etd_load_port 			= dt['etd_load_port']
		ir.eta_discharge_port 		= dt['eta_discharge_port']
		ir.etd_discharge_port 		= dt['etd_discharge_port']
		ir.laden_leg_distance 		= dt['loden_leg_dist']
		ir.loading_port  			= dt['loading_port']
		ir.discharging_port 		= dt['discharge_port']
		try:		
			ir.quantity 		    = float(dt['qty'])
		except:
			ir.quantity = 0.0
			pass
		ir.cargo_grade_no 		    = dt['grade_no']
		
		try:
			ir.load_temp 		    = float(dt['ext_load_temp'])
		except:
			pass
			
		try:
			ir.discharge_temp 	    = float(dt['temp_dispatch_port'])
		except:			
			pass
		try:
			ir.trans_temp 		    = float(dt['temp_during_transit'])
		except:
			pass
		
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
				

	query 	 = "SELECT * FROM heatsolc.dht_head where chp_id ='" + str(chp_id)+ "' order by dht_date"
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

	query   = "SELECT dt.*, dh.dht_date FROM dht_trans dt, dht_head dh WHERE dt.dht_id = dh.dht_id and dt.chp_id = '"+str(chp_id)+"'"
	cursor.execute(query)
	print query
	tankdht = cursor.fetchall()
	for td in tankdht:
		dtank  = models.DHT_tank_wise()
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

	

def copyCHPPlan(chp_id,voy_id):
	query  = "SELECT pm.proj_date,pm.grade_no,pm.grade_temp,pm.fo_cons_cargo_grade,pm.condensate_temp_cargo,pcs.total_hours,pm.total_focons,pcs.cargo_qty,pcs.heating_schedule_from,pcs.heating_schedule_to,ph.date1,ph.id FROM projected_chp_santosh pcs, projected_middle pm,projected_head ph WHERE pm.chp_id='"+str(chp_id)+"' AND (pm.chp_id=pcs.chp_id) AND (pm.pid=pcs.pid) AND (pm.chp_id=ph.chp_id) AND (pcs.chp_id=ph.chp_id) AND (pm.proj_date=pcs.proj_date) ORDER BY ph.id"
	cursor.execute(query)
	cht    = cursor.fetchall()
	try:
		p_id   = cht[0]['id']
	except:
		pass
	voyage = models.Voyage.objects.filter(id=voy_id)[0]	
	for dt in cht:
		plan = models.CargoHeatingPlan()
		if p_id==dt['id']:			
			plan.date 				= dt['proj_date']
			plan.temperature 		= dt['grade_temp']			
			plan.total_foc 			= dt['total_focons']		
						
			try:
				plan.cargo_qty 		= float(dt['cargo_qty'])
			except:
				plan.cargo_qty		=	0
				pass			
			plan.heating_hours 		= dt['total_hours']
			plan.update_date 		= dt['date1']
			plan.heat_from 			= dt['heating_schedule_from']
			plan.heat_to 			= dt['heating_schedule_to']
			plan.boiler_load		= 0
			plan.boiler_eff 		= 0	
			try:
				plan.cargo 			= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no=dt['grade_no'])[0]
			except:
				pass
			plan.voyage 			= voyage						
			plan.save()
			
		else:
			p_id 					= dt['id']			
			plan.date 				= dt['proj_date']
			plan.temperature 		= dt['grade_temp']			
			plan.total_foc 			= dt['total_focons']	

			try:
				plan.cargo_qty 		= float(dt['cargo_qty'])
			except:
				plan.cargo_qty		=	0
				pass
			plan.heating_hours 		= dt['total_hours']		
			plan.update_date 		= dt['date1'] - timedelta(days=1) 
			plan.heat_from 			= dt['heating_schedule_from']
			plan.heat_to 			= dt['heating_schedule_to']
			plan.boiler_load		= 0
			plan.boiler_eff 		= 0			
			try:
				plan.cargo			= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no=dt['grade_no'])[0]			
			except:
				pass
			plan.voyage 			= voyage			
			plan.save()

		query 					= "SELECT MAX(pm.pid),pm.grade_no,pm.CHP_FO,pm.chp_start_date,pm.chp_end_date,ee.pv_complete_date,ee.chp_id,ee.vess_name,ee.voyage_no FROM projected_middle pm, eeoi ee WHERE pm.chp_id='"+str(chp_id)+"' AND (ee.chp_id=pm.chp_id) GROUP BY pm.grade_no ORDER BY grade_no"
		cursor.execute(query)
		chp_start_end 			= cursor.fetchall()	
		for start in chp_start_end:		
			ed      			= models.InitialReport.objects.filter(voyage__ship__ship_name=start['vess_name'],voyage__voyage_no=start['voyage_no'],cargo_grade_no=start['grade_no'])[0]		
			ed.chp_start_date  	= start['chp_start_date'] 
			ed.chp_end_date     = start['chp_end_date']
			print '_________Start Date',ed.chp_start_date
			print '___________End Date',ed.chp_end_date
			ed.save()

			#===================================== for Additional FO ===========================================================
			# QryMnt   				= "SELECT CHP_FO FROM heatsolc.projected_middle where chp_id='"+str(chp_id)+"' and pid=(SELECT MAX(pid) FROM projected_middle where chp_id='"+str(chp_id)+"') order by chp_fo desc limit 1"
			# cursor.execute(QryMnt)
			# chpfo  					= cursor.fetchall()
			# chp_fo 					= chpfo[0]['CHP_FO']	
			# QryDnt                  = "SELECT MAX(chp_end_date) FROM heatsolc.projected_middle where chp_id='"+str(chp_id)+"'"
			# cursor.execute(QryDnt)
			# endDate  				= cursor.fetchall()
			# chpDate 				= endDate[0]['MAX(chp_end_date)']
			# if chp_fo!=None:
			# 	plans 				= models.CargoHeatingPlan.objects.filter(voyage=voyage)[0]
			# 	plans.foc  			= chp_fo
			# 	try:
			# 		plans.date 			= chpDate + timedelta(days=1)
			# 	except:
			# 		pass
			# 	plans.cargo_qty     = 0
			# 	plans.temperature   = 0
			# 	plans.heat_to       = ''
			# 	plans.heating_hours = 0
			# 	plans.total_foc     = 0		
			# 	QryDt               = "SELECT update_date FROM heatbank.hb_cargoheatingplan where voyage_id='"+str(voyage)+"' and update_date=(SELECT MAX(update_date) FROM heatbank.hb_cargoheatingplan where voyage_id='"+str(voyage)+"') limit 1"
			# 	cursor.execute(QryDt) 	
			# 	chpDate  			= cursor.fetchall()
			# 	chp_date 			= chpDate[0]['update_date']		
			# 	plans.update_date 	= chp_date + timedelta(days=1)		
			# 	plans.save()		
			# else:
			# 	print 'ok'

def copyStartEndDate(chp_id,voy_id):
	query  = "SELECT MAX(pm.pid),pm.grade_no,pm.CHP_FO,pm.chp_start_date,pm.chp_end_date,ee.pv_complete_date,ee.chp_id,ee.vess_name,ee.voyage_no FROM projected_middle pm, eeoi ee WHERE pm.chp_id='"+str(chp_id)+"' AND (ee.chp_id=pm.chp_id) GROUP BY pm.grade_no ORDER BY grade_no"
	#query  = "SELECT vm.vess_name,ch.voy_no, pt.actual_focons_maintain, pt.actual_focons_toraise,pt.grade_no FROM post_voyages_head ph,post_voyages_trans pt,chp_head ch,vessel_master vm where ch.chp_id='"+str(chp_id)+"' and (ph.vessel_id=ch.vess_id) and (pt.chp_id=ch.chp_id) and (vm.vess_id=ch.vess_id) and (vm.vess_id=ph.vessel_id) group by pt.grade_no order by pt.grade_no"
	#query   = "SELECT vess_name,voy_no,bench_mark,grade_no from bench_mark where chp_id='"+str(chp_id)+"'  order by grade_no"
	#query  = "SELECT grade_no,cargo_temp_trans FROM heatsolc.post_voyages_trans where chp_id='"+str(chp_id)+"' group by grade_no"
	cursor.execute(query)
	chp_start_end = cursor.fetchall()	
	for start in chp_start_end:	
		try:	
			#ed  =	models.InitialReport.objects.filter(voyage_id=voy_id, cargo_grade_no=start['grade_no'])[0]
			ed 	=	models.Voyage.objects.filter(id=voy_id)[0]	
		except:
			pass
		try:
			#ed.actual_benchmark 	= start['bench_mark']
			ed.pv_complete_date 	= start['pv_complete_date']
			#ed.trans_temp = start['cargo_temp_trans']
			print '_______',ed.pv_complete_date		
		except:
			pass		
		ed.save()


def copyFOCPlan(chp_id,voy_id):
	# voyage = models.Voyage.objects.filter(id=voy_id)[0]
	# grd    = voyage.total_grades	
	Qry  = "SELECT proj_date,fo_cons_cargo_grade,grade_no from projected_middle where chp_id='"+str(chp_id)+"' and pid=(SELECT max(pid) from projected_middle where chp_id='"+str(chp_id)+"')"
	cursor.execute(Qry)	
	try:
		mfoc  = cursor.fetchall()
	except:
		pass
	for c in mfoc:
		try:
			ir      = models.InitialReport.objects.filter(voyage_id=voy_id,cargo_grade_no=c['grade_no'])[0]
			pl 		= models.CargoHeatingPlan.objects.filter(voyage_id=voy_id,date=c['proj_date'],cargo_id=ir.id).order_by('-update_date')[0]
			pl.foc 	= c['fo_cons_cargo_grade']
			print '______CHP ID Done till',chp_id
			print '______Voy ID Done till',voy_id
			print '______________________________'
			pl.save()		
		except:
			pass


# from hb.copyOldData import copydata


# for u in range(1498,1499):
# 	lp     = u
# 	QryVyD = "SELECT id from heatbank.hb_voyage where id='"+str(lp)+"' order by id ASC"	
# 	cursor.execute(QryVyD)
# 	VyID   = cursor.fetchall()
# 	for x in VyID:
# 		voy_ID = x['id']
# 		QryCnt = "SELECT sh.ship_name,vg.voyage_no,vg.id FROM heatbank.hb_ship sh,heatbank.hb_voyage vg WHERE (sh.id=vg.ship_id) and vg.id='"+str(voy_ID)+"' order by vg.id"		
# 		cursor.execute(QryCnt)
# 		chk    = cursor.fetchall()			
# 		for c in chk:
# 			ship_name = c['ship_name']
# 			voy_no    = c['voyage_no']	
# 			QryD	  = "SELECT ch.chp_id,vm.vess_name,ch.voy_no FROM chp_head ch,vessel_master vm where (vm.vess_id=ch.vess_id) and vm.vess_name='"+str(ship_name)+"' and ch.voy_no='"+str(voy_no)+"' order by ch.chp_id"
# 			cursor.execute(QryD)
# 			VoyID     = cursor.fetchall()
# 			chp_id    = VoyID[0]['chp_id']
# 			voy_id 	  = lp
			
# 			#copyStartEndDate(chp_id,voy_id)
# 			#copyVoyageData(chp_id,voy_id)
# 			copyCHPPlan(chp_id,voy_id)
# 			#copyFOCPlan(chp_id,voy_id)
# 			print '____________________________________'
# 			print '____________CHP ID Done till',chp_id
# 			print '____________Voy ID Done till',voy_id
# 			print '____________________________________'	




#query  = "SELECT distinct(ch.chp_id) from heatsolc.chp_head ch, heatsolc.vessel_master vm,heatsolc.eeoi ee,heatsolc.chp_trans ct where ee.pv_complete_date>='2013-01-01' and ee.pv_complete_date<='2013-12-31' and (vm.vess_id=ch.vess_id) and (ch.chp_id=ee.chp_id) and (ee.vess_name=vm.vess_name) and (ch.voy_no=ee.voyage_no) and (ch.chp_id=ct.chp_id) and (ee.chp_id=ct.chp_id) order by ch.chp_id ASC;"
# query  = "SELECT (chp_id) from heatsolc.chp_head where chp_id='456'  order by chp_id ASC"
# cursor.execute(query)
# chpids = cursor.fetchall()
# for chp in chpids:
# 	try:	
# 	 	VoyageEntry(chp['chp_id'])
# 	except:
# 		pass

#########################################################################################################
# # def CHP_PROJ_HEAD(chp_id):
# # 	Qry1 	= "SELECT count(id) FROM projected_head WHERE chp_id='"+str(chp_id)+"'"
# # 	cursor.execute(Qry1)
# # 	t1 		= cursor.fetchall()
# # 	count 	= t1[0]['count(id)']

# # # ########################################################################################################

# # 	for x in range(0,count):
# # 		Qry 		= "SELECT id,date1 FROM projected_head WHERE chp_id='"+str(chp_id)+"' order by id"
# # 		cursor.execute(Qry)
# # 		up 			= cursor.fetchall()
# # 		update_date = up[0]['date1']
# # 		pid 		= up[x]['id']
# # 		change_date = update_date + timedelta(days=x)	
# # 		Qry2 		= "UPDATE projected_head set date1='"+str(change_date)+"' WHERE id='"+str(pid)+"' and chp_id='"+str(chp_id)+"'"
# # 		cursor.execute(Qry2)
# # 		update1 	= cursor.fetchall()
# # 		print '_____',Qry2	


# #query  = "SELECT distinct(ch.chp_id) from heatsolc.chp_head ch, heatsolc.vessel_master vm,heatsolc.eeoi ee,heatsolc.chp_trans ct where ee.pv_complete_date>='2013-01-01' and ee.pv_complete_date<='2013-12-31' and (vm.vess_id=ch.vess_id) and (ch.chp_id=ee.chp_id) and (ee.vess_name=vm.vess_name) and (ch.voy_no=ee.voyage_no) and (ch.chp_id=ct.chp_id) and (ee.chp_id=ct.chp_id) order by ch.chp_id ASC;"
# query  = "SELECT (chp_id) from heatsolc.chp_head where chp_id='1264'  order by chp_id ASC"
# cursor.execute(query)
# chpids = cursor.fetchall()
# for chp in chpids:
# 	try:	
# 	 	CHP_PROJ_HEAD(chp['chp_id'])
# 	except:
# 		pass

for x in range(1350,1351):
	voyage_id = x
	md 		  = models.Voyage.objects.filter(id=voyage_id)[0]
	ship_id	  = md.ship_id
	ship_det  = models.Ship.objects.filter(id=ship_id)[0]
	ship_name = ship_det.ship_name
	voyage_no = md.voyage_no
	ship_name = ship_name
	voy_no    = voyage_no	
	QryD	  = "SELECT ch.chp_id,vm.vess_name,ch.voy_no,ch.total_grade FROM chp_head ch,vessel_master vm where (vm.vess_id=ch.vess_id) and vm.vess_name='"+str(ship_name)+"' and ch.voy_no='"+str(voy_no)+"' order by ch.chp_id"
	cursor.execute(QryD)
	VoyID     = cursor.fetchall()
	chp_id    = VoyID[0]['chp_id']
	tg 		  = VoyID[0]['total_grade']
	#####__________________from CHP Trans 
	Qry	      = "SELECT ch.chp_id,vm.vess_name,ch.voy_no FROM chp_head ch,vessel_master vm where (vm.vess_id=ch.vess_id) and vm.vess_name='"+str(ship_name)+"' and ch.voy_no='"+str(voy_no)+"' order by ch.chp_id"
	cursor.execute(Qry)
	ir_det    = cursor.fetchall()
	chp_id    = ir_det[0]['chp_id']

	for c in range(0,tg):
		Qry	       = "SELECT ext_load_temp,temp_during_transit,temp_dispatch_port,chp_id FROM heatsolc.chp_trans where chp_id='"+str(chp_id)+"' order by grade_no"
		cursor.execute(Qry)
		ir_det     = cursor.fetchall()
		load_temp  = ir_det[0]['ext_load_temp']
		trans_temp = ir_det[0]['temp_during_transit']
		disch_temp = ir_det[0]['temp_dispatch_port']
		chp_id 	   = ir_det[0]['chp_id']

		ir_update = models.InitialReport.objects.filter(voyage_id=voyage_id)[0]
		ir_update.load_temp 	 = load_temp		
		ir_update.trans_temp 	 = trans_temp
		ir_update.discharge_temp = disch_temp
		print '__________Load Temp',ir_update.load_temp
		print '_________Trans Temp',ir_update.trans_temp
		print '_________Disch Temp',ir_update.discharge_temp
		print '_________Voy ID',voyage_id, '_______CHP_ID',chp_id
		print '_________Done'
		ir_update.save()


#from hb.copyOldData import copydata