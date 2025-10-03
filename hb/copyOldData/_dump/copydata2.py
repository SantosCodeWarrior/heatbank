import MySQLdb
import connection
import json
from hb import models
from datetime import date,timedelta,datetime
from array import *

conn = connection.get_connection()
cursor = conn.cursor(MySQLdb.cursors.DictCursor)

def copyClients():
	query = "SELECT * FROM customer_master"
	cursor.execute(query)
	clients = cursor.fetchall()
	models.Pool.objects.all().delete()
	models.Client.objects.all().delete()
	for client in clients:
		cl 				= models.Client()
		cl.client_name 	= client['cust_name']
		cl.save()

def copyPools():
	clients = models.Client.objects.all()
	models.Pool.objects.all().delete()
	for client in clients:
		pool 			= models.Pool()
		pool.client 	= client
		pool.pool_name 	= client.client_name
		pool.save()
		print pool

def copyVesselData():
	query = "select vm.vess_name, dm.*,  cm.cust_name from vessel_master vm, customer_master cm, dimensionmaster dm where vm.cust_id = cm.cust_id and dm.vess_id = vm.vess_id"
	cursor.execute(query)
	vessels = cursor.fetchall()
	models.Ship.objects.all().delete()
	for vessel in vessels:
		ship 				= models.Ship()
		ship.ship_name 		= vessel['vess_name']
		pool 				= models.Pool.objects.filter( pool_name = vessel['cust_name'])[0]
		ship.pool 			= pool
		ship.loa 			= vessel['ShipLOA']
		ship.width 			= vessel['ShipMWidth']
		ship.depth 			= vessel['Depth']
		ship.dead_weight 	= vessel['DWT']
		ship.num_of_tanks 	= vessel['NumOfTanks']
		ship.save()

def addMoreShips():
	query = "select vm.cust_id, vm.vess_name, cm.cust_name from vessel_master vm, customer_master cm where vm.cust_id = cm.cust_id"
	cursor.execute(query)
	ships = cursor.fetchall()
	for ship in ships:
		vess = models.Ship.objects.filter(ship_name = ship['vess_name'])
		if len(vess) == 0:
			vess1 			= models.Ship()
			pool 			= models.Pool.objects.filter( pool_name = ship['cust_name'])[0]
			vess1.ship_name = ship['vess_name']
			vess1.pool 		= pool
			vess1.save()

def copyVoyageManager():
	query = "SELECT vm.voyage_manager,cm.cust_name FROM voyagemaster vm,chp_head ch, vessel_master vsm, customer_master cm where ch.vess_id=vsm.vess_id and vsm.cust_id=cm.cust_id and vm.id=ch.voy_manager_id group by vm.id"
	cursor.execute(query)
	vms = cursor.fetchall()
	models.Voyage_Manager.objects.all().delete()
	for vm in vms:
		vmgr 			= models.Voyage_Manager()
		vmgr.vm_name 	= vm['voyage_manager']
		client 			= models.Client.objects.filter(client_name = vm['cust_name'])[0]
		vmgr.client 	= client
		vmgr.save()
		print vmgr

def createTanks():
	models.Tank.objects.all().delete()
	for i in xrange(0, 15):
		for j in xrange(0, 2):
			tank = models.Tank()
			p_s = ''
			if j == 0:
				p_s = 'P'
			else:
				p_s = 'S'
			tn = "" + str(i + 1) + p_s
			tank.tank_name = tn
			tank.row = i
			tank.column = j
			tank.save()

def copyDimensions():
	query = "SELECT REPLACE(dm.TankName, ' ', '') as TankName, dm.L, dm.W, dm.H, dm.RecID, vm.vess_name FROM dimensiontrans dm, vessel_master vm where vm.vess_id = dm.vess_id"
	cursor.execute(query)
	dims  = cursor.fetchall()
	models.Tank_Dimension.objects.all().delete()
	for dm in dims:
		tank_dim 	= models.Tank_Dimension()
		ship 		= models.Ship.objects.filter(ship_name = dm['vess_name'])[0]
		tank_name 	= dm['TankName']
		s1 			= tank_name[0:2]
		if s1[1] == 'C':
			s1 = s1[0]
		s2 			= tank_name[len(tank_name) - 1]
		tank_name = s1 + s2
		#print tank_name, "hmm ", dm['TankName'], dm['RecID']
		tank 				= models.Tank.objects.filter(tank_name = tank_name)[0]
		tank_dim.ship 		= ship
		tank_dim.tank 		= tank
		tank_dim.length	 	= dm['L']
		tank_dim.height 	= dm['H']
		tank_dim.breadth 	= dm['W']
		tank_dim.save()
		# print tank_dim
