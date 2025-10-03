from django.shortcuts import render
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
from hb import models
from django.template import RequestContext
from django.db import connection
import json
import datetime
from datetime import timedelta,datetime
from datetime import date,time

from django.views.decorators.csrf import csrf_exempt
from openpyxl import load_workbook
import os
import rob_mapping
from hb import check_user_type
from django.conf import settings
from hb import json_serializer
import scan_dht,scan_dht_2
from hb import check_user_type

def get_template_rob(request):
	if check_user_type.check_valid(request.user):
		ships = models.Ship.objects.all()
		return render_to_response('excel_automation/excel_rob_mapping.html', {'ship': ships})
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_tank_alieses(request):
	if check_user_type.check_valid(request.user):
		ships = models.Ship.objects.all()
		return render_to_response('excel_automation/tank_alieses.html', {'ship': ships})
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def excel_mapping_function(request):
	if check_user_type.check_valid(request.user):
		ship=request.POST['ship_id']
		# details = []
		# print
		check_exist_map=models.rob_mapping_temp.objects.filter(ship_id=ship)
		details = {
		"details"		:		request.POST['details'],
		"details_dht"	:		request.POST['details_dht'],
		"details_dht_foc"	:	request.POST['detail_dht_foc'],
		"details_dht_cargo"	:	request.POST['detail_dht_cargo'],
		}
		# print "===============",request.POST['details']
		# print "===============",request.POST['details_dht']
		if 'submit' in request.POST:
			if check_exist_map:
				check_exist_map.delete()
			excel_mapping=models.rob_mapping_temp()
			excel_mapping.ship_id=request.POST['ship_id']
			excel_mapping.details=json.dumps(details)
			excel_mapping.footer_row=request.POST['blank_row']
			excel_mapping.start_row=request.POST['start_row']
			excel_mapping.end_row=request.POST['end_row']

			excel_mapping.save()
			result="done"
		elif 'read' in request.POST:
			if check_exist_map:
				result=check_exist_map.first().details
			else:
				details=None
		return HttpResponse(json.dumps(result))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_values_from_excel(request):
	if check_user_type.check_valid(request.user):
		ship_id = request.GET['ship_id']
		voyage_id = request.GET['voyage_id']
		dht_data  =	json.loads(request.GET['dht_data'])
		excel_mapping=models.rob_mapping_temp.objects.filter(ship_id=ship_id).first()
		file_name=str(ship_id)+"_"+str(voyage_id)+"_ROB"+".xlsx"
		if excel_mapping:
			# print excel_mapping
			footer_row=excel_mapping.footer_row
			excel_mapping=json.loads(excel_mapping.details)
		else:
			return HttpResponse(json.dumps("None"))
		if os.path.exists(os.path.join(settings.PYTH_DIR,"Data/reports/"+file_name)):
			file_name=os.path.join(settings.PYTH_DIR,"Data/reports/"+file_name)
			wb=load_workbook(filename=file_name)
			ws=wb.worksheets[0]
			ship_name = ws['C3'].value
	# 		footer_row = 13
			last_row_index=get_row_num_for_last_row(ws,footer_row,'B')
			ready_data = {}
			rob_excel_mapping=json.loads(excel_mapping['details'])
			for key,value in rob_excel_mapping[0].items():
				print ("key",key,"====",value)
				if last_row_index!=-1:
					ready_data[key]=ws[value+str(last_row_index)].value
			del ready_data['date']
			for key,value in ready_data.items():
				if value is None or value=="":
					ready_data[key]=0.0
			#print ready_data
			ready_data['cargo_hsfo']	= 	ready_data['cargo_hsfo']  + ready_data['aux_heat_hsfo']
			ready_data['cargo_lsfo']	= 	ready_data['cargo_lsfo']  + ready_data['aux_heat_lsfo']
			ready_data['cargo_mgo']		= 	ready_data['cargo_mgo']   + ready_data['aux_heat_mgo']
			ready_data['cargo_lsmgo']	= 	ready_data['cargo_lsmgo'] + ready_data['aux_heat_lsmgo']
			ready_data['cargo_lsmdo']   =   ready_data['cargo_lsmdo'] + ready_data['aux_heat_lsmdo']
			extra_keys = ['rob_mdo','me_mdo','ae_mdo','tank_hsfo','tank_lsfo','tank_lsmgo','tank_mgo','tank_mdo','blst_mdo','cargo_mdo','boiler_other_mdo']
			for ek in extra_keys:
				ready_data[ek] = 0.0
		else:
			ready_data=None
		client = models.Ship.objects.filter(id=ship_id).first().pool.client
		if client.id==6 or client.id==15 or client.id==3 or client.id==30:
			dht_form2_data,dht_form5_data,dht_tank_data= scan_dht_2.read_dht(ship_id,voyage_id)
		else:
			dht_form2_data,dht_form5_data,dht_tank_data= scan_dht.read_dht(ship_id,voyage_id)
				# return None
		if dht_form2_data is None:
			return HttpResponse(json.dumps("No Mapping available for DHT"))
		ready_for_db={}
		list_seq=["Time Of Observation","BC Cargo Heating","BC Non Cargo Heating","ME & Aux","Cargo Heating","Av SW Temp","Av Air Temp","Wind Force","Rel Wind Dir","Deck Wetness","FO ROB","Deck Main Cond Temp","Deck Main Steam Temp","Latitude","Longitude","Av Vessel Speed","Deck Main Steam Pressure","Next Port","ETA Next Disch Port","Remark"]
		dht_form2_tag={
			"Time Of Observation":"Hrs",
			"BC Cargo Heating":"MT",
			"BC Non Cargo Heating":"MT",
			"ME & Aux":"MT",
			"Cargo Heating":"Hrs",
			"Av SW Temp":"Deg C",
			"Av Air Temp":"Deg C",
			"Wind Force":"Beaufort",
			"Rel Wind Dir":"",
			"Deck Wetness":"",
			"FO ROB":"MT",
			"Deck Main Cond Temp":"Deg C",
			"Deck Main Steam Temp":"Deg C",
			"Latitude":"",
			"Longitude":"",
			"Av Vessel Speed":"Knots",
			"Deck Main Steam Pressure":"Kg/cm2",
			"Next Port":"",
			"ETA Next Disch Port":"",
			"Remark":""
		}
		dht_head=[]
		for l in list_seq:
			if l in dht_form2_tag:
				if l=='ETA Next Disch Port' or l=='Time Of Observation':
					dht_form2_data[l]=str(dht_form2_data[l])
				dht_head.append({
					'rows'	: 	l,
					'data'	: 	dht_form2_data[l],
					'tag'	: 	dht_form2_tag[l]
					})
		dht_form5_data['type']='Boiler Cons For Cargo Heating(MT)'
		for new in dht_tank_data:
			for exist in dht_data:
				if new['tank']==exist['tank']:
					if exist['tank'] is None:
						continue
					# print new['tank'],"---->",exist['tank'],exist
					new['tank']=exist['tank']
					new['cargo_id']=exist['cargo_id']
					new['cargo_grade']=exist['cargo_grade']
					break
		if not isinstance(dht_form2_data['date'], date):
			datee=proc_date(dht_form2_data['date'],0)
		else:
			datee=dht_form2_data['date']
			datee=str(datee)[0:10]
		ready_for_db={
		'dht_form2_data':dht_head,
		'dht_form5_data':dht_form5_data,
		'dht_tank_data':dht_tank_data,
		'ready_data':ready_data,
		'date'	: 	str(datee)
		}
		# print ready_for_db

		return HttpResponse(json.dumps(ready_for_db, default = json_serializer.json_serial))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_row_num_for_last_row(sheet_data,blank_row_index,col_str):
	flag=True
	i=0
	blank_row_index=int(blank_row_index)
	while flag==True:
		col_val=sheet_data[col_str+str(blank_row_index+i)].value
		if col_val==None or col_val==" ":
			break
		i+=1
	if i==0:
		return -1
	else:
		#print blank_row_index
		return (blank_row_index+i)-1


