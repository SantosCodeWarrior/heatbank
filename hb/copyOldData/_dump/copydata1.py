import MySQLdb
import connection
import json
from hb import models
from datetime import date,timedelta,datetime

conn = connection.get_connection()
cursor = conn.cursor(MySQLdb.cursors.DictCursor)

def copyClients():
	query = "SELECT * FROM customer_master"
	cursor.execute(query)
	clients = cursor.fetchall()
	models.Pool.objects.all().delete()
	models.Client.objects.all().delete()
	for client in clients:
		cl = models.Client()
		cl.client_name = client['cust_name']
		cl.save()

def copyPools():
	clients = models.Client.objects.all()
	models.Pool.objects.all().delete()
	for client in clients:
		pool = models.Pool()
		pool.client = client
		pool.pool_name = client.client_name
		pool.save()
		print pool

def copyVesselData():
	query = "select vm.vess_name, dm.*,  cm.cust_name from vessel_master vm, customer_master cm, dimensionmaster dm where vm.cust_id = cm.cust_id and dm.vess_id = vm.vess_id"
	cursor.execute(query)
	vessels = cursor.fetchall()
	models.Ship.objects.all().delete()
	for vessel in vessels:
		ship = models.Ship()
		ship.ship_name = vessel['vess_name']
		pool = models.Pool.objects.filter( pool_name = vessel['cust_name'])[0]
		ship.pool = pool
		ship.loa = vessel['ShipLOA']
		ship.width = vessel['ShipMWidth']
		ship.depth = vessel['Depth']
		ship.dead_weight = vessel['DWT']
		ship.num_of_tanks = vessel['NumOfTanks']
		ship.save()

def addMoreShips():
	query = "select vm.cust_id, vm.vess_name, cm.cust_name from vessel_master vm, customer_master cm where vm.cust_id = cm.cust_id"
	cursor.execute(query)
	ships = cursor.fetchall()
	for ship in ships:
		vess = models.Ship.objects.filter(ship_name = ship['vess_name'])
		if len(vess) == 0:
			vess1 = models.Ship()
			pool = models.Pool.objects.filter( pool_name = ship['cust_name'])[0]
			vess1.ship_name = ship['vess_name']
			vess1.pool = pool
			vess1.save()

def copyVoyageManager():
	query = "SELECT vm.voyage_manager,cm.cust_name FROM voyagemaster vm,chp_head ch, vessel_master vsm, customer_master cm where ch.vess_id=vsm.vess_id and vsm.cust_id=cm.cust_id and vm.id=ch.voy_manager_id group by vm.id"
	cursor.execute(query)
	vms = cursor.fetchall()
	models.Voyage_Manager.objects.all().delete()
	for vm in vms:
		vmgr = models.Voyage_Manager()
		vmgr.vm_name = vm['voyage_manager']
		client = models.Client.objects.filter(client_name = vm['cust_name'])[0]
		vmgr.client = client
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
	dims = cursor.fetchall()
	models.Tank_Dimension.objects.all().delete()
	for dm in dims:
		tank_dim = models.Tank_Dimension()
		ship = models.Ship.objects.filter(ship_name = dm['vess_name'])[0]
		tank_name = dm['TankName']
		s1 = tank_name[0:2]
		if s1[1] == 'C':
			s1 = s1[0]
		s2 = tank_name[len(tank_name) - 1]
		tank_name = s1 + s2
		print tank_name, "hmm ", dm['TankName'], dm['RecID']
		tank = models.Tank.objects.filter(tank_name = tank_name)[0]
		tank_dim.ship = ship
		tank_dim.tank = tank
		tank_dim.length = dm['L']
		tank_dim.height = dm['H']
		tank_dim.breadth = dm['W']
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
		pl = models.Pool()
		pl.pool_name = pool['pool']
		cn = pool['cust_name']
		client = models.Client.objects.filter(client_name = cn)[0]
		pl.client = client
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
		pn = ship['pool']
		print pn
		print ship['vess_name']
		pl = models.Pool.objects.filter(pool_name = pn)[0]
		vess = models.Ship.objects.filter(ship_name = ship['vess_name'])[0]
		vess.pool = pl
		vess.save()

