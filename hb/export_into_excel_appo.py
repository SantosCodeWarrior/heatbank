from hb import models
from django.shortcuts import render
from django.shortcuts import render, render_to_response
import pprint
from django.http import HttpResponse
import json
import string
from hb import calculators
from django.views.decorators.csrf import csrf_exempt
import os
from shutil import copyfile
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.compat import range
try:
	from openpyxl.cell import get_column_letter
except ImportError:
	from openpyxl.utils import get_column_letter

from django.core.servers.basehttp import FileWrapper
from django.conf import settings
import mimetypes
from datetime import timedelta, datetime
from appo_me import get_grade_wise_details, tank_name

@csrf_exempt
def import_into_xl(request):
	data = json.loads(request.POST['appo_data'])
	voyage_id = request.POST['voyage_id']
	grades_name = request.POST['grades']
	export_type = request.POST['export_type']
	if export_type=='export(teekay)':
		template_name = "Teekay_Heating_Report.xlsx"
	else:
		template_name = "CARGO_HEATING_REPORT.xlsx"
	updated_data = convert_into_list(data, voyage_id) #{'date':date, '1_c':charter, '1_o':owner}
	# print updated_data
	db_data, amb_temp = get_values_from_db(voyage_id) #[date/tank_name] = date/avg_temp
	final_dict, no_of_grades, dates=list_to_export(updated_data, db_data, voyage_id) #[cargo_grade_no][date][tank_name]=avg_temp
	select_dir = os.path.dirname(__file__)
	srcfile = select_dir+'/templates/'+template_name
	dstroot = select_dir+'/'+template_name
	copyfile(srcfile, dstroot)
	location = select_dir+'/'+template_name
	wb = load_workbook(select_dir+'/'+template_name)
	# print final_dict
	# for key in final_dict.keys():
	# 	print key
	for key in final_dict.keys():
		# print grade_no
		ir_id=models.InitialReport.objects.filter(cargo_grade_no=key).first()
		for date in final_dict[key].keys():

			print '-----',final_dict[key][date]['c']

		# print final_dict[key]
		export(key,final_dict[key],no_of_grades,template_name, wb, select_dir, amb_temp, dates)
	dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	return HttpResponse(json.dumps(template_name))

@csrf_exempt
def save_in_db(request):
	proportion 		 = json.loads(request.POST['proportion'])
	owner_friendly   = json.loads(request.POST['owner'])
	charter_friendly = json.loads(request.POST['charter'])
	voyage_id        = request.POST['voyage_id']
	foc 			 = json.loads(request.POST['calc'])
	cons_elem 		 = json.loads(request.POST['cons_elem'])
	elem 			 = ''

	if cons_elem=='All consumption on Charterers Account':
		elem = 'charter'
	if cons_elem=='All consumption on Owners Account':
		elem = 'owner'

	for p in proportion.keys():
		dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id,date=p).first()
		models.apportionment_export.objects.filter(cargo_id__voyage_id=voyage_id,date=p).delete()
		if dht_head:
			dht_head=dht_head.id
		else:
			dht_head=None

		for grade_no in proportion[p].keys():
			ir_id=models.InitialReport.objects.filter(cargo_grade_no=grade_no,voyage_id=voyage_id).first()
			appo_db=models.apportionment_export()
			if ir_id:
				appo_db.cargo_id 		= ir_id
			appo_db.cargo_grade_no 		= grade_no
			appo_db.prop_owner_cons 	= proportion[p][grade_no]['o']
			appo_db.prop_charter_cons 	= proportion[p][grade_no]['c']
			appo_db.date 				= p
			appo_db.dht_head_id 		= dht_head
			if p in foc:
				grade_foc=foc[p][grade_no]
			else:
				grade_foc=0
			if p in owner_friendly:
				if grade_no in owner_friendly[p]:
					if elem=='charter':
						tot_ch 						 = float(owner_friendly[p][grade_no]['o'])+float(owner_friendly[p][grade_no]['c'])
						appo_db.ofriend_owner_cons   = 0.00
						appo_db.ofriend_charter_cons = tot_ch
					elif elem=='owner':
						tot_own 					 = float(owner_friendly[p][grade_no]['o'])+float(owner_friendly[p][grade_no]['c'])
						appo_db.ofriend_owner_cons   = tot_own
						appo_db.ofriend_charter_cons = 0.00
					else:
						appo_db.ofriend_owner_cons   = owner_friendly[p][grade_no]['o']
						appo_db.ofriend_charter_cons = owner_friendly[p][grade_no]['c']

					if appo_db.ofriend_owner_cons==0 and appo_db.ofriend_charter_cons==0 and grade_foc!=0:
						if elem=='charter':
							tot_cons_ch 				 = float(proportion[p][grade_no]['o'])+float(proportion[p][grade_no]['c'])
							appo_db.ofriend_owner_cons   = 0.00
							appo_db.ofriend_charter_cons = tot_cons_ch
						elif elem=='owner':
							tot_cons_ownx 				 = float(proportion[p][grade_no]['o'])+float(proportion[p][grade_no]['c'])
							appo_db.ofriend_owner_cons   = tot_cons_ownx
							appo_db.ofriend_charter_cons = 0.00

						appo_db.ofriend_owner_cons   = proportion[p][grade_no]['o']
						appo_db.ofriend_charter_cons = proportion[p][grade_no]['c']

			if p in charter_friendly:
				if grade_no in charter_friendly[p]:
					if elem=='charter':
						tot_chx 					 = float(charter_friendly[p][grade_no]['o'])+float(charter_friendly[p][grade_no]['c'])
						appo_db.cfriend_owner_cons   = 0.00
						appo_db.cfriend_charter_cons = tot_chx
					elif elem=='owner':
						tot_ownx 					 = float(charter_friendly[p][grade_no]['o'])+float(charter_friendly[p][grade_no]['c'])
						appo_db.cfriend_owner_cons 	 = tot_ownx
						appo_db.cfriend_charter_cons = 0.00
					else:
						appo_db.cfriend_owner_cons   = charter_friendly[p][grade_no]['o']
						appo_db.cfriend_charter_cons = charter_friendly[p][grade_no]['c']

					if appo_db.cfriend_charter_cons==0 and appo_db.cfriend_owner_cons==0 and grade_foc!=0:
						if elem=='charter':
							tot_foc_ch 					 = float(proportion[p][grade_no]['o'])+float(proportion[p][grade_no]['c'])
							appo_db.cfriend_owner_cons 	 = 0.00
							appo_db.cfriend_charter_cons = tot_foc_ch
						elif elem=='owner':
							tot_foc_own 				 = float(proportion[p][grade_no]['o'])+float(proportion[p][grade_no]['c'])
							appo_db.cfriend_owner_cons 	 = tot_foc_own
							appo_db.cfriend_charter_cons = 0.00
						else:
							appo_db.cfriend_owner_cons 	 = proportion[p][grade_no]['o']
							appo_db.cfriend_charter_cons = proportion[p][grade_no]['c']

			appo_db.save()

			prop_owner_charter_dict 	= split_owner_charter_basis_actual_grade(dht_head,appo_db.prop_owner_cons,appo_db.prop_charter_cons)
			ofriend_owner_charter_dict 	= split_owner_charter_basis_actual_grade(dht_head,appo_db.ofriend_owner_cons,appo_db.ofriend_charter_cons)
			cfriend_owner_charter_dict 	= split_owner_charter_basis_actual_grade(dht_head,appo_db.cfriend_owner_cons,appo_db.cfriend_charter_cons)
			exist_app_split 			= models.apportionment_export_grade_wise.objects.filter(apportioment=appo_db,apportioment__dht_head__date=p).first()

			if exist_app_split is None:
				exist_app_split = models.apportionment_export_grade_wise()

			exist_app_split.apportioment 					= appo_db
			exist_app_split.prop_owner_high_sulphur 		= prop_owner_charter_dict["owner_high_sulphur"]
			exist_app_split.prop_owner_low_sulphur 			= prop_owner_charter_dict["owner_low_sulphur"]
			exist_app_split.prop_owner_gas 					= prop_owner_charter_dict["owner_gas"]
			exist_app_split.prop_charter_high_sulphur 		= prop_owner_charter_dict["charter_high_sulphur"]
			exist_app_split.prop_charter_low_sulphur 		= prop_owner_charter_dict["charter_low_sulphur"]
			exist_app_split.prop_charter_gas 				= prop_owner_charter_dict["charter_gas"]
			exist_app_split.ofriend_owner_high_sulphur 		= ofriend_owner_charter_dict["owner_high_sulphur"]
			exist_app_split.ofriend_owner_low_sulphur 		= ofriend_owner_charter_dict["owner_low_sulphur"]
			exist_app_split.ofriend_owner_gas 				= ofriend_owner_charter_dict["owner_gas"]
			exist_app_split.ofriend_charter_high_sulphur 	= ofriend_owner_charter_dict["charter_high_sulphur"]
			exist_app_split.ofriend_charter_low_sulphur 	= ofriend_owner_charter_dict["charter_low_sulphur"]
			exist_app_split.ofriend_charter_gas 			= ofriend_owner_charter_dict["charter_gas"]
			exist_app_split.cfriend_owner_high_sulphur 		= cfriend_owner_charter_dict["owner_high_sulphur"]
			exist_app_split.cfriend_owner_low_sulphur 		= cfriend_owner_charter_dict["owner_low_sulphur"]
			exist_app_split.cfriend_owner_gas 				= cfriend_owner_charter_dict["owner_gas"]
			exist_app_split.cfriend_charter_high_sulphur 	= cfriend_owner_charter_dict["charter_high_sulphur"]
			exist_app_split.cfriend_charter_low_sulphur 	= cfriend_owner_charter_dict["charter_low_sulphur"]
			exist_app_split.cfriend_charter_gas 			= cfriend_owner_charter_dict["charter_gas"]
			exist_app_split.save()

	return HttpResponse(json.dumps("done"))

