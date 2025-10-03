from hb import models
import pprint
from django.http import HttpResponse
import json
import string
from champ import calculators
from django.views.decorators.csrf import csrf_exempt
import os
from shutil import copyfile
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.compat import range
from openpyxl.cell import get_column_letter
from django.core.servers.basehttp import FileWrapper
from django.conf import settings
import mimetypes
from datetime import timedelta, datetime
# from hb import export_into_excel_appo as export_c

def get_grade_wise_details(dht_tanks): #gives grade-wise details
	grade_wise_details = {}
	for dht_tank in dht_tanks:
		if not dht_tank:
			continue
		if not dht_tank.cargo:
			continue
		if (dht_tank.quantity > 0):
			qty = dht_tank.quantity
		else:
			qty = 0
		if (dht_tank.avg_temp > 0):
			temp = dht_tank.avg_temp
		else:
			temp = 0
		if (dht_tank.cargo.cargo_grade.specific_gravity > 0):
			sg = dht_tank.cargo.cargo_grade.specific_gravity
		else:
			sg = 0
		if dht_tank.cargo.id not in grade_wise_details:
			grade_wise_details[dht_tank.cargo.id] = {
				'cargo_grade' : dht_tank.cargo.cargo_grade_no,
				'cargo_name' : dht_tank.cargo.cargo_grade.cargo_grade_name,
				'temp_quantity' : qty * temp,
				'quantity' : qty,
				'specific_gravity' : sg,
			}
		else:
			grade_wise_details[dht_tank.cargo.id]['temp_quantity'] += qty * temp
			grade_wise_details[dht_tank.cargo.id]['quantity'] += qty
	for cargo_id in grade_wise_details:
		cargo_details = grade_wise_details[cargo_id]
		if cargo_details['quantity'] > 0:
			ir_grade = models.InitialReport.objects.filter(id = cargo_id).first()
			cargo_details['avg_temp'] = cargo_details['temp_quantity'] / cargo_details['quantity']
			if ir_grade.transit_temp_lb:
				cargo_details['min_temp']=ir_grade.transit_temp_lb
			else:
				cargo_details['min_temp']=50.0
			if ir_grade.transit_temp_ub:
				cargo_details['max_temp']=ir_grade.transit_temp_ub
			else:
				cargo_details['max_temp']=60.0
		else:
			cargo_details['avg_temp'] = 0
	return grade_wise_details

