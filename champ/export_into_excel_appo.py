from hb import models
from django.shortcuts import render
from django.shortcuts import render, render_to_response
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
from appo_me import get_grade_wise_details, tank_name
from django.http import HttpResponseRedirect
from openpyxl.drawing.image import Image
@csrf_exempt
def import_into_xl(request):
	print "dakjgduabusuy"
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
	#print '______',select_dir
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

			print '----->',final_dict[key][date]['c']

		# print final_dict[key]
		export(key,final_dict[key],no_of_grades,template_name, wb, select_dir, amb_temp, dates)
	dht_head = models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')
	return HttpResponse(json.dumps(template_name))

@csrf_exempt
def save_in_db(request):
	proportion=json.loads(request.POST['proportion'])
	owner_friendly=json.loads(request.POST['owner'])
	charter_friendly=json.loads(request.POST['charter'])
	voyage_id=request.POST['voyage_id']
	foc= json.loads(request.POST['calc'])
	for p in proportion.keys():
		dht_head=models.DHT_head.objects.filter(voyage_id=voyage_id,date=p).first()
		models.apportionment_export.objects.filter(cargo_id__voyage_id=voyage_id,date=p).delete()
		if dht_head:
			dht_head=dht_head.id
		else:
			dht_head=None
		for grade_no in proportion[p].keys():
			ir_id=models.InitialReport.objects.filter(cargo_grade_no=grade_no,voyage_id=voyage_id).first()
			appo_db=models.apportionment_export()
			if ir_id:
				appo_db.cargo_id=ir_id
			appo_db.cargo_grade_no=grade_no
			appo_db.prop_owner_cons=proportion[p][grade_no]['o']
			appo_db.prop_charter_cons=proportion[p][grade_no]['c']
			appo_db.date=p
			appo_db.dht_head_id=dht_head
			if p in foc:
				grade_foc=foc[p][grade_no]
			else:
				grade_foc=0
			if p in owner_friendly:
				if grade_no in owner_friendly[p]:
					appo_db.ofriend_owner_cons=owner_friendly[p][grade_no]['o']
					appo_db.ofriend_charter_cons=owner_friendly[p][grade_no]['c']
					if appo_db.ofriend_owner_cons==0 and appo_db.ofriend_charter_cons==0 and grade_foc!=0:
						appo_db.ofriend_owner_cons=proportion[p][grade_no]['o']
						appo_db.ofriend_charter_cons=proportion[p][grade_no]['c']
			if p in charter_friendly:
				if grade_no in charter_friendly[p]:
					appo_db.cfriend_owner_cons=charter_friendly[p][grade_no]['o']
					appo_db.cfriend_charter_cons=charter_friendly[p][grade_no]['c']
					if appo_db.cfriend_charter_cons==0 and appo_db.cfriend_owner_cons==0 and grade_foc!=0:
						appo_db.cfriend_owner_cons=proportion[p][grade_no]['o']
						appo_db.cfriend_charter_cons=proportion[p][grade_no]['c']
			appo_db.save()
	return HttpResponse(json.dumps("done"))


def export(grade_no, value, no_of_grades, template_name, wb, select_dir, amb_temp, dates):
	sheet='Sheet'+str(grade_no)
	ws = wb.get_sheet_by_name(sheet)
	row=9
	dict_temp={}
	v1={}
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
		print date, amb_temp[date]['air']
		print date,amb_temp[date]['sea']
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
	filename=request.GET['file_name']
	fname=request.GET['file_name']
	select_dir = os.path.dirname(__file__)
	filename     = select_dir+'/'+filename # Select your file here.
	download_name =filename
	wrapper      = FileWrapper(open(filename))
	content_type = mimetypes.guess_type(filename)[0]
	response     = HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%fname
	return response