def makePools():
	query = "SELECT vm.cust_id, cm.cust_name, ch.pool, ch.cust_id, vm.vess_id, vm.vess_name " + \
	"FROM chp_head ch, vessel_master vm, customer_master cm "+\
	"where vm.vess_id = ch.vess_id and cm.cust_id = vm.cust_id "+\
	"and ch.pool <> '' and ch.pool <> '?' group by pool order by pool"
	cursor.execute(query)
	pools = cursor.fetchall()
	for pool in pools:
		pl 				= models.Pool()
		pl.pool_name 	= pool['pool']
		cn 				= pool['cust_name']
		client 			= models.Client.objects.filter(client_name = cn)[0]
		pl.client 		= client
		pl.save()
		print pl

def assign_pools():
	query = "SELECT vm.cust_id, cm.cust_name, ch.pool, ch.cust_id, vm.vess_id, vm.vess_name " + \
	"FROM chp_head ch, vessel_master vm, customer_master cm "+\
	"where vm.vess_id = ch.vess_id and cm.cust_id = vm.cust_id "+\
	"and ch.pool <> '' and ch.pool <> '?' group by vess_id"
	cursor.execute(query)
	ships = cursor.fetchall()
	for ship in ships:
		pn 			= ship['pool']
		#print pn
		#print ship['vess_name']
		pl 			= models.Pool.objects.filter(pool_name = pn)[0]
		vess 		= models.Ship.objects.filter(ship_name = ship['vess_name'])[0]
		vess.pool 	= pl
		vess.save()

def copyCHPPlan(chp_id,voyage):
	query = "SELECT pm.proj_date,pm.grade_no,pm.grade_temp,pm.fo_cons_cargo_grade,pm.condensate_temp_cargo,pcs.total_hours,pm.total_focons,pcs.cargo_qty,pcs.heating_schedule_from,pcs.heating_schedule_to,ph.date1,ph.id FROM projected_chp_santosh pcs, projected_middle pm,projected_head ph where pm.chp_id='"+str(chp_id)+"' and (pm.chp_id=pcs.chp_id) and (pm.pid=pcs.pid) and (pm.chp_id=ph.chp_id) and (pcs.chp_id=ph.chp_id) and (pcs.proj_date=pm.proj_date) and (pm.pid=ph.id) order by ph.id"
	# print 'AAAAA',query
	cursor.execute(query)
	cht = cursor.fetchall()
	if cht:
		p_id=cht[0]['id']
		
		for dt in cht:
			plan = models.CargoHeatingPlan()
			if p_id==dt['id']:			
				plan.date 				= dt['proj_date']
				plan.temperature 		= dt['grade_temp']
				plan.foc 				= dt['fo_cons_cargo_grade']				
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
				# try:
				plan.cargo 				= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no=dt['grade_no'])[0]
				# except:
				# 	pass
				plan.voyage 			= voyage						
				plan.save()
			else:

				p_id 					= dt['id']			
				plan.date 				= dt['proj_date']
				plan.temperature 		= dt['grade_temp']
				plan.foc 				= dt['fo_cons_cargo_grade']
				try:
					plan.cargo_qty 		= dt['cargo_qty']
				except:
					plan.cargo_qty		=	0
					pass
				plan.heating_hours 		= dt['total_hours']		
				plan.update_date 		= dt['date1'] - timedelta(days=1) 
				plan.heat_from 			= dt['heating_schedule_from']
				plan.heat_to 			= dt['heating_schedule_to']
				plan.boiler_load		= 0
				plan.boiler_eff 		= 0
				# try:
				plan.cargo				= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no=dt['grade_no'])[0]
				# except:
				# 	pass
				plan.voyage 			= voyage						
				plan.save()
	else:
		print "chp not uploaded"

	