#######################################################################################
def do_it(voyage_id): # grade-wise foc distribution
	#print "!!!!!!!!!!!!!!!!!!!!!!!!in do_it for apportionment"
	dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	final={}
	ir = models.InitialReport.objects.filter(voyage_id = voyage_id)
	cargos_temp=[] #deals with cargos having load temp < discharge or transit
	cargos={}  #deals with cargo having app=1
	load_temp = {}
	for i in ir:
		if i.load_temp:
			if i.load_temp<=i.discharge_temp:
				cargos_temp.append(i.id)
			else:
				if i.transit_temp_lb:
					if i.load_temp<=i.transit_temp_lb:
						cargos_temp.append(i.id)
			load_temp[i.id]=i.load_temp
		else:
			load_temp[i.id]=None
	# print '---------->CCCCCCCCCCCC',cargos_temp
	day=0
	sum_factors_div=0.0
	no_of_days_count=0
	sum_tables={}
	sum_quant_temp_var={}
	sum_quant_temp_diff={}
	avg_foc={}
	method2={}
	const_for_method2=999.99
	quant_temp_var={}
	quant_temp_diff={}
	sum_quant_temp_var={}
	sum_quant_temp_diff={}
	prev_grade_wise={}
	prev_temp={}
	first_date=''
	first_day_of_grade={}
	for dh in dht_head:
		cargos[dh.id]=[]
		for i in cargos_temp:
			cargos[dh.id].append(i)
		day+=1
		date=str(dh.date)[0:10]
		dht_tanks = models.DHT_tank_wise_appo.objects.filter(dht_head_id = dh.id)
		for dht_tank in dht_tanks:
			if dht_tank.apportionment==0:
				if dht_tank.cargo_id in cargos[dh.id]:
					cargos[dh.id].remove(dht_tank.cargo_id)
		grade_wise = get_grade_wise_details(dht_tanks)
		temp_var={}#temp variation
		quant_temp_var_temp={} #quantity*temp_variation
		quant_temp_diff_temp = {} #Qty*(Cargo Temp - Ambient Temp)
		if not (dh.air_temp and dh.sea_temp):
			break
		avg_foc[date]=dh.boiler_cargo_heating_foc
		amb_temp=((dh.air_temp)+(dh.sea_temp))/2
		sum_quant_temp_var_temp=0.0 #sum of quantity*temp_variation for all the grades
		sum_quant_temp_diff_temp=0.0 #sum of Qty*(Cargo Temp - Ambient Temp) for all the grades
		int_temp_var=0.0
		max_temp_var=99.99
		p=0
		for gw in grade_wise:
			if grade_wise[gw]['avg_temp']>0.0:
				if grade_wise[gw]['cargo_grade'] not in first_day_of_grade:
					first_day_of_grade[grade_wise[gw]['cargo_grade']]=day
			else:
				if grade_wise[gw]['cargo_grade'] not in first_day_of_grade:
					continue
			if gw in cargos[dh.id]:
				# if (day==1) or (prev_temp=={}) or(gw not in prev_temp):
				if (day<=first_day_of_grade[grade_wise[gw]['cargo_grade']]) or (prev_temp=={}) or(gw not in prev_temp):
					if grade_wise[gw]['quantity']>0.0:
						temp_var[grade_wise[gw]['cargo_grade']]=grade_wise[gw]['avg_temp']-load_temp[gw]#EX - Variation in Temp
						prev_temp[gw]=load_temp[gw]
					else:
						temp_var[grade_wise[gw]['cargo_grade']]=0.0

				else:
					if grade_wise[gw]['quantity']>0.0:
						temp_var[grade_wise[gw]['cargo_grade']]=grade_wise[gw]['avg_temp']-prev_grade_wise[gw]#EX - Variation in Temp
						prev_temp[gw]=prev_grade_wise[gw]
					else:
						temp_var[grade_wise[gw]['cargo_grade']]=0.0
				if temp_var[grade_wise[gw]['cargo_grade']]>0:
					p=1
				int_temp_var+=temp_var[grade_wise[gw]['cargo_grade']]
				quant_temp_var_temp[grade_wise[gw]['cargo_grade']] = grade_wise[gw]['quantity']*temp_var[grade_wise[gw]['cargo_grade']]#EX - Qty*Temp Variation

				# if temp_var[grade_wise[gw]['cargo_grade']]>0:
				# else:
				if grade_wise[gw]['avg_temp']>0:
					sum_quant_temp_var_temp_grade_wise = grade_wise[gw]['quantity']*temp_var[grade_wise[gw]['cargo_grade']]
					quant_temp_diff_temp[grade_wise[gw]['cargo_grade']] = grade_wise[gw]['quantity']*(grade_wise[gw]['avg_temp']-amb_temp)#EX - Qty*(Cargo Temp - Ambient Temp)
					sum_quant_temp_diff_temp_gradewise = grade_wise[gw]['quantity']*(grade_wise[gw]['avg_temp']-amb_temp)
				else:
					sum_quant_temp_var_temp_grade_wise = 0.0
					quant_temp_diff_temp[grade_wise[gw]['cargo_grade']]=0.0
					sum_quant_temp_diff_temp_gradewise=0.0
				sum_quant_temp_diff_temp+=sum_quant_temp_diff_temp_gradewise
				sum_quant_temp_var_temp+=sum_quant_temp_var_temp_grade_wise
				# print "date = ",date," grade = ",gw," sum_quant_temp_diff_temp_gradewise = ",sum_quant_temp_diff_temp_gradewise
			else:
				if day==1:
					temp_var[grade_wise[gw]['cargo_grade']]=grade_wise[gw]['avg_temp']-load_temp[gw]#EX - Variation in Temp
					prev_temp[gw]=load_temp[gw]
				else:
					if gw in prev_grade_wise:
						temp_var[grade_wise[gw]['cargo_grade']]=grade_wise[gw]['avg_temp']-prev_grade_wise[gw]#EX - Variation in Temp
						prev_temp[gw]=prev_grade_wise[gw]
					else:
						temp_var[grade_wise[gw]['cargo_grade']]=grade_wise[gw]['avg_temp']-load_temp[gw]#EX - Variation in Temp
						prev_temp[gw]=load_temp[gw]

			if temp_var[grade_wise[gw]['cargo_grade']]<max_temp_var:
				max_temp_var=temp_var[grade_wise[gw]['cargo_grade']]
		# print "prev_grade_wise before = ",prev_grade_wise
		for gw in grade_wise:
			prev_grade_wise[gw]=grade_wise[gw]['avg_temp']
			# if grade_wise[gw]['cargo_grade'] in temp_var:
			# 	print 'XXXXXXXXXXXXXXXXXXXXXXXXX',temp_var[grade_wise[gw]['cargo_grade']],grade_wise[gw]['cargo_grade']
		# print "prev_grade_wise after = ",prev_grade_wise
		if p==0 and day!=1:
			# print "------- isk anda rh",date
			method2[date]=grade_wise
			if max_temp_var<const_for_method2:
				const_for_method2=max_temp_var
		quant_temp_var[date]=quant_temp_var_temp
		quant_temp_diff[date]=quant_temp_diff_temp
		sum_quant_temp_var[date]=sum_quant_temp_var_temp
		sum_quant_temp_diff[date]=sum_quant_temp_diff_temp
		if sum_quant_temp_diff_temp!=0.0:
			factors_div = float(sum_quant_temp_var_temp/sum_quant_temp_diff_temp)#EX - FACTOR A /FACTOR B
			# print date,'---->',sum_quant_temp_var_temp,'--------->',sum_quant_temp_diff_temp
			sum_factors_div+=factors_div
			if factors_div !=0:
				no_of_days_count+=1
				# print "date = ",date,"sum_quant_temp_var_temp = ",sum_quant_temp_var_temp,"sum_quant_temp_diff_temp = ",sum_quant_temp_diff_temp," factors_div = ",factors_div
	# print "sum_quant_temp_var = ",sum_quant_temp_var
	# print "sum_quant_temp_diff = ",sum_quant_temp_diff
	# print "factors_div = ",factors_div
	ah3 = sum_factors_div/no_of_days_count #cell ah3 in excel file
	table_sum={}
	calc={}
	print "ah3 = ",ah3
	for dh_id in quant_temp_diff:
		table_sum[dh_id]={}
		sum_tables[dh_id]=0.0
		for gw in quant_temp_diff[dh_id]:
			table_sum[dh_id][gw]=(quant_temp_diff[dh_id][gw]*ah3)+quant_temp_var[dh_id][gw]#EX - TABLE A+B*Avg BT
			if table_sum[dh_id][gw]<0:
				table_sum[dh_id][gw]=0.0#EX - Eliminate Negative Value
			sum_tables[dh_id]+= table_sum[dh_id][gw]
			# print "table_sum[dh_id][gw] = ",table_sum[dh_id][gw]
		if avg_foc[dh_id]>=0:
			calc[dh_id]={}
			for gw in quant_temp_diff[dh_id]:
				if table_sum[dh_id][gw]>0:
					calc[dh_id][gw] = table_sum[dh_id][gw]/sum_tables[dh_id]*avg_foc[dh_id]#EX - Parth Factor: Result of Calculation
					# print "calc[dh_id][gw] =",calc[dh_id][gw]
				else: #changed
					calc[dh_id][gw] = 0.0
		else:
			pass
	# print "sum_tables[dh_id] = ",sum_tables[dh_id]
	# print "quant_temp_diff = ",quant_temp_diff
	if method2!={}:
		# print "method2 = "
		# pprint.pprint(method2)
		const_for_method2=abs(const_for_method2)+0.1
		for head in method2:
			dht_head=models.DHT_head.objects.filter(date=head, voyage_id=voyage_id).order_by('id').first()
			calc[head]=method_2(voyage_id, dht_head, method2[head], const_for_method2, cargos)#check it
	dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	# for dht in dht_head:
	# 	date=str(dh.date)[0:10]
	# 	if date not in calc:
	# 		calc[dht.date]={}
	print"calc = "
	# pprint.pprint(calc)
	return calc, cargos, ah3

