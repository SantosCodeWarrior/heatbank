from django.shortcuts import render
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
import models
from django.template import RequestContext
from django.db import connection
import json
import datetime
from datetime import timedelta,datetime
from datetime import date
from django.views.decorators.csrf import csrf_exempt

from hb import check_user_type

def IR_entry(request):
	if check_user_type.check_valid(request.user):
		all_grades 		 = models.Cargo_Grade.objects.values_list('cargo_grade_name', 'id', 'specific_gravity', 'pour_point', 'cloud_point','api','flash_point','melting_point').all()
		client  		 = models.Client.objects.values_list('client_name', 'id').all()
		grades 			 = models.Cargo_Grade.objects.values_list('cargo_grade_name', 'id').all().order_by('cargo_grade_name')
		loading_port     = models.Port.objects.values_list('port_name','id').all().order_by('port_name')
		discharging_port = models.Port.objects.values_list('port_name','id').all().order_by('port_name')
		all_grades_json	 = json.dumps(list(all_grades))
		return render_to_response('data_entry/IR_entry.html', {'client' : client, 'grades' : grades ,'loading_port' : loading_port, 'discharging_port' : discharging_port, 'all_grades_json': all_grades_json})
	else:
		return HttpResponseRedirect('/hb/user_login')

def load_specific_gravity(request):
	if check_user_type.check_valid(request.user):
		getID   	= request.GET['gradeID']
		get_api 	= models.Cargo_Grade.objects.filter(id=getID).first()
		api 		= get_api.api
		flash_point = get_api.flash_point
		sg 			= get_api.specific_gravity
		cld_pt 		= get_api.cloud_point
		pour_pt     = get_api.pour_point
		melt 		= get_api.melting_point
		get_array = []
		get_array.append({
			'api' 		  	   : api,
			'flash_point' 	   : flash_point,
			'specific_gravity' : sg,
			'cloud_point'      : cld_pt,
			'pour_point'  	   : pour_pt,
			'melting_point'    : melt,
			})
		return HttpResponse(json.dumps(get_array))
	else:
		return HttpResponseRedirect('/hb/user_login')


def pool_selecthandler_ir(request):
	if check_user_type.check_valid(request.user):
		from operator import itemgetter
		id_client 	= int(request.GET['id'])
		client 		= models.Client.objects.filter(id=id_client)
		pool 		= models.Pool.objects.filter(client=client)
		vms 		= models.Voyage_Manager.objects.filter(client = client)
		mstrs 		= models.Master.objects.filter(client=client)
		acc_array  	= models.account_tab_entry.objects.filter(client_id=id_client)
		ship_dets   = models.Ship.objects.filter(pool__client_id=client)
		vm_list 	= []
		pool_list   = []
		master_list = []
		acc_list    = []
		ship_list   = []
		ship_arr    = []
		ship        = models.Ship.objects.filter(pool__client_id=id_client)
		for s in ship:
			ship_list.append({
				'ship_id'	: s.id,
				'ship_name'	: s.ship_name
				})
		ship_list = sorted(ship_list, key=itemgetter('ship_name'))

		for p in pool:
			pool_namex = p.pool_name
			#print '-----------------',pool_namex
			pool_list.append({
				'pool_id'   : p.id,
				'pool_name' : pool_namex,#p.pool_name
				})

		for sh in ship_dets:
			ship_arr.append({
				'ship_id'	: sh.id,
				#'ship_name' : sh.ship_name,
				'ship_name' : str(sh.ship_name)+' - '+str(sh.pool.pool_name),
				})

		for vm in vms:
			vm_list.append({
				'vm_id'   : vm.id,
				'vm_name' : vm.vm_name,
				})

		for ml in mstrs:
			master_list.append({
				'm_id':ml.id,
				'm_name':ml.master_name
				})

		for al in acc_array:
			acc_list.append({
				'id'          : al.id,
				'account_tab' : al.account_tab,
				})

		context = {
			'pool_list'   : pool_list,
			'vm_list'     : vm_list,
			'master_list' : master_list,
			'acc_list'    : acc_list,
			#'ship_list'  : ship_list
			'ship_list'   : ship_arr
		}
		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')



def ship_selecthandler(request):
	from operator import itemgetter
	if check_user_type.check_valid(request.user):
		id_pool=request.GET['id']
		pool=models.Pool.objects.filter(id=id_pool)
		ship=models.Ship.objects.filter(pool=pool)
		ship_list=[]
		for s in ship:

			ship_list.append({
				'ship_id':s.id,
				'ship_name':s.ship_name
				})
		ship_list = sorted(ship_list, key=itemgetter('ship_name'))
		return HttpResponse(json.dumps(ship_list))
	else:
		return HttpResponseRedirect('/hb/user_login')

def ship_selecthandler_vessel_pool(request):
	#from operator import itemgetter
	if check_user_type.check_valid(request.user):
		vess_pool_nme = request.GET['vessl_pool_nme']		
		ship_list     = []
		shp_details   = models.Voyage.objects.filter(ship__vessel_pool=vess_pool_nme)
		qury 		  = "select sh.id,sh.ship_name from hb_voyage vg, hb_ship sh where sh.vessel_pool='"+str(vess_pool_nme)+"' and (sh.id=vg.ship_id) group by sh.vessel_pool;"
		
		cursor 		  = connection.cursor()
		cursor.execute(qury)
		shp_details 		  = cursor.fetchall()
		for s in shp_details:
			ship_list.append({
				'ship_id'   : s[0],
				'ship_name' : s[1],
				})
		#ship_list = sorted(ship_list, key=itemgetter('ship_name'))
		return HttpResponse(json.dumps(ship_list))
	else:
		return HttpResponseRedirect('/hb/user_login')

def ship_selecthandler_for_asr(request):
	if check_user_type.check_valid(request.user):
		id_pool=request.GET['id']
		pool=models.Pool.objects.filter(id=id_pool)
		ship=models.Voyage.objects.filter(ship__pool_id=pool,cancel_voyage=None,pv_complete_date=None)
		ship_list=[]
		print(ship)
		for s in ship:
			ship_list.append({
				'ship_id':s.ship.id,
				'ship_name':s.ship.ship_name
				})
		return HttpResponse(json.dumps(ship_list))
	else:
		return HttpResponseRedirect('/hb/user_login')



# def save_IR(request):
# 	if check_user_type.check_valid(request.user):
# 		ship_id 	= json.loads(request.GET['ship'])
# 		voy_no 		= json.loads(request.GET['voy_no'])
# 		max_temp    = json.loads(request.GET['max_temp'])
# 		no_of_day   = json.loads(request.GET['no_of_day'])
# 		heating_instruction = json.loads(request.GET['heating_instruction'])
# 		if json.loads(request.GET['voy_no']) =='':
# 			return HttpResponse(json.dumps("Please select Voyage No"))
# 		master 		= json.loads(request.GET['master'])
# 		vm_id 		= json.loads(request.GET['vm'])
# 		grades_data = json.loads(request.GET['grades_data'])


# 		voyage      = models.Voyage.objects.filter(ship_id=ship_id,voyage_no=voy_no).count()
# 		if voyage==0:
# 			voyage = models.Voyage()
# 			voyage.ship_id = ship_id
# 			if vm_id > 0:
# 				voyage.voyage_manager_id = vm_id
# 			if master>0:
# 				voyage.master_id=master
# 			voyage.voyage_no = voy_no
# 			try:
# 			    voyage.heating_instruction = heating_instruction
# 			except:
# 			    voyage.heating_instruction = None
# 			voyage.total_grades = len(grades_data['grade_id'])
# 			voyage.heating_system = models.Ship.objects.filter( id = ship_id)[0].medium_of_heating
# 			voyage.save()
# 			for i in xrange(0, len(grades_data['grade_id'])):
# 				ir = models.InitialReport()
# 				ir.voyage = voyage