def split_owner_charter_basis_actual_grade(dht_headx,owner_cons,charter_cons):
	dht_head 			= models.DHT_head.objects.filter(id=dht_headx).order_by('date').first()
 	high_sulpur_fuel 	= float(dht_head.ch_FO)+float(dht_head.power_FO)
 	low_sulpur_fuel 	= float(dht_head.ch_LSFO)+float(dht_head.ch_vlsfo)+float(dht_head.ch_ulsfo)+float(dht_head.power_LSFO)+float(dht_head.power_vlsfo)+float(dht_head.power_ulsfo)
 	gas 				= float(dht_head.ch_MGO)+float(dht_head.ch_MDO)+float(dht_head.ch_LSMGO)+float(dht_head.power_LSMDO)+float(dht_head.power_MGO)+float(dht_head.power_LSMGO)
 	total_cons 	 		= float(dht_head.ch_total_consumption)+float(dht_head.power_total_consumption)

 	if total_cons == 0.0:
		return {
			"owner_high_sulphur"	: 	0.0,
			"owner_low_sulphur"		: 	0.0,
			"owner_gas"				: 	0.0,
			"charter_high_sulphur"	: 	0.0,
			"charter_low_sulphur"	: 	0.0,
			"charter_gas"			: 	0.0,
		}

	#if total_cons!=0.0:
	high_sulpur_fuel_ratio 	= high_sulpur_fuel/total_cons
	low_sulpur_fuel_ratio 	= low_sulpur_fuel/total_cons
	gas_ratio 				= gas/total_cons
	# else:
	# 	high_sulpur_fuel_ratio  = 0.0
	#  	low_sulpur_fuel_ratio   = 0.0
	#  	gas_ratio 				= 0.0

	return {
		"owner_high_sulphur"	: 	owner_cons*high_sulpur_fuel_ratio,
		"owner_low_sulphur"		: 	owner_cons*low_sulpur_fuel_ratio,
		"owner_gas"				: 	owner_cons*gas_ratio,
		"charter_high_sulphur"	: 	charter_cons*high_sulpur_fuel_ratio,
		"charter_low_sulphur"	: 	charter_cons*low_sulpur_fuel_ratio,
		"charter_gas"			: 	charter_cons*gas_ratio,
	}