def method_2(voyage_id, dht_head, grade_wise, const, cargos): #working #function for 2nd method #used when temp var for all grades for that day are -ve
	final={}
	detail={}
	total=0
	temp_var={}
	prev_date = dht_head.date-timedelta(days=1)
	dht_head_prev = models.DHT_head.objects.filter(voyage_id=voyage_id, date=prev_date).first()
	dht_tanks = models.DHT_tank_wise_appo.objects.filter(dht_head_id = dht_head_prev.id)
	grade_wise_prev = get_grade_wise_details(dht_tanks)
	for gw in grade_wise:
		if gw in cargos[dht_head.id]:
			# print grade_wise_prev
			load_temp=models.InitialReport.objects.filter(id=gw).first()
			if load_temp:
				load_temp=load_temp.load_temp
			else:
				load_temp=1000000.0
			if gw not in grade_wise_prev:
				temp_var[grade_wise[gw]['cargo_grade']]=grade_wise[gw]['avg_temp']-load_temp
			else:
				temp_var[grade_wise[gw]['cargo_grade']]=grade_wise[gw]['avg_temp']-grade_wise_prev[gw]['avg_temp']
			detail[gw]=(abs(const)-abs(temp_var[grade_wise[gw]['cargo_grade']]))*grade_wise[gw]['quantity']*0.00007
			total+=detail[gw]
	# print "--------->",dht_head.date,"-------->",total
	for gw in grade_wise:
		if gw in cargos[dht_head.id]:
			
			if total:
				final[grade_wise[gw]['cargo_grade']]=(detail[gw]*(dht_head.boiler_cargo_heating_foc))/total
			else:
				final[grade_wise[gw]['cargo_grade']]=0.0
	return final

def apportionment_det(request): #new #returns grade wise temp to front end
	grades=[]
	grades_last=[]
	dates=[]
	avg_foc=[]
	voyage_id=request.GET['voyage_id']
	dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	grade_wise_temp={}
	grades_id_name={} #{grade_id:grade_id+". "+grade_name}
	for head in dht_head:
		date=str(head.date)[0:10]
		dh_id=head.id
		if not (head.air_temp and head.sea_temp):
			break
		dht_tanks = models.DHT_tank_wise_appo.objects.filter(dht_head_id = dh_id)
		grade_wise = get_grade_wise_details(dht_tanks)
		dates.append(date)
		avg_foc.append(head.boiler_cargo_heating_foc)
		grade_wise_temp_temp={}
		for gw in grade_wise:
			# print grade_wise[gw],date
			if grade_wise[gw]['cargo_grade'] not in grades:
				# print '---------------------->',grade_wise[gw]['cargo_grade']
				ir=models.InitialReport.objects.filter(voyage_id=voyage_id,cargo_grade_no=grade_wise[gw]['cargo_grade']).first().appo_last_day
				if ir:
					grades_last.append(ir)
				else:
					grades_last.append('0,0')
				grades.append(grade_wise[gw]['cargo_grade'])
				grades_id_name[grade_wise[gw]['cargo_grade']]=str(grade_wise[gw]['cargo_grade'])+". "+str(grade_wise[gw]['cargo_name'])
			grade_wise_temp_temp[grade_wise[gw]['cargo_grade']]=round(grade_wise[gw]['avg_temp'],1)
		grade_wise_temp[date]=grade_wise_temp_temp
	grade_wise_temp=final_check(voyage_id, grade_wise_temp, grades, 0)
	context={
		'dates' 			: dates,
		'avg_foc'			: avg_foc,
		'grade_wise_temp'	: grade_wise_temp,
		'grades'			: grades,
		'grades_last'		: grades_last,
		'grades_id_name'	: grades_id_name
	}
	# print context
	return HttpResponse(json.dumps(context))

def apportionment_grade_details(request): #returns final result to front end #calls rest of the function
	voyage_id=request.GET['voyage_id']
	total_days=int(request.GET['days'])
	grades_str=request.GET['grades']
	day_prior=json.loads(request.GET['days_prior'])
	print "days_prior = ",day_prior
	days_prior={}
	temp_prior={}
	for i in day_prior:
		i=str(i)
		ir_days=models.InitialReport.objects.filter(voyage_id=voyage_id,cargo_grade_no=i).first()
		ir_days.appo_last_day=day_prior[i]
		ir_days.save()
		days_temp = day_prior[i].split(",")
		days_prior[i]=int(days_temp[0])
		if days_temp[1]!='':
			temp_prior[i]=float(days_temp[1])
		else:
			temp_prior[i]=0
	# print "*"*30
	# print"days_prior = ",days_prior
	# print"temp_prior = ",temp_prior
	# print "*"*30

	grades_per_day = grades_str.split(";")
	grades_per_day.remove(grades_per_day[len(grades_per_day)-1])
	dates=[]
	all_grades=[]
	dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	for head in dht_head:
		dht_tanks = models.DHT_tank_wise_appo.objects.filter(dht_head_id = head.id)
		grade_wise = get_grade_wise_details(dht_tanks)
		for gw in grade_wise:
			if grade_wise[gw]['cargo_grade'] not in all_grades:
				all_grades.append(grade_wise[gw]['cargo_grade'])
	days_for_raise={}
	temp_for_raise={}
	for gr in days_prior:
		if days_prior[gr]=='':
			days_for_raise[int(gr)]=total_days
		else:
			days_for_raise[int(gr)]=total_days-int(days_prior[gr])
		temp_for_raise[int(gr)]=temp_prior[gr]
	# print "days_for_raise = ",days_for_raise
	grades=[]
	# print "days for raise = ",days_for_raise
	for i in grades_per_day:
		day,grade=i.split("|")
		dates.append(day)
		grade2=string.replace(grade, '_', ' ')
		grades.append(grade2)
	index=0
	for d in dates:
		dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id, date=d).first()
		dht_tanks = models.DHT_tank_wise_appo.objects.filter(dht_head_id = dht_head.id)
		for dt in dht_tanks:
			grade_name=dt.cargo.cargo_grade.cargo_grade_name
			if grade_name==grades[index]:
				dt.apportionment='0'
				dt.save()
		index+=1
	calc, cargos, ah3 = do_it(voyage_id)
	final_calc = final_check(voyage_id, calc, all_grades, 0)
	bench, owner, charter, morr_det, quantity, amb_temp, ignore_grade = calc_cost(voyage_id, final_calc, cargos, days_for_raise, temp_for_raise, all_grades, dates)
	# if bench==0:
	# 	context={
	# 	'date' : amb_temp
	# 	}
	# 	return HttpResponse(json.dumps(context))
	# pprint.pprint(quantity)
	print "ah3",ah3
	new_quant = final_check(voyage_id, quantity, all_grades, 0)
	final_bench = final_check(voyage_id, bench, all_grades, 1)
	final_owner = final_check(voyage_id, owner, all_grades, 1)
	final_charter = final_check(voyage_id, charter, all_grades, 1)
	context={
		'bench'			: final_bench,
		'owner'			: final_owner,
		'charter'		: final_charter,
		'calc'			: final_calc,
		'quantity'		: quantity,
		'amb_temp'		: amb_temp,
		'morr_det'		: morr_det,
		'ah3'			: ah3
	}
	# print 'final_charter+++++++++++ =',final_charter
	return HttpResponse(json.dumps(context))