def copyCHPPlan(chp_id,voyage):
	query = "SELECT pm.proj_date,pm.grade_no,pm.grade_temp,pm.fo_cons_cargo_grade,pm.condensate_temp_cargo,pcs.total_hours,pm.total_focons,pcs.cargo_qty,pcs.heating_schedule_from,pcs.heating_schedule_to,ph.date1,ph.id FROM projected_chp_santosh pcs, projected_middle pm,projected_head ph where pm.chp_id='"+str(chp_id)+"' and (pm.chp_id=pcs.chp_id) and (pm.pid=pcs.pid) and (pm.chp_id=ph.chp_id) and (pcs.chp_id=ph.chp_id) and  (pm.proj_date=pcs.proj_date) order by ph.id"
	print 'AAAAA',query
	cursor.execute(query)
	cht = cursor.fetchall()
	p_id=cht[0]['id']
	voyage = models.Voyage.objects.filter(id=voyage)[0]
	# print '===', p_id
	for dt in cht:
		plan = models.CargoHeatingPlan()
		if p_id==dt['id']:			
			plan.date 				= dt['proj_date']
			plan.temperature 		= dt['grade_temp']
			plan.foc 				= dt['fo_cons_cargo_grade']
			print "XXXXXXXXXXXXXXXX",dt['cargo_qty']
			try:
				plan.cargo_qty 			= float(dt['cargo_qty'])
			except:
				plan.cargo_qty			=	0
				pass
			print "Chala CHP Plan....."
			plan.heating_hours 		= dt['total_hours']		
			plan.update_date 		= dt['date1']
			plan.heat_from 			= dt['heating_schedule_from']
			plan.heat_to 			= dt['heating_schedule_to']
			plan.boiler_load		= 0
			plan.boiler_eff 		= 0
			# try:
			plan.cargo 			= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no=dt['grade_no'])[0]
			# except:
			# 	pass
			plan.voyage 			= voyage						
			plan.save()
		else:

			p_id 					= dt['id']			
			plan.date 				= dt['proj_date']
			plan.temperature 				= dt['grade_temp']
			plan.foc 				= dt['fo_cons_cargo_grade']
			try:
				plan.cargo_qty 			= dt['cargo_qty']
			except:
				plan.cargo_qty			=	0
				pass
			plan.heating_hours 		= dt['total_hours']		
			plan.update_date 		= dt['date1'] - timedelta(days=1) 
			plan.heat_from 			= dt['heating_schedule_from']
			plan.heat_to 			= dt['heating_schedule_to']
			plan.boiler_load		= 0
			plan.boiler_eff 		= 0
			# try:
			plan.cargo			= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no=dt['grade_no'])[0]
			# except:
			# 	pass
			plan.voyage 			= voyage						
			plan.save()

