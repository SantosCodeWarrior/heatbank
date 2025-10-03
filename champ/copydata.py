#import MySQLdb
#import connection
import json
from hb import models
from datetime import date,timedelta,datetime

#conn = connection.get_connection()
#cursor = conn.cursor(MySQLdb.cursors.DictCursor)

def DischTempPV(voyage_id):
	temp = models.InitialReport.objects.filter(voyage_id=voyage_id)
	for c in temp:
		up = models.InitialReport.objects.filter(voyage_id=voyage_id,cargo_grade_no=c.cargo_grade_no)[0]
		up.load_temp_for_maintain  = c.load_temp
		up.trans_temp_for_maintain = c.trans_temp
		up.disch_temp_for_maintain = c.discharge_temp
		up.save()
		print '___Load',c.load_temp,'_____Trans',c.trans_temp,'____Disch',c.discharge_temp,'___VoyID',voyage_id

for x in range(1000,1795):
	DischTempPV(x)
#from hb.copyOldData import copydata
#MAX 1794