def final_check(voyage_id, calc, grades, p): #appends '0' to all the grades, not present in backend
	dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	for dh in dht_head:
		dht_tanks = models.DHT_tank_wise_appo.objects.filter(dht_head_id = dh.id)
		grade_wise = get_grade_wise_details(dht_tanks)
		date = str(dh.date)[0:10]
		if date not in calc:
			# calc[date]={}
			continue
		for gw in grades:
			if p==0:
				if gw not in calc[date]:
					calc[date][gw]=0.0
				else:
					calc[date][gw]=round(calc[date][gw],2)

			else:
				if gw not in calc[date]:
					calc[date][gw]={}
					calc[date][gw]['c']=0.0
					calc[date][gw]['o']=0.0

				else:
					if 'c' not in calc[date][gw]:
						calc[date][gw]['c']=0.0
					else:
						calc[date][gw]['c']=round(calc[date][gw]['c'],2)
						
					if 'o' not in calc[date][gw]:
						calc[date][gw]['o']=0.0	
					else:
						calc[date][gw]['o']=round(calc[date][gw]['o'],2)
	
	return calc


def calc_cost(voyage_id, calc, cargos, days_for_raise, temp_for_raise, all_grades, dates): #main_function that calculates proportionate, owner friendly and charter friendly dictionaries
	dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	start_date = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date').first().date
	raise_date={}
	check_load_temp={}
	for gr in all_grades:
		raise_date[gr] = start_date+timedelta(days=days_for_raise[gr])

	ir = models.InitialReport.objects.filter(voyage_id=voyage_id)
	load_temp={}
	disch_temp={}
	quantity={}
	transit_min={}
	last_temp_raise={}
	# transit_max={} #not required as per new plan
	for i in ir:
		load_temp[i.cargo_grade_no]=i.load_temp #round(i.load_temp,2)
		disch_temp[i.cargo_grade_no]=i.discharge_temp #round(i.discharge_temp,2)
		check_load_temp[i.cargo_grade_no]=0
		last_temp_raise[i.cargo_grade_no]=None
		if i.transit_temp_lb:
			transit_min[i.cargo_grade_no]=i.transit_temp_lb #round(i.transit_temp_lb #,2)
		# if i.transit_temp_ub:
		# 	transit_max[i.cargo_grade_no]=round(i.transit_temp_ub,2)
	temp_var={}
	amb_temp={}
	dates=[]
	temp={}
	day=0
	temp_yest={}
	non_zero_temp={} #added_sat
	ignore_grade={}
	transit_flag={}
	disch_flag={}
	for dh in dht_head:
		day+=1
		dht_tanks = models.DHT_tank_wise_appo.objects.filter(dht_head_id = dh.id)
		grade_wise = get_grade_wise_details(dht_tanks)
		date=str(dh.date)[0:10]
		if date not in calc:
			continue
		dates.append(date)
		quantity[date]={}
		temp_var[date]={}
		temp[date]={}
		temp_today={}
		amb_temp[date]=((dh.sea_temp+dh.air_temp)/2) #round(((dh.sea_temp+dh.air_temp)/2),1)
		for gw in grade_wise:
			if grade_wise[gw]['cargo_grade'] in ignore_grade:
				continue
			quantity[date][grade_wise[gw]['cargo_grade']]=grade_wise[gw]['quantity']
			if (grade_wise[gw]['avg_temp']==0.0 and (gw in non_zero_temp)): #temp '0' after a non-zero days
				ignore_grade[grade_wise[gw]['cargo_grade']]=(day-1)
			if (grade_wise[gw]['avg_temp']>0.0) and (gw not in non_zero_temp): #added_sat
				non_zero_temp[gw]=day #added_sat
			if gw in cargos[dh.id]:
				temp_today[grade_wise[gw]['cargo_grade']]=grade_wise[gw]['avg_temp'] #round(grade_wise[gw]['avg_temp'],1)
				if (day==1) or (temp_yest=={}) or(gw not in temp_yest)or (temp_yest[gw]==0) or (gw not in non_zero_temp): #added_sat
					temp_var[date][grade_wise[gw]['cargo_grade']]=(grade_wise[gw]['avg_temp']-load_temp[grade_wise[gw]['cargo_grade']])
				else:
					temp_var[date][grade_wise[gw]['cargo_grade']]=(grade_wise[gw]['avg_temp']-temp_yest[gw])
			else:
				print "gw not in cargos"
			temp[date][grade_wise[gw]['cargo_grade']]=grade_wise[gw]['avg_temp'] #round(grade_wise[gw]['avg_temp'],1)
		for gw in grade_wise:
			if gw not in transit_flag:
				transit_flag[grade_wise[gw]['cargo_grade']]=0
				disch_flag[grade_wise[gw]['cargo_grade']]=0
			temp_yest[gw]=grade_wise[gw]['avg_temp'] #round(grade_wise[gw]['avg_temp'],2)
	# print "&"*50
	# pprint.pprint(ignore_grade)
	# print "&"*50
	# pprint.pprint(transit_min)
	# print "&"*50

	day=-1
	owner={}
	charter={}
	bench={}
	morr_det={}
	# transit_flag=0
	# disch_flag=0
	last_days_disch_flag=0
	# print "load = ",load_temp
	# print "amb = ",amb_temp
	
	# last_temp_raise=None
	for date in dates:
		print "----------------->Check loadss",check_load_temp
		day+=1
		date_temp=datetime.strptime(date,'%Y-%m-%d')
		owner[date]={}
		charter[date]={}
		morr_det[date]={}
		bench[date]={}
		for grade in calc[date]:
			if grade in ignore_grade:
				if day>=ignore_grade[grade]:
					morr_det[date][grade]='temp nahi hai sir g!!'
					continue
			morr_det[date][grade]=' '
			p=0
			bench[date][grade]={}
			owner[date][grade]={}
			charter[date][grade]={}
			###########################
			# print date,'----------------->',temp_var[date]
			if grade not in temp_var[date]:
				# print "--------->",grade,date
				if grade not in transit_min:
					morr_det[date][grade]+='transit_ min not provided.'
					bench[date][grade]['o']=0.0
					bench[date][grade]['c']=0.0
					owner[date][grade]['o']=0.0
					owner[date][grade]['c']=0.0
					charter[date][grade]['o']=0.0
					charter[date][grade]['c']=0.0
					continue
			else:
				if day>=days_for_raise[grade]: 
					p=1
					if day==days_for_raise[grade]:
						if temp[date][grade]>disch_temp[grade]:
							rais_temp=disch_temp[grade]-temp_for_raise[grade]
						else:
							rais_temp=temp[date][grade]-temp_for_raise[grade]
							last_temp_raise[grade]=temp[date][grade]
						# rais_temp=temp[date][grade]-temp_for_raise[grade]
						rais = rais_temp*quantity[date][grade]*0.00007
						mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
						mlt_disch = calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
						malt = mlt_disch - mlt
						morr_det[date][grade] +='raise by '+str(round(rais,6))+'. temp less than disch. malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6))
						morr = malt+rais
					else:
						morr_det[date][grade] += 'last days.'
						if temp[date][grade]<= disch_temp[grade]:
							if disch_flag[grade]==0: #temp b/w trans and disch
								if temp_var[date][grade]<0: #malt
									# print "---------------"
									mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
									mlt_disch = calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
									malt = mlt_disch - mlt
									morr_det[date][grade] += 'temp less than disch. malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6)) +' mlt_disch = '+str(round(mlt_disch,6))
									morr = malt
								else: #raise
									mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
									mlt_disch = calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
									malt = mlt_disch - mlt
									if last_temp_raise[grade]:
										temp_var[date][grade]=temp[date][grade]-last_temp_raise[grade]#temp. drop after raise take the previous day temp as last temp. raised
									if temp_var[date][grade]>0:
										last_temp_raise[grade]=temp[date][grade]
									print "last days",date,temp_var[date][grade]
									rais = temp_var[date][grade]*quantity[date][grade]*0.00007
									morr = malt+rais
									morr_det[date][grade] += 'temp less than disch.raise =  '+str(round(rais,6))+'malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6))+' mlt_disch = '+str(round(mlt_disch,6))
							else:
								mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
								mlt_disch = calculators.Benchmark(disch_temp[grade],amb_temp[date],quantity[date][grade])
								malt = mlt_disch - mlt
								morr = malt
								morr_det[date][grade] += 'temp>disch(actually, not. malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6))
						else:
							if disch_flag[grade]==0: #first day of achieving discharge
								if last_temp_raise[grade]:
									temp_var[date][grade]=temp[date][grade]-last_temp_raise[grade]#temp. drop after raise take the previous day temp as last temp. raised
								if temp_var[date][grade]>0:
									last_temp_raise[grade]=temp[date][grade]
								raise_temp = temp_var[date][grade]-(temp[date][grade]-disch_temp[grade])
								rais = raise_temp*quantity[date][grade]*0.00007
								mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
								mlt_disch = calculators.Benchmark(disch_temp[grade],amb_temp[date],quantity[date][grade])
								malt = mlt_disch-mlt
								morr = malt+rais
								morr_det[date][grade] += 'disch achieved. raise = '+str(round(rais,6))+'. malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6))

								disch_flag[grade]=1
							else: #already achieved discharge
								mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
								mlt_disch = calculators.Benchmark(disch_temp[grade],amb_temp[date],quantity[date][grade])
								malt = mlt_disch - mlt
								morr = malt
								morr_det[date][grade] += 'disch already achieved. malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6))
				else:
					morr_det[date][grade] += 'non last days'
					if temp[date][grade]<load_temp[grade]:
						# print "1-date",date,grade
						mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
						# mlt_disch = calculators.Benchmark(disch_temp[grade],amb_temp[date],quantity[date][grade])
						# malt = mlt_disch-mlt
						# morr = malt
						morr_det[date][grade] += 'temp.less than load. mlt = '+str(round(mlt,6))
					else:
						# print "2-date",date,grade
						p = 1
						
						if temp[date][grade]<=transit_min[grade]:
							if transit_flag[grade]==0:
								
								mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
								mlt_trans = calculators.Benchmark(transit_min[grade],amb_temp[date],quantity[date][grade])
								malt = mlt_trans - mlt
								# print date,'AAAAAAAA--------------------->',temp[date][grade],load_temp[grade],check_load_temp[grade],last_temp_raise[grade]
								if temp[date][grade]>load_temp[grade] and check_load_temp[grade]==0:
									check_load_temp[grade]=1
									temp_var[date][grade]=temp[date][grade]-load_temp[grade]
									
								# print '-------raise',temp_var[date][grade],temp[date][grade]
								if last_temp_raise[grade]:
									temp_var[date][grade]=temp[date][grade]-last_temp_raise[grade]#temp. drop after raise take the previous day temp as last temp. raised
								if temp_var[date][grade]>0:
									last_temp_raise[grade]=temp[date][grade]
								# 

								rais = temp_var[date][grade]*quantity[date][grade]*0.00007
								if rais>=0:
									morr = malt + rais
								else:
									morr = malt
								morr_det[date][grade]+='temp b/w load n trans. raise = '+str(round(rais,6))+' malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6))
							else:

								mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
								mlt_disch = calculators.Benchmark(transit_min[grade],amb_temp[date],quantity[date][grade])
								malt = mlt_disch - mlt
								morr = malt
								morr_det[date][grade] += 'temp less than trans(actually, not). malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6))
						else: #temp>transit
							# if transit_flag==0:
								# print"transit acieved = ",date
							# print "----->",date,grade
							if temp[date][grade]<=disch_temp[grade]:
								if transit_flag[grade]==0:
									if (temp[date][grade]-temp_var[date][grade])<load_temp[grade]:
										raise_temp=transit_min[grade]-load_temp[grade]
									else:
										# print "----------yhi",temp_var[date][grade],temp[date][grade],transit_min[grade]
										if last_temp_raise[grade]:
											temp_var[date][grade]=temp[date][grade]-last_temp_raise[grade] #temp. drop after raise take the previous day temp as last temp. raised
										raise_temp = temp_var[date][grade]-(temp[date][grade]-transit_min[grade])
									
									# print 'raise temp',raise_temp
									rais = raise_temp*quantity[date][grade]*0.00007
									mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
									mlt_disch = calculators.Benchmark(transit_min[grade],amb_temp[date],quantity[date][grade])
									malt = mlt_disch - mlt
									morr = malt+rais
									morr_det[date][grade] += 'temp less than disch. malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6))+'mlt_disch = '+str(round(mlt_disch,6))
									transit_flag[grade] = 1
								else:
									mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
									mlt_disch = calculators.Benchmark(transit_min[grade],amb_temp[date],quantity[date][grade])
									malt = mlt_disch - mlt
									morr = malt
									morr_det[date][grade] += 'temp>disch(actually, not. malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6))
							else:
								if disch_flag[grade]==0: #first day of achieving discharge
									# print "yha hu ma"
									raise_temp = temp_var[date][grade]-(temp[date][grade]-disch_temp[grade])
									rais = raise_temp*quantity[date][grade]*0.00007
									mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
									mlt_disch = calculators.Benchmark(disch_temp[grade],amb_temp[date],quantity[date][grade])
									malt = mlt_disch-mlt
									morr = malt+rais
									morr_det[date][grade] += 'disch achieved. raise = '+str(round(rais,6))+'. malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6))
									disch_flag[grade]=1
								else: #already achieved discharge
									mlt = calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
									mlt_disch = calculators.Benchmark(disch_temp[grade],amb_temp[date],quantity[date][grade])
									malt = mlt_disch - mlt
									morr = malt
									morr_det[date][grade] += 'disch already achieved. malt = '+str(round(malt,6))+' mlt = '+str(round(mlt,6))
			if p==0:
				bench[date][grade]['o'] = calc[date][grade]
				bench[date][grade]['c'] = 0.0
				owner[date][grade]['o'] = calc[date][grade]
				owner[date][grade]['c'] = 0.0
				charter[date][grade]['o'] = calc[date][grade]
				charter[date][grade]['c'] = 0.0
				morr_det[date][grade]+=' o=100%. c=0%.'
			else:
				# print "date = ",date
				# print "grade = ",grade
				# print "rem = ",morr_det[date][grade]
				morr_per = float((morr)/(morr+mlt))
				if morr_per<0:
					morr_per=0.0
				mlt_per = float(1-morr_per)
				bench[date][grade]['o']=float(calc[date][grade]*mlt_per)
				bench[date][grade]['c']=float(calc[date][grade]*morr_per)
				if morr<calc[date][grade]:
					owner[date][grade]['c']=morr
					owner[date][grade]['o']=calc[date][grade]-morr
				else:
					owner[date][grade]['o']=0.0
					owner[date][grade]['c']=0.0
					morr_det[date][grade]+=' morr > foc.'						

				if mlt<calc[date][grade]:
					charter[date][grade]['o']=mlt
					charter[date][grade]['c']=calc[date][grade]-mlt
				else:
					charter[date][grade]['o']=0.0
					charter[date][grade]['c']=0.0
					morr_det[date][grade]+=' mlt > foc.'
				morr_det[date][grade]+=' c='+str(morr_per)+'. o='+str(mlt_per)						
				# morr_det[date][grade]+=' c='+str(round(morr_per,2))+'. o='+str(round(mlt_per,2))						
			
			''' old_apportionment
			# raise_date[grade]=datetime.strptime((str(raise_date[grade])[0:10]),'%Y-%m-%d')
			# p=0
			# bench[date][grade]={}
			# owner[date][grade]={}
			# charter[date][grade]={}
			# morr_det[date][grade]=''
			# if calc[date][grade]==0.0:
			# 	morr_det[date][grade]='foc = 0'
			# 	bench[date][grade]['o']=0.0
			# 	bench[date][grade]['c']=0.0
			# 	owner[date][grade]['o']=0.0
			# 	owner[date][grade]['c']=0.0
			# 	charter[date][grade]['o']=0.0
			# 	charter[date][grade]['c']=0.0
			# 	continue
			# if grade in temp_var[date]:
			# 	p=0
			# 	if grade not in transit_max:
			# 		morr_det[date][grade]='transit range not provided'
			# 		bench[date][grade]['o']=0.0
			# 		bench[date][grade]['c']=0.0
			# 		owner[date][grade]['o']=0.0
			# 		owner[date][grade]['c']=0.0
			# 		charter[date][grade]['o']=0.0
			# 		charter[date][grade]['c']=0.0
			# 		continue
			# 	if load_temp[grade]==disch_temp[grade]: #case1 #mlt
			# 		morr_det[date][grade]='case1. mlt'
			# 		bench[date][grade]['o']=calc[date][grade]
			# 		bench[date][grade]['c']=0.0
			# 		owner[date][grade]['o']=calc[date][grade]
			# 		owner[date][grade]['c']=0.0
			# 		charter[date][grade]['o']=calc[date][grade]
			# 		charter[date][grade]['c']=0.0
			# 		continue
			# 	if load_temp[grade]>transit_min[grade]: #case2
			# 		if temp[date][grade]>transit_min[grade] and temp[date][grade]<transit_max[grade]: #mlt
			# 			morr_det[date][grade]='case2. mlt'
			# 			bench[date][grade]['o']=calc[date][grade]
			# 			bench[date][grade]['c']=0.0
			# 			owner[date][grade]['o']=calc[date][grade]
			# 			owner[date][grade]['c']=0.0
			# 			charter[date][grade]['o']=calc[date][grade]
			# 			charter[date][grade]['c']=0.0
			# 		else:
			# 			# if temp[date][grade]<disch_temp[grade]:
			# 			if date_temp>=raise_date[grade]:#raise
			# 				if temp_var[date][grade]>0.0: #raise
			# 					p=1
			# 					morr_det[date][grade]='case2. last day raise'
			# 					morr=temp_var[date][grade]*quantity[date][grade]*0.00007
			# 					mlt=calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
			# 				else: #malt
			# 					mlt_curr=calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
			# 					mlt=calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
			# 					morr=mlt-mlt_curr
			# 					morr_det[date][grade]='case2. last day malt'
			# 			else: #mlt
			# 				mlt_curr=calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
			# 				mlt=calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
			# 				morr=mlt-mlt_curr
			# 				morr_det[date][grade]='case2. malt'
			# 	else: #case3
			# 		p=1
			# 		if temp[date][grade]<transit_min[grade]: #raise/malt/mlt
			# 			##############
			# 			if temp_var[date][grade]>0: #raise
			# 				morr=temp_var[date][grade]*quantity[date][grade]*0.00007
			# 				mlt=calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
			# 				morr_det[date][grade]='case3. pure_raise'
			# 			else: #malt/mlt
			# 				if temp[date][grade]>load_temp[grade]: #malt
			# 					mlt_curr=calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
			# 					mlt=calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
			# 					morr=mlt-mlt_curr
			# 					morr_det[date][grade]='case2. malt'
			# 				else: #mlt
			# 					p=0
			# 					morr_det[date][grade]='case2. mlt'
			# 					bench[date][grade]['o']=calc[date][grade]
			# 					bench[date][grade]['c']=0.0
			# 		else: #raise n malt
			# 			if date_temp>=raise_date[grade]: #raise
			# 				if temp[date][grade]<disch_temp[grade]: #raise
			# 					morr=temp_var[date][grade]*quantity[date][grade]*0.00007
			# 					mlt=calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
			# 					morr_det[date][grade]='case3. last_days_raise'
			# 				###############to-be discussed
			# 				elif temp[date][grade]-disch_temp[grade]<temp_var[date][grade]: #raise n malt #disch b/w temp yest and temp_today
			# 					morr_raise = (temp_var[date][grade]-(temp[date][grade]-disch_temp[grade]))*quantity[date][grade]*0.00007
			# 					mlt=calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
			# 					mlt_curr=calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
			# 					morr_malt = mlt-mlt_curr
			# 					morr = morr_raise+morr_malt
			# 					morr_det[date][grade]='case3. last days raise. just crossed disch'
			# 				else: #malt
			# 					mlt_curr=calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
			# 					mlt=calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
			# 					morr=mlt-mlt_curr
			# 					morr_det[date][grade]='case3. last days malt'
			# 			else: #temp over min transit, but last days heating not achieved
			# 				if temp[date][grade]-transit_min[grade]<temp_var[date][grade]: #raise n malt
			# 					morr_raise = (temp_var[date][grade]-(temp[date][grade]-transit_min[grade]))*quantity[date][grade]*0.00007
			# 					mlt=calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
			# 					mlt_curr=calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
			# 					morr_malt = mlt-mlt_curr
			# 					morr = morr_raise+morr_malt
			# 					morr_det[date][grade]='case3. raise. just crossed trans_min. raise = '+str(morr_raise)+" malt = "+str(morr_malt)+"mlt = "+str(mlt)
			# 				else: #malt
			# 					mlt_curr=calculators.Benchmark(load_temp[grade],amb_temp[date],quantity[date][grade])
			# 					mlt=calculators.Benchmark(temp[date][grade],amb_temp[date],quantity[date][grade])
			# 					morr=mlt-mlt_curr
			# 					morr_det[date][grade]='case3. malt'				
			# 	if p==1: #if raise or malt
			# 		if (morr+mlt)!=0:
			# 			bench[date][grade]['c']=round(((morr/(morr+mlt))*calc[date][grade]),2)
			# 			bench[date][grade]['o']=round(((mlt/(morr+mlt))*calc[date][grade]),2)
			# 			if morr<calc[date][grade]:
			# 				owner[date][grade]['c']=morr
			# 				owner[date][grade]['o']=calc[date][grade]-morr
			# 			else:
			# 				owner[date][grade]['o']=0.0
			# 				owner[date][grade]['c']=0.0
			# 				morr_det[date][grade]+='. morr > foc'						

			# 			if mlt<calc[date][grade]:
			# 				charter[date][grade]['o']=mlt
			# 				charter[date][grade]['c']=calc[date][grade]-mlt
			# 			else:
			# 				charter[date][grade]['o']=0.0
			# 				charter[date][grade]['c']=0.0
			# 				morr_det[date][grade]+='. mlt > foc'						

			# 		else:
			# 			bench[date][grade]['c']=0.0
			# 			bench[date][grade]['o']=0.0
			# 			owner[date][grade]['o']=0.0
			# 			owner[date][grade]['c']=0.0
			# 			charter[date][grade]['o']=0.0
			# 			charter[date][grade]['c']=0.0
			# else:
			# 	print "grade not in temp_var"
			'''
	return bench, owner, charter, morr_det,quantity, amb_temp, ignore_grade