# 				#==========================for inserting ASR=============================================================================
# 				#for Actual Act Temp
# 				voyage_id 	    = voyage.id
# 				remark 		    = 'Req. DHT'
# 				remqry   	    = "SELECT id,remark FROM hb_voyage WHERE id='"+str(voyage_id)+"'"
# 				cursor 		    = connection.cursor()
# 				cursor.execute(remqry)
# 				rem 		    = cursor.fetchone()[0]
# 				remdb 		    = models.Voyage.objects.filter(id=rem)[0]
# 				login           = models.Users.objects.filter(user=request.user).first()
# 				username        = login.user.username
# 				remdb.remark    = remark
# 				remdb.user_name = username
# 				remdb.save()

# 				try:
# 					update_voyage = models.Voyage.objects.filter(id=voyage_id).first()
# 					update_voyage.no_of_day = no_of_day
# 					update_voyage.max_temp = max_temp
# 					update_voyage.save()
# 				except:
# 					pass

# 				#======================================================================================================================

# 				ir.cargo_grade_id 		= grades_data['grade_id'][i]
# 				ir.load_port_id   		= grades_data['loading_port_id'][i]
# 				ir.discharge_port_id   	= grades_data['discharge_port_id'][i]
# 				#print ir.discharge_port_id
# 				if grades_data['etb_load_port'][i] != '':
# 					ir.etb_load_port = grades_data['etb_load_port'][i]
# 				if grades_data['etd_load_port'][i] != '':
# 					ir.etd_load_port = grades_data['etd_load_port'][i]
# 					ir.default_etd_load_port = grades_data['etd_load_port'][i]
# 				if grades_data['eta_disch_port'][i] != '':
# 					ir.eta_discharge_port = grades_data['eta_disch_port'][i]
# 				if grades_data['etd_disch_port'][i] != '':
# 					ir.etd_discharge_port = grades_data['etd_disch_port'][i]

# 				load_port_name = models.Port.objects.filter(id=grades_data['loading_port_id'][i])#grades_data['loading_port'][i]
# 				for v in load_port_name:
# 					ir.loading_port = v.port_name

# 				discharge_port_name = models.Port.objects.filter(id=grades_data['discharge_port_id'][i])#grades_data['loading_port'][i]
# 				for c in discharge_port_name:
# 					ir.discharging_port = c.port_name

# 				if grades_data['quantity'][i] != '':
# 					ir.quantity = grades_data['quantity'][i]
# 					ir.quantity_txt = grades_data['quantity'][i]
# 				if grades_data['load_temp'][i] != '':
# 					ir.load_temp = grades_data['load_temp'][i]
# 					ir.load_temp_txt = grades_data['load_temp'][i]
# 					ir.load_temp_for_maintain = grades_data['disch_temp'][i]
# 				if grades_data['disch_temp'][i] != '':
# 					ir.discharge_temp = grades_data['disch_temp'][i]
# 					ir.discharge_temp_txt = grades_data['disch_temp'][i]
# 					ir.discharge_temp_pv  = grades_data['disch_temp'][i]
# 					ir.disch_temp_for_maintain = grades_data['disch_temp'][i]
# 				if grades_data['trans_temp'][i] != '':
# 				 	ir.trans_temp = grades_data['trans_temp'][i]
# 				 	ir.trans_temp_for_maintain = grades_data['trans_temp'][i]
# 				ir.cargo_grade_no = (i+1)
# 				if grades_data['dist_laden'][i] != '':
# 					ir.laden_leg_distance = grades_data['dist_laden'][i]

# 				if grades_data['sg'][i] != '':
# 					ir.specific_gravity = grades_data['sg'][i]
# 				if grades_data['cp'][i] != '':
# 					ir.cloud_point = grades_data['cp'][i]
# 				if grades_data['api'][i] != '':
# 					ir.api = grades_data['api'][i]
# 				if grades_data['flash_point'][i] != '':
# 					ir.flash_point = grades_data['flash_point'][i]
# 				if grades_data['mp'][i] != '':
# 					ir.pour_point = grades_data['mp'][i]
# 				if grades_data['melt'][i] != '':
# 					ir.melting_point = grades_data['melt'][i]
# 				ir.save()

# 			ir = models.InitialReport.objects.filter(voyage=voyage_id).order_by('-etd_discharge_port').first()
# 			if ir:
# 				check_date = models.Discharge_date.objects.filter(voyage_id=voyage_id).count()
# 				if check_date>0:
# 					naya_date_hai 			= models.Discharge_date.objects.filter(voyage_id=voyage_id).first()
# 					max_discharge_date 		= ir.etd_discharge_port
# 					naya_date_hai.voyage_id = voyage_id
# 					naya_date_hai.max_etd_discharge = max_discharge_date
# 					naya_date_hai.save()
# 				else:
# 					naya_date_hai 			= models.Discharge_date()
# 					max_discharge_date 		= ir.etd_discharge_port
# 					naya_date_hai.voyage_id = voyage_id
# 					naya_date_hai.max_etd_discharge = max_discharge_date
# 					naya_date_hai.save()

# 				max_voyage = models.Voyage.objects.filter(id=voyage_id).first()
# 				max_voyage.max_etd_discharge = max_discharge_date
# 				max_voyage.save()
# 			####################################################################################################
# 			return HttpResponse(json.dumps('done'))
# 		else:
# 			return HttpResponse(json.dumps('IR already updated'))
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

