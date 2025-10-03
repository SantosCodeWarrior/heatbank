from hb import views
from hb import models
from django.db import connection

for x in range(1,12):
	Query = "SELECT count(ee.total_pi) as total_ship,sum(ir.quantity),AVG(ir.load_temp),AVG(ir.trans_temp), AVG(ir.discharge_temp), SUM(ee.no_of_day), sum(ee.actual_total),sum(ee.proj_total),sum(ee.actual_to_maintain), max(ir.laden_leg_distance),sum(total_bench_total),SUM(ee.actual_to_maintain),SUM(ee.proj_projected),MONTH(vg.max_etd_discharge),YEAR(vg.max_etd_discharge) from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id  join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id 	Where month(vg.max_etd_discharge)>="+str(x)+" and month(vg.max_etd_discharge)<="+str(x)+" and year(vg.max_etd_discharge)='2021' and cl.id='1' and vg.cancel_voyage is null;"
	cursor    = connection.cursor()
	cursor.execute(Query)
	counter    = cursor.fetchall()
	for c in counter:
		print '----',c

	