def tank_name(x): #returns name of the tank, according to tank number
	s = str(int((x+1)/2))
	if x%2==0:
		s+='S'
	else:
		s+='P'
	return s


def handson_details(request): #sends details for front-end handson table
	# print "in handson"
	voyage_id=request.GET['voyage_id']
	dht_heads = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	columns=[]
	x={}
	x['data']='id'
	columns.append(x)
	x={}
	x['data']='date'
	columns.append(x)
	colHeaders = ['id','date']
	data = []
	dht_heads = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	dht_tank_app=models.DHT_tank_wise_appo.objects.filter(dht_head=dht_heads)
	if not dht_tank_app:
		save_in_model(voyage_id)
	no_of_days, no_of_tanks, dates, data_appo,tank_col = getHandsonValues(voyage_id)
	print tank_col
	for t in tank_col:
		x={}
		x['data']=t
		columns.append(x)
		colHeaders.append(t)
	get_remark,columns2,col_headers_grade=get_remark_det_from_db(voyage_id)
	# for t in tank_col:
	# 	colHeaders.append(t)
	# for i in range(1,(no_of_tanks)+1):
	# 	x={}
	# 	tank = tank_name(i)
	# 	x['data'] = tank
	# 	columns.append(x)
	# 	colHeaders.append(tank)

	context={
		'columns'		: columns,
		'colHeaders'	: colHeaders,
		'no_of_days'	: no_of_days,
		'no_of_tanks'	: no_of_tanks,
		'dates'			: dates,
		'data_appo'		: data_appo,
		'remarks'		: get_remark,
		'columns_grade'		: columns2,
		'col_headers_grade':col_headers_grade
	}
	return HttpResponse(json.dumps(context))
	