def save_IR(request):
	if check_user_type.check_valid(request.user):
		ship_id 			= json.loads(request.GET['ship'])
		voy_no 				= json.loads(request.GET['voy_no'])
		max_temp    		= json.loads(request.GET['max_temp'])
		no_of_day   		= json.loads(request.GET['no_of_day'])
		heating_instruction = json.loads(request.GET['heating_instruction'])
		cost_clause			= json.loads(request.GET['cost_clause'])
		late_nomination		= json.loads(request.GET['late_nomination'])
		rob_observed 		= json.loads(request.GET['rob_observed'])
		crude_oil_wash      = json.loads(request.GET['crude_oil_wash'])
		rob_remarks 		= json.loads(request.GET['rob_remarks'])
		nominated_date 		= json.loads(request.GET['nominated_date'])	
		if json.loads(request.GET['voy_no']) =='':
			return HttpResponse(json.dumps("Please select Voyage No"))
		
		master 		= json.loads(request.GET['master'])
		vm_id 		= json.loads(request.GET['vm'])
		grades_data = json.loads(request.GET['grades_data'])
		

		voyage      = models.Voyage.objects.filter(ship_id=ship_id,voyage_no=voy_no).count()
		if voyage==0:
			voyage = models.Voyage()
			voyage.ship_id = ship_id
			if vm_id > 0:
				voyage.voyage_manager_id = vm_id
			if master>0:
				voyage.master_id=master
			voyage.voyage_no = voy_no
			try:
			    voyage.heating_instruction = heating_instruction
			except:
			    voyage.heating_instruction = None

			voyage.cost_clause      = cost_clause
			voyage.late_nomination  = late_nomination
			voyage.bunker_observed  = rob_observed
			voyage.crude_oil_wash   = crude_oil_wash
			voyage.bunker_remarks   = str(rob_remarks)
			voyage.bp_formula       = 0			
			voyage.total_grades 	= len(grades_data['grade_id'])
			voyage.heating_system 	= models.Ship.objects.filter( id = ship_id)[0].medium_of_heating
			voyage.nomination_date 	= nominated_date			
			voyage.save()

			for i in xrange(0, len(grades_data['grade_id'])):
		 		ir = models.InitialReport()
		 		ir.voyage = voyage		 		

			# 	#==========================for inserting ASR=============================================================================
			# 	#for Actual Act Temp
				voyage_id 	    = voyage.id
				remark 		    = 'Req. DHT'
				remqry   	    = "SELECT id,remark FROM hb_voyage WHERE id='"+str(voyage_id)+"'"
				cursor 		    = connection.cursor()
				cursor.execute(remqry)
				rem 		    = cursor.fetchone()[0]
				remdb 		    = models.Voyage.objects.filter(id=rem)[0]
				login           = models.Users.objects.filter(user=request.user).first()
				username        = login.user.username
				remdb.remark    = remark
				remdb.user_name = username
				remdb.save()

				try:
					update_voyage = models.Voyage.objects.filter(id=voyage_id).first()
					update_voyage.no_of_day = no_of_day
					update_voyage.max_temp = max_temp
					update_voyage.save()
				except:
					pass

			# 	#======================================================================================================================
				
				ir.cargo_grade_id 				= grades_data['grade_id'][i]				
				ir.load_port   					= str(grades_data['loading_port_id'][i])			
				ir.disch_port   				= grades_data['discharge_port_id'][i]
				if grades_data['etb_load_port'][i] != '':
					ir.etb_load_port 			= grades_data['etb_load_port'][i]
				if grades_data['etd_load_port'][i] != '':
					ir.etd_load_port 			= grades_data['etd_load_port'][i]
					ir.default_etd_load_port 	= grades_data['etd_load_port'][i]
				if grades_data['eta_disch_port'][i] != '':
					ir.eta_discharge_port 		= grades_data['eta_disch_port'][i]
				if grades_data['etd_disch_port'][i] != '':
					ir.etd_discharge_port 		= grades_data['etd_disch_port'][i]

				
				#load_port_name = models.Port.objects.filter(id=grades_data['loading_port_id'][i])
				#for v in load_port_name:
				# 	ir.loading_port = v.port_name
				arr1 = []
				arr2 = []
				get_load_name = grades_data['loading_port_id'][i]
				for c in get_load_name:
					load_port_name = models.Port.objects.filter(id=c).first()
					arr1.append(load_port_name.port_name)
					ir.loading_port = arr1

				get_discharge_name = grades_data['discharge_port_id'][i]
				for d in get_discharge_name:
					discharge_port_name = models.Port.objects.filter(id=d).first()
					arr2.append(discharge_port_name.port_name)
					ir.discharging_port = arr2

				# discharge_port_name = models.Port.objects.filter(id=grades_data['discharge_port_id'][i])#grades_data['loading_port'][i]
				# for c in discharge_port_name:
				# 	ir.discharging_port = c.port_name

				if grades_data['quantity'][i] != '':
					ir.quantity = grades_data['quantity'][i]
					ir.quantity_txt = grades_data['quantity'][i]
				if grades_data['load_temp'][i] != '':
					ir.load_temp = grades_data['load_temp'][i]
					ir.load_temp_txt = grades_data['load_temp'][i]
					ir.load_temp_for_maintain = grades_data['disch_temp'][i]
				if grades_data['disch_temp'][i] != '':
					ir.discharge_temp = grades_data['disch_temp'][i]
					ir.discharge_temp_txt = grades_data['disch_temp'][i]
					ir.discharge_temp_pv  = grades_data['disch_temp'][i]
					ir.disch_temp_for_maintain = grades_data['disch_temp'][i]
				if grades_data['trans_temp'][i] != '':
				 	ir.trans_temp = grades_data['trans_temp'][i]
				 	ir.trans_temp_for_maintain = grades_data['trans_temp'][i]
				ir.cargo_grade_no = (i+1)
				if grades_data['dist_laden'][i] != '':
					ir.laden_leg_distance = grades_data['dist_laden'][i]

				if grades_data['sg'][i] != '':
					ir.specific_gravity = grades_data['sg'][i]
				if grades_data['cp'][i] != '':
					ir.cloud_point = grades_data['cp'][i]
				if grades_data['api'][i] != '':
					ir.api = grades_data['api'][i]
				if grades_data['flash_point'][i] != '':
					ir.flash_point = grades_data['flash_point'][i]
				if grades_data['mp'][i] != '':
					ir.pour_point = grades_data['mp'][i]
				if grades_data['melt'][i] != '':
					ir.melting_point = grades_data['melt'][i]
				ir.save()

			ir = models.InitialReport.objects.filter(voyage=voyage_id).order_by('-etd_discharge_port').first()
			if ir:
				check_date = models.Discharge_date.objects.filter(voyage_id=voyage_id).count()
				if check_date>0:
					naya_date_hai 			= models.Discharge_date.objects.filter(voyage_id=voyage_id).first()
					max_discharge_date 		= ir.etd_discharge_port
					naya_date_hai.voyage_id = voyage_id
					naya_date_hai.max_etd_discharge = max_discharge_date
					naya_date_hai.save()
				else:
					naya_date_hai 			= models.Discharge_date()
					max_discharge_date 		= ir.etd_discharge_port
					naya_date_hai.voyage_id = voyage_id
					naya_date_hai.max_etd_discharge = max_discharge_date
					naya_date_hai.save()

				max_voyage = models.Voyage.objects.filter(id=voyage_id).first()
				max_voyage.max_etd_discharge = max_discharge_date
				max_voyage.save()
			###################################################################################################
			return HttpResponse(json.dumps('done'))
		else:
			return HttpResponse(json.dumps('IR already updated'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def dht_entry(request):
	if check_user_type.check_valid(request.user):
		ships = models.Ship.objects.values_list('ship_name', 'id').all()
		return render_to_response('data_entry/dht_entry.html', {'ship': ships})
	else:
		return HttpResponseRedirect('/hb/user_login')

def voyage_selecthandler(request):
	if check_user_type.check_valid(request.user):
		id_ship =  request.GET['id']
		ship_name =  models.Ship.objects.filter(id=id_ship)[0]
		voyages = models.Voyage.objects.filter(ship=ship_name)
		voyage_list = []
		for vg in voyages:
			voyage_list.append({
				'voyage_id': vg.id,
				'voyage_no': vg.voyage_no,
				})

		no_of_tanks = 0
		if ship_name.num_of_tanks > 0:
			no_of_tanks = ship_name.num_of_tanks
		else:
			no_of_tanks = 24
		context = {
			'voyage_list' : voyage_list,
			'no_of_tanks' : no_of_tanks
		}
		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def update_ir(request):
	if check_user_type.check_valid(request.user):
		voy_id  				 = json.loads( request.POST['voy_id'])[0]
		edit_voyage_no  		 = json.loads(request.POST['edit_voyage_no'])
		get_nominated_date 		 = json.loads(request.POST['nominated_date'])
		crude_fuel_list 		 = json.loads(request.POST['crude_fuel_list'])
		edit_reason 			 = json.loads(request.POST['edit_reason'])
		
		voyage_updatez 			 = models.Voyage.objects.filter(id=voy_id).first()
		voyage_updatez.voyage_no = edit_voyage_no
		voyage_updatez.save()

		voyage_header  	 		 = json.loads(request.POST['voyage_header'])
		gd1  			 		 = json.loads(request.POST['gd1'])
		gd2  		 	 		 = json.loads(request.POST['gd2'])
		gd3  			 		 = json.loads(request.POST['gd3'])
		gd5  			 		 = json.loads(request.POST['gd5'])
		grades_data 	 		 = json.loads(request.POST['grades_data'])
		voyage  		 		 = models.Voyage.objects.filter( id = voy_id )[0]
		faren  			 		 = json.loads(request.POST['faren'])
		load_data 		 		 = json.loads(request.POST['load_data'])
		disch_data 		 		 = json.loads(request.POST['disch_data'])
		edit_instruction 		 = json.loads(request.POST['edit_instruction'])
		edit_reference   		 = json.loads(request.POST['edit_reference'])
		
		ship  					 = voyage.ship
		voyage.total_grades      = len(grades_data)

		voyage.cost_clause       = json.loads(request.POST['cost_data'])
		voyage.bp_formula        = json.loads(request.POST['for_bp'])
		voyage.late_nomination   = json.loads(request.POST['late_tag'])
		voyage.crude_oil_wash    = json.loads(request.POST['oil_tag'])
		voyage.pv_status  		 = json.loads(request.POST['tag_pv_status'])
		voyage.invoice_status	 = json.loads(request.POST['invoice_done_tag'])
		voyage.operation_remarks = json.loads(request.POST['edit_oper_remarks'])
		
		try:
			voyage.referencess 	= edit_reference
		except:
			voyage.referencess 	= ""

		try:
			voyage.heating_system = ship.medium_of_heating
			voyage.heating_instruction = edit_instruction
			if faren!=0:
				faren = 1
			else:
				faren = None
			voyage.cancel_voyage = faren
			voyage.max_temp      = json.loads(request.POST['get_max_temp'])
			voyage.no_of_day     = json.loads(request.POST['get_no_day'])
		except:
			voyage.max_temp  = 0.0
			voyage.no_of_day = 0

		if get_nominated_date!='':
			voyage.nomination_date = json.loads(request.POST['nominated_date'])
		else:
			voyage.nomination_date = None

		try:
			voyage.crude_fuel_list     = crude_fuel_list
		except:
			voyage.crude_fuel_list 	   = ''

		voyage.edit_reason 		= edit_reason
		voyage.save()

		irs = models.InitialReport.objects.filter(voyage=voyage).order_by('cargo_grade_no')
		lod_arr = []
		for i in xrange(0, len(grades_data)):
				if i < len(irs):
					ir = irs[i] #Default
				else:
					ir = models.InitialReport() #New grade added
				ir.voyage  			 = voyage
				ir.cargo_grade_id    = grades_data[i]
				ir.load_port_id		 = load_data[i]
				ir.discharge_port_id = disch_data[i]
				load_port_name = models.Port.objects.filter(id=load_data[i])#grades_data['loading_port'][i]
				for v in load_port_name:
					lod_arr.append(v.port_name)
					ir.loading_port = lod_arr
					#print '---------->>>>>>',lod_arr

				discharge_port_name = models.Port.objects.filter(id=disch_data[i])#grades_data['loading_port'][i]
				for c in discharge_port_name:
					ir.discharging_port = c.port_name

				if gd1[i]['ETB format Load Port']:
					ir.etb_load_port = gd1[i]['ETB format Load Port']
				else:
					ir.etb_load_port=None

				if gd1[i]['ETA format Disch. Port']:
					ir.eta_discharge_port = gd1[i]['ETA format Disch. Port']
				else:
					ir.eta_discharge_port = None

				if gd1[i]['ETD format Disch. Port']:
					ir.etd_discharge_port = gd1[i]['ETD format Disch. Port']
				else:
					ir.etd_discharge_port = None

				if gd1[i]['ETD format Load Port']:
					ir.etd_load_port = gd1[i]['ETD format Load Port']
				else:
					ir.etd_load_port = None

				if gd1[i]['Default ETD format Load Port']:
					ir.default_etd_load_port = gd1[i]['Default ETD format Load Port']
				else:
					ir.default_etd_load_port = None

				#try:
				eta_dischx 	= str(gd1[i]['ETA format Disch. Port'])
				etd_loadx  	= str(gd1[i]['ETD format Load Port'])
				date_format = "%Y-%m-%d %H:%M"				
				date1 		= datetime.strptime(eta_dischx, date_format)
				date2 		= datetime.strptime(etd_loadx, date_format)				
				difference 	= abs(date1-date2)
				minutes 	= difference*24*12
				print '----',(minutes.days+1)
				#except:
				#	pass

				# if gd1[i]['Distance']:
				# try:
				# 	ir.laden_leg_distance = minutes #gd1[i]['Distance']
				# except:
				# 	ir.laden_leg_distance = 0
				# else:
				# 	ir.laden_leg_distance = None

				if gd2[i]['Quantity']:
					ir.quantity = gd2[i]['Quantity']
				else:
					ir.quantity = 0

				if gd2[i]['Percent Factor']:
					ir.percent_factor = gd2[i]['Percent Factor']
				else:
					ir.percent_factor = 0

				if 	gd2[i]['Load Temp']:
					ir.load_temp = gd2[i]['Load Temp']
				else:
					ir.load_temp =  0

				if gd2[i]['Disch Temp']:
					ir.discharge_temp    = gd2[i]['Disch Temp']
					if ir.discharge_temp==ir.discharge_temp_pv:
						ir.discharge_temp_pv = ir.discharge_temp
					else:
						if gd2[i]['Disch Temp for PV']:
							ir.discharge_temp_pv = gd2[i]['Disch Temp for PV']
						else:
							ir.discharge_temp_pv = 0
				else:
					ir.discharge_temp = 0

				if gd2[i]['Transit Temp']:
				 	ir.trans_temp = str(gd2[i]['Transit Temp'])
				else:
				 	ir.trans_temp = 0
				if gd2[i]['Transit Temp LB']:
				 	ir.transit_temp_lb = gd2[i]['Transit Temp LB']
				else:
				 	ir.transit_temp_lb = 0
				if gd2[i]['Transit Temp UB']:
				 	ir.transit_temp_ub = gd2[i]['Transit Temp UB']
				else:
				 	ir.transit_temp_ub = 0

				if gd2[i]['Distance']:
					ir.laden_leg_distance = minutes.days+1 #gd2[i]['Distance']
				else:
					#ir.laden_leg_distance = None
					return HttpResponse(json.dumps('alert'))
				#######################################################################
				if 	gd3[i]['Load Temp for Maintain']:
					ir.load_temp_for_maintain = gd2[i]['Load Temp']#gd3[i]['Load Temp for Maintain']
				else:
					ir.load_temp_for_maintain =  0

				if gd3[i]['Disch Temp for Maintain']:
					ir.disch_temp_for_maintain    = gd2[i]['Disch Temp']#gd3[i]['Disch Temp for Maintain']
				else:
					ir.disch_temp_for_maintain = 0

				if gd3[i]['Trans Temp for Maintain']:
				 	ir.trans_temp_for_maintain = str(gd2[i]['Transit Temp'])#str(gd3[i]['Trans Temp for Maintain'])
				else:
				 	ir.trans_temp_for_maintain = 0

				if gd3[i]['Trans Temp UB']:
				 	ir.ir_transit_temp_ub = str(gd3[i]['Trans Temp UB'])
				else:
				 	ir.ir_transit_temp_ub = 0

				if gd3[i]['Trans Temp LB']:
				 	ir.ir_transit_temp_lb = str(gd3[i]['Trans Temp LB'])
				else:
				 	ir.ir_transit_temp_lb = 0
				#######################################################################
				if gd5[i]['API']:
				 	ir.api = str(gd5[i]['API'])
				else:
				 	ir.api = 0

				if gd5[i]['Cloud Point']:
				 	ir.cloud_point = str(gd5[i]['Cloud Point'])
				else:
				 	ir.cloud_point = 0

				if gd5[i]['Melting Point']:
				 	ir.melting_point = str(gd5[i]['Melting Point'])
				else:
				 	ir.melting_point = 0

				if gd5[i]['Specific Gravity']:
				 	ir.specific_gravity = str(gd5[i]['Specific Gravity'])
				else:
				 	ir.specific_gravity = 0

				if gd5[i]['Pour Point']:
				 	ir.pour_point = str(gd5[i]['Pour Point'])
				else:
				 	ir.pour_point = 0

				if gd5[i]['Flash Point']:
				 	ir.flash_point = str(gd5[i]['Flash Point'])
				else:
					ir.flash_point = 0

				try:
					ir_det = models.InitialReport.objects.filter(voyage=voyage).order_by('-etd_discharge_port').first()
					old_date_hai = models.Discharge_date.objects.filter(voyage_id=voyage).first()
					old_date_hai.voyage_id = voyage
					old_date_hai.max_etd_discharge =  ir_det.etd_discharge_port
					old_date_hai.save()
					ir.cargo_grade_no = (i+1)
					ir.save()
				except:
					pass

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def find_grade_temp(dht_tw, total_grades ):
	grade_temp = []
	for i in xrange(0, total_grades):
		temp = 0.0
		qty  = 0.0
		name = ''
		min_temp = 500
		for rec in dht_tw:
			try:
				if rec.cargo.cargo_grade_no == i+1:
					if (rec.avg_temp > 90):
						convert = ((rec.avg_temp-32)*5/9)
						temp += convert * rec.quantity
					else:
						temp += rec.avg_temp * rec.quantity
					qty += rec.quantity
					name = rec.cargo.cargo_grade.cargo_grade_name

					if(min_temp > rec.rt_top and rec.rt_top > 0):
						if rec.rt_top > 90:
							convert = ((rec.avg_temp-32)*5/9)
							min_temp =  convert
						else:
							min_temp = rec.rt_top

					if(min_temp > rec.rt_middle and rec.rt_middle > 0):
						if rec.rt_middle > 90:
							convert = ((rec.avg_temp-32)*5/9)
							min_temp =  convert
						else:
							min_temp = rec.rt_middle

					if(min_temp > rec.rt_bottom and rec.rt_bottom > 0):
						if rec.rt_bottom > 90:
							convert = ((rec.avg_temp-32)*5/9)
							min_temp =  convert
						else:
							min_temp = rec.rt_bottom

					if(min_temp > rec.mn_top and rec.mn_top > 0):
						if rec.mn_top > 90:
							convert = ((rec.avg_temp-32)*5/9)
							min_temp =  convert
						else:
							min_temp = rec.mn_top

					if(min_temp > rec.mn_middle and rec.mn_middle > 0):
						if rec.mn_middle > 90:
							convert = ((rec.avg_temp-32)*5/9)
							min_temp =  convert
						else:
							min_temp = rec.mn_middle

					if(min_temp > rec.mn_bottom and rec.mn_bottom > 0):
						if rec.mn_bottom > 90:
							convert = ((rec.avg_temp-32)*5/9)
							min_temp =  convert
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
			'min_temp' : min_temp
			})

	return grade_temp

