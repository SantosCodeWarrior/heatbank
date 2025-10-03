from openpyxl import load_workbook
import os
import json
from hb import models
from django.conf import settings

def proc_formula(ws,value):#take sheet object and key
	value=value.replace('=','')
	cell_values=value.split('+')
	final_value=0
	for c in cell_values:
		if ws[c].value is None:
			ws[c].value=0
		final_value+=ws[c].value
	return final_value

def determine_tank_name(tank_name,ship_id):
	tank_mapping=models.dht_tank_mapping.objects.filter(ship_id=ship_id)
	tank_aliases={}
	if len(tank_mapping)==0:
		return tank_name
	for t in tank_mapping:
		tank_aliases[t.tank.tank_name]=t.tank_aliesis
	tank=tank_name
	for key,value in tank_aliases.items():
		tank_al=value.split(';')
		# print tank_al
		# print tank_al,tank_name
		if tank_name in tank_al:
			tank=key
			#print tank_name,tank
		# break
	return tank

def read_dht(ship_id,voyage_id):
	excel_mapping=models.rob_mapping_temp.objects.filter(ship_id=ship_id).first()
	if excel_mapping:
		mapping_details=json.loads(excel_mapping.details)
	else:
		return None,None,None
	dht_form2_mapping=json.loads(mapping_details['details_dht'])
	dht_form5_mapping=json.loads(mapping_details['details_dht_foc'])
	dht_tank_mapping=json.loads(mapping_details['details_dht_cargo'])
	tank_start_row=excel_mapping.start_row
	tank_end_row=excel_mapping.end_row
	#print dht_form2_mapping
	file_name=str(ship_id)+"_"+str(voyage_id)+"_DHT.xlsx"
	file_path=os.path.join(settings.PYTH_DIR,"Data/reports/"+file_name)
	wb=load_workbook(filename=file_path,data_only=True)
	ws=wb.active
	dht_form2_data={}
	# dht_form2_mapping=json.loads
	for key,value in dht_form2_mapping[0].items():
		if '=' in value:
			dht_form2_data[key]=proc_formula(ws,value)
		else:
			dht_form2_data[key]=ws[value].value

	dht_form5_data={}
	for key2,value2 in dht_form5_mapping[0].items():
		print "=======asasa",value2,dht_form5_mapping
		if value2 is None:
			continue
		if "=" in value2:
			dht_form5_data[key2]=proc_formula(ws,value2)

	# print dht_form5_data,dht_form2_data
	dht_tank_data=[]
	for i in xrange(int(tank_start_row),int(tank_end_row)):
		inner_dict={}
		for key3,value3 in dht_tank_mapping[0].items():
			if value3=='-':
				continue
			else:
				# print key3,ws[value3+str(i)].value
				inner_dict[key3]=ws[value3+str(i)].value
		dht_tank_data.append(inner_dict)
	for d in dht_tank_data:
		for key,value in d.items():
			if value=='#DIV/0!':
				d[key]=None
		if d['tank'] is not None:
			d['tank']=d['tank'].strip()
			d['tank']=d['tank'].replace(' ','')
			d['tank']=d['tank'].upper()
			# print d['tank']
			d['tank']=determine_tank_name(d['tank'],ship_id)
		# print d
	# for dt in dht_tank_data:
	# 	print dt
	return dht_form2_data,dht_form5_data,dht_tank_data