def save_in_model(voyage_id): #saves data from dht_tanks to dht_tanks_appo
	dht_heads = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')	
	for dh in dht_heads:
		dht_tanks = models.DHT_tank_wise.objects.filter(dht_head_id = dh.id).order_by('id')
		dht_tanks_appo = models.DHT_tank_wise_appo.objects.filter(dht_head_id = dh.id).order_by('id')

		for dt in dht_tanks:
			dht_tanks_appo = models.DHT_tank_wise_appo()
			dht_tanks_appo.dht_head=dt.dht_head
			dht_tanks_appo.tank=dt.tank
			dht_tanks_appo.cargo=dt.cargo
			dht_tanks_appo.quantity=dt.quantity
			dht_tanks_appo.rt_top=dt.rt_top
			dht_tanks_appo.rt_middle=dt.rt_middle
			dht_tanks_appo.rt_bottom=dt.rt_bottom
			dht_tanks_appo.mn_top=dt.mn_top
			dht_tanks_appo.mn_middle=dt.mn_middle
			dht_tanks_appo.mn_bottom=dt.mn_bottom
			dht_tanks_appo.condensate_temp=dt.condensate_temp
			dht_tanks_appo.avg_temp=dt.avg_temp
			dht_tanks_appo.remote=dt.remote
			dht_tanks_appo.manual=dt.manual
			dht_tanks_appo.save()