#==========================================
#for remote only
def find_remote_temp(dht_tw, total_grades ):
	remote_temp = []
	for i in xrange(0, total_grades):
		temp = 0.0
		qty  = 0.0
		name =''
		min_temp = 500
		for rec in dht_tw:
			try:
				if rec.cargo.cargo_grade_no == i+1:
					if (rec.avg_temp > 90):
						convert = ((rec.avg_temp-32)*5/9)
						temp += convert * rec.quantity
					else:
						temp += rec.avg_temp * rec.quantity
					qty += rec.quantity
					name = rec.cargo.cargo_grade.cargo_grade_name

					if(min_temp > rec.rt_top and rec.rt_top > 0):
						if rec.rt_top > 90:
							convert = ((rec.avg_temp-32)*5/9)
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_top

					if(min_temp > rec.rt_middle and rec.rt_middle > 0):
					  	if rec.rt_middle > 90:
							convert = ((rec.avg_temp-32)*5/9)
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_middle

					if(min_temp > rec.rt_bottom and rec.rt_bottom > 0):
					  	if rec.rt_bottom > 90:
							convert = ((rec.avg_temp-32)*5/9)
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_bottom
			except:
				pass

		if min_temp == 500:
			min_temp = ''
		if qty == 0:
			temp = 0
		else:
			temp /= qty
		remote_temp.append({
			'avg_temp' : temp,
			'quantity' : qty,
			'name' : name,
			'min_temp' : min_temp
			})

	return remote_temp

