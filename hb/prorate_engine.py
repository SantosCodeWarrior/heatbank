from hb import models
from hb import calculators as calc


def prorate_data(hla_det,voyage,chp_data):
	daily_data=hla_det['daily_data']
	daily_grade_data=hla_det['daily_grade_data']
	daily_grade_data_proj=hla_det['daily_grade_data_proj']
	chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
	chp_end_date = str(chp_date.chp_end_date)[0:20]
	i=0
	ready_for_pro={}
	for d in daily_data:
		prorated=models.prorated_cons.objects.filter(voyage=voyage,date=d['date'])
		if len(prorated)!=0:
			i+=1
			continue

		chp_date=models.api_chp.objects.filter(voyage=voyage,date=d['date'])
		if len(chp_date)==0:
			i+=1
			continue
		if d['date'] not in ready_for_pro:
			c_date=str(d['date'])[0:10]
			ready_for_pro[c_date]={}
			ready_for_pro[c_date]['act_foc']=d['boiler_cargo_heating_foc']
			ready_for_pro[c_date]['act_air_temp']=d['air_temp']
			ready_for_pro[c_date]['act_sea_temp']=d['sea_temp']
			ready_for_pro[c_date]['proj_air_temp']=d['proj_air_temp']
			ready_for_pro[c_date]['proj_sea_temp']=d['proj_sea_temp']
			ready_for_pro[c_date]['grade_wise']=[]
		for j in xrange(0,len(daily_grade_data)):
			det_day=daily_grade_data[j]
			print daily_grade_data[j][i]
			# break
			if 'cargo_grade_no' in det_day[i]:
				grade_no=det_day[i]['cargo_grade_no']
				grad_chp=chp_date.filter(cargo__cargo_grade_no=det_day[i]['cargo_grade_no']).first()
				if grad_chp is not None:
					chp_fo=grad_chp.foc
					qty=grad_chp.cargo.quantity
					cargo=grad_chp.cargo
				else:
					chp_fo=0.0
					qty=0.0
					cargo=None
			# else:



				ready_for_pro[c_date]['grade_wise'].append({
					'cargo_grade_no'	: 		det_day[i]['cargo_grade_no'],
					'proj_diff'			: 		det_day[i]['proj_diff'],
					'act_diff'			: 		det_day[i]['diff'],
					'proj_temp'			: 		det_day[i]['proj_temp'],
					'act_temp'			: 		det_day[i]['avg_temp'],
					'proj_foc'			:	 	chp_fo,
					'qty'				:	 	qty,
					'cargo_grade'		: 		cargo
				})



		i+=1
	pro_engine(ready_for_pro,voyage)


def pro_engine(ready_for_pro,voyage):
	# grade_wise_avg_raise=get_gradewise_mt_deg(ready_for_pro)
	for date,details in ready_for_pro.items():
		for g in details['grade_wise']:
			calc_pro(g,date,details,voyage)

def calc_pro(det,date,details,voyage):
	pro=models.prorated_cons()
	pro.voyage=voyage
	pro.date=date
	pro.cargo=det['cargo_grade']
	print det['proj_diff'],det['act_diff'],date,det['proj_foc']
	if det['proj_diff']>0 and det['act_diff']>0:
		det['prorated']=(det['proj_foc']/det['proj_diff'])*det['act_diff']
	else:
		det['prorated']=det['proj_foc']
	pro.fo_cons=det['prorated']
	pro.save()













	# i=0
	# for d in daily_grade_data:
	# 	print daily_grade_data[i],daily_data[i]
	# 	i+=1