def getHandsonValues(voyage_id): #gets the value from handson tables
	dht_heads = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	max_tanks = 0
	no_of_days = 0
	data = []
	dates=[]
	x=[]
	for dh in dht_heads:
		date = str(dh.date)[0:10]
		dates.append(date)
		dht_tanks_appo = models.DHT_tank_wise_appo.objects.filter(dht_head_id = dh.id).order_by('id')
		no_of_tanks = 1
		data_temp={}
		data_temp['date']=date
		data_temp['id']=dh.id
		# x={}
		
		print dht_tanks_appo
		for dt in dht_tanks_appo:
			if dt.tank.tank_name not in x:
				x.append(dt.tank.tank_name)
			# tank=tank_name(no_of_tanks)
			data_temp[dt.tank.tank_name]=round((dt.avg_temp),1)
			no_of_tanks+=1
			max_tanks=max((no_of_tanks-1),max_tanks)
			no_of_days+=1
		data.append(data_temp)
	return no_of_days, max_tanks, dates, data,x


@csrf_exempt

def update_dht_tank_appo(request): #updates db when front end handon is tempered
	dht_data=json.loads(request.POST['dht_data'])
	# print dht_data
	for d in dht_data:
		d_id=d['id']
		for key,value in d.iteritems():
			if key!='date' and key!='id':
				print d_id
				print key
				dht_tank_appo=models.DHT_tank_wise_appo.objects.filter(dht_head_id=d_id,tank__tank_name=key).first()	
				if dht_tank_appo:
					dht_tank_appo.avg_temp=float(value)
					dht_tank_appo.save()
		# index=2	
		# # for d in d2:
		# # if not d or d =='' or d=='null':
		# # 	pass
		# # 	# dht_tank_appo.avg_temp=float(d[index])
		# # 	# for dht_tank in dht_tank_appo:
		# # 	# dht_tank.avg_temp=0.0
		# # else:
		# for d in d2:
		# 	tankname=tank_name(index-1)
		# 	print '----',tankname
		# 	dht_tank_appo=models.DHT_tank_wise_appo.objects.filter(dht_head_id=d2[0],tank__tank_name=tankname).first()
		# 	# print dht_tank_appo
		# 	if dht_tank_appo:
		# 		dht_tank_appo.avg_temp=float(d2[index])
		# 	# 	index+=1
		# 		dht_tank_appo.save()
		# 	index+=1
	return HttpResponse(json.dumps("done"))