#Voyage Data	
def copyVoyageData(chp_id):
	
	models.DHT_head.objects.filter
	# print "chp id ", chpid
	query = "SELECT ch.*, vm.vess_name FROM chp_head ch, vessel_master vm where vm.vess_id = ch.vess_id and chp_id ='"+str(chp_id)+"'"
	print query
	cursor.execute(query)
	head = cursor.fetchall()[0]
	voyage = models.Voyage()
	sh = models.Ship.objects.filter( ship_name = head['vess_name'])[0]
	voyage.ship = sh
	if head['voy_manager_id']:
		query = "select * from voyagemaster where id="+str(head['voy_manager_id'])
		cursor.execute(query)
		vm = cursor.fetchall()[0]
		voyage.voyage_manager = models.Voyage_Manager.objects.filter(vm_name = vm['voyage_manager'])[0]
	voyage.voyage_no = head['voy_no']
	voyage.total_grades = head['total_grade']
	voyage.heating_system = head['heating_system']
	voyage.save()

	# INITIAL REPORT ________________
	# MIGHT need to update cargo_grades correctly
	query = "select * from chp_trans where chp_id ='"+str(chp_id)+"' order by grade_no"
	cursor.execute(query)
	cht = cursor.fetchall()
	for dt in cht:
		ir 					  = models.InitialReport()
		ir.voyage 			  = voyage
		ir.cargo_grade 		  = models.Cargo_Grade.objects.filter( cargo_grade_name = dt['cargo_grade_name'])[0]
		ir.etb_load_port 	  = dt['etb_load_port']
		ir.etd_load_port 	  = dt['etd_load_port']
		ir.eta_discharge_port = dt['eta_discharge_port']
		ir.etd_discharge_port = dt['etd_discharge_port']
		ir.laden_leg_distance = dt['loden_leg_dist']
		ir.loading_port  	  = dt['loading_port']
		ir.discharging_port   = dt['discharge_port']	
		# if ir.quantity:	
		ir.quantity = dt['qty']
		# else:
		# 	ir.quantity=0

		ir.cargo_grade_no = dt['grade_no']
		# if ir.load_temp:
		try:
			ir.load_temp = float(dt['ext_load_temp'])
		except:
			ir.load_temp_txt = dt['ext_load_temp']
			pass
		# else:
		# 	ir.load_temp=0

		# if ir.discharge_temp:
		try:
			ir.discharge_temp = float(dt['temp_dispatch_port'])
		except:
			ir.discharge_temp_txt = dt['temp_dispatch_port']
			pass
		# else:
		# 	ir.discharge_temp = 0

		# if ir.trans_temp:
		try:
			ir.trans_temp = (dt['temp_dispatch_port'])
		except:
			pass
		# else:
		# 	ir.trans_temp = 0

		ir.voyage.ship.heating_coil_flag = dt['vessel_fitted']
		ir.voyage.ship.deck_mounted_flag = dt['vessel_deck']
		ir.voyage.ship.medium_of_heating = dt['medium_heating']
		ir.voyage.ship.save()
		ir.blue_date = dt['blue_date']

		# if ir.cargo_grade.specific_gravity:
		print 'API......',dt['api_sp_gravity']
		try:
			ir.cargo_grade.specific_gravity = float(dt['api_sp_gravity'])			
		except:
			ir.cargo_grade.specific_gravity_txt = dt['api_sp_gravity']
			pass
		# else:
		# 	ir.cargo_grade.specific_gravity = 0

		# if ir.cargo_grade.pour_point:
		print 'Pour Point.....',dt['pour_point']
		try:
			ir.cargo_grade.pour_point = float(dt['pour_point'])
		except:
			ir.cargo_grade.pour_point_txt = dt['pour_point']
			pass
		# else:
		# 	ir.cargo_grade.pour_point = 0

		# if ir.cargo_grade.cloud_point:
		print 'Cloud Point...',dt['cloud_point']
		try:
			ir.cargo_grade.cloud_point = float(dt['cloud_point'])
		except:
			ir.cargo_grade.cloud_point_txt = dt['cloud_point']
			pass
		# else:
		# 	ir.cargo_grade.cloud_point = 0
		ir.cargo_grade.save()
		ir.save()

	query = "SELECT * FROM heatsolc.dht_head where chp_id ='" + str(chp_id)+ "' order by dht_date;"
	cursor.execute(query)
	dhtheads = cursor.fetchall()
	for dh in dhtheads:
		dhead 								= models.DHT_head()
		dhead.voyage 						= voyage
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
			dhead.lat = float(dh['lat'])
		except:
			pass
		try:
			dhead.lon = float(dh['lng'])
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
		dhead.next_port_txt 			= dh['next_port']
		dhead.heating_hours 			= dh['ch_hrs_to_noon']
		dhead.save()

	query = "SELECT dt.*, dh.dht_date FROM dht_trans dt, dht_head dh WHERE dt.dht_id = dh.dht_id and dt.chp_id = '"+str(chp_id)+"'"
	cursor.execute(query)
	tankdht = cursor.fetchall()
	for td in tankdht:
		dtank = models.DHT_tank_wise()
		dh = models.DHT_head.objects.filter(date = td['dht_date'],voyage=voyage).order_by('date')[0]
		dtank.dht_head = dh
		print "Chal rha h"
		try:
			tnk = models.Tank.objects.filter(tank_name = td['tank'])[0]
		except:
			tnk = models.Tank.objects.filter(tank_name = "sl")[0]
		dtank.tank = tnk
		if(td['cargo_grade'] > 0):
			print 'hhhhhhhhhhhhhhhhhhhhhhhhh',td['cargo_grade']
			print 'ccccccccccccccc', chp_id
			dtank.cargo = models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no = td['cargo_grade'])[0]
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
			dtank.remote 			= td['remote_temp']
		else:
			dtank.remote 			=	0
		if td['menual_temp']:
			dtank.manual 			= td['menual_temp']
		else:
			dtank.manual 			= 	0
		dtank.save()
	copyCHPPlan(chp_id,voyage)
	print chp_id