def get_tanks_number(request):
	if check_user_type.check_valid(request.user):
		#ship_id = int(request.GET['v_id'])
		details_tank = []
		ship_id = request.GET['ship_id']
		# print "ship_iddddddddddddd",ship_id
		ship = models.Ship.objects.filter(id=ship_id)[0]
		tank = ship.num_of_tanks
		tanks_details  = models.dht_tank_mapping.objects.filter(ship_id=ship_id)
		if tanks_details:
			for td in tanks_details:
				details_tank.append({
					'tank'			:	td.tank.tank_name,
					'tank_aliases'	:	td.tank_aliesis,
					})
		else:
			details_tank.append(tank)
		return HttpResponse(json.dumps(details_tank))
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def save_tank_aliases(request):
	if check_user_type.check_valid(request.user):
		ship=request.POST['ship_id']
		tanks_details  = models.dht_tank_mapping.objects.filter(ship_id=ship)
		detail = json.loads(request.POST['details'])
		if tanks_details:
			tanks_details.delete()

		for det in detail:
			print "det",det['tank'],det['tank_aliases']
			tank_mapping=models.dht_tank_mapping()
			tank_mapping.ship_id=request.POST['ship_id']
			tankid 		= det['tank']
			tankID 		= models.Tank.objects.filter(tank_name= tankid).first()
			tank_mapping.tank_id = tankID.id
			tank_mapping.tank_aliesis=det['tank_aliases']
			tank_mapping.save()

		return HttpResponse(json.dumps("Done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_excel_mapping(request):
	if check_user_type.check_valid(request.user):
		ship_id=request.GET['ship_id']
		#print "ship_id",ship_id
		check_exist_map=models.rob_mapping_temp.objects.filter(ship_id=ship_id)
		if check_exist_map:
			result=check_exist_map.first().details
		else:
			result=None
		# print "=====================",result['details']
		# result=json.loads(result)
		if result:
			result = json.loads(result)
			final_res={
				'result'	: 	json.loads(result['details']),
				'dht_result'	: 	json.loads(result['details_dht']),
				'dht_foc'		:	json.loads(result['details_dht_foc']),
				'dht_cargo'		:	json.loads(result['details_dht_cargo']),
				'footer_row'	: 	json.dumps(check_exist_map.first().footer_row),
				'start_row'		: 	json.dumps(check_exist_map.first().start_row),
				'end_row'		: 	json.dumps(check_exist_map.first().end_row),
			}
			# print "==============",final_res['result']
			return HttpResponse(json.dumps(final_res))
		else:
			return HttpResponse(json.dumps(result))
	else:
		return HttpResponseRedirect('/hb/user_login')
# get_values_from_excel()
def proc_date(xl_date,xl_time):

	# if ' L.T' in xl_time:
	# xl_time=xl_time.replace(' L.T','')
	# try:
	print type(xl_date)
	datee=date(1900,1,1)+timedelta(xl_date-2)
	if xl_time=="":
		xl_time=0

	xl_time=int(float(xl_time)*24*3600)

	my_time = time(xl_time//3600, (xl_time%3600)//60, xl_time%60)
	datee = str(datee)
	time_e=str(my_time)
	noon_date=datee
	return noon_date
	# except:
	# 	return None

def del_old_tank_details(request):
	shipID = request.GET['ship_id']
	models.dht_tank_mapping.objects.filter(ship_id=shipID).delete()

	return HttpResponse(json.dumps('done'))