def export(grade_no, value, no_of_grades, template_name, wb, select_dir, amb_temp, dates):
	sheet='Sheet'+str(grade_no)
	ws        = wb.get_sheet_by_name(sheet)
	row       = 9
	dict_temp = {}
	v1        = {}
	#print '=========uiuiu',grade_no


	for date in dates:
		ws._add_row()
		if date in value:
			v1=value[date]
		else:
			v1['o']=0.0
			v1['c']=0.0
		date_cell='B'+str(row)
		ws[date_cell] = date
		dict_temp[date_cell]=date
		#print date, amb_temp[date]['air']
		#print date,amb_temp[date]['sea']

		try:
			ws[('P55')] = vg.cost_clause
		except:
			ws[('P55')] = ''

		ws[('D'+str(row))]=float(amb_temp[date]['air'])
		ws[('E'+str(row))]=float(amb_temp[date]['sea'])
		if v1['o']=='NA' or v1['c']=='NA':
			total_foc='NA'
		else:
			if float(v1['o'])==0 and float(v1['c'])==0:
				total_foc=0
			else:
				total_foc = float(v1['o'])+float(v1['c'])
		if (total_foc==0) or (total_foc=='NA'):
			ws[('F'+str(row))]=0.0
			ws[('I'+str(row))]=0.0
			ws[('J'+str(row))]=0.0
		else:
			ws[('F'+str(row))]=total_foc
			ws[('I'+str(row))]=(float(v1['o'])/float(total_foc))*100
			ws[('J'+str(row))]=(float(v1['c'])/float(total_foc))*100
		ws[('G'+str(row))]=float(v1['o'])
		ws[('H'+str(row))]=float(v1['c'])
		for index in xrange(1,(no_of_grades)):
			tank=tank_name(index)
			cell=str(chr(74+index))+str(row)
			if tank not in v1:
				ws[cell]='0.0'
				dict_temp[cell]='0.0'
			else:
				ws[cell]=float(v1[tank])
				dict_temp[cell]=float(v1[tank])
		row+=1
	wb.save(select_dir+'/'+template_name)

def list_to_export(updated_data, db_data, voyage_id):
	final_dict={}
	dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	index=0
	no_of_grades=0
	dates=[]
	for dh in dht_head:
		date=str(dh.date)[0:10]
		dates.append(date)
		dht_tanks_appo = models.DHT_tank_wise_appo.objects.filter(dht_head_id=dh.id).order_by('id')
		tank=1
		for dt in dht_tanks_appo:
			# print dt.cargo.cargo_grade_no
			if dt.cargo.cargo_grade_no not in final_dict:
				final_dict[dt.cargo.cargo_grade_no]={}
				final_dict[dt.cargo.cargo_grade_no][date]={}
				final_dict[dt.cargo.cargo_grade_no][date][dt.tank.tank_name]=dt.avg_temp
			else:
				if date in final_dict[dt.cargo.cargo_grade_no]:
					final_dict[dt.cargo.cargo_grade_no][date][dt.tank.tank_name]=dt.avg_temp
				else:
					final_dict[dt.cargo.cargo_grade_no][date]={}
					final_dict[dt.cargo.cargo_grade_no][date][dt.tank.tank_name]=dt.avg_temp
			if index<len(updated_data):
				final_dict[dt.cargo.cargo_grade_no][date]['c'] = updated_data[index][str(dt.cargo.cargo_grade_no)+"_c"]
				final_dict[dt.cargo.cargo_grade_no][date]['o'] = updated_data[index][str(dt.cargo.cargo_grade_no)+"_o"]
			else:
				final_dict[dt.cargo.cargo_grade_no][date]['c'] = 'NA'
				final_dict[dt.cargo.cargo_grade_no][date]['o'] = 'NA'
			tank+=1
		if index==0:
			no_of_grades=tank
		else:
			no_of_grades=max(no_of_grades,tank)
		index+=1
	# print final_dict
	return final_dict, no_of_grades, dates

def convert_into_list(data, voyage_id):
	final_list=[]
	# print data
	for i in xrange(3,len(data)):
		dict_temp={}
		for j in xrange(1,len(data[i]),2):
			# print data[i]
			dict_temp['date'] = data[i]['A']
			# print chr(65+j)
			key1=str(int(j/2)+1)+'_c'
			key2=str(int(j/2)+1)+'_o'
			# print key1,key2,data[i][chr(65+j)]
			dict_temp[key1]=data[i][chr(65+j)]
			dict_temp[key2]=data[i][chr(66+j)]
		final_list.append(dict_temp)
	return final_list

def get_values_from_db(voyage_id):
	dht_heads = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	final_list=[]
	amb_temp={}
	for dh in dht_heads:
		date=str(dh.date)[0:10]
		dict_temp={}
		dict_temp['date']=date
		amb_dict_temp={}
		if dh.air_temp:
			amb_dict_temp['air']=dh.air_temp
		else:
			amb_dict_temp['air']='NA'
		if dh.sea_temp:
			amb_dict_temp['sea']=dh.sea_temp
		else:
			amb_dict_temp['sea']='NA'
		tank=1
		dht_tank_appo=models.DHT_tank_wise_appo.objects.filter(dht_head=dh.id).order_by('id')
		for dt in dht_tank_appo:
			dict_temp[dt.tank.tank_name]=dt.avg_temp
			tank+=1
		final_list.append(dict_temp)
		amb_temp[date]=amb_dict_temp
	return final_list, amb_temp

def download_report(request):
	filename 						= request.GET['file_name']
	fname 							= request.GET['file_name']
	select_dir 						= os.path.dirname(__file__)
	filename     					= select_dir+'/'+filename # Select your file here.
	download_name 					= filename
	wrapper      					= FileWrapper(open(filename))
	content_type 					= mimetypes.guess_type(filename)[0]
	response     					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%fname
	return response

def find_grade_temp(dht_tw, total_grades ):#to calculate grade wise average temp. using tankwise
	grade_temp = []
	for i in xrange(0, total_grades):
		temp = 0.0
		qty  = 0.0
		name = ''
		drop = 0
		min_temp = 500
		for rec in dht_tw:
			try:
				if rec.cargo.cargo_grade_no == i+1:
					if (rec.avg_temp > 0):
						convert = ((rec.avg_temp))
						temp += convert * rec.quantity
					else:
						temp += rec.avg_temp * rec.quantity

					qty += rec.quantity
					name = rec.cargo.cargo_grade.cargo_grade_name

					if rec.rt_top:
						if min_temp< rec.rt_top:
							min_temp = min_temp
						else:
							min_temp = rec.rt_top

					if rec.rt_middle:
						if min_temp< rec.rt_middle:
							min_temp = min_temp
						else:
							min_temp = rec.rt_middle

					if rec.rt_bottom:
						if min_temp< rec.rt_bottom:
							min_temp = min_temp
						else:
							min_temp = rec.rt_bottom

					if rec.mn_top:
						if min_temp< rec.mn_top:
							min_temp = min_temp
						else:
							min_temp = rec.mn_top

					if rec.mn_middle:
						if min_temp< rec.mn_middle:
							min_temp = min_temp
						else:
							min_temp = rec.mn_middle

					if rec.mn_bottom:
						if min_temp< rec.mn_bottom:
							min_temp = min_temp
						else:
							min_temp = rec.mn_bottom

			except:
				pass

		if min_temp == 500:
			min_temp = ''
		if qty == 0:
			temp = 0
		else:
			temp /= qty

		grade_temp.append({
			'avg_temp' : temp,
			'quantity' : qty,
			'name' : name,
			'min_temp' : min_temp,
			'cargo_grade_no' : i+1
			})

	return grade_temp