def copyCHPS():
	return 1
	
def copyGrades():
	query = "select * from cargo_grade"
	cursor.execute(query)
	grades = cursor.fetchall()
	for grade in grades:
		model_grade = models.Cargo_Grade()
		model_grade.cargo_grade_name = grade['cargo_grade_name']
		model_grade.save()
	print "done"

def copyStartEndDate(chp_id):
	qry = "SELECT MAX(pid) FROM projected_middle WHERE chp_id='"+str(chp_id)+"' and proj_date<>'0000-00-00'"
	print 'PID :',qry
	cursor.execute(qry)
	pid = cursor.fetchall()
	vid=pid[0]['MAX(pid)']
	print 'PID :',vid
	print 'MAX pid wala'


	query = "SELECT pm.grade_no,pm.CHP_FO,pm.chp_start_date,pm.chp_end_date,ee.pv_complete_date,ee.chp_id,ee.vess_name,ee.voyage_no FROM projected_middle pm, eeoi ee WHERE pm.chp_id='"+str(chp_id)+"' AND  pm.pid='"+str(vid)+"' AND (ee.chp_id=pm.chp_id) and pm.proj_date<>'0000-00-00' GROUP BY pm.grade_no ORDER BY pm.grade_no"
	print query
	print 'Addtional wala'
	cursor.execute(query)
	chp_start_end = cursor.fetchall()	
	for start in chp_start_end:
		ed 				   = models.InitialReport.objects.filter(voyage__ship__ship_name=start['vess_name'],voyage__voyage_no=start['voyage_no'],cargo_grade_no=start['grade_no'])[0]		
		ed.chp_start_date  = start['chp_start_date']
		ed.chp_end_date	   = start['chp_end_date']
		ed.additional_FO   = start['CHP_FO']
		ed.save()

def copyMaintainTemp(chp_id):
	query  = "SELECT vm.vess_name,ch.voy_no, pt.actual_focons_maintain, pt.actual_focons_toraise,pt.grade_no FROM post_voyages_head ph,post_voyages_trans pt,chp_head ch,vessel_master vm where ch.chp_id='"+str(chp_id)+"' and (ph.vessel_id=ch.vess_id) and (pt.chp_id=ch.chp_id) and (vm.vess_id=ch.vess_id) and (vm.vess_id=ph.vessel_id) group by pt.grade_no order by pt.grade_no"
	print 'Raise Temp wala'
	cursor.execute(query)
	main_temp 		 	 = cursor.fetchall()
	for mt in main_temp:
		ed 					 = models.InitialReport.objects.filter(voyage__ship__ship_name=mt['vess_name'],voyage__voyage_no=mt['voy_no'],cargo_grade_no=mt['grade_no'])[0]
		ed.maintain_temp 	 = mt['actual_focons_maintain']
		ed.raise_temp 		 = mt['actual_focons_toraise']	
		ed.save()

