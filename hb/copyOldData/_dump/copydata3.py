# import MySQLdb
# import connection
# import json
# from hb import models
# from datetime import date,timedelta,datetime
# from array import *

# conn = connection.get_connection()
# cursor = conn.cursor(MySQLdb.cursors.DictCursor)

#from hb.copyOldData import copydata	
# def copyVoyageData(chp_id):	
# 	query = "SELECT * FROM heatsolc.dht_head where chp_id ='"+str(chp_id)+"' order by dht_date"
# 	cursor.execute(query)
# 	dhtheads = cursor.fetchall()

# 	for dh in dhtheads:		
# 		dhead 			= models.DHT_head.objects.filter(voyage_id=16,date=dh['dht_date'])[0]
# 		try:			
# 			date_object = datetime.strptime(dh['eta_next_dispatch_port'],'%d/%m/%Y')
# 		except:			
# 			date_object = dh['eta_next_dispatch_port']		
# 		dhead.eta_next_port = date_object				
# 		dhead.port_next     = dh['next_port']
# 		dhead.lat 			= dh['lat'] 
# 		dhead.lon 			= dh['lng']		
# 		dhead.save()
		
# query = "SELECT ch.chp_id from chp_head ch, dht_head dh where (dh.chp_id=ch.chp_id) and ch.chp_id='1315' group by ch.chp_id"
# cursor.execute(query)
# chpids = cursor.fetchall()
# copyVoyageData(1315)
import MySQLdb
import connection
import json
from hb import models
from datetime import date,timedelta,datetime
from array import *

conn = connection.get_connection()
cursor = conn.cursor(MySQLdb.cursors.DictCursor)

#from hb.copyOldData import copydata	
def copyVoyageData(chp_id):
	for z in range(506,1000):	#497,498,309 ,	
		QryCnt = "SELECT sh.ship_name,vg.voyage_no,vg.id FROM heatbank.hb_ship sh,heatbank.hb_voyage vg WHERE (sh.id=vg.ship_id) and vg.id='"+str(z)+"' order by vg.id"		
		cursor.execute(QryCnt)
		chk    = cursor.fetchall()		
		for c in chk:
			ship_name = c['ship_name']
			voy_no    = c['voyage_no']
			#QryD 	  = "SELECT vg.id from heatbank.hb_ship sh,heatbank.hb_voyage vg where (sh.id=vg.ship_id) and sh.ship_name='"+str(ship_name)+"' and vg.voyage_no='"+str(voy_no)+"' order by vg.id"
			QryD 	  = "SELECT ch.chp_id,vm.vess_name,ch.voy_no FROM chp_head ch,vessel_master vm where (vm.vess_id=ch.vess_id) and vm.vess_name='"+str(ship_name)+"' and ch.voy_no='"+str(voy_no)+"' order by ch.chp_id"
			cursor.execute(QryD)
			VoyID     = cursor.fetchall()
			try:
				chp_id    = VoyID[0]['chp_id']
			except:
				pass
			
			query = "SELECT	*	FROM heatsolc.dht_head where chp_id ='"+str(chp_id)+"' order by dht_date"				
			cursor.execute(query)
			dhtheads = cursor.fetchall()
			for dh in dhtheads:
				try:	
					dhead 			= models.DHT_head.objects.filter(voyage_id=z,date=dh['dht_date'])[0]
				except:
					pass
				try:
					date_object = datetime.strptime(dh['eta_next_dispatch_port'],'%d/%m/%Y')
				except:
					date_object = dh['eta_next_dispatch_port']		
				dhead.eta_next_port = date_object
				dhead.port_next     = dh['next_port']			
				dhead.lat 			= dh['lat'] 
				dhead.lon 			= dh['lng']
				print '_____________',dhead.lon
				print '_____________',dhead.voyage_id

				dhead.save()
				

for z in range(506,1000):		
	QryCnt = "SELECT sh.ship_name,vg.voyage_no,vg.id FROM heatbank.hb_ship sh,heatbank.hb_voyage vg WHERE (sh.id=vg.ship_id) and vg.id='"+str(z)+"' order by vg.id"		
	cursor.execute(QryCnt)
	chk    = cursor.fetchall()	
	for c in chk:
		ship_name = c['ship_name']
		voy_no    = c['voyage_no']		
		QryD 	  = "SELECT ch.chp_id,vm.vess_name,ch.voy_no FROM chp_head ch,vessel_master vm where (vm.vess_id=ch.vess_id) and vm.vess_name='"+str(ship_name)+"' and ch.voy_no='"+str(voy_no)+"' order by ch.chp_id"
		cursor.execute(QryD)
		VoyID     = cursor.fetchall()
		chp_id    = VoyID[0]['chp_id']		
		copyVoyageData(chp_id)				
		