#==========================================
#for manual only
def find_manual_temp(dht_tw, total_grades ):
	manual_temp = []
	for i in xrange(0, total_grades):
		temp = 0.0
		qty = 0.0
		name =''
		min_temp = 500
		for rec in dht_tw:
			try:
				if rec.cargo.cargo_grade_no == i+1:
					if (rec.avg_temp > 90):
						convert = ((rec.avg_temp-32)*5/9)
						temp += convert * rec.quantity
					else:
						temp += rec.avg_temp * rec.quantity
					qty += rec.quantity
					name = rec.cargo.cargo_grade.cargo_grade_name

					if(min_temp > rec.mn_top and rec.mn_top > 0):
						if rec.mn_top > 90:
							convert = ((rec.avg_temp-32)*5/9)
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_top

					if(min_temp > rec.mn_middle and rec.mn_middle > 0):
					  	if rec.mn_middle > 90:
							convert = ((rec.avg_temp-32)*5/9)
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_middle

					if(min_temp > rec.mn_bottom and rec.mn_bottom > 0):
					  	if rec.mn_bottom > 90:
							convert = ((rec.avg_temp-32)*5/9)
					  		min_temp =  convert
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
		manual_temp.append({
			'avg_temp' : temp,
			'quantity' : qty,
			'name' : name,
			'min_temp' : min_temp
			})

	return manual_temp



def find_port(port, port_txt):
	if port:
		return port.port_name
	else:
		return port_txt

def find_cargo_props(cargo_grade):
	cargo_prop = {}
	if cargo_grade.pour_point:
		cargo_prop['pour_point'] = cargo_grade.pour_point
	else:
		cargo_prop['pour_point'] = cargo_grade.pour_point_txt

	if cargo_grade.cloud_point:
		cargo_prop['cloud_point'] = cargo_grade.cloud_point
	else:
		cargo_prop['cloud_point'] = cargo_grade.cloud_point_txt

	if cargo_grade.specific_gravity:
		cargo_prop['specific_gravity'] = cargo_grade.specific_gravity
	else:
		cargo_prop['specific_gravity'] = cargo_grade.specific_gravity_txt

	return cargo_prop

def find_load_discharge_temp(ir):
	temp = {}
	if ir.load_temp:
		temp['load_temp'] = ir.load_temp
	else:
		temp['load_temp'] = ir.load_temp_txt

	if ir.discharge_temp:
		temp['discharge_temp'] = ir.discharge_temp
	else:
		temp['discharge_temp'] = ir.discharge_temp_txt
	return temp
#all_tank = models.Tank.objects.values_list('tank_name', 'id').all()

