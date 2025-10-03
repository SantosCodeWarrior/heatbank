from openpyxl import load_workbook
import os
import re
import pprint
from hb import models
import json
from django.conf import settings
# import xlrd
# from xlrd import open_workbook

# file_name=os.path.join(settings.PYTH_DIR,"Data/Noon_reports/"+file_name)
# dht_tank_mapping={
# 	'tank' 		    : '1',
# 	'cargo_qty'     : '3',
# 	'cargo_id' 	    : '-',
# 	'cargo_grade'   : '2',
# 	'remote_top'    : '++0',
# 	'remote_mid'    : '++1',
# 	'remote_bottom' : '++2',
# 	'manual_top'    : '-',
# 	'manual_mid'    : '-',
# 	'manual_bottom' : '-',
# 	'cond_temp'     : '++3',
# }
# dht_form5_mapping={
# 	'fo'    : '~61',
# 	'lsfo'  : '~62',
# 	'mgo'   : '~63',
# 	'lsmgo' : '~64',
# 	'total' : '~60',
# }
# dht_form2_row_mapping={
# 	'date'							: 		'~18',#the first char in this case represents that there is change in column name
# 	'time'							: 		'~19',#the first char in this case represents that there is change in column name
# 	'vessel_name'					: 		'B3',#no char will says it needs to execute as it is
# 	'voy_no'						: 		'B5',
# 	"Time Of Observation"			: 		'~19',
# 	"BC Cargo Heating"				: 		'~60',
# 	"BC Non Cargo Heating"			: 		'~41',
# 	"ME & Aux"						: 		'~42',
# 	"Cargo Heating"					: 		'~43',
# 	"Av SW Temp"					: 		'~45',
# 	"Av Air Temp"					: 		'~44',
# 	"Wind Force"					: 		'~46',
# 	"Rel Wind Dir"					: 		'~47',
# 	"Deck Wetness"					: 		'~49',
# 	"FO ROB"						: 		'~50',
# 	"Deck Main Cond Temp"			: 		'~51',
# 	"Deck Main Steam Temp"			: 		'~52',
# 	"Latitude"						: 		'~53',
# 	"Longitude"						: 		'~54',
# 	"Av Vessel Speed"				: 		'~55',
# 	"Deck Main Steam Pressure"		: 		'~56',
# 	"Next Port"						: 		'~57',
# 	"ETA Next Disch Port"			: 		'~58',
# 	'remark'						: 		'~65',
# }
remove_non_numeric=["BC Cargo Heating","BC Non Cargo Heating","ME & Aux","Cargo Heating","Av SW Temp","Av Air Temp","Wind Force","Rel Wind Dir","Deck Wetness","FO ROB","Deck Main Cond Temp","Deck Main Steam Temp","remark"]

# def colnum_string(n):
#     string = ""
#     while n > 0:
#         n, remainder = divmod(n - 1, 26)
#         string = chr(65 + remainder) + string
#     return string
def proc_formula(ws,value):#take sheet object and key
	value=value.replace('=','')
	cell_values=value.split('+')
	final_value=0
	for c in cell_values:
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



def remove_char(string):
	result = re.sub('[^0-9]','', string)
	return result

def read_dht(ship_id,voyage_id):
	# tank_start_row=9
	# tank_end_row=28
	excel_mapping=models.rob_mapping_temp.objects.filter(ship_id=ship_id).first()
	if excel_mapping:
		mapping_details=json.loads(excel_mapping.details)
	else:
		return None,None,None
	dht_form2_row_mapping=json.loads(mapping_details['details_dht'])
	dht_form5_mapping=json.loads(mapping_details['details_dht_foc'])
	dht_tank_mapping=json.loads(mapping_details['details_dht_cargo'])
	tank_start_row=excel_mapping.start_row
	tank_end_row=excel_mapping.end_row
	# print tank_start_row,tank_end_row
	file_name=str(ship_id)+"_"+str(voyage_id)+"_DHT.xlsx"
	file_path=os.path.join(settings.PYTH_DIR,"Data/reports/"+file_name)
	wb=load_workbook(filename=file_path,data_only=True)
	ws=wb['Heating Data Entry']
	check_none_counter=0
	latest_column=None

	for i in xrange(4,148):
		# print ws.cell(row=18,column=i).value
		if ws.cell(row=18,column=i).value is None:
			check_none_counter+=1
		else:
			latest_column=i
			check_none_counter=0
		if check_none_counter>60:
			break
	dht_tank_data=[]
	dht_head_data={}
	dht_foc_data={}
	if latest_column is not None:
		for key,value in dht_form2_row_mapping[0].items():
			if value == '-':
				continue
			if '~' in value:
				value=value.replace('~','')
				cell_value=ws.cell(row=int(value),column=latest_column).value
				if key in remove_non_numeric:
					if isinstance(cell_value,str):
						cell_value=remove_char(cell_value)
				dht_head_data[key]=cell_value
		for i in xrange(int(tank_start_row),int(tank_end_row)):
			inner_dict={}
			for key2,value2 in dht_tank_mapping[0].items():
				if value2=="-":
					continue
				if '++' in value2:
					value2=value2.replace('++','')
					cell_value=ws.cell(row=i,column=latest_column+int(value2)).value
					inner_dict[key2]=cell_value
					continue
				cell_value=ws.cell(row=i,column=int(value2)).value
				if key2=="tank":
					cell_value=cell_value.strip()
					cell_value=cell_value.replace(' ','')
					cell_value=cell_value.upper()
					cell_value=determine_tank_name(cell_value,ship_id)
				inner_dict[key2]=cell_value
			dht_tank_data.append(inner_dict)
		for key3,value3 in dht_form5_mapping[0].items():

			if value3=='-':
				continue
			# print value3
			if '~' in value3:
				value3= value3.replace('~','')
				print value3,latest_column

				# cell_value=ws.cell(row=value3,column=latest_column).value
				# dht_foc_data[key3]=cell_value
				# continue

			cell_value=ws.cell(row=int(value3),column=latest_column).value
			dht_foc_data[key3]=cell_value
			# print latest_column,value3,cell_value

		return dht_head_data,dht_foc_data,dht_tank_data




	# for key,value in dht_tank_mapping.items():
	# 	if '->' in value:
	# 		proc_dht_list[key]=value
	# 		continue
	# 	if value == '-':
	# 		continue


	# 	for i in xrange(21,35):
	# 		# inner_data={}
	# 		for j in xrange(latest_column,latest_column+4):
	# 			print i,j,ws.cell(row=i,column=j).value


# for column in ws.columns:
# 	for cell in column:
		# print cell.value,cell.row,cell.column