#Voyage Data	
def copyVoyageData(chp_id,voy_id):
	
	models.DHT_head.objects.filter
	# print "chp id ", chpid
	# query = "SELECT ch.*, vm.vess_name FROM chp_head ch, vessel_master vm where vm.vess_id = ch.vess_id and chp_id ='"+str(chp_id)+"'"
	# print query
	# cursor.execute(query)
	# head = cursor.fetchall()[0]
	voyage = models.Voyage.objects.filter(id=voy_id)[0]
	# sh = models.Ship.objects.filter( ship_name = head['vess_name'])[0]
	# voyage.ship = sh
	# if head['voy_manager_id']:
	# 	query = "select * from voyagemaster where id="+str(head['voy_manager_id'])
	# 	cursor.execute(query)
	# 	vm = cursor.fetchall()[0]
	# 	voyage.voyage_manager = models.Voyage_Manager.objects.filter(vm_name = vm['voyage_manager'])[0]
	# voyage.voyage_no = head['voy_no']
	# voyage.total_grades = head['total_grade']
	# voyage.heating_system = head['heating_system']
	# voyage.save()

	# INITIAL REPORT ________________
	# MIGHT need to update cargo_grades correctly
	query = "SELECT * from chp_trans where chp_id ='"+str(chp_id)+"' order by grade_no"
	cursor.execute(query)
	cht = cursor.fetchall()
	for dt in cht:
		ir = models.InitialReport()
		ir.voyage = voyage
		ir.cargo_grade = models.Cargo_Grade.objects.filter( cargo_grade_name = dt['cargo_grade_name'])[0]
		ir.etb_load_port = dt['etb_load_port']
		ir.etd_load_port = dt['etd_load_port']
		ir.eta_discharge_port = dt['eta_discharge_port']
		ir.etd_discharge_port = dt['etd_discharge_port']
		ir.laden_leg_distance = dt['loden_leg_dist']
		# lp = models.Port()
		# lp.port_name = dt['loading_port']
		# lp.save()
		# dp = models.Port()
		# dp.port_name = dt['discharge_port']
		# dp.save()
		# ir.load_port = lp
		# ir.discharge_port = dp
		ir.loading_port  = dt['loading_port']
		ir.discharging_port =  dt['discharge_port']		
		ir.quantity = dt['qty']
		ir.cargo_grade_no = dt['grade_no']
		try:
			ir.load_temp = float(dt['ext_load_temp'])
		except:
			ir.load_temp_txt = dt['ext_load_temp']
			pass
		try:
			ir.discharge_temp = float(dt['temp_dispatch_port'])
		except:
			ir.discharge_temp_txt = dt['temp_dispatch_port']
			pass
		try:
			ir.trans_temp = (dt['ext_load_temp'])
		except:
			pass
		ir.voyage.ship.heating_coil_flag = dt['vessel_fitted']
		ir.voyage.ship.deck_mounted_flag = dt['vessel_deck']
		ir.voyage.ship.medium_of_heating = dt['medium_heating']
		ir.voyage.ship.save()
		ir.blue_date = dt['blue_date']
		try:
			ir.cargo_grade.specific_gravity = float(dt['api_sp_gravity'])
		except:
			ir.cargo_grade.specific_gravity_txt = dt['api_sp_gravity']
			pass
		try:
			ir.cargo_grade.pour_point = float(dt['pour_point'])
		except:
			ir.cargo_grade.pour_point_txt = dt['pour_point']
			pass
		try:
			ir.cargo_grade.cloud_point = float(dt['cloud_point'])
		except:
			ir.cargo_grade.cloud_point_txt = dt['cloud_point']
			pass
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
		print "Chal rha h...Jai Bhole Nath.."
		try:
			tnk = models.Tank.objects.filter(tank_name = td['tank_name'])[0]
		except:
			tnk = models.Tank.objects.filter(tank_name = "sl")[0]
		dtank.tank = tnk
		if(td['cargo_grade'] > 0):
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
	#query = "SELECT MAX(pm.pid),pm.grade_no,pm.CHP_FO,pm.chp_start_date,pm.chp_end_date,ee.pv_complete_date,ee.chp_id,ee.vess_name,ee.voyage_no FROM projected_middle pm, eeoi ee WHERE pm.chp_id='"+str(chp_id)+"' AND (ee.chp_id=pm.chp_id) GROUP BY pm.grade_no ORDER BY grade_no"
	#query  = "SELECT vm.vess_name,ch.voy_no, pt.actual_focons_maintain, pt.actual_focons_toraise,pt.grade_no FROM post_voyages_head ph,post_voyages_trans pt,chp_head ch,vessel_master vm where ch.chp_id='"+str(chp_id)+"' and (ph.vessel_id=ch.vess_id) and (pt.chp_id=ch.chp_id) and (vm.vess_id=ch.vess_id) and (vm.vess_id=ph.vessel_id) group by pt.grade_no order by pt.grade_no"
	query  = "select vess_name,voy_no,bench_mark,grade_no from bench_mark where chp_id='"+str(chp_id)+"'  order by grade_no"
	print query
	cursor.execute(query)
	chp_start_end = cursor.fetchall()	
	for start in chp_start_end:
		ed 		=	models.CargoHeatingPlan.objects.filter(voyage__ship__ship_name=start['vess_name'],voyage__voyage_no=start['voy_no'],cargo_grade_no=start['grade_no'])[0]		
		ed.actual_benchmark 	= start['bench_mark'] 		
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
# copyCHPPlan()

query = "select vm.vess_name,ch.voy_no,ch.chp_id from vessel_master vm,chp_head ch where vm.vess_id=ch.vess_id and ch.chp_id between 100 and 200 order by ch.chp_id;"
cursor.execute(query)
chpids = cursor.fetchall()
# for chpid in chpids[1:]:
# 	try:
		# voy=models.Voyage.objects.filter(ship__ship_name=chpid['vess_name'],voyage_no=chpid['voy_no'])[0]
		# print "VVVVVVVVVVVVVV",voy.id
		# voyage=models.CargoHeatingPlan.objects.filter(voyage__ship__ship_name=chpid['vess_name'],voyage__voyage_no=chpid['voy_no'])[0]

#copyCHPPlan(chp_id,voyage_id)		
copyCHPPlan(1905,1784)

# 	except:
# 		print "error in : ",chpid['chp_id']
# print "kaam khtm"
#copyCHPPlan(105,78)


# select max(pm.pid),pm.grade_no,pm.CHP_FO,pm.chp_start_date,pm.chp_end_date,ee.pv_complete_date,ee.vess_name,ee.voyage_no from 
# projected_middle pm, eeoi ee where pm.chp_id='1829'  and (ee.chp_id=pm.chp_id) 
# group by pm.grade_no order by grade_no;