def view_dht(request):
	if check_user_type.check_valid(request.user):
		dht_head 		= models.DHT_head.objects.filter(id = request.GET['dht_id'])[0]
		DHT_tank_wise 	= models.DHT_tank_wise.objects.filter(dht_head = dht_head)
		ship_name 		= dht_head.voyage.ship.ship_name
		tank 		 	= dht_head.voyage.voyage_no
		voy_no 			= dht_head.voyage.voyage_no

		if(dht_head.condensate_temp_dm==None):
			dht_head.condensate_temp_dm = " "
		if(dht_head.ch_FO==None):
			dht_head.ch_FO=" "
		if(dht_head.ch_MGO==None):
			dht_head.ch_MGO=" "
		if(dht_head.ch_LSFO==None):
			dht_head.ch_LSFO=" "
		if(dht_head.ch_LSMGO==None):
			dht_head.ch_LSMGO=" "
		if(dht_head.ch_total_consumption==None):
			dht_head.ch_total_consumption=" "

		if(dht_head.power_FO==None):
			dht_head.power_FO=" "
		if(dht_head.power_MGO==None):
			dht_head.power_MGO=" "
		if(dht_head.power_LSFO==None):
			dht_head.power_LSFO=" "
		if(dht_head.power_LSMGO==None):
			dht_head.power_LSMGO=" "
		if(dht_head.power_total_consumption==None):
			dht_head.power_total_consumption=" "

		if(dht_head.steam_pressure_dm==None):
			dht_head.steam_pressure_dm=" "
		if(dht_head.lat==None):
			dht_head.lat=" "
		if(dht_head.lon==None):
			dht_head.lon=" "
		if(dht_head.eta_next_port==None):
			dht_head.eta_next_port=" "
		if(dht_head.steam_temp_dm==None):
			dht_head.steam_temp_dm=" "
		if(dht_head.port_next==None):
			dht_head.port_next=" "

		dht_trans_data = []
		dht_head_data = {
			'date'							:	(dht_head.date),
			'air_temp'						:	dht_head.air_temp,
			'sea_temp'						:	dht_head.sea_temp,
			'wind_force'					:	validate_wind_force(dht_head.wind_force),
			'deck_wetness'					:	dht_head.deck_wetness,
			'wind_direction'				:	dht_head.wind_direction,
			'lat'							:	dht_head.lat,
			'lon'							:	dht_head.lon,
			'vessel_speed'					:	dht_head.vessel_speed,
			'boiler_cargo_heating_foc'		:	dht_head.boiler_cargo_heating_foc,
			'boiler_non_cargo_heating_foc'	:	dht_head.boiler_non_cargo_heating_foc,
			'foc_me_aux'					:	dht_head.foc_me_aux,
			'fo_rob'						:	dht_head.fo_rob,
			'steam_pressure_dm'				:	dht_head.steam_pressure_dm,
			'condensate_temp_dm'			:	dht_head.condensate_temp_dm,
			'steam_temp_dm'					:	dht_head.steam_temp_dm,
			'next_port'						:	find_port(dht_head.next_port,dht_head.next_port_txt),
			'eta_next_port'					:	dht_head.eta_next_port,
			'heating_hours'					:	dht_head.heating_hours,
			'ch_FO'							:	dht_head.ch_FO,
			'ch_MGO'						:	dht_head.ch_MGO,
			'ch_LSFO'						:	dht_head.ch_LSFO,
			'ch_LSMGO'						:	dht_head.ch_LSMGO,
			'ch_total_consumption'			:	dht_head.ch_total_consumption,
			'power_FO'						:	dht_head.power_FO,
			'power_MGO'						:	dht_head.power_MGO,
			'power_LSFO'					:	dht_head.power_LSFO,
			'power_LSMGO'					:	dht_head.power_LSMGO,
			'power_total_consumption'		:	dht_head.power_total_consumption,
			'next_port_txt'					:	dht_head.next_port_txt,
			'port_next'						:	dht_head.port_next,
			'remark'						:	dht_head.remark,
		}

		#dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)
		if len_remote==count:
			dht_grade_wise_data = find_remote_temp(DHT_tank_wise, dht_head.voyage.total_grades)
			#print 'remote wala'
		elif len_default==count:
			dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)
			#print 'default wala'
		elif len_manual==count:
			dht_grade_wise_data = find_manual_temp(DHT_tank_wise, dht_head.voyage.total_grades)
			#print 'manual wala'

		for dht_id in DHT_tank_wise:
			dht_trans_data.append({
				'tank'				:	dht_id.tank.tank_name,
				'cargo'				:	find_cargo_grade(dht_id.cargo)[0],
				'grade_no'			: 	find_cargo_grade(dht_id.cargo)[1],
				'quantity'			:	dht_id.quantity,
				'rt_top'			:	dht_id.rt_top,
				'rt_middle'			:	dht_id.rt_middle,
				'rt_bottom'			:	dht_id.rt_bottom,
				'mn_top'			:	dht_id.mn_top,
				'mn_middle'			:	dht_id.mn_middle,
				'mn_bottom'			:	dht_id.mn_bottom,
				'condensate_temp'	:	dht_id.condensate_temp,
				'avg_temp'			:	dht_id.avg_temp,
				'remote'			:	dht_id.remote,
				'manual'			:	dht_id.manual,
			})
		contest = {
			'dht_head' 				: dht_head_data,
			'dht_trans_data'		: dht_trans_data,
			'ship_name'				: ship_name,
			'tank'					: voy_no,
			'voy_no'				: voy_no,
			'dht_grade_wise_data' 	: dht_grade_wise_data,
			'all_tank'				: all_tank,
		}

		return render_to_response('data_display/View_DHT.html', contest)
		return HttpResponse(json.dumps(contest))
	else:
		return HttpResponseRedirect('/hb/user_login')

def find_cargo_grade(cargo):
	try:
		return cargo.cargo_grade.cargo_grade_name, cargo.cargo_grade_no
	except:
		return None

def validate_wind_force(wind_force):
	if wind_force<=12:
		return wind_force
	else:
		return None