def get_apportion_from_db(voyage_id):
	# apportion_det=models.apportionment_export.objects.filter(cargo_id__voyage_id=voyage_id).order_by('date')
	final_apportion = {}
	grades 			= []
	classs 			= []
	dates  			= []

	dht_heads=models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')

	for d in dht_heads:
		dht_tank_appo = models.DHT_tank_wise_appo.objects.filter(dht_head=d).order_by('dht_head__date')
		if dht_tank_appo:
			apportion_det   = models.apportionment_export.objects.filter(dht_head=d).order_by('date')
			grade_det       = find_grade_temp(dht_tank_appo,d.voyage.total_grades)
			if apportion_det:
				for g in grade_det:
					# if a.cargo_grade_no not in final_apportion:
					# final_apportion[g['cargo_grade_no']]={}
					#print g['cargo_grade_no']
					if not g['cargo_grade_no'] in final_apportion:
						final_apportion[g['cargo_grade_no']]={
							'net_total_cons'			: 0,
							'net_prop_owner_cons'		: 0,
							'net_prop_charter_cons'		: 0,
							'net_o_owner_cons'			: 0,
							'net_o_charter_cons'		: 0,
							'net_c_owner_cons'			: 0,
							'net_c_charter_cons'		: 0,
							'percent_p_owner'			: 0,
							'percent_p_charter'			: 0,
							'percent_o_owner'			: 0,
							'percent_o_charter'			: 0,
							'percent_c_owner'			: 0,
							'percent_c_charter'			: 0,

							'net_prop_c_hsfo_cons'		: 0,
							'net_prop_o_hsfo_cons'  	: 0,

							'net_prop_c_lsfo_cons'		: 0,
							'net_prop_o_lsfo_cons'		: 0,

							'net_prop_c_gas_cons'		: 0,
							'net_prop_o_gas_cons'		: 0,

							'net_ofriend_o_hsfo_cons'	: 0,
							'net_ofriend_c_hsfo_cons'   : 0,

							'net_ofriend_o_lsfo_cons'	: 0,
							'net_ofriend_c_lsfo_cons'   : 0,

							'net_ofriend_o_gas_cons'	: 0,
							'net_ofriend_c_gas_cons'    : 0,

							'net_cfriend_o_hsfo_cons'   : 0,
							'net_cfriend_c_hsfo_cons'   : 0,

							'net_cfriend_o_lsfo_cons'   : 0,
							'net_cfriend_c_lsfo_cons'   : 0,

							'net_cfriend_charter_gas'	: 0,
							'net_cfriend_owner_gas'		: 0,

							'percent_p_owner_hsfo' 		: 0,
							'percent_p_charter_hsfo' 	: 0,
							'percent_p_owner_lsfo' 		: 0,
							'percent_p_charter_lsfo' 	: 0,
							'percent_p_owner_gas' 		: 0,
							'percent_p_charter_gas' 	: 0,
							'percent_o_owner_hsfo' 		: 0,
							'percent_o_charter_hsfo' 	: 0,
							'percent_o_owner_lsfo' 		: 0,
							'percent_o_charter_lsfo' 	: 0,
							'percent_o_owner_gas' 		: 0,
							'percent_o_charter_gas' 	: 0,
							'percent_c_owner_hsfo' 		: 0,
							'percent_c_charter_hsfo' 	: 0,
							'percent_c_owner_lsfo' 		: 0,
							'percent_c_charter_lsfo' 	: 0,
							'percent_c_owner_gas' 		: 0,
							'percent_c_charter_gas' 	: 0,

							'date_wise_det' 			: []
						}
					# final_apportion[g['cargo_grade_no']]={}
					i=0
					for a in apportion_det:
						print '_-------------------------------------->>>',a.id
						grade_wise_det 	= models.apportionment_export_grade_wise.objects.filter(apportioment_id=a.id).first()  #,apportioment__cargo_id__cargo_grade_no=a.cargo_grade_no,apportioment__dht_head=d
						if a.cargo_grade_no not in grades:
							grades.append(a.cargo_grade_no)
						if a.cargo_grade_no==g['cargo_grade_no']:
							final_apportion[a.cargo_grade_no]['net_total_cons']+=(a.prop_owner_cons+a.prop_charter_cons)
							final_apportion[a.cargo_grade_no]['net_prop_owner_cons']+=(a.prop_owner_cons)
							final_apportion[a.cargo_grade_no]['net_prop_charter_cons']+=(a.prop_charter_cons)
							final_apportion[a.cargo_grade_no]['net_o_owner_cons']+=(a.ofriend_owner_cons)
							final_apportion[a.cargo_grade_no]['net_o_charter_cons']+=(a.ofriend_charter_cons)
							final_apportion[a.cargo_grade_no]['net_c_owner_cons']+=(a.cfriend_owner_cons)
							final_apportion[a.cargo_grade_no]['net_c_charter_cons']+=(a.cfriend_charter_cons)

							final_apportion[a.cargo_grade_no]['net_prop_c_hsfo_cons']+=(grade_wise_det.prop_charter_high_sulphur)
							final_apportion[a.cargo_grade_no]['net_prop_o_hsfo_cons']+=grade_wise_det.prop_owner_high_sulphur

							final_apportion[a.cargo_grade_no]['net_prop_c_lsfo_cons']+=grade_wise_det.prop_charter_low_sulphur
							final_apportion[a.cargo_grade_no]['net_prop_o_lsfo_cons']+=grade_wise_det.prop_owner_low_sulphur

							final_apportion[a.cargo_grade_no]['net_prop_c_gas_cons']+=grade_wise_det.prop_charter_gas
							final_apportion[a.cargo_grade_no]['net_prop_o_gas_cons']+=grade_wise_det.prop_owner_gas

							final_apportion[a.cargo_grade_no]['net_ofriend_c_hsfo_cons']+=grade_wise_det.ofriend_charter_high_sulphur
							final_apportion[a.cargo_grade_no]['net_ofriend_o_hsfo_cons']+=grade_wise_det.ofriend_owner_high_sulphur

							final_apportion[a.cargo_grade_no]['net_ofriend_c_lsfo_cons']+=grade_wise_det.ofriend_charter_low_sulphur
							final_apportion[a.cargo_grade_no]['net_ofriend_o_lsfo_cons']+=grade_wise_det.ofriend_owner_low_sulphur

							final_apportion[a.cargo_grade_no]['net_ofriend_c_gas_cons']+=grade_wise_det.ofriend_charter_gas
							final_apportion[a.cargo_grade_no]['net_ofriend_o_gas_cons']+=grade_wise_det.ofriend_owner_gas

							final_apportion[a.cargo_grade_no]['net_cfriend_c_hsfo_cons']+=grade_wise_det.cfriend_charter_high_sulphur
							final_apportion[a.cargo_grade_no]['net_cfriend_o_hsfo_cons']+=grade_wise_det.cfriend_owner_high_sulphur

							final_apportion[a.cargo_grade_no]['net_cfriend_c_lsfo_cons']+=grade_wise_det.cfriend_charter_low_sulphur
							final_apportion[a.cargo_grade_no]['net_cfriend_o_lsfo_cons']+=grade_wise_det.cfriend_owner_low_sulphur

							final_apportion[a.cargo_grade_no]['net_cfriend_charter_gas']+=grade_wise_det.cfriend_charter_gas
							final_apportion[a.cargo_grade_no]['net_cfriend_owner_gas']+=grade_wise_det.cfriend_owner_gas

							otot_high_sulphur = (grade_wise_det.prop_owner_low_sulphur)+grade_wise_det.prop_owner_high_sulphur+grade_wise_det.prop_owner_gas
							ctot_low_suplhur  = (grade_wise_det.prop_charter_low_sulphur)+grade_wise_det.prop_charter_high_sulphur+grade_wise_det.prop_charter_gas

							fotot_high_sulphur = (grade_wise_det.ofriend_owner_high_sulphur)+grade_wise_det.ofriend_owner_low_sulphur+grade_wise_det.ofriend_owner_gas
							fctot_low_suplhur  = (grade_wise_det.ofriend_charter_high_sulphur)+grade_wise_det.ofriend_charter_low_sulphur+grade_wise_det.ofriend_charter_gas

							cfotot_high_sulphur = (grade_wise_det.cfriend_owner_high_sulphur)+grade_wise_det.cfriend_owner_low_sulphur+grade_wise_det.cfriend_owner_gas
							cfctot_low_suplhur  = (grade_wise_det.cfriend_charter_high_sulphur)+grade_wise_det.cfriend_charter_low_sulphur+grade_wise_det.cfriend_charter_gas


							final_apportion[a.cargo_grade_no]['date_wise_det'].append({
								'date'							: str(a.date)[0:10],
								'prop_owner_cons'				: a.prop_owner_cons,
								'prop_charter_cons'				: a.prop_charter_cons,
								'ofriend_owner_cons'			: a.ofriend_owner_cons,
								'ofriend_charter_cons'			: a.ofriend_charter_cons,
								'cfriend_owner_cons'			: a.cfriend_owner_cons,
								'cfriend_charter_cons'			: a.cfriend_charter_cons,

								'prop_charter_hsfo_cons'		: grade_wise_det.prop_charter_high_sulphur,
								'prop_owner_hsfo_cons'		    : grade_wise_det.prop_owner_high_sulphur,

								'prop_charter_lsfo_cons'		: grade_wise_det.prop_charter_low_sulphur,
								'prop_owner_lsfo_cons'		    : grade_wise_det.prop_owner_low_sulphur,

								'prop_charter_gas_cons'			: grade_wise_det.prop_charter_gas,
								'prop_owner_gas_cons'		    : grade_wise_det.prop_owner_gas,

								'o_charter_hsfo_cons'			: grade_wise_det.ofriend_charter_high_sulphur,
								'o_owner_hsfo_cons'		    	: grade_wise_det.ofriend_owner_high_sulphur,

								'o_charter_lsfo_cons'			: grade_wise_det.ofriend_charter_low_sulphur,
								'o_owner_lsfo_cons'		    	: grade_wise_det.ofriend_owner_low_sulphur,

								'o_charter_gas_cons'			: grade_wise_det.ofriend_charter_gas,
								'o_owner_gas_cons'		    	: grade_wise_det.ofriend_owner_gas,

								'c_charter_hsfo_cons'			: grade_wise_det.cfriend_charter_high_sulphur,
								'c_owner_hsfo_cons'		    	: grade_wise_det.cfriend_owner_high_sulphur,

								'c_charter_lsfo_cons'			: grade_wise_det.cfriend_charter_low_sulphur,
								'c_owner_lsfo_cons'		    	: grade_wise_det.cfriend_owner_low_sulphur,


								'c_charter_gas_cons'			: grade_wise_det.cfriend_charter_gas,
								'c_owner_gas_cons'		    	: grade_wise_det.cfriend_owner_gas,

								'remark'						: a.remark,
								'avg_temp'						: g['avg_temp'],
								'total_cons'					: a.prop_owner_cons+a.prop_charter_cons,
								'otot_high_sulphur' 			: otot_high_sulphur,
								'ctot_low_suplhur' 				: ctot_low_suplhur,

								'fotot_high_sulphur' 			: fotot_high_sulphur,
								'fctot_low_suplhur' 			: fctot_low_suplhur,
								'cfotot_high_sulphur' 			: cfotot_high_sulphur,
								'cfctot_low_suplhur' 			: cfctot_low_suplhur,

							})

							#print final_apportion[a.cargo_grade_no]['date_wise_det']
							if final_apportion[a.cargo_grade_no]['net_total_cons']!=0:
								#print '----------',final_apportion[a.cargo_grade_no]['prop_owner_hsfo_cons']
								final_apportion[a.cargo_grade_no]['percent_p_owner']=(final_apportion[a.cargo_grade_no]['net_prop_owner_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_p_charter']=(final_apportion[a.cargo_grade_no]['net_prop_charter_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_o_owner']=(final_apportion[a.cargo_grade_no]['net_o_owner_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_o_charter']=(final_apportion[a.cargo_grade_no]['net_o_charter_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_c_owner']=(final_apportion[a.cargo_grade_no]['net_c_owner_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_c_charter']=(final_apportion[a.cargo_grade_no]['net_c_charter_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100

								final_apportion[a.cargo_grade_no]['percent_p_owner_hsfo']=(final_apportion[a.cargo_grade_no]['net_prop_o_hsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_p_charter_hsfo']=(final_apportion[a.cargo_grade_no]['net_prop_c_hsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100

								final_apportion[a.cargo_grade_no]['percent_p_owner_lsfo']=(final_apportion[a.cargo_grade_no]['net_prop_o_lsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_p_charter_lsfo']=(final_apportion[a.cargo_grade_no]['net_prop_c_lsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100

								final_apportion[a.cargo_grade_no]['percent_p_owner_gas']=(final_apportion[a.cargo_grade_no]['net_prop_o_gas_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_p_charter_gas']=(final_apportion[a.cargo_grade_no]['net_prop_c_gas_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100

								final_apportion[a.cargo_grade_no]['percent_o_owner_hsfo']=(final_apportion[a.cargo_grade_no]['net_ofriend_o_hsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_o_charter_hsfo']=(final_apportion[a.cargo_grade_no]['net_ofriend_c_hsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100

								final_apportion[a.cargo_grade_no]['percent_o_owner_lsfo']=(final_apportion[a.cargo_grade_no]['net_ofriend_o_lsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_o_charter_lsfo']=(final_apportion[a.cargo_grade_no]['net_ofriend_c_lsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100

								final_apportion[a.cargo_grade_no]['percent_o_owner_gas']=(final_apportion[a.cargo_grade_no]['net_ofriend_o_gas_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_o_charter_gas']=(final_apportion[a.cargo_grade_no]['net_ofriend_c_gas_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100

								final_apportion[a.cargo_grade_no]['percent_c_owner_hsfo']=(final_apportion[a.cargo_grade_no]['net_cfriend_o_hsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_c_charter_hsfo']=(final_apportion[a.cargo_grade_no]['net_cfriend_c_hsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100

								final_apportion[a.cargo_grade_no]['percent_c_owner_lsfo']=(final_apportion[a.cargo_grade_no]['net_cfriend_o_lsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_c_charter_lsfo']=(final_apportion[a.cargo_grade_no]['net_cfriend_c_lsfo_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100

								final_apportion[a.cargo_grade_no]['percent_c_owner_gas']=(final_apportion[a.cargo_grade_no]['net_cfriend_owner_gas']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_c_charter_gas']=(final_apportion[a.cargo_grade_no]['net_cfriend_charter_gas']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100


	#print final_apportion

	return final_apportion,grades


def apportion_final(request):
	if 'voyage_id' in request.GET:
		voyage_id = request.GET['voyage_id']
		vg 		  = models.Voyage.objects.filter(id=voyage_id).first()
		ship_list = models.Ship.objects.all()
		pool      = models.Pool.objects.all()
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})

		ship_li=[]
		for sh in ship_list:
			ship_li.append({
			# 	'ship_name' : sh.ship_name,
			 	'id'		: sh.id,
			    'ship_name' : sh.ship_name,
			    'pool_name' : sh.pool.pool_name
			})
		apportion,grades=get_apportion_from_db(voyage_id)
		return render_to_response('apportion_details.html',{'apportion':apportion,'grades':grades,'voyage_id':voyage_id,'pool_list':pool_list,'ship_name': vg.ship.ship_name,'voyage_no' : vg.voyage_no,'ship_list_details': ship_li,'ship_id': vg.ship.id,'voyID': vg.id})
	else:
		vg 		  = models.Voyage.objects.all()
		pool 	  = models.Pool.objects.all()
		ship_list = models.Ship.objects.all()
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})

		ship_li=[]
		for sh in ship_list:
			ship_li.append({
			# 	'ship_name' : sh.ship_name,
			 	'id'		: sh.id,
			    'ship_name' : sh.ship_name,
			    'pool_name' : sh.pool.pool_name
			})
		# apportion,grades=get_apportion_from_db(voyage_id)
		return render_to_response('apportion_details.html',{'pool_list':pool_list,'ship_name': '','voyage_no' : '','ship_list_details': ship_li,'ship_id': '','voyID': ''})



def export_apportion(request):
	voyage_id=request.GET['voyage_id']
	selection_det=json.loads(request.GET['selection_det'])
	voy_details = models.Voyage.objects.filter(id=voyage_id).first()
	if voy_details.ship.pool.client==1:
		template_name='Teekay_Heating_Report.xlsx'
	else:
		template_name='Heating_Report.xlsx'

	if len(selection_det)!=0:
		i=0
		for s in selection_det:
			s_array=s.split('_')
			if i==0:
				export_into_excel(voyage_id,s_array[1],s_array[0],'create',template_name,voy_details.ship.pool.client.client_name)
			else:
				export_into_excel(voyage_id,s_array[1],s_array[0],'',template_name,voy_details.ship.pool.client.client_name)
			i+=1
		return HttpResponse(json.dumps(template_name))
	else:
		return HttpResponse(json.dumps("NA"))

def export_into_excel(voyage_id,selection_type,cargo_no,tyy,template_name,client_name):
	apportion_db = models.apportionment_export.objects.filter(dht_head__voyage_id=voyage_id,cargo_grade_no=cargo_no).order_by('date')
	final_dict   = {}
	dates        = []
	amb_temp     = []
	dhts         = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	for d in dhts:
		dates.append(str(d.date)[0:10])
	if apportion_db:
		app 		= apportion_db.first()
		ship_name   = app.cargo_id.voyage.ship.ship_name
		voyage_no   = app.cargo_id.voyage.voyage_no
		# if app.cargo_id.voyage.cost_clause=='Default':
		# 	clause_txt = ''
		# else:
		# 	clause_txt = app.cargo_id.voyage.cost_clause

		header_details={
		'ship_name'			: ship_name,
		'voyage_no'			: voyage_no,
		'loading_port'		: apportion_db.first().cargo_id.loading_port,
		'discharging_port'	: apportion_db.first().cargo_id.discharging_port,
		'sailed'			: apportion_db.first().cargo_id.etd_load_port,
		'arrived'			: apportion_db.first().cargo_id.eta_discharge_port,
		'grade_name' 		: app.cargo_id.cargo_grade.cargo_grade_name,
		'qty'				: app.cargo_id.quantity,
		'load_temp' 		: app.cargo_id.load_temp,
		'disch_temp' 		: app.cargo_id.discharge_temp,
		'trans_temp' 		: app.cargo_id.trans_temp,
		'etd'				: app.cargo_id.etd_discharge_port,
		#'clause_txt' 		: clause_txt #app.cargo_id.voyage.cost_clause

		}
		arr = []
		for a in apportion_db:

			b = models.apportionment_export_grade_wise.objects.filter(apportioment_id=a.id,apportioment__dht_head__voyage_id=voyage_id,apportioment__cargo_grade_no=cargo_no).order_by('apportioment__date').first()
			prop_ch_high  = b.prop_charter_high_sulphur
			prop_own_high = b.prop_owner_high_sulphur
			prop_ch_low   = b.prop_charter_low_sulphur
			prop_own_low  = b.prop_owner_low_sulphur
			prop_ch_gas   = b.prop_charter_gas
			prop_own_gas  = b.prop_owner_gas

			arr.append({
				'prop_ch_high'  : b.prop_charter_high_sulphur,
				'prop_own_high' : b.prop_owner_high_sulphur,
				'prop_ch_low'   : b.prop_charter_low_sulphur,
				'prop_own_low'  : b.prop_owner_low_sulphur,
				'prop_ch_gas'   : b.prop_charter_gas,
				'prop_own_gas'  : b.prop_owner_gas,

				'o_ch_high'     : b.ofriend_charter_high_sulphur,
				'o_own_high'    : b.ofriend_owner_high_sulphur,
				'o_ch_low'      : b.ofriend_charter_low_sulphur,
				'o_own_low'     : b.ofriend_owner_low_sulphur,
				'o_ch_gas'      : b.ofriend_charter_gas,
				'o_own_gas'     : b.ofriend_owner_gas,

				'c_ch_high'     : b.cfriend_charter_high_sulphur,
				'c_own_high'    : b.cfriend_owner_high_sulphur,
				'c_ch_low'      : b.cfriend_charter_low_sulphur,
				'c_own_low'     : b.cfriend_owner_low_sulphur,
				'c_ch_gas'      : b.cfriend_charter_gas,
				'c_own_gas'     : b.cfriend_owner_gas,
			})

			a.date=str(a.date)[0:10]
			if a.dht_head.air_temp:
				if a.date not in final_dict:
					final_dict[a.date]={}
			else:
				continue

			if selection_type=='p':
				final_dict[a.date]['c']=a.prop_charter_cons
				final_dict[a.date]['o']=a.prop_owner_cons


			if selection_type=='o':
				final_dict[a.date]['c']=a.ofriend_charter_cons
				final_dict[a.date]['o']=a.ofriend_owner_cons

			if selection_type=='c':
				final_dict[a.date]['c']=a.cfriend_charter_cons
				final_dict[a.date]['o']=a.cfriend_owner_cons

			final_dict[a.date]['air_temp'] = a.dht_head.air_temp
			final_dict[a.date]['sea_temp'] = a.dht_head.sea_temp
			final_dict[a.date]['remark']   = a.remark



			dht_tank_appo = models.DHT_tank_wise_appo.objects.filter(dht_head=a.dht_head,cargo__cargo_grade_no=cargo_no)
			if dht_tank_appo:
				for d in dht_tank_appo:
					final_dict[a.date][d.tank_id]=d.avg_temp
	write_xl(final_dict,dates,cargo_no,tyy,header_details,template_name,arr,selection_type,client_name)

def write_xl(final_dict,dates,grade_no,tyy,header_details,template_name,arr,selection_type,client_name):
	select_dir 	= os.path.dirname(__file__)
	srcfile 	= select_dir+'/templates/'+template_name
	dstroot 	= select_dir+'/'+template_name
	if tyy=='create':
		copyfile(srcfile, dstroot)
	location = select_dir+'/'+template_name
	wb 		 = load_workbook(select_dir+'/'+template_name)
	sheet 	 = 'Grade '+str(grade_no)
	ws 		 = wb.get_sheet_by_name(sheet)
	if template_name=='Heating_Report.xlsx':
		row       	= 17
		dict_temp 	= {}
		v1        	= {}
		ws['C6']  	= header_details['ship_name']
		ws['C8']  	= header_details['voyage_no']
		ws['G8']  	= header_details['loading_port']
		ws['C10']  	= header_details['grade_name']
		ws['E10']  	= header_details['qty']
		ws['D11']  	= header_details['load_temp']
		ws['N11'] 	= header_details['trans_temp']
		ws['Q11']	= header_details['disch_temp']
		ws['M8']  	= header_details['discharging_port']
		ws['M10'] 	= header_details['etd'].strftime('%d-%b-%Y')
		ws['S15'] 	= client_name
		# ws['L6']  = header_details['discharging_port']
		# ws['L8']  = header_details['etd']
		# ws['M9']  = header_details['disch_temp']
		# ws['P55'] = header_details['clause_txt']
		r             = 0
		sum_owner_foc = 0
		sum_ch_foc    = 0

		for date in dates:
			ws._add_row()
			if date in final_dict:
				v1 = final_dict[date]
			else:
				v1['o'] = 0.0
				v1['c'] = 0.0

			dht_date_oppo 		 = datetime.strptime(date, "%Y-%m-%d").strftime('%d-%b-%Y')
			date_cell     		 = 'B'+str(row)
			ws[date_cell] 		 = dht_date_oppo #date
			dict_temp[date_cell] = dht_date_oppo #date

			if float(v1['o'])==0 and float(v1['c'])==0:
				total_foc=0
			else:
				total_foc = float(v1['o'])+float(v1['c'])

			#ws[('Q'+str(row))]  = total_foc
			#ws[('R'+str(row))]  = float(v1['o'])
			#ws[('S'+str(row))]  = float(v1['c'])
			sum_owner_foc+=float(v1['o'])
			sum_ch_foc+=float(v1['c'])

			ws[('R'+str(row))]  = total_foc
			#ws[('S'+str(row))]  = float(v1['o'])
			#ws[('T'+str(row))]  = float(v1['c'])
			ws[('AA'+str(row))] = v1['remark']
			total_foc_owner = sum_owner_foc
			total_foc_ch    = sum_ch_foc

			try:
				if selection_type=='p':
					ws[('S'+str(row))]  = arr[r]['prop_own_high']
					ws[('T'+str(row))]  = arr[r]['prop_own_low']
					ws[('U'+str(row))]  = arr[r]['prop_own_gas']
					tot 				= float(arr[r]['prop_own_high'])+float(arr[r]['prop_own_low'])+float(arr[r]['prop_own_gas'])
					ws[('V'+str(row))]  = tot

					ws[('W'+str(row))]  = arr[r]['prop_ch_high']
					ws[('X'+str(row))]  = arr[r]['prop_ch_low']
					ws[('Y'+str(row))]  = arr[r]['prop_ch_gas']
					tot1 				= float(arr[r]['prop_ch_high'])+float(arr[r]['prop_ch_low'])+float(arr[r]['prop_ch_gas'])
					ws[('Z'+str(row))]  = tot1

				if selection_type=='c':
					ws[('W'+str(row))]  = arr[r]['c_ch_high']
					ws[('X'+str(row))]  = arr[r]['c_ch_low']
					ws[('Y'+str(row))]  = arr[r]['c_ch_gas']
					tot 				= float(arr[r]['c_ch_high'])+float(arr[r]['c_ch_low'])+float(arr[r]['c_ch_gas'])
					ws[('Z'+str(row))]  = tot

					ws[('S'+str(row))]  = arr[r]['c_own_high']
					ws[('T'+str(row))]  = arr[r]['c_own_low']
					ws[('U'+str(row))]  = arr[r]['c_own_gas']
					tot1 				= float(arr[r]['c_own_high'])+float(arr[r]['c_own_low'])+float(arr[r]['c_own_gas'])
					ws[('V'+str(row))]  = tot1

				if selection_type=='o':
					ws[('S'+str(row))]  = arr[r]['o_own_high']
					ws[('T'+str(row))]  = arr[r]['o_own_low']
					ws[('U'+str(row))]  = arr[r]['o_own_gas']
					tot 				= float(arr[r]['o_own_high'])+float(arr[r]['o_own_low'])+float(arr[r]['o_own_gas'])
					ws[('V'+str(row))]  = tot

					ws[('W'+str(row))]  = arr[r]['o_ch_high']
					ws[('X'+str(row))]  = arr[r]['o_ch_low']
					ws[('Y'+str(row))]  = arr[r]['o_ch_gas']
					tot1 				= float(arr[r]['o_ch_high'])+float(arr[r]['o_ch_low'])+float(arr[r]['o_ch_gas'])
					ws[('Z'+str(row))]  = tot1

				for key,value in final_dict[date].items():
					if key!='air_temp' and key!='sea_temp' and key!='c' and key!='o' and key!='remark':
						ws[chr(66+int(key))+str(row)]=value

				row+=1
				r+=1
			except:
				pass

		ws['F79'] = "{:.1f}".format(total_foc_owner)
		ws['F80'] = "{:.1f}".format(total_foc_ch)


	else:
		print '-------2'
		row=6
		dict_temp={}
		v1={}
		ws['B2']=header_details['ship_name']
		# ws['U4']3=header_details['voyage_no']
		ws['B3']=header_details['loading_port']
		ws['K3']=header_details['sailed']
		ws['P3']=header_details['discharging_port']
		ws['Y3']=header_details['arrived']
		#print '==========',header_details['ship_name']
		#ws['P55']=header_details['clause_txt']
		for date in dates:
			ws._add_row()
			if date in final_dict:
				v1=final_dict[date]
			else:
				v1['o']=0.0
				v1['c']=0.0
			date_cell='A'+str(row)
			#dht_date_oppo 		 = datetime.strptime(date, "%Y-%m-%d").strftime('%d-%b-%Y')
			ws[date_cell] = date
			dict_temp[date_cell]=date
			if date in final_dict:
				ws[('C'+str(row))]=float(final_dict[date]['air_temp'])
				ws[('D'+str(row))]=float(final_dict[date]['sea_temp'])
				ws[('W'+str(row))]=final_dict[date]['remark']
				if float(v1['o'])==0 and float(v1['c'])==0:
					total_foc=0
				else:
					total_foc = float(v1['o'])+float(v1['c'])
				ws[('E'+str(row))]=total_foc
				# ws[('I'+str(row))]=(float(v1['o'])/float(total_foc))*100
				# ws[('J'+str(row))]=(float(v1['c'])/float(total_foc))*100
				ws[('F'+str(row))]=float(v1['o'])
				ws[('G'+str(row))]=float(v1['c'])
				for key,value in final_dict[date].items():
					if key!='air_temp' and key!='sea_temp' and key!='c' and key!='o' and key!='remark':
						ws[chr(71+int(key))+str(row)]=value
				row+=1
			else:
				continue
	wb.save(select_dir+'/'+template_name)

def get_remark_det_from_db(voyage_id):
	appor_db   = models.apportionment_export.objects.filter(cargo_id__voyage_id=voyage_id).order_by('date')
	final_appo = []
	inner_dict ={
		'date' : None,
	}
	if appor_db:
		for a in appor_db:
			#print str(a.date)[0:10],inner_dict['date']
			if str(a.date)[0:10] != inner_dict['date']:
				if inner_dict['date']:
					final_appo.append(inner_dict)
				inner_dict={}
				inner_dict['date']=str(a.date)[0:10]
				#print '------------>',a.remark
				inner_dict[a.cargo_grade_no]= a.remark
			else:
				inner_dict[a.cargo_grade_no]=a.remark
		final_appo.append(inner_dict)
	# print final_appo
	return HttpResponse(json.dumps(final_appo))

@csrf_exempt
def submit_remarks(request):
	remarks   = json.loads(request.POST['remarks'])
	voyage_id = request.POST['voyage_id']

	for r in remarks:
		for key,value in r.items():
			if key!='date' and key!='id':
				app=models.apportionment_export.objects.filter(date=r['date'],cargo_grade_no=key,cargo_id__voyage_id=voyage_id)
				if app:
					app=app.first()
					app.remark=value
					app.save()
	return HttpResponse(json.dumps("done"))