def copyActualBenchmark(chp_id):	
	query  = "SELECT bm.vess_name,ch.voy_no,bm.bench_mark,bm.grade_no,bm.pv_complete_date,bm.maintain,bm.avg_day FROM bench_mark bm,chp_head ch WHERE bm.chp_id='"+str(chp_id)+"' AND (bm.chp_id=ch.chp_id)  ORDER BY bm.grade_no"
	print 'Actual Benchmark wala'
	cursor.execute(query)
	actual_bench 		 = cursor.fetchall()
	for ab in actual_bench:
		ed 					 = models.InitialReport.objects.filter(voyage__ship__ship_name=ab['vess_name'],voyage__voyage_no=ab['voy_no'],cargo_grade_no=ab['grade_no'])[0]
		ed.actual_benchmark  = ab['bench_mark']	
		ed.save()

def copyAVGMaintain(chp_id):
	query  = "SELECT bm.vess_name,ch.voy_no,bm.bench_mark,bm.grade_no,bm.pv_complete_date,bm.maintain,bm.avg_day FROM bench_mark bm,chp_head ch WHERE bm.chp_id='"+str(chp_id)+"' AND (bm.chp_id=ch.chp_id)  ORDER BY bm.grade_no"
	print query
	print 'AVG Maintain wala'
	cursor.execute(query)
	avg_maintain = cursor.fetchall()
	for am in avg_maintain:
		ed 					 = models.Voyage.objects.filter(ship__ship_name=am['vess_name'],voyage_no=am['voy_no'])[0]		
		ed.pv_complete_date	 = am['pv_complete_date']		
		if am['maintain']=="Total":
			ed.avg_maintain 	 = "MUL"
		elif am['maintain']=="AVG":
			ed.avg_maintain 	 = "AVG"
		ed.avg_day			 = am['avg_day']
		ed.save()

def copyTotalBench(chp_id):
	query  = "SELECT bm.vess_name,ch.voy_no,bm.bench_mark,bm.grade_no,bm.pv_complete_date,bm.maintain,bm.avg_day,bm.total_benchmark FROM bench_mark bm,chp_head ch WHERE bm.chp_id='"+str(chp_id)+"' AND (bm.chp_id=ch.chp_id) and bm.total_benchmark<>'' ORDER BY bm.grade_no"
	print query
	print 'Total Benchmark wala'
	cursor.execute(query)
	total_benchmark = cursor.fetchall()
	for tb in total_benchmark:
		ed 				 = models.Voyage.objects.filter(ship__ship_name=tb['vess_name'],voyage_no=tb['voy_no'])[0]
		ed.total_bench	 = tb['total_benchmark']
		ed.save()

# copyClients()
# copyPools()
# copyVesselData()
# copyVoyageManager()
# createTanks()
# copyDimensions()
# makePools()
# addMoreShips()
# assign_pools()
# copyGrades()
#copyCHPPlan()

#copyStartEndDate
#copyVoyageData

# query = "SELECT chp_id FROM chp_head WHERE chp_id=1211"
# cursor.execute(query)
# chpids = cursor.fetchall()
#copyStartEndDate(1211)


# query = "select chp_id from chp_head where chp_id between 1216 and 1253"
#query = "SELECT ch.chp_id from chp_head ch, dht_head dh where (dh.chp_id=ch.chp_id) and year(dh.dht_date)='2015'  group by ch.chp_id"
query = "SELECT ch.chp_id from chp_head ch, dht_head dh where (dh.chp_id=ch.chp_id) and ch.chp_id='1880'  group by ch.chp_id"
cursor.execute(query)
chpids = cursor.fetchall()
# for chpid in chpids[1:]:
# 	try:
copyVoyageData(1880)
# copyStartEndDate(1880)
# copyMaintainTemp(1880)
# copyActualBenchmark(1880)
# copyAVGMaintain(1880)
# copyTotalBench(1880)
	# except:
	# 	errr=models.error()
	# 	errr.error=chpid['chp_id']
	# 	errr.save()
	# 	print "error in : ", chpid['chp_id']
	# print chpid