@csrf_exempt
def update_dht(request):
	if check_user_type.check_valid(request.user):
		dht_id 			= json.loads(request.POST['dht_id'])[0]
		dht_header 		= json.loads(request.POST['hd1'])
		dht_tanker		= json.loads(request.POST['dht_trans_data'])
		head 			= models.DHT_head.objects.filter(id = dht_id)[0]
		voyage 			= head.voyage
		tank_name		= json.loads(request.POST['tank_name'])
		tank 	 		= models.DHT_tank_wise.objects.filter(dht_head_id = dht_id).order_by('id')
		count 			= models.DHT_tank_wise.objects.filter(dht_head= head).count()
		count_data		= len(tank_name)
		remark 			= json.loads(request.POST['remark'])
		rob_list 		= json.loads(request.POST['rob'])
		power_list 		= json.loads(request.POST['power_data'])

		head.remark  	= remark
		head.save()

		ir_raise_data	= json.loads(request.POST['ir_raise_data'])
		for i in ir_raise_data:
			tank_cargo=models.DHT_tank_wise.objects.filter(dht_head_id=dht_id,cargo_id=i['cargo_id'])
			for t in tank_cargo:
				t.raise_temp=(i['raise_tem'])
				t.save()

		remote 			= models.DHT_tank_wise.objects.filter(dht_head=head,remote=1)
		manual 			= models.DHT_tank_wise.objects.filter(dht_head=head,manual=1)
		default 		= models.DHT_tank_wise.objects.filter(dht_head=head,remote=0, manual=0)
		len_remote 		= len(remote)
		len_manual      = len(manual)
		len_default     = len(default)

		checkID = models.DHT_ROBS.objects.filter(dht_id=dht_id)
		if checkID:
			rob 			= checkID.first()
		else:
			rob = models.DHT_ROBS()
			rob.dht_id=dht_id

		rob.rob_hsfo 	= float(rob_list[0]['rob_hsfo'])
		rob.rob_lsfo 	= float(rob_list[0]['rob_lsfo'])
		rob.rob_lsmgo	= float(rob_list[0]['rob_lsmgo'])
		rob.rob_mgo 	= float(rob_list[0]['rob_mgo'])
		rob.rob_mdo 	= float(rob_list[0]['rob_mdo'])
		rob.rob_ulsfo 	= float(rob_list[0]['rob_ulsfo'])
		rob.rob_vlsfo 	= float(rob_list[0]['rob_vlsfo'])

		rob.me_hsfo		= float(rob_list[0]['me_hsfo'])
		rob.me_lsfo		= float(rob_list[0]['me_lsfo'])
		rob.me_lsmgo	= float(rob_list[0]['me_lsmgo'])
		rob.me_mgo		= float(rob_list[0]['me_mgo'])
		rob.me_mdo		= float(rob_list[0]['me_mdo'])
		rob.me_ulsfo 	= float(rob_list[0]['me_ulsfo'])
		rob.me_vlsfo 	= float(rob_list[0]['me_vlsfo'])

		rob.ae_hsfo		= float(rob_list[0]['ae_hsfo'])
		rob.ae_lsfo		= float(rob_list[0]['ae_lsfo'])
		rob.ae_lsmgo	= float(rob_list[0]['ae_lsmgo'])
		rob.ae_mgo		= float(rob_list[0]['ae_mgo'])
		rob.ae_mdo		= float(rob_list[0]['ae_mdo'])
		rob.ae_ulsfo 	= float(rob_list[0]['ae_ulsfo'])
		rob.ae_vlsfo 	= float(rob_list[0]['ae_vlsfo'])

		rob.tank_lsmgo  = float(rob_list[0]['tank_lsmgo'])
		rob.tank_hsfo	= float(rob_list[0]['tank_hsfo'])
		rob.tank_lsfo	= float(rob_list[0]['tank_lsfo'])
		rob.tank_lsmgo	= float(rob_list[0]['tank_lsmgo'])
		rob.tank_mgo	= float(rob_list[0]['tank_mgo'])
		rob.tank_mdo	= float(rob_list[0]['tank_mdo'])
		rob.tank_ulsfo 	= float(rob_list[0]['tank_ulsfo'])
		rob.tank_vlsfo 	= float(rob_list[0]['tank_vlsfo'])

		rob.blst_lsmgo  = float(rob_list[0]['blst_lsmgo'])
		rob.blst_hsfo	= float(rob_list[0]['blst_hsfo'])
		rob.blst_lsfo	= float(rob_list[0]['blst_lsfo'])
		rob.blst_lsmgo	= float(rob_list[0]['blst_lsmgo'])
		rob.blst_mgo	= float(rob_list[0]['blst_mgo'])
		rob.blst_mdo	= float(rob_list[0]['blst_mdo'])
		rob.blst_ulsfo 	= float(rob_list[0]['blst_ulsfo'])
		rob.blst_vlsfo 	= float(rob_list[0]['blst_vlsfo'])

		rob.cargo_hsfo	= float(rob_list[0]['cargo_hsfo'])
		rob.cargo_lsfo	= float(rob_list[0]['cargo_lsfo'])
		rob.cargo_lsmgo	= float(rob_list[0]['cargo_lsmgo'])
		rob.cargo_mgo	= float(rob_list[0]['cargo_mgo'])
		rob.cargo_mdo   = float(rob_list[0]['cargo_mdo'])
		rob.cargo_ulsfo = float(rob_list[0]['cargo_ulsfo'])
		rob.cargo_vlsfo = float(rob_list[0]['cargo_vlsfo'])

		rob.power_hsfo	= float(rob_list[0]['power_hsfo'])
		rob.power_lsfo	= float(rob_list[0]['power_lsfo'])
		rob.power_lsmgo	= float(rob_list[0]['power_lsmgo'])
		rob.power_mgo	= float(rob_list[0]['power_mgo'])
		rob.power_mdo   = float(rob_list[0]['power_mdo'])
		rob.power_ulsfo = float(rob_list[0]['power_ulsfo'])
		rob.power_vlsfo = float(rob_list[0]['power_vlsfo'])

		# _updateDHT = models.DHT_head.objects.filter(id=dht_id).first()
		# _updateDHT.power_FO 	= float(rob_list[0]['power_hsfo'])
		# _updateDHT.power_LSFO	= float(rob_list[0]['power_lsfo'])
		# _updateDHT.power_LSMGO	= float(rob_list[0]['power_lsmgo'])
		# _updateDHT.power_MGO	= float(rob_list[0]['power_mgo'])
		# _updateDHT.power_LSMDO  = float(rob_list[0]['power_mdo'])
		# _updateDHT.power_ulsfo  = float(rob_list[0]['power_ulsfo'])
		# _updateDHT.power_vlsfo  = float(rob_list[0]['power_vlsfo'])
		# _updateDHT.save()

		rob.boiler_other_hsfo	= float(rob_list[0]['boiler_other_hsfo'])
		rob.boiler_other_lsfo	= float(rob_list[0]['boiler_other_lsfo'])
		rob.boiler_other_lsmgo	= float(rob_list[0]['boiler_other_lsmgo'])
		rob.boiler_other_mgo	= float(rob_list[0]['boiler_other_mgo'])
		rob.boiler_other_mdo    = float(rob_list[0]['boiler_other_mdo'])
		rob.boiler_other_ulsfo 	= float(rob_list[0]['boiler_other_ulsfo'])
		rob.boiler_other_vlsfo 	= float(rob_list[0]['boiler_other_vlsfo'])

		rob.other_hsfo	= float(rob_list[0]['other_hsfo'])
		rob.other_lsfo	= float(rob_list[0]['other_lsfo'])
		rob.other_lsmgo	= float(rob_list[0]['other_lsmgo'])
		rob.other_mgo	= float(rob_list[0]['other_mgo'])
		rob.other_mdo   = float(rob_list[0]['other_mdo'])
		rob.other_ulsfo = float(rob_list[0]['other_ulsfo'])
		rob.other_vlsfo = float(rob_list[0]['other_vlsfo'])
		rob.save()


		update_details = models.DHT_head.objects.filter(id=dht_id).first()
		update_details.power_FO 	= float(power_list[0]['fo_pck'])
		update_details.power_LSFO	= float(power_list[0]['lsfo_pck'])
		update_details.power_LSMGO	= float(power_list[0]['lsmgo_pck'])
		update_details.power_MGO	= float(power_list[0]['mgo_pck'])
		update_details.power_LSMDO  = float(power_list[0]['lsmdo_pck'])
		update_details.power_ulsfo  = float(power_list[0]['ulsfo_pck'])
		update_details.power_vlsfo  = float(power_list[0]['vlsfo_pck'])

		# update_details.ch_FO 	    = float(rob_list[0]['cargo_hsfo'])
		# update_details.ch_LSFO	    = float(rob_list[0]['cargo_lsfo'])
		# update_details.ch_LSMGO	    = float(rob_list[0]['cargo_lsmgo'])
		# update_details.ch_MGO	    = float(rob_list[0]['cargo_mgo'])
		# update_details.ch_LSMDO     = float(rob_list[0]['cargo_mdo'])
		# update_details.ch_ulsfo     = float(rob_list[0]['cargo_ulsfo'])
		# update_details.ch_vlsfo     = float(rob_list[0]['cargo_vlsfo'])

		# update_details.power_total_consumption 	= float(power_list[0]['fo_pck'])+float(power_list[0]['lsfo_pck'])+float(power_list[0]['lsmgo_pck'])+float(power_list[0]['mgo_pck'])+float(power_list[0]['lsmdo_pck'])+float(power_list[0]['vlsfo_pck'])+float(power_list[0]['ulsfo_pck'])
		# update_details.ch_total_consumption    	= float(rob_list[0]['cargo_hsfo'])+float(rob_list[0]['cargo_lsfo'])+float(rob_list[0]['cargo_lsmgo'])+float(rob_list[0]['cargo_mgo'])+float(rob_list[0]['cargo_mdo'])+float(rob_list[0]['cargo_ulsfo'])+float(rob_list[0]['cargo_vlsfo'])
		# sum_of_bc_heating 						= float(power_list[0]['fo_pck'])+float(power_list[0]['lsfo_pck'])+float(power_list[0]['lsmgo_pck'])+float(power_list[0]['mgo_pck'])+float(power_list[0]['lsmdo_pck'])+float(power_list[0]['vlsfo_pck'])+float(power_list[0]['ulsfo_pck'])+float(rob_list[0]['cargo_hsfo'])+float(rob_list[0]['cargo_lsfo'])+float(rob_list[0]['cargo_lsmgo'])+float(rob_list[0]['cargo_mgo'])+float(rob_list[0]['cargo_mdo'])+float(rob_list[0]['cargo_ulsfo'])+float(rob_list[0]['cargo_vlsfo'])
		# update_details.boiler_cargo_heating_foc = sum_of_bc_heating
		# update_details.save()






		for i in xrange(count,count_data):
			if not dht_tanker[i+2]['qty']:
				dht_tanker[i+2]['qty']=0
			if not dht_tanker[i+2]['r_bottom']:
				dht_tanker[i+2]['r_bottom']=0
			if not dht_tanker[i+2]['r_top']:
				dht_tanker[i+2]['r_top']=0
			if not dht_tanker[i+2]['r_middle']:
				dht_tanker[i+2]['r_middle']=0
			if not dht_tanker[i+2]['m_bottom']:
				dht_tanker[i+2]['m_bottom']=0
			if not dht_tanker[i+2]['m_top']:
				dht_tanker[i+2]['m_top']=0
			if not dht_tanker[i+2]['m_middle']:
				dht_tanker[i+2]['m_middle']=0
			if not dht_tanker[i+2]['condensate_temp']:
				dht_tanker[i+2]['condensate_temp']=0
			if not dht_tanker[i+2]['tank']:
				dht_tanker[i+2]['tank']=0

			tank_wise 				= models.DHT_tank_wise()
			tank_id 				= models.Tank.objects.filter(tank_name=tank_name[i])[0]
			tank_wise.dht_head 		= head
			tank_wise.tank 			= tank_id
			cargo 					= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=dht_tanker[i+2]['grade_no'])[0]
			tank_wise.cargo 		= cargo
			tank_wise.quantity 		= 0
			tank_wise.rt_top 		= dht_tanker[i+2]['r_top']
			tank_wise.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_rob(request):
	if check_user_type.check_valid(request.user):
		dht 		= json.loads(request.GET['dht'])[0]
		rob_details = models.DHT_ROBS.objects.filter(dht_id=dht)
		rob_array 	= []
		for x in rob_details:
			rob_array.append({
		    'rob_hsfo'   		 : x.rob_hsfo,
	        'rob_lsfo'   		 : x.rob_lsfo,
	        'rob_vlsfo'			 : x.rob_vlsfo,
	        'rob_ulsfo'			 : x.rob_ulsfo,
	        'rob_mgo' 	 		 : x.rob_mgo,
	        'rob_lsmgo'  		 : x.rob_lsmgo,
	        'rob_mdo' 	 		 : x.rob_mdo,

	        'ae_hsfo'	 		 : x.ae_hsfo,
	        'ae_lsfo'	 		 : x.ae_lsfo,
	        'ae_vlsfo'			 : x.ae_vlsfo,
	        'ae_ulsfo'			 : x.ae_ulsfo,
	        'ae_mgo' 	 		 : x.ae_mgo,
	        'ae_lsmgo' 	 		 : x.ae_lsmgo,
	        'ae_mdo' 	 		 : x.ae_mdo,

	        'me_hsfo' 	 		 : x.me_hsfo,
	        'me_lsfo' 	 		 : x.me_lsfo,
	        'me_vlsfo'			 : x.me_vlsfo,
	        'me_ulsfo'			 : x.me_ulsfo,
	        'me_mgo' 	 		 : x.me_mgo,
	        'me_lsmgo' 	 		 : x.me_lsmgo,
	        'me_mdo' 	 		 : x.me_mdo,

	        'cargo_hsfo'         : x.cargo_hsfo,
	        'cargo_lsfo'         : x.cargo_lsfo,
	        'cargo_vlsfo'		 : x.cargo_vlsfo,
	        'cargo_ulsfo'		 : x.cargo_ulsfo,
	        'cargo_mgo'          : x.cargo_mgo,
	        'cargo_lsmgo'        : x.cargo_lsmgo,
	        'cargo_mdo'          : x.cargo_mdo,

	        'power_hsfo'         : x.power_hsfo,
	        'power_lsfo'         : x.power_lsfo,
	        'power_vlsfo'		 : x.power_vlsfo,
	        'power_ulsfo'		 : x.power_ulsfo,
	        'power_mgo'          : x.power_mgo,
	        'power_lsmgo'        : x.power_lsmgo,
	        'power_mdo'          : x.power_mdo,

	        'tank_hsfo'          : x.tank_hsfo,
	        'tank_lsfo'          : x.tank_lsfo,
	        'tank_vlsfo'		 : x.tank_vlsfo,
	        'tank_ulsfo'		 : x.tank_ulsfo,
	        'tank_mgo'           : x.tank_mgo,
	        'tank_lsmgo'         : x.tank_lsmgo,
	        'tank_mdo'           : x.tank_mdo,

	        'blst_hsfo'          : x.blst_hsfo,
	        'blst_lsfo'          : x.blst_lsfo,
	        'blst_vlsfo'		 : x.blst_vlsfo,
	        'blst_ulsfo'		 : x.blst_ulsfo,
	        'blst_mgo'           : x.blst_mgo,
	        'blst_lsmgo'         : x.blst_lsmgo,
	        'blst_mdo'           : x.blst_mdo,


			'boiler_other_hsfo'  : x.boiler_other_hsfo,
	        'boiler_other_lsfo'  : x.boiler_other_lsfo,
	        'boiler_other_vlsfo' : x.boiler_other_vlsfo,
	        'boiler_other_ulsfo' : x.boiler_other_ulsfo,
	        'boiler_other_mgo'   : x.boiler_other_mgo,
	        'boiler_other_lsmgo' : x.boiler_other_lsmgo,
	        'boiler_other_mdo'   : x.boiler_other_mdo,

	        'other_hsfo'         : x.other_hsfo,
	        'other_lsfo'         : x.other_lsfo,
	        'other_vlsfo'		 : x.other_vlsfo,
	        'other_ulsfo'		 : x.other_ulsfo,
	        'other_mgo'          : x.other_mgo,
	        'other_lsmgo'        : x.other_lsmgo,
	        'other_mdo'          : x.other_mdo,
			})
		context={
		'rob_array' : rob_array,
		}
		return HttpResponse(json.dumps(rob_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_raise_temp(request):
	if check_user_type.check_valid(request.user):
		dht_id=json.loads(request.GET['dht_id'])[0]
		dht_head=models.DHT_head.objects.filter(id=dht_id).first()
		ir=models.InitialReport.objects.filter(voyage=dht_head.voyage)
		raise_temps=[]
		for i in ir:
			tanks_cargo=models.DHT_tank_wise.objects.filter(dht_head=dht_head,cargo=i)
			if tanks_cargo:
				counter=0
				raise_tem=0
				for t in tanks_cargo:
					if t.raise_temp:
						raise_tem+=t.raise_temp
					else:
						raise_tem+=0
					if t.raise_temp!=0 and t.raise_temp is not None:
						counter+=1
				if counter!=0:
					raise_tem=raise_tem/counter
				raise_temps.append({
					'cargo_id'	:	i.id,
					'cargo_name':i.cargo_grade.cargo_grade_name,
					'raise_tem':raise_tem
					})
			else:
				raise_temps.append({
					'cargo_id'	:	i.id,
					'cargo_name':i.cargo_grade.cargo_grade_name,
					'raise_tem':0.0
					})
		return HttpResponse(json.dumps(raise_temps))
	else:
		return HttpResponseRedirect('/hb/user_login')