def nothing_to_appo_db(request): #no change in handson
	return HttpResponse()

def delete_dht_tank_appo(request):
	voyage_id = request.GET['voyage_id']
	dh = models.DHT_head.objects.filter(voyage_id=voyage_id)
	models.DHT_tank_wise_appo.objects.filter(dht_head=dh).delete()
	return HttpResponse(json.dumps("1"))


def get_remark_det_from_db(voyage_id):
	appor_db=models.apportionment_export.objects.filter(cargo_id__voyage_id=voyage_id).order_by('date')
	final_appo=[]
	inner_dict={
		'date' : None,
	}
	columns=[]
	col_headers=['id','date']
	x={}
	x['data']='id'
	columns.append(x)
	x={}
	x['data']='date'
	columns.append(x)
	ir=models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('cargo_grade_no')
	for i in ir:
		x={}
		x['data']=i.cargo_grade_no
		columns.append(x)
		col_headers.append(i.cargo_grade_no)
	if appor_db:
		i=0
		for a in appor_db:
			if str(a.date)[0:10] != inner_dict['date']:
				if inner_dict['date']:
					final_appo.append(inner_dict)
				inner_dict={}
				inner_dict['id']=a.id
				inner_dict['date']=str(a.date)[0:10]
				inner_dict[a.cargo_grade_no]= a.remark
				# if i==0:
				# 	columns.append({'data':a.cargo_grade_no})
			else:
				# if a.cargo_grade_no not in columns:
				# 	columns.append({'data':a.cargo_grade_no})
				inner_dict[a.cargo_grade_no]=a.remark
			# i+=1
		final_appo.append(inner_dict)
	print final_appo
	return final_appo,columns,col_headers