def find_grade_temp(dht_tw, total_grades ):#to calculate grade wise average temp. using tankwise

	grade_temp = []
	for i in xrange(0, total_grades): # for($i = 0; $i < total_grades; $i++)
		temp = 0.0
		qty = 0.0
		name =''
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
	final_apportion={}
	grades=[]
	classs=[]
	dates=[]

	dht_heads=models.DHT_head.objects.filter(voyage_id=voyage_id).order_by('date')


	for d in dht_heads:
		dht_tank_appo=models.DHT_tank_wise_appo.objects.filter(dht_head=d).order_by('dht_head__date')
		if dht_tank_appo:
			apportion_det=models.apportionment_export.objects.filter(dht_head=d).order_by('date')
			grade_det=find_grade_temp(dht_tank_appo,d.voyage.total_grades)
			if apportion_det:

				for g in grade_det:
					# if a.cargo_grade_no not in final_apportion:
					# final_apportion[g['cargo_grade_no']]={}
					#print g['cargo_grade_no']
					if not g['cargo_grade_no'] in final_apportion:
						final_apportion[g['cargo_grade_no']]={
							'net_total_cons'		:	0,
							'net_prop_owner_cons'		:	0,
							'net_prop_charter_cons'		:	0,
							'net_o_owner_cons'		:	0,
							'net_o_charter_cons'		:	0,
							'net_c_owner_cons'		:	0,
							'net_c_charter_cons'		:	0,
							'percent_p_owner'	:0,
							'percent_p_charter'	:0,
							'percent_o_owner'	:0,
							'percent_o_charter'	:0,
							'percent_c_owner'	:0,
							'percent_c_charter'	:0,
							'date_wise_det':[]
						}
					# final_apportion[g['cargo_grade_no']]={}
					i=0
					for a in apportion_det:
						if a.cargo_grade_no not in grades:
							grades.append(a.cargo_grade_no)
						if a.cargo_grade_no==g['cargo_grade_no']:
							#print '-------------->'
							final_apportion[a.cargo_grade_no]['net_total_cons']+=(a.prop_owner_cons+a.prop_charter_cons)
							final_apportion[a.cargo_grade_no]['net_prop_owner_cons']+=(a.prop_owner_cons)
							final_apportion[a.cargo_grade_no]['net_prop_charter_cons']+=(a.prop_charter_cons)
							final_apportion[a.cargo_grade_no]['net_o_owner_cons']+=(a.ofriend_owner_cons)
							final_apportion[a.cargo_grade_no]['net_o_charter_cons']+=(a.ofriend_charter_cons)
							final_apportion[a.cargo_grade_no]['net_c_owner_cons']+=(a.cfriend_owner_cons)
							final_apportion[a.cargo_grade_no]['net_c_charter_cons']+=(a.cfriend_charter_cons)


							final_apportion[a.cargo_grade_no]['date_wise_det'].append({
								'date'							:	str(a.date)[0:10],
								'prop_owner_cons'				:	a.prop_owner_cons,
								'prop_charter_cons'				:	a.prop_charter_cons,
								'ofriend_owner_cons'			:	a.ofriend_owner_cons,
								'ofriend_charter_cons'			:	a.ofriend_charter_cons,
								'cfriend_owner_cons'			:	a.cfriend_owner_cons,
								'cfriend_charter_cons'			:	a.cfriend_charter_cons,
								'remark'						:	a.remark,
								'avg_temp'						:	g['avg_temp'],
								'total_cons'					:	a.prop_owner_cons+a.prop_charter_cons
							})
							#print final_apportion[a.cargo_grade_no]['date_wise_det']
							if final_apportion[a.cargo_grade_no]['net_total_cons']!=0:
								final_apportion[a.cargo_grade_no]['percent_p_owner']=(final_apportion[a.cargo_grade_no]['net_prop_owner_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_p_charter']=(final_apportion[a.cargo_grade_no]['net_prop_charter_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_o_owner']=(final_apportion[a.cargo_grade_no]['net_o_owner_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_o_charter']=(final_apportion[a.cargo_grade_no]['net_o_charter_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_c_owner']=(final_apportion[a.cargo_grade_no]['net_c_owner_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
								final_apportion[a.cargo_grade_no]['percent_c_charter']=(final_apportion[a.cargo_grade_no]['net_c_charter_cons']/final_apportion[a.cargo_grade_no]['net_total_cons'])*100
	print final_apportion

	return final_apportion,grades


def apportion_final(request):
	if 'voyage_id' in request.GET:
		voyage_id= request.GET['voyage_id']
		if request.user.is_authenticated():
			user 	  = models.Users.objects.filter(user=request.user)[0]
			check=check_user_authentic(user,voyage_id)
		if check==1:
			voyage=models.Voyage.objects.filter(id=voyage_id).first()
			apportion,grades=get_apportion_from_db(request.GET['voyage_id'])
			client_name = voyage.voyage_manager.client.client_name

			if client_name=='Shell':
				display = 'none'
				alert   = 'Please Select Logical'
				avoid_text = ''
				kindly_text = ''
			elif client_name=='Essar Oil':
				display = 'none'
				alert   = 'Please Select Logical'
				avoid_text  = ''
				kindly_text = ''
			else:
				display = ''
				alert   = 'Please Select one of the apportion type from Logical,Standard Heat Up, Standard MLT'
				avoid_text  = 'To avoid issues/charterers claim with regards to inconsistency in the allocated consumption, use of logical style is highly recommended.'
				kindly_text = 'Kindly select one of the below options to download apportioned log as per your preference'
			#print '----------------------',apportion
			return render_to_response('champ/apportion_details.html',{'apportion':apportion,'grades':grades,'voyage_id':voyage_id,'ship_name':voyage.ship.ship_name,'voyage_no':voyage.voyage_no,'display' : display,'alert' : alert,'avoid_text' : avoid_text,'kindly_text' : kindly_text})
		else:
			return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/current_voyage')


def check_user_authentic(user,voyage_id):
	user_type = user.user_type
	user_ID   = user.user_id
	vm_id     = user.voyage_manager_id
	shp_id    = user.ship_id
	cl_id     = user.client_id
	verif=models.Voyage.objects.filter(id=voyage_id).first()
	check=0
	if user_type=='client' and verif.ship.pool.client.id==cl_id:
		check=1
	if user_type=='voyage_manager' and verif.voyage_manager.id==vm_id:
		check=1
	if user_type=='admin':
		check=1
	return check


def export_apportion(request):
	voyage_id 		= request.GET['voyage_id']
	selection_det 	= json.loads(request.GET['selection_det'])
	appo_type 		= json.loads(request.GET['appo_type'])
	down_name = []
	if request.user.is_authenticated():
			user 	  = models.Users.objects.filter(user=request.user)[0]
			check 	  = check_user_authentic(user,voyage_id)
			if check==1:
				verif=models.Voyage.objects.filter(id=voyage_id).first()
				template_name='Heating_Report.xlsx'
				logo_name=None
				if user.user_type=='client' and verif.ship.pool.client.id==29:
					logo_name='shell.jpg'
				if user.user_type=='voyage_manager' and verif.voyage_manager.client.id==29:
					logo_name='shell.jpg'
				if user.user_type=='client' and verif.ship.pool.client.id==6:
					logo_name='navig8.png'
				if user.user_type=='voyage_manager' and verif.voyage_manager.client.id==6:
					logo_name='navig8.png'
				if user.user_type=='client' and verif.ship.pool.client.id==1:
					template_name='Teekay_Heating_Report.xlsx'
					logo_name='tee.png'
				if user.user_type=='voyage_manager' and verif.voyage_manager.client.id==1:
					template_name='Teekay_Heating_Report.xlsx'
					logo_name='tee.png'
				client_name=verif.ship.pool.client.client_name
				if len(selection_det)!=0:
					i=0
					for s in selection_det:
						s_array=s.split('_')
						if i==0:
							down_name.append(export_into_excel(voyage_id,s_array[1],s_array[0],'create',template_name,logo_name,appo_type,client_name))
						else:
							down_name.append(export_into_excel(voyage_id,s_array[1],s_array[0],'',template_name,logo_name,appo_type,client_name))
						i+=1
					return HttpResponse(json.dumps(down_name))
				else:
					return HttpResponse(json.dumps("NA"))
			else:
				return HttpResponseRedirect("/champ/current_user")
	else:
		return HttpResponseRedirect("/champ/current_user")

def export_into_excel(voyage_id,selection_type,cargo_no,tyy,template_name,logo_name,appo_type,client_name):
	#print voyage_id
	apportion_db = models.apportionment_export.objects.filter(dht_head__voyage_id=voyage_id,cargo_grade_no=cargo_no)
	final_dict   = {}
	dates        = []
	amb_temp     = []
	dhts         = models.DHT_head.objects.filter(voyage_id=voyage_id).exclude(idl=1).order_by('date')
	for d in dhts:
	    if d.air_temp:
		    dates.append(str(d.date)[0:10])
	if apportion_db:
		app  	  = apportion_db.first()
		ship_name = app.cargo_id.voyage.ship.ship_name
		voyage_no = app.cargo_id.voyage.voyage_no
		header_details={
		'ship_name'	:	ship_name,
		'voyage_no'	:	voyage_no,
		'loading_port'	:	apportion_db.first().cargo_id.loading_port,
		'discharging_port'	:	apportion_db.first().cargo_id.discharging_port,
		'sailed'	:	apportion_db.first().cargo_id.etd_load_port,
		'arrived'	:	apportion_db.first().cargo_id.eta_discharge_port,
		'grade_name':app.cargo_id.cargo_grade.cargo_grade_name,
		'qty'	:app.cargo_id.quantity,
		'load_temp':app.cargo_id.load_temp,
		'disch_temp':app.cargo_id.discharge_temp,
		'etd'	:	app.cargo_id.etd_discharge_port

		}
		for a in apportion_db:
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
			final_dict[a.date]['air_temp']=a.dht_head.air_temp
			final_dict[a.date]['sea_temp']=a.dht_head.sea_temp
			final_dict[a.date]['remark']=a.remark
			dht_tank_appo=models.DHT_tank_wise_appo.objects.filter(dht_head=a.dht_head,cargo__cargo_grade_no=cargo_no)
			if dht_tank_appo:
				for d in dht_tank_appo:
					final_dict[a.date][d.tank_id]=d.avg_temp
	return write_ankit_xl(final_dict,dates,cargo_no,tyy,header_details,template_name,logo_name,appo_type,client_name)

def write_ankit_xl(final_dict,dates,grade_no,tyy,header_details,template_name,logo_name,appo_type,client_name):
	select_dir = os.path.dirname(__file__)[:19]
	srcfile = select_dir+'hb/templates/'+template_name
	dstroot = select_dir+'/'+template_name
	if tyy=='create':
		copyfile(srcfile, dstroot)
	location = select_dir+'/'+template_name
	wb = load_workbook(select_dir+'/'+template_name)

	if template_name=='Heating_Report.xlsx':

		sheet='Grade '+str(grade_no)
		ws = wb.get_sheet_by_name(sheet)
		if appo_type=='Charter':
			ws['S13']=client_name
		if appo_type=='Owner':
			ws['R13']=client_name
		row=14
		dict_temp={}
		v1={}
		if logo_name:
			img = Image(logo_name)
			img.anchor(ws.cell('R1'))
			ws.add_image(img)
		ws['C4']=header_details['ship_name']
		ws['B6']=header_details['voyage_no']
		ws['F6']=header_details['loading_port']
		ws['L6']=header_details['discharging_port']
		ws['C8']=header_details['grade_name']
		ws['E8']=header_details['qty']
		ws['L8']=header_details['etd']
		ws['D9']=header_details['load_temp']
		ws['M9']=header_details['disch_temp']
		for date in dates:
			ws._add_row()
			if date in final_dict:
				v1=final_dict[date]
			else:
				v1['o']=0.0
				v1['c']=0.0
			date_cell='A'+str(row)
			ws[date_cell]=date
			#ws['B'+str(row)]='12:00'
			dict_temp[date_cell]=date
			if float(v1['o'])==0 and float(v1['c'])==0:
				total_foc=0
			else:
				total_foc = float(v1['o'])+float(v1['c'])
			ws[('Q'+str(row))]=total_foc
			# ws[('I'+str(row))]=(float(v1['o'])/float(total_foc))*100
			# ws[('J'+str(row))]=(float(v1['c'])/float(total_foc))*100
			ws[('R'+str(row))]=float(v1['o'])
			ws[('S'+str(row))]=float(v1['c'])
			ws[('T'+str(row))]=v1['remark']
			for key,value in final_dict[date].items():
				if key!='air_temp' and key!='sea_temp' and key!='c' and key!='o' and key!='remark':
					ws[chr(65+int(key))+str(row)]=value
			row+=1


	else:
		ext= template_name[-5:]
		template_name=template_name[0:-5]+'_Grade'+str(grade_no)+ext
		dstroot = select_dir+'/'+template_name
		copyfile(srcfile, dstroot)
		wb = load_workbook(select_dir+'/'+template_name)
		i=1
		sheet='Page'+str(i)
		ws = wb.get_sheet_by_name(sheet)
		row=8
		dict_temp={}
		v1={}
		img = Image("tee.jpg")
		img.anchor(ws.cell('A1'))
		ws.add_image(img)
		ws['B3']=header_details['ship_name']
		ws['R3']=header_details['voyage_no']
		ws['B4']=header_details['loading_port']
		ws['K4']=header_details['sailed']
		ws['P4']=header_details['discharging_port']
		ws['AC4']=header_details['arrived']
		count=1
		for date in dates:
			count+=1

			if count==i*24:
				i+=1
				sheet='Page'+str(i)
				ws = wb.get_sheet_by_name(sheet)
				row=8
				dict_temp={}
				v1={}
				img = Image("tee.jpg")
				img.anchor(ws.cell('A1'))
				ws.add_image(img)
				ws['B3']=header_details['ship_name']
				ws['R3']=header_details['voyage_no']
				ws['B4']=header_details['loading_port']
				ws['K4']=header_details['sailed']
				ws['P4']=header_details['discharging_port']
				ws['AC4']=header_details['arrived']
			ws._add_row()
			if date in final_dict:
				v1=final_dict[date]
			else:
				v1['o']=0.0
				v1['c']=0.0
			date_cell='A'+str(row)
			ws[date_cell] = date
			ws['B'+str(row)]='12:00'
			dict_temp[date_cell]=date
			ws[('C'+str(row))]=float(final_dict[date]['air_temp'])
			ws[('D'+str(row))]=float(final_dict[date]['sea_temp'])
			ws[('Z'+str(row))]=final_dict[date]['remark']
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
	wb.save(select_dir+'/'+template_name)
	return template_name


def get_remark_det_from_db(voyage_id):
	appor_db=models.apportionment_export.objects.filter(cargo_id__voyage_id=voyage_id).order_by('date')
	final_appo=[]
	inner_dict={
		'date' : None,
	}
	if appor_db:
		for a in appor_db:
			if str(a.date)[0:10] != inner_dict['date']:
				if inner_dict['date']:
					final_appo.append(inner_dict)
				inner_dict={}
				inner_dict['date']=str(a.date)[0:10]
				inner_dict[a.cargo_grade_no]= a.remark
			else:
				inner_dict[a.cargo_grade_no]=a.remark
		final_appo.append(inner_dict)
	print final_appo
	return HttpResponse(json.dumps(final_appo))

@csrf_exempt
def submit_remarks(request):
	remarks= json.loads(request.POST['remarks'])
	for r in remarks:
		for key,value in r.items():
			if key!='date' and key!='id':
				app=models.apportionment_export.objects.filter(date=r['date'],cargo_grade_no=key).first()
				app.remark=value
				app.save()
	return HttpResponse(json.dumps("done"))



