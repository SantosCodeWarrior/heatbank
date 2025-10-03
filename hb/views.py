from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
from collections import Counter
import numpy as np
import decimal
#for uploading
from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import HttpResponseRedirect
from django.core.urlresolvers import reverse
##############################################
import xlsxwriter
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.compat import range
from openpyxl.cell import get_column_letter
import os
import time
from openpyxl.styles import PatternFill, Border, Side, Alignment, Protection, Font
from openpyxl.worksheet.properties import WorksheetProperties, PageSetupProperties
from openpyxl.styles import Color, Fill
from openpyxl.cell import Cell
from openpyxl.styles.borders import Border, Side
from shutil import copyfile
import shutil
from openpyxl.styles import Style
from django.views.decorators.csrf import csrf_exempt
################################################
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from hb.forms import DocumentForm
################################################
from hb import check_user_type


def home(request):
	if check_user_type.check_valid(request.user):
		return render_to_response('base.html',{})
	else:
		return HttpResponseRedirect('/hb/user_login')

def dashboard(request):
	return render_to_response("dashboard.html", {})

def client_master(request):
	if check_user_type.check_valid(request.user):
		client_list = models.Client.objects.all().order_by('id')
		return render_to_response("client_master.html",{'client_list' : client_list})
	else:
		return HttpResponseRedirect('/hb/user_login')

def vessel_master(request):
	if check_user_type.check_valid(request.user):
		vessel_list = models.Ship.objects.all().order_by('id')
		client_list = models.Client.objects.all().order_by('client_name')
		account_list = models.account_tab_entry.objects.all().order_by('account_tab')
		return render_to_response("vessel_master.html", {'vessel_list' : vessel_list, 'client_list' : client_list, 'account_list': account_list})
	else:
		return HttpResponseRedirect('/hb/user_login')

# def cargo_grade_kv(request):
# 	grade_list = models.Cargo_Grade.objects.all()
# 	port_list  = models.Port.objects.all().order_by('port_name')
#
# 	return render_to_response("cargo_grade_kv.html", {'grade_list' : grade_list, 'port_list' : port_list})

def voyage_manager(request):
	if check_user_type.check_valid(request.user):
		client_list 	= models.Client.objects.all().order_by('id')
		voyage_man_list = models.Voyage_Manager.objects.all()
		vm_data = []
		for vm in voyage_man_list:
			vm_data.append({
				'vm_id'			: vm.id,
				'vm_name' 		: vm.vm_name,
				'email' 		: vm.email,
				'phone'			: vm.phone,
				'client_name'	: vm.client.client_name
				})
		return render_to_response("voyage_manager.html",{'client_list' : client_list,'vm_data':vm_data})
	else:
		return HttpResponseRedirect('/hb/user_login')

def master(request):
	if check_user_type.check_valid(request.user):
		client_list = models.Client.objects.all().order_by('id')
		master_list=models.Master.objects.all()
		ml_data=[]
		for ml in master_list:
			ml_data.append({
				'ml_id':ml.id,
				'ml_name':ml.master_name,
				'rate'	: ml.rating,
				'client_name':ml.client.client_name
				})
		return render_to_response("master.html",{'client_list' : client_list,'ml_data':ml_data})
	else:
		return HttpResponseRedirect('/hb/user_login')

def captain_entry(request):
	if check_user_type.check_valid(request.user):
		client = request.GET['client']
		m_name = request.GET['m_name']
		rate   = request.GET['rate']
		chk    = models.Master.objects.filter(master_name=m_name,client_id=client).count()
		if chk>0:
			return HttpResponse(json.dumps("already"))
		else:
			master = models.Master()
			master.master_name = m_name
			master.client_id   = client
			master.rating      = rate
			master.save()
			return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_rate(request):
	if check_user_type.check_valid(request.user):
		master=request.GET['master_id']
		rating=request.GET['rating']
		master=models.Master.objects.filter(id=master).first()
		master.rating=rating
		master.save()
		return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def grade_master(request):
	if check_user_type.check_valid(request.user):
		grade_list = models.Cargo_Grade.objects.all()
		return render_to_response("grade_master.html", {'grade_list' : grade_list})
	else:
		return HttpResponseRedirect('/hb/user_login')

def pool_selecthandler(request):
	if check_user_type.check_valid(request.user):
		id_client=request.GET['id']
		client=models.Client.objects.filter(id=id_client)
		pool=models.Pool.objects.filter(client=client)
		pool_list=[]
		for p in pool:
			pool_list.append({
				'pool_id':p.id,
				'pool_name':p.pool_name
				})
		return HttpResponse(json.dumps(pool_list))
	else:
		return HttpResponseRedirect('/hb/user_login')

def voyage_selecthandler(request):
	if check_user_type.check_valid(request.user):
		ship_id = 	request.GET['id']
		ship = models.Ship.objects.filter(id=ship_id)
		voyage_list = models.Voyage.objects.filter(ship=ship)
		voyage = []
		for v in voyage_list:
			voyage.append({
				'id':v.id,
				'voyage_no':v.voyage_no,
				})

		return HttpResponse(json.dumps(voyage))
	else:
		return HttpResponseRedirect('/hb/user_login')


def submit_vessel(request):
	if check_user_type.check_valid(request.user):
		ship 			= models.Ship()
		client 			= models.Client()
		ship.pool 		= models.Pool.objects.filter(id = request.GET['pool'])[0]
		ship.ship_name 	= request.GET['vessel_name']
		client			= request.GET['client']
		hot_water_flag  = request.GET['hot_water_flag']

		cursor     =	connection.cursor()
		Query 	   =	"SELECT count(sh.id) FROM hb_ship sh, hb_pool pl,hb_client cl where pool_id='"+str(ship.pool)+"' and sh.ship_name='"+str(ship.ship_name)+"' and cl.id='"+str(client)+"' and sh.pool_id=pl.id and cl.id=pl.client_id;"
		cursor.execute(Query)
		pool_id    =	cursor.fetchone()[0]

		if pool_id>=1:
			return HttpResponse(json.dumps('Already updated.'))
		else:
			if request.GET['loa']== "":
				ship.loa = 0
			else:
				ship.loa = float(request.GET['loa'])

			if request.GET['width']== "":
				ship.width = 0
			else:
				ship.width = float(request.GET['width'])

			if request.GET['depth']== "":
				ship.depth = 0
			else:
				ship.depth = float(request.GET['depth'])

			if request.GET['dead_weight'] == "":
				ship.dead_weight = 0
			else:
				ship.dead_weight = float(request.GET['dead_weight'])

			if request.GET['num_tanks']== "":
				ship.num_of_tanks = 14
			else:
				ship.num_of_tanks = float(request.GET['num_tanks'])

			# if request.GET['heating_coil'] >0:
			# 	ship.heating_coil_flag = 0
			# else:
			# 	ship.heating_coil_flag = float(request.GET['heating_coil'])
			try:
				ship.heating_coil_flag = request.GET['heating_coil']
			except:
				ship.heating_coil_flag = None

			# if request.GET['deck_flag'] >0:
			# 	ship.deck_mounted_flag = 0
			# else:
			# 	ship.deck_mounted_flag = float(request.GET['deck_flag'])
			try:
				ship.deck_mounted_flag = request.GET['deck_flag']
			except:
				ship.deck_mounted_flag = None

			try:
				ship.imo_number = (request.GET['imo_num'])
			except:
				ship.imo_number = None

			try:
				ship.mmsi = (request.GET['mmsi_no'])
			except:
				ship.mmsi = None

			try:
				ship.hot_water = hot_water_flag
			except:
				ship.hot_water = None

			if request.GET['medium_heating'] == "":
				ship.medium_of_heating = ""
			else:
				ship.medium_of_heating = request.GET['medium_heating']
			ship.save()

			if request.GET['num_tanks']=="":
				num_of_tanks = 14
			else:
				num_of_tanks = float(request.GET['num_tanks'])


			check_dim = models.Tank_Dimension.objects.filter(ship_id=ship).count()
			if check_dim>0:
				print '____'
			else:
				tank_details = models.Tank.objects.filter(id__gte=1,id__lte=num_of_tanks)
				for t in tank_details:
					insert_dim = models.Tank_Dimension()
					insert_dim.ship_id = str(ship)
					insert_dim.tank_id = str(t)
					insert_dim.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def update_vessel(request):
	if check_user_type.check_valid(request.user):
		id_vessel				= request.GET['id']
		ship 					= models.Ship.objects.filter(id=id_vessel)[0]
		ship.ship_name 			= request.GET['ship_name']
		ship.num_of_tanks 		= request.GET['num_of_tanks']
		ship.loa 				= request.GET['loa']
		ship.width 				= request.GET['width']
		ship.depth 				= request.GET['depth']
		ship.dead_weight 		= request.GET['dead_weight']
		account_typex 			= request.GET['account_typex']
		check = models.account_tab_entry.objects.filter(account_tab=account_typex).first()
		accID = check

		try:
			ship.imo_number = request.GET['imo_number']
		except:
			ship.imo_number = 0

		try:
			ship.mmsi       = request.GET['e_mmsi_no']
		except:
			ship.mmsi       = 0

		ship.account_id 		= accID
		ship.heating_coil_flag  = bool(int(request.GET['heating_coil_flag']))
		ship.deck_mounted_flag  = bool(int(request.GET['deck_mounted_flag']))
		ship.medium_of_heating  = request.GET['medium_of_heating']
		ship.hot_water 			= bool(int(request.GET['update_hot_water']))
		ship.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def submit_client(request):
	if check_user_type.check_valid(request.user):
		client_name = request.GET['client_name']
		chk_cl 		= models.Client.objects.filter(client_name=client_name).count()
		if chk_cl>0:
			return HttpResponse(json.dumps('Already Exist...'))
		else:
			client = models.Client()
			client.client_name 	= client_name
			client.email 		= request.GET['email']
			client.phone_no 	= request.GET['phone_no']
			client.save()
		return HttpResponse(json.dumps('Client successfully inserted'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def chp_base(request):
	if check_user_type.check_valid(request.user):
		ship_array = models.Ship.objects.all()
		pool 	   = models.Pool.objects.all()
		pool_list  = []
		ship_list  = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})
		for s in ship_array:
			ship_list.append({
				'id'          : s.id,
				'ship_name'   : s.ship_name,
				'pool_name'   : s.pool.pool_name,
				'client_name' : s.pool.client.client_name
				})
		return render_to_response("chp.html",{'ship_list':ship_list,'pool_list':pool_list})
	else:
		return HttpResponseRedirect('/hb/user_login')


def submit_rate(request):
	if check_user_type.check_valid(request.user):
		rating=request.GET['rating']
		voyage_id=request.GET['voyage_id']
		update_rating=models.Voyage.objects.filter(id=voyage_id).first()
		update_rating.rating=rating
		update_rating.save()
		return HttpResponse(json.dumps("Review Submitted successfully"));
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def submit_chp(request):
	if check_user_type.check_valid(request.user):
		data         = json.loads(request.POST['data2'])
		#print '__________>>>>>>>>>>.',data
		voyage_id    = json.loads(request.POST['voyage_id2'])
		voyage       = models.Voyage.objects.filter(id = voyage_id)
		data3        = json.loads(request.POST['data3'])
		idl 		 = json.loads(request.POST['idl'])
		veg_oil      = json.loads(request.POST['veg_oil'])
		select_view  = json.loads(request.POST['select_view'])
		if select_view==1:
			view_chp = 1
		else:
			view_chp = None
		chp_all      = models.CargoHeatingPlan.objects.filter(voyage = voyage).order_by('-update_date')
		chp_end_date = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')
		if len(chp_end_date)>0:
			chp_end_date=chp_end_date[0].chp_end_date
		else:
			chp_end_date=0

		if len(chp_all) > 0:
			update_date = chp_all[0].update_date + timedelta(days = 1)
			chp_max=chp_all[0]
		else:
			update_date = date.today()
		cursor  		   = connection.cursor()

		qty_details = models.InitialReport.objects.filter(voyage = voyage).first()
		if qty_details.quantity==None:
			return HttpResponse(json.dumps('alert'))

		get_api_chp(voyage_id,data,veg_oil,data3,idl,voyage)

		#dht_detail = models.DHT_head.objects.filter(voyage_id=voyage_id,lat=None,air_temp=None)
		#dht_detail.delete()
		for d in data:
			##########################################################################################
			voyage_id = voyage_id
			try:
				dht_ID 	  	  = models.DHT_head.objects.filter(voyage_id=voyage_id,date=d['date']).first()
				dht_ID.date   = d['date']
				dht_ID.save()
			except:
				dht           = models.DHT_head()
				dht.voyage_id = voyage_id
				dht.date      = d['date']
				dht.save()
			##########################################################################################
			glen=len(d['grade_temp'])

			for i in xrange(0,glen):
				chp = models.CargoHeatingPlan()
				#print "i yahan hain-", i
				#print chp
				chp.voyage = models.Voyage.objects.filter(id=voyage_id)[0]
				if chp.voyage > 0:
					chp.date  = d['date']
					chp.cargo = models.InitialReport.objects.filter(cargo_grade_no=i+1,voyage_id=voyage_id)[0]
					chp.update_date = date.today()

					if not (d['grade_temp'][str(i)]):
						chp.temperature = 0
					else:
						chp.temperature = float(d['grade_temp'][str(i)])
					print "ye hai styelhjbvauhsvd",d['grade_foc'][str(i)]
					if not (d['grade_foc'][str(i)]):
						chp.foc = 0
					else:
						chp.foc = d['grade_foc'][str(i)]

					if (d['CT'][str(i)]):
						#chp.condensate_temp = 0
						chp.condensate_temp = float(d['CT'][str(i)])
					else:
						#chp.condensate_temp = float(d['CT'][str(i)])
						chp.condensate_temp = 0

					if not (d['cargo_qty']):
						chp.cargo_qty = 0
					else:
						chp.cargo_qty = float(d['cargo_qty'])

					if not (d['total_hours']):
						chp.heating_hours = 0
					else:
						chp.heating_hours = (d['total_hours'])

					###############################################################################
					if not (d['sea_temp']):
						chp.sea_temp = 0
					else:
						chp.sea_temp = (d['sea_temp'])

					if not (d['air_temp']):
						chp.air_temp = 0
					else:
						chp.air_temp = (d['air_temp'])

					if not (d['wind_force']):
						chp.wind_force = 0
					else:
						chp.wind_force = (d['wind_force'])

					if not (d['wind_dir']):
						chp.wind_dir = 0
					else:
						chp.wind_dir = (d['wind_dir'])


					if not (d['rec_heating_hours']):
						chp.rec_heating_hours = None
						chp.view_part = view_chp
					else:
						chp.rec_heating_hours = (d['rec_heating_hours'])
						chp.view_part = view_chp


					if not d['heat_from']:
						chp.heat_from = 0
					else:
						chp.heat_from = d['heat_from']

					if not d['heat_to']:
						chp.heat_to = 0
					else:
						chp.heat_to = d['heat_to']

					if not d['total_fo']:
						chp.total_foc  = 0
					else:
						chp.total_foc  = d['total_fo']

					if not d['pp']:
						chp.power_pack = 0
					else:
						chp.power_pack = d['pp']

					chp.chk_veg 	= veg_oil
					chp.idl 	= idl
					chp.boiler_load = 0
					chp.boiler_eff 	= 0


					if chp_end_date:
						chp_end_date = datetime.strptime(str(chp_end_date)[0:10], "%Y-%m-%d").date()
						d['date']    = datetime.strptime(str(d['date']), "%Y-%m-%d").date()

						if d['date']>chp_end_date:
							try:
								chp_additional=models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id,date=d['date'],cargo=chp.cargo)
								if chp_additional:
									for c in chp_additional:
										models.CargoHeatingPlan.objects.filter(id=c.id).delete()
								update_date        = chp_max.update_date
								additional_fo_date = update_date + timedelta(days = 1)
								update_date        = additional_fo_date
								#print (additional_fo_date)
							except:
								pass


						else:
							update_date=update_date
					else:
						update_date=update_date

					chp.update_date=update_date
					chp.save()

					if idl==1:
						chp_date     = models.InitialReport.objects.filter(voyage = voyage_id).order_by('-chp_end_date')[0]
						chp_end_date = str(chp_date.chp_end_date)[0:20]
						latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage_id,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
						latest_date  = latest_date.update_date
						dht_details  = models.DHT_head.objects.filter(voyage_id=voyage_id,date=d['date'],idl=0).order_by('date')
						ir_details   = models.InitialReport.objects.filter(voyage_id=voyage_id).first()
						for t in dht_details:
							chp_details = models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id,date=t.date,update_date=latest_date).select_related('cargo')
							for cx in chp_details:
						 		cx.idl = t.id
								cx.save()
					else:
						pass
				try:
					Query      = "SELECT sum(foc) from hb_cargoheatingplan where voyage_id='"+voyage_id+"' and update_date='"+str(additional_fo_date)+"'"
					cursor.execute(Query)
					foc        = cursor.fetchall()
					sum_chp_fo = foc[0][0]
				except:
					pass

		for j in xrange(0,glen):
			chp=models.CargoHeatingPlan()
			ir_foc = models.InitialReport.objects.filter(voyage_id=voyage_id)[0]
			chp.voyage=models.Voyage.objects.filter(id=voyage_id)[0]
			if chp.voyage>0:
				cargo=models.InitialReport.objects.filter(cargo_grade_no=j+1,voyage_id=voyage_id)[0]

				cargo.chp_start_date=data3[j]['start']
				cargo.chp_end_date  =  data3[j]['end']

				try:
					ir_foc.additional_FO  = sum_chp_fo
				except:
					ir_foc.additional_FO  = 0
				ir_foc.save()
				cargo.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def get_api_chp(voyage_id,data,veg_oil,data3,idl,voyage):
	chp_all      = models.CargoHeatingPlan.objects.filter(voyage = voyage).order_by('-update_date')
	chp_end_date = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')
	max_voyage_id = 2745
	if voyage_id>max_voyage_id:
		if len(chp_end_date)>0:
			chp_end_date=chp_end_date[0].chp_end_date
		else:
			chp_end_date=0

		if len(chp_all) > 0:
			update_date = chp_all[0].update_date + timedelta(days = 1)
			chp_max=chp_all[0]
		else:
			update_date = date.today()
		cursor  		= connection.cursor()
		initial_report_all=models.InitialReport.objects.filter(voyage_id=voyage_id)
		heated_quantity=0
		for ir_d in initial_report_all:
			# print "asjhdyasvydyaubsda",type(ir_d.trans_temp)
			if ir_d.trans_temp!=0.0 and ir_d.trans_temp!="":
				heated_quantity+=ir_d.quantity

		for d in data:
			voyage_id = voyage_id
			try:
				dht_ID 	  	  = models.DHT_head.objects.filter(voyage_id=voyage_id,date=d['date']).first()
				dht_ID.date   = d['date']
				dht_ID.save()
			except:
				dht           = models.DHT_head()
				dht.voyage_id = voyage_id
				dht.date      = d['date']
				dht.save()
			##########################################################################################
			glen=len(d['grade_temp'])

			api_sum_qty=0
			for i in xrange(0,glen):
				chp = models.api_chp()
				chp.voyage = models.Voyage.objects.filter(id=voyage_id)[0]
				if chp.voyage > 0:

					chp.date  = d['date']
					exist_api_chp=models.api_chp.objects.filter(cargo__cargo_grade_no=i+1,voyage_id=voyage_id,date=chp.date)
					if exist_api_chp:
						exist_api_chp.delete()

					cargo = models.InitialReport.objects.filter(cargo_grade_no=i+1,voyage_id=voyage_id)[0]
					chp.cargo = cargo
					chp.update_date = date.today()

					dht_details = models.DHT_head.objects.filter(date=d['date'],voyage_id=voyage_id).first()
					# print '__________',dht_details.boiler_cargo_heating_foc,'____',d['date'],'_______',d['grade_foc'][str(i)]
					api_qty = cargo.quantity
					api_trans_temp = cargo.trans_temp

					# print '_______',api_qty
					if not (d['grade_temp'][str(i)]):

						chp.temperature = 0
					else:
						chp.temperature = float(d['grade_temp'][str(i)])

					if (d['grade_foc'][str(i)]):
						if d['total_hours'] == None or d['total_hours'] == '':
							if api_trans_temp:
								if heated_quantity!=0.0:
									# print "------------------->",heated_quantity,api_qty
									chp.foc = 	(dht_details.boiler_cargo_heating_foc/heated_quantity)*api_qty
								else:
									chp.foc =	0
							else:
								chp.foc = 0
						else:
							chp.foc = d['grade_foc'][str(i)]
					else:
						chp.foc = 0
					if (d['CT'][str(i)]):
						chp.condensate_temp = float(d['CT'][str(i)])
					else:
						chp.condensate_temp = 0

					if not (d['cargo_qty']):
						chp.cargo_qty = 0
					else:
						chp.cargo_qty = float(d['cargo_qty'])

					if not (d['total_hours']):
						chp.heating_hours = 0
					else:
						chp.heating_hours = (d['total_hours'])

					if not (d['sea_temp']):
						chp.sea_temp = 0
					else:
						chp.sea_temp = (d['sea_temp'])

					if not (d['air_temp']):
						chp.air_temp = 0
					else:
						chp.air_temp = (d['air_temp'])

					if not (d['wind_force']):
						chp.wind_force = 0
					else:
						chp.wind_force = (d['wind_force'])

					if not (d['wind_dir']):
						chp.wind_dir = 0
					else:
						chp.wind_dir = (d['wind_dir'])

					if not (d['rec_heating_hours']):
						chp.rec_heating_hours = None
					else:
						chp.rec_heating_hours = (d['rec_heating_hours'])

					if not d['heat_from']:
						chp.heat_from = 0
					else:
						chp.heat_from = d['heat_from']

					if not d['heat_to']:
						chp.heat_to = 0
					else:
						chp.heat_to = d['heat_to']

					if d['total_fo']:
						if d['total_hours'] == None or d['total_hours'] == '':
							chp.total_foc  = dht_details.boiler_cargo_heating_foc
						else:
							chp.total_foc  = d['total_fo']
					else:
						chp.total_foc  = 0


					if not d['pp']:
						chp.power_pack = 0
					else:
						chp.power_pack = d['pp']

					chp.chk_veg 	= veg_oil
					chp.idl 	= idl
					chp.boiler_load = 0
					chp.boiler_eff 	= 0



					if chp_end_date:
						chp_end_date = datetime.strptime(str(chp_end_date)[0:10], "%Y-%m-%d").date()
						d['date']    = datetime.strptime(str(d['date']), "%Y-%m-%d").date()
						if d['date']>chp_end_date:
							try:
								chp_additional=models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id,date=d['date'],cargo=chp.cargo)
								if chp_additional:
									for c in chp_additional:
										models.CargoHeatingPlan.objects.filter(id=c.id).delete()
								update_date        = chp_max.update_date
								additional_fo_date = update_date + timedelta(days = 1)
								update_date        = additional_fo_date

							except:
								pass
						else:
							update_date=update_date
					else:
						update_date = update_date
					chp.update_date = update_date
					chp.save()
	return HttpResponse(json.dumps('done'))

def update_client(request):
	if check_user_type.check_valid(request.user):
		id_client=request.GET['id']
		client=models.Client.objects.filter(id=id_client)[0]
		client.client_name=request.GET['client_name']
		client.email=request.GET['email']
		client.phone_no=request.GET['phone']
		client.active=request.GET['actives']
		print '========',request.GET['actives']
		client.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def submit_grade(request):
	if check_user_type.check_valid(request.user):
		grade 						= models.Cargo_Grade()
		grade.cargo_grade_name 		= request.GET['cargo_grade_name']
		grade.specific_gravity_text = request.GET['specific_gravity']
		grade.specific_heat_txt 	= request.GET['specific_heat']
		grade.pour_point_txt 		= request.GET['pour_point']
		grade.cloud_point_txt 		= request.GET['cloud_point']

		chk_grade = models.Cargo_Grade.objects.filter(cargo_grade_name=request.GET['cargo_grade_name']).count()
		if chk_grade>0:
			return HttpResponse(json.dumps('Already Exist...'))
		try:
			grade.api = request.GET['api']
		except:
			grade.api = None
		try:
			grade.flash_point  = request.GET['flash_point']
		except:
			grade.flash_point  = None
		try:
			grade.specific_gravity = float(request.GET['specific_gravity'])
		except:
			grade.specific_gravity = None
		try:
			grade.specific_heat = float(request.GET['specific_heat'])
		except:
			grade.specific_heat = None
		try:
			grade.pour_point = float(request.GET['pour_point'])
		except:
			grade.pour_point = None
		try:
			grade.cloud_point = float(request.GET['cloud_point'])
		except:
			grade.cloud_point = None
		try:
			grade.density = float(request.GET['dens'])
		except:
			grade.density = None
		try:
			grade.melting_point = float(request.GET['melt'])
		except:
			grade.melting_point = None
		try:
			grade.tick = float(request.GET['flag'])
		except:
			grade.tick = 0

		grade.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_grade(request):
	if check_user_type.check_valid(request.user):
		id_grade 					= request.GET['id']
		grade 						= models.Cargo_Grade.objects.filter(id = id_grade)[0]
		grade.cargo_grade_name 		= request.GET['cargo_grade_name']
		grade.specific_gravity_text = request.GET['specific_gravity']
		grade.specific_heat_txt 	= request.GET['specific_heat']
		grade.pour_point_txt 		= request.GET['pour_point']
		grade.cloud_point_txt 		= request.GET['cloud_point']
		try:
			grade.api 	 = request.GET['api']
		except:
			grade.api 	 = 0
		try:
			grade.flash_point  = request.GET['flash_point']
		except:
			grade.flash_point  = 0
		try:
			grade.specific_gravity = float(request.GET['specific_gravity'])
		except:
			grade.specific_gravity = 0
		try:
			grade.specific_heat = float(request.GET['specific_heat'])
		except:
			grade.specific_heat = 0
		try:
			grade.pour_point = float(request.GET['pour_point'])
		except:
			grade.pour_point = 0
		try:
			grade.cloud_point = float(request.GET['cloud_point'])
		except:
			grade.cloud_point = 0
		try:
			grade.density = float(request.GET['density'])
		except:
			grade.density = 0
		try:
			grade.melting_point = float(request.GET['melt'])
		except:
			grade.melting_point = 0
		try:
			grade.tick = float(request.GET['check_veg'])
		except:
			grade.tick = 0
		grade.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def submit_voyage_manager(request):
	if check_user_type.check_valid(request.user):
		client  	= models.Client.objects.filter(id=request.GET['id'])[0]
		manager 	= request.GET['vm_name']
		email 		= request.GET['e_mail']
		phone 		= request.GET['e_phone']
		chk 		= models.Voyage_Manager.objects.filter(vm_name=manager,client_id=client,email=email,phone=phone).count()
		if chk>0:
			return HttpResponse(json.dumps('Already updated'))
		else:
			vm   		= models.Voyage_Manager()
			vm.vm_name  = manager
			vm.client 	= client
			vm.email 	= email
			vm.phone 	= phone
			vm.save()
			return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_manager(request):
	if check_user_type.check_valid(request.user):
		id_manager  = request.GET['id']
		vm 			= models.Voyage_Manager.objects.filter(id=id_manager)[0]
		vm.vm_name  = request.GET['vm_name']
		vm.email    = request.GET['e_mail']
		#print '--------',request.GET['e_phone'],'=----------',request.GET['e_mail']
		try:
		 	vm.phone    = request.GET['e_phone']
		except:
		 	vm.phone    = 0
		vm.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_master(request):
	if check_user_type.check_valid(request.user):
		id_manager 	= request.GET['id']
		vm 			= models.Master.objects.filter(id=id_manager)[0]
		vm.master_name 	= request.GET['vm_name']
		vm.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def view_dsr(request):
	if check_user_type.check_valid(request.user):
		client_id        = int(request.GET['id'])
		for_start_date   = request.GET['start_date']
		for_end_date     = request.GET['end_date']
		
		try:
			shipID       = int(request.GET['ship_name'])
		except:
			shipID 		 = 0
		
		dsr_export       = json.loads(request.GET['dsr_export'])
		completed_vessel = (json.loads(request.GET['completed_vessel']))
		current_vessel   = (json.loads(request.GET['current_vessel']))
		start_date       = datetime.strptime(for_start_date, "%m/%d/%Y").strftime('%Y-%m-%d')
		end_date         = datetime.strptime(for_end_date, "%m/%d/%Y").strftime('%Y-%m-%d')
		query            = None
		#print '====',current_vessel,'=====',completed_vessel

		if completed_vessel=={}:
			com_vess = 0
		else:
			com_vess = completed_vessel

		if current_vessel=={}:
			curr_vess = 0
		else:
			curr_vess = current_vessel

		if client_id!=0 and shipID==0 and com_vess==0 and curr_vess==0:
			query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,ir.eta_discharge_port,vm.vm_name,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.nomination_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id Where vg.nomination_date between '"+str(start_date)+"' and '"+str(end_date)+"' and cl.id='"+str(client_id)+"' and vg.cancel_voyage is null order by vg.id,ir.cargo_grade_no"
			print '========1',query
		if client_id!=0 and shipID==0 and com_vess!=0 and curr_vess==0:
			query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,ir.eta_discharge_port,vm.vm_name,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.nomination_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id Where vg.max_etd_discharge between '"+str(start_date)+"' and '"+str(end_date)+"' and cl.id='"+str(client_id)+"' and vg.pv_complete_date is not null and vg.cancel_voyage is null order by vg.id,ir.cargo_grade_no"
			print '========2',query
		if client_id!=0 and shipID==0 and com_vess==0 and curr_vess!=0:
			query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,ir.eta_discharge_port,vm.vm_name,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.nomination_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id Where vg.max_etd_discharge between '"+str(start_date)+"' and '"+str(end_date)+"' and cl.id='"+str(client_id)+"' and vg.pv_complete_date is null and vg.cancel_voyage is null order by vg.id,ir.cargo_grade_no"
			print '========3',query

		if client_id!=0 and shipID!=0 and com_vess!=0 and curr_vess==0:
			query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,ir.eta_discharge_port,vm.vm_name,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.nomination_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id Where vg.max_etd_discharge between '"+str(start_date)+"' and '"+str(end_date)+"' and cl.id='"+str(client_id)+"' and vg.ship_id='"+str(shipID)+"' and vg.pv_complete_date is not null and vg.cancel_voyage is null order by vg.id,ir.cargo_grade_no"
			print '========4',query

		if client_id!=0 and shipID!=0 and com_vess==0 and curr_vess!=0:
			query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,ir.eta_discharge_port,vm.vm_name,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.nomination_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id Where vg.max_etd_discharge between '"+str(start_date)+"' and '"+str(end_date)+"' and cl.id='"+str(client_id)+"' and vg.ship_id='"+str(shipID)+"' and vg.pv_complete_date is null and vg.cancel_voyage is null order by vg.id,ir.cargo_grade_no"
			print '========5',query

		if client_id!=0 and shipID==0 and com_vess!=0 and curr_vess==0:
			query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,ir.eta_discharge_port,vm.vm_name,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.nomination_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id Where vg.max_etd_discharge between '"+str(start_date)+"' and '"+str(end_date)+"' and cl.id='"+str(client_id)+"' and vg.pv_complete_date is not null and vg.cancel_voyage is null order by vg.id,ir.cargo_grade_no"
			print '========6',query
		if client_id!=0 and shipID!=0 and com_vess==0 and curr_vess==0:
			query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,ir.eta_discharge_port,vm.vm_name,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.nomination_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id Where vg.max_etd_discharge between '"+str(start_date)+"' and '"+str(end_date)+"' and cl.id='"+str(client_id)+"' and vg.ship_id='"+str(shipID)+"' and vg.cancel_voyage is null order by vg.id,ir.cargo_grade_no"
			print '========7',query
		
		if client_id==0 and shipID==0 and com_vess==0 and curr_vess!=0:
			query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,ir.eta_discharge_port,vm.vm_name,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.nomination_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id Where vg.nomination_date between '"+str(start_date)+"' and '"+str(end_date)+"' and vg.cancel_voyage is null order by vg.id,ir.cargo_grade_no"
			print '========9',query


		cursor 		= connection.cursor()
		cursor.execute(query)
		rows   		= cursor.fetchall()
		voyages 	= []
		voyage_data = []
		x 			= 0
		s_no 		= 1
		counter     = len(rows)+1

		for row in rows:
			if row[14] not in voyages:
				voyages.append(row[14])
				voyage_data.append({})
				voyage_data[x]['client_name']			= row[2]
				voyage_data[x]['ship_name']				= row[0]
				voyage_data[x]['total_grades']			= row[3]
				voyage_data[x]['voyage_no']				= row[4]
				voyage_data[x]['id']					= row[14]
				voyage_data[x]['laden_leg_distance']	= row[16]
				voyage_data[x]['manager_name']			= row[20]
				voyage_data[x]['dht_update_date'] 		= str(row[21])
				voyage_data[x]['chp_update_date'] 		= str(row[22])
				check_dd = models.eeoi.objects.filter(voyage_id=row[14]).count()
				if check_dd>=1:
					if str(row[23]) =='PV Completed':
						voyage_data[x]['remark'] = 'Voyage Completed'
					else:
						voyage_data[x]['remark'] = 'Voyage Completed'
				else:
					voyage_data[x]['remark'] = 'Running'#str(row[23])
				#print '--------',row[0],'=====',row[4]

				try:
					voyage_data[x]['nomination_date'] = str(row[24])
				except:
					voyage_data[x]['nomination_date'] = ""


				act_foc_details  = models.DHT_head.objects.filter(voyage_id=row[14]).exclude(idl=None)
				f=0
				for fc in act_foc_details:
					f+=fc.boiler_cargo_heating_foc
				act_foc = f
				try:
					voyage_data[x]['foc_total_actual'] = round(act_foc,1)
				except:
					voyage_data[x]['foc_total_actual'] = ''

				try:
					chp_date     = models.InitialReport.objects.filter(voyage = row[14]).order_by('-chp_end_date')[0]
					chp_end_date = str(chp_date.chp_end_date)[0:20]
				except:
					chp_end_date = ""

				try:
					dhtdet = models.DHT_head.objects.filter(voyage_id=row[14]).exclude(idl=None)
					for xx in dhtdet:
						large_date = xx.date
					dht_date = large_date
					upto_date  	 = models.CargoHeatingPlan.objects.filter(voyage = row[14],date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
					highest_date = upto_date.update_date
					foc_details  = models.CargoHeatingPlan.objects.filter(update_date=highest_date,voyage_id=row[14])
					sum_foc=0
					for f in foc_details:
						sum_foc+=f.foc
					sum_of_foc = sum_foc
				except:
					sum_of_foc = 0

				try:
					voyage_data[x]['foc_total_proj'] = round(sum_of_foc,1)
				except:
					voyage_data[x]['foc_total_proj'] = ''
				voyage_data[x]['voyage_id'] 		= row[14]
				voyage_data[x]['s_no'] 		        = s_no
				voyage_data[x]['grade_data']        = []
				x+=1
				s_no+=1

			gl = len(voyage_data[x-1]['grade_data'])
			try:
				c = models.eeoi.objects.filter(voyage_id=row[19]).aggregate(Avg('no_of_day'))
			except:
				pass

			voyage_data[x-1]['grade_data'].append({})

			try:
				voyage_data[x-1]['grade_data'][gl]['cargo_grade_name']	= row[5]
			except:
				voyage_data[x-1]['grade_data'][gl]['cargo_grade_name']	= ""
			voyage_data[x-1]['grade_data'][gl]['loading_port']			= row[6]
			try:
				voyage_data[x-1]['grade_data'][gl]['etd_load_port']		= str(row[7])
			except:
				voyage_data[x-1]['grade_data'][gl]['etd_load_port']		= ''

			voyage_data[x-1]['grade_data'][gl]['discharging_port']		= row[8]
			voyage_data[x-1]['grade_data'][gl]['etd_discharge_port']	= str(row[9])
			voyage_data[x-1]['grade_data'][gl]['quantity']				= row[10]
			voyage_data[x-1]['grade_data'][gl]['load_temp']				= row[11]
			voyage_data[x-1]['grade_data'][gl]['trans_temp']			= row[12]
			voyage_data[x-1]['grade_data'][gl]['discharge_temp']		= row[13]
			voyage_data[x-1]['grade_data'][gl]['voyage_id'] 			= row[14]
			voyage_data[x-1]['grade_data'][gl]['cargo_grade_no']   		= row[15]
			voyage_data[x-1]['grade_data'][gl]['eta_discharge_port']	= str(row[19])

		#print '=================...',dsr_export
		if dsr_export==1:
			dsr_writeintoxl(voyage_data,"1","DSR",start_date,end_date,client_id)
		else:
			print ''

		context={
			'voyage_data':voyage_data
		}
		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')

def dsr_writeintoxl(voyage_data,flag,tag,start_date,end_date,client_id):
	if flag!='2':
		i = 4
	else:
		i = 3
	j = 1
	#print '=========',tag
	select_dir  = os.path.dirname(__file__)
	if flag=="1":
		if tag=="ASR":
			excel_file = '/static/view_asr.xlsx'
			file_name  = 'view_asr.xlsx'
		else:
			excel_file = '/static/view_dsr.xlsx'
			file_name  = 'view_dsr.xlsx'
	elif flag=="2":
		excel_file = '/static/asr.xlsx'
		file_name  = 'asr.xlsx'
		#get_export_concise(voyage_data,flag)

	srcfile     = str(select_dir)+str(excel_file)
	dstroot     = str(select_dir)+'/'+str(file_name)
	copyfile(srcfile,dstroot)
	my_dir 	    = os.path.dirname(__file__)
	location    = (my_dir+'/'+str(file_name))
	wb 	   	    = load_workbook(my_dir+'/'+str(file_name))
	ws     	    = wb.get_sheet_by_name("ASR")
	thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style    = Style(font=Font(name='Console', size=10, bold=False),border=thin_border)
	for m in voyage_data:
		thin_border                 	  = Border(left=Side(style='thin',color='a4a2a2'),right=Side(style='thin',color='a4a2a2'),top=Side(style='thin',color='a4a2a2'),bottom=Side(style='thin',color='a4a2a2'))
		my_style 				    	  = Style(font=Font(name='Console', size=10, bold=False),border=thin_border,alignment=Alignment(vertical='center',horizontal='center'))
		ws.cell('A'+str(i)).value   	  = j
		ws.cell('A'+str(i)).style   	  = my_style


		ws.cell('B'+str(i)).value   	  = m['client_name']
		ws.cell('B'+str(i)).style   	  = my_style
		ws.cell('C'+str(i)).value   	  = m['ship_name']
		ws.cell('C'+str(i)).style   	  = my_style
		ws.cell('D'+str(i)).value   	  = m['voyage_no']
		ws.cell('D'+str(i)).style   	  = my_style
		ws.cell('E'+str(i)).value   	  = m['manager_name']
		ws.cell('E'+str(i)).style   	  = my_style
		ws.cell('O'+str(i)).value   	  = m['foc_total_actual']
		ws.cell('O'+str(i)).style   	  = my_style
		ws.cell('P'+str(i)).value   	  = m['foc_total_proj']
		ws.cell('P'+str(i)).style   	  = my_style
		ws.cell('I'+str(i)).number_format = '0.0'
		ws.cell('J'+str(i)).number_format = '0.0'

		for g in voyage_data[j-1]['grade_data']:
			thin_border               = Border(left=Side(style='thin',color='a4a2a2'),right=Side(style='thin',color='a4a2a2'),top=Side(style='thin',color='a4a2a2'),bottom=Side(style='thin',color='a4a2a2'))
			my_style 				  = Style(font=Font(name='Console', size=10, bold=False),border=thin_border,alignment=Alignment(vertical='center',horizontal='center'))
			###################################-Border-##########################################
			ws.cell('A'+str(i)).style = my_style
			ws.cell('B'+str(i)).style = my_style
			ws.cell('C'+str(i)).style = my_style
			ws.cell('D'+str(i)).style = my_style
			ws.cell('E'+str(i)).style = my_style
			ws.cell('O'+str(i)).style = my_style
			ws.cell('P'+str(i)).style = my_style
			ws.cell('L'+str(i)).style = my_style
			ws.cell('M'+str(i)).style = my_style
			ws.cell('R'+str(i)).style = my_style
			ws.cell('Q'+str(i)).style = my_style
			ws.cell('S'+str(i)).style = my_style
			i+=1
		j+=1
	# if m['client_name']=='Shell NWE':
	# 	qury     = "SELECT sh.ship_name from hb_voyage vg,hb_ship sh, hb_client cl,hb_pool pl where (vg.ship_id=sh.id) and (pl.client_id=cl.id) and (pl.id=sh.pool_id) and cl.id='"+str(client_id)+"' and vg.max_etd_discharge>='"+str(start_date)+"' and vg.max_etd_discharge<='"+str(end_date)+"' group by sh.ship_name;"
	# 	cursor 	 = connection.cursor()
	# 	cursor.execute(qury)
	# 	shrt_det = cursor.fetchall()
	# 	shg =[]
	# 	for c in shrt_det:
	# 		ship_name = c[0]
	# 		vg = models.Voyage.objects.filter(ship__ship_name=ship_name,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,ship__pool__client_id=34)
	# 		for e in vg:
	# 			print '=========',e.voyage_no

	wb.save(my_dir+'/'+str(file_name))
	return

def download_dsr(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= (my_dir+'/view_dsr.xlsx')
	filename 	   					= my_dir+'/view_dsr.xlsx' # Select your file here.
	download_name  					= "View DSR.xlsx"
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response



def view_asr(request):
	if check_user_type.check_valid(request.user):
		if 'id' in request.GET:
			client_id = int(request.GET['id'])
			today = request.GET['today']
			cons  	  = request.GET['cons_cal']
			export 	  = request.GET['asr_export']
			#print 'Today::::::::::',today
			query = None

			if client_id == 0:
				query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,ir.etb_load_port,ir.eta_discharge_port,ir.blue_date,ir.etd_load_port,ir.discharge_temp,ir.current_temp_actual,ir.current_temp_proj,vg.foc_total_actual,vg.foc_total_proj,cg.cargo_grade_name,ir.loading_port as load_port,ir.discharging_port as discharge_port,vg.voyage_no,vg.total_grades,vm.vm_name, ir.etd_discharge_port,cg.cargo_grade_name,ir.voyage_id,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.id,vg.con_cal,ir.ir_transit_temp_lb, vg.edit_tasks, ir.chp_end_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id  join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id where (vg.cancel_voyage is null) and vg.pv_complete_date is null and vg.pv_status is null"
				#print query
			else:
				query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,ir.etb_load_port,ir.eta_discharge_port,ir.blue_date,ir.etd_load_port,ir.discharge_temp,ir.current_temp_actual,ir.current_temp_proj,vg.foc_total_actual,vg.foc_total_proj,cg.cargo_grade_name,ir.loading_port as load_port,ir.discharging_port as discharge_port,vg.voyage_no,vg.total_grades,vm.vm_name, ir.etd_discharge_port,cg.cargo_grade_name,ir.voyage_id,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.id,vg.con_cal,ir.ir_transit_temp_lb, vg.edit_tasks, ir.chp_end_date from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id  join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id where (vg.cancel_voyage is null) and vg.pv_complete_date is null and pl.client_id = '%s'" %  client_id

			
			cursor = connection.cursor()
			cursor.execute(query)
			rows = cursor.fetchall()
			voyages = []
			voyage_data = []

			x = 0
			s_no =1
			for row in rows:
				if (client_id==0 or row[1] == client_id):
					if row[0] not in voyages:
						voyages.append(str(row[0]))
						voyage_data.append({})
						voyage_data[x]['ship_name'] = row[0]
						try:
							voyage_data[x]['manager_name'] = row[17]
						except:
							voyage_data[x]['manager_name'] = ''
						voyage_data[x]['voyage_no'] = row[15]
						voyage_data[x]['total_grades'] = row[16]

						act_foc_details  = models.DHT_head.objects.filter(voyage_id=row[20]).exclude(idl=None)
						
						f=0
						for fc in act_foc_details:
							f+=fc.boiler_cargo_heating_foc
							#print '--------',fc.date,'---',fc.voyage_id
						act_foc = f
						try:
							voyage_data[x]['foc_total_actual'] = round(act_foc,1)
						except:
							voyage_data[x]['foc_total_actual'] = ''

						chp_date     	 = models.InitialReport.objects.filter(voyage = row[20]).order_by('-chp_end_date')[0]
						chp_end_date 	 = str(chp_date.chp_end_date)[0:20]
						try:
							dhtdet = models.DHT_head.objects.filter(voyage_id=row[20]).exclude(idl=None).order_by('date')
							for xx in dhtdet:
								large_date = xx.date
							dht_date = large_date								
							#print '-----',dht_date,'---',row[20]						
							upto_date  	 = models.CargoHeatingPlan.objects.filter(voyage = row[20],date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
							highest_date = upto_date.update_date
							last_chp_date =  upto_date.date
							foc_details  = models.CargoHeatingPlan.objects.filter(update_date=highest_date, date__lte=dht_date, voyage_id=row[20])
							# qryt 		 = "SELECT sum(foc) FROM hb_cargoheatingplan where voyage_id='"+str(row[20])+"' and update_date='"+str(highest_date)+"' and date<='"+str(dht_date)+"'"
							# cursor 	 = connection.cursor()
							# cursor.execute(qryt)
							# foc_details 	= cursor.fetchall()
							curr_dte 			= models.DHT_head.objects.filter(voyage_id=row[20]).exclude(idl=None).order_by('-date').first()
							current_dht_cons  	= models.DHT_head.objects.filter(voyage_id=row[20], date=dht_date).first()			
							current_chp_cons  	= models.CargoHeatingPlan.objects.filter(update_date=highest_date, date=dht_date, voyage_id=row[20]).first()
							_chp_cons  			= models.CargoHeatingPlan.objects.filter(voyage = row[20],date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
							#print '---------->>>',_chp_cons.date,'---',_chp_cons.voyage_id

							sum_foc      = 0
							sum_of_foc   = 0
							for f in foc_details:
								
								sum_foc+=f.foc
							sum_of_foc = sum_foc
						except:
							sum_of_foc = 0

						try:
							voyage_data[x]['foc_total_proj'] = round(sum_of_foc,1)
						except:
							voyage_data[x]['foc_total_proj'] = ''

						voyage_data[x]['client_name'] = row[2]
						voyage_data[x]['dht_update_date'] = str(row[21])
						voyage_data[x]['chp_update_date'] = str(row[21])
						
						try:
							voyage_data[x]['current_dht_foc'] = curr_dte.boiler_cargo_heating_foc#current_dht_cons.boiler_cargo_heating_foc
						except:
							voyage_data[x]['current_dht_foc'] = 0.0
						
						try:
							voyage_data[x]['current_chp_foc'] = current_chp_cons.foc
						except:
							voyage_data[x]['current_chp_foc'] = 0.0
						

						voyage_data[x]['last_dht_update'] 	= str(row[21])
						#voyage_data[x]['last_chp_date'] 	= str(last_chp_date)
						

						
						

						try:
							voyage_data[x]['remark'] = current_dht_cons.remark
						except:
							voyage_data[x]['remark'] = ''

						voyage_data[x]['id'] 		 = str(row[24])
						# voyage_data[x]['con_cal'] = str(row[25])
						voyage_data[x]['edit_tasks'] = str(row[27])
						voyage_data[x]['s_no'] 		 = s_no
						voyage_data[x]['grade_data'] = []

						#######################################-=CONS Calculator=-######################################################################################################################################################################################
						voyage_id = row[20]
						if cons=='1':
							#Qry_MAX   		= "SELECT MAX(date) FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' and lat is not null"
							Qry_MAX			= "SELECT MAX(dh.date) FROM hb_dht_head dh,hb_dht_tank_wise dt WHERE dh.voyage_id='"+str(voyage_id)+"' and (dh.id=dt.dht_head_id) and (dt.rt_top<>'' or dt.rt_middle<>'' or dt.rt_bottom<>'' or dt.mn_top<>'' or dt.mn_middle<>'' or dt.mn_bottom<>'') and dh.idl is not null"
							cursor 	  		= connection.cursor()
							cursor.execute(Qry_MAX)
							MAX 	  		= cursor.fetchall()
							max_date  		= MAX[0][0]
							try:
								diff_prev_date  = max_date - timedelta(days = 1)
							except:
								pass
							#print '================',max_date
							#print '================',diff_prev_date
							total     = 0
							Qry       = "SELECT count(voyage_id) FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date>'"+str(max_date)+"' order by cargo_id"
							cursor 	  = connection.cursor()
							cursor.execute(Qry)
							totchp    = cursor.fetchall()
							loop      = totchp[0][0]
							#print '=========',loop
							# ##############for Current Temp of CHP####################
							QryCur    = "SELECT temperature,total_foc,date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date>'"+str(max_date)+"' group by date"
							cursor 	  = connection.cursor()
							cursor.execute(QryCur)
							curTemp   = cursor.fetchall()
							# ##############for Previous Temp of CHP#################
							QryPrev   = "SELECT temperature,total_foc,date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date>'"+str(diff_prev_date)+"' group by date"
							cursor 	  = connection.cursor()
							cursor.execute(QryPrev)
							preTemp   = cursor.fetchall()
							############for counting grade wise#######################
							voyage 	  = models.Voyage.objects.filter(id=voyage_id)[0]
							gradet    = voyage.total_grades
							sum_raise = 0
							sum_grade = 0
							main_temp = 0
							for j in range(0,loop):
								try:
									raise_temp = (curTemp[j][0]-preTemp[j][0])
									#print '===========',raise_temp
									if raise_temp>0:
										raise_tmp = raise_temp
										#print '=========',raise_tmp
										totalfoc  = curTemp[j][1] #for getting CHP temp in which its raise is high
										#print '========',totalfoc
										sum_raise +=raise_tmp
										#print 'sum________--',sum_raise
										FO_deg    = (curTemp[j][1]/raise_tmp)
										#print '=======',FO_deg
										sum_grade +=curTemp[j][1]	#74.5
										#print '=====',sum_grade
									else:
										raise_tmp = 0
										if raise_temp==0:
											maint_temp = curTemp[j][1]
											main_temp+=maint_temp
											#print '=====',maint_temp
								except:
									raise_temp = 0
							try:
								Qry_max_date 	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date')[0]
							except:
								pass
							try:
								max_update_date = Qry_max_date.update_date
							except:
								pass
							count_for_chp  	 = models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date').count()
							try:
								Qry_max_date = models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date')[0]
							except:
								pass
							try:
								max_update_date = Qry_max_date.update_date
							except:
								pass
							count_for_chp  	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date').count()
							try:
								QryMAX 		= "SELECT total_foc FROM hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(max_update_date)+"' and date>='"+str(max_date)+"'"
							except:
								pass
							cursor 	  		= connection.cursor()
							try:
								cursor.execute(QryMAX)
							except:
								pass
							try:
								heating_foc		= cursor.fetchall()
							except:
								pass
							sum_overall     = 0
							sum_chp_foc     = 0
							sum_raise_tmp   = 0
							sum_other_tmp   = 0

							for i in reversed(range(0,count_for_chp)):
								try:
									raise_temp = (curTemp[i][0]-preTemp[i][0])
									if raise_temp>0:
										raise_tmp = raise_temp
										sum_raise_tmp +=raise_tmp
										chp_foc   = curTemp[i][1]
										sum_chp_foc += chp_foc
										overalli   = (chp_foc/raise_tmp)
										#print '===',raise_tmp
										sum_overall+=overall
								except:
									raise_temp = 0
							try:
								first = overalli
								#print '===',first
							except:
								first = 0

							for c in range(0,count_for_chp):
								try:
									raise_temp = (curTemp[c][0]-preTemp[c][0])
									if raise_temp>0:
										raise_tmp = raise_temp
										#print '****',raise_tmp
										sum_raise_tmp+=raise_tmp
										chp_foc   = curTemp[c][1]
										sum_chp_foc += chp_foc
										overall   = (chp_foc/raise_tmp)
										#print '=====',overall
										sum_overall +=overall
									else:
										other_neg_raise = curTemp[c][1]
										#print '=========',other_neg_raise
										sum_other_tmp+=other_neg_raise
										#print '======',sum_other_tmp
								except:
									raise_temp = 0

							total_other_tmp = (sum_other_tmp)
							total_overall 	= (sum_overall)
							total_chp_foc   = (sum_chp_foc)
							total_raise_tmp = (sum_raise_tmp)
							try:
								factor 		= (total_chp_foc/total_raise_tmp)
								#print '=====',factor
							except:
								factor 		= 0
							#print '==========',factor 6.83486238532
							#print '======',total_chp_foc
							try:
								DHT_prev_ID     = models.DHT_head.objects.filter(voyage_id=voyage_id,date=diff_prev_date)[0]
								tank_wise  	   	= models.DHT_tank_wise.objects.filter(dht_head_id=DHT_prev_ID)
								tank_wise_temp  = find_manual_temp(tank_wise, dht_head.voyage.total_grades)
							except:
								DHT_prev_ID 	= 0
								tank_wise 		= 0
								tank_wise_temp  = 0

							voyage 		  	= models.Voyage.objects.filter(id=voyage_id)[0]
							gd      	   	= voyage.total_grades
							Cunt 		  	= models.DHT_head.objects.filter(voyage_id=voyage_id).exclude(lat=0).count()

							for g in range(0,gd):
								try:
									DHT_Curr_ID     = models.DHT_head.objects.filter(voyage_id=voyage_id,date=max_date)[0]
								except:
									pass
								tank_curr_wise	= models.DHT_tank_wise.objects.filter(dht_head_id=DHT_Curr_ID)
								curr_wise_temp  = find_manual_temp(tank_curr_wise, voyage.total_grades)
								current_temp  	= curr_wise_temp[g]['avg_temp']
								try:
									prev_act_temp 	= tank_wise_temp[g]['avg_temp']
									#print '===',prev_act_temp
									raise_temp    	= (current_temp-prev_act_temp)
									#print '=====',raise_temp
								except:
									prev_act_temp   = 0
									raise_temp      = 0
								#print '====',raise_temp

							Qry_Dht   		= "SELECT boiler_cargo_heating_foc,voyage_id FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' and date='"+str(max_date)+"'"
							cursor 	  		= connection.cursor()
							cursor.execute(Qry_Dht)
							bc_heat   		= cursor.fetchall()

							Qry_DT   		= "SELECT count(date) FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"'"
							cursor 	  		= connection.cursor()
							cursor.execute(Qry_DT)
							Count_DHT  		= cursor.fetchall()
							COUNTDHT 		= Count_DHT[0][0]
							QryBC   		= "SELECT boiler_cargo_heating_foc,voyage_id,date FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' and date<'"+str(max_date)+"' and boiler_cargo_heating_foc<>''"
							cursor 	  		= connection.cursor()
							cursor.execute(QryBC)
							BcHeat   		= cursor.fetchall()
							try:
								foc_DHT  = bc_heat[0][0]
								#print '========',foc_DHT
								if foc_DHT==0:
									for v in range(0,COUNTDHT):
										bc_heating = BcHeat[v][0]
										#print '===',bc_heating
							except:
								foc_DHT  = 0

							if foc_DHT==0:
								try:
									prev_bc_heating = bc_heating
								except:
									prev_bc_heating = 0
									#print 'Prev heating',prev_bc_heating
							else:
								prev_bc_heating = foc_DHT
								#print 'Next heating',prev_bc_heating
							try:
								factor_DHT_CHP 			= (prev_bc_heating/raise_temp)
								factor_between_DHT_CHP 	= (factor_DHT_CHP/factor)
							except:
								factor_DHT_CHP 			= 0
								factor_between_DHT_CHP 	= 0
							#print '===',factor_between_DHT_CHP
							Qry_MAX_Next  	= "SELECT MAX(dh.date) FROM hb_dht_head dh,hb_dht_tank_wise dt WHERE dh.voyage_id='"+str(voyage_id)+"' and (dh.id=dt.dht_head_id) and (dt.rt_top<>'' or dt.rt_middle<>'' or dt.rt_bottom<>'' or dt.mn_top<>'' or dt.mn_middle<>'' or dt.mn_bottom<>'')"
							cursor 	  		= connection.cursor()
							cursor.execute(Qry_MAX_Next)
							Next_MAX 	  	= cursor.fetchall()
							Next_max_date  	= Next_MAX[0][0]
							try:
								diff_next_date  = Next_max_date + timedelta(days=1)
							except:
								pass
							#print '====',diff_next_date
							#yunt = models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).count()

							try:
								Qry_max_date 	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date')[0]
							except:
								pass
							try:
								max_update_date = Qry_max_date.update_date
							except:
								pass
							count_for_chp  	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date').count()
							try:
								QryMAX 			= "SELECT total_foc FROM hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(max_update_date)+"' and date>='"+str(max_date)+"'"
							except:
								pass
							cursor 	  		= connection.cursor()
							try:
								cursor.execute(QryMAX)
							except:
								pass
							try:
								heating_foc		= cursor.fetchall()
							except:
								pass
							sum_bc_heating  = 0
							sum_diff_temp 	= 0
							QryCurNext		= "SELECT temperature,total_foc,date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date>'"+str(max_date)+"' group by date"
							cursor 	  		= connection.cursor()
							cursor.execute(QryCurNext)
							curTempNext		= cursor.fetchall()
							for g in range(0,gd):
								try:
									DHT_Curr_ID = models.DHT_head.objects.filter(voyage_id=voyage_id,date=max_date)[0]
									#print '======',DHT_Curr_ID
								except:
									pass
								tank_curr_wise	= models.DHT_tank_wise.objects.filter(dht_head_id=DHT_Curr_ID)
								curr_wise_temp  = find_manual_temp(tank_curr_wise, voyage.total_grades)
								current_temp  	= curr_wise_temp[g]['avg_temp']
								try:
									prev_act_temp 	= tank_wise_temp[g]['avg_temp']
								except:
									prev_act_temp   = 0

								try:
									CHP_next_temp   = curTempNext[g][0]
								except:
									CHP_next_temp   = 0
								raise_temp    	= (current_temp-prev_act_temp)
								diff_next_temp  = (CHP_next_temp-current_temp)
								if diff_next_temp>0:
									diff_next_temp = diff_next_temp
									sum_diff_temp +=diff_next_temp
								else:
									diff_next_temp = 0
								try:
									raise_factor    = (prev_bc_heating/raise_temp)
									#print '=====',raise_factor
								except:
									raise_factor    = 0
								#print '===',diff_next_temp #===0.686344272831
							#print '===',sum_diff_temp
							try:
								Qry_max_date 	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date')[0]
							except:
								pass
							try:
								max_update_date = Qry_max_date.update_date
							except:
								pass
							count_for_chp  	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date').count()
							try:
								Qry_max_date 	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date')[0]
							except:
								pass
							try:
								max_update_date = Qry_max_date.update_date
							except:
								pass
							count_for_chp  	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date').count()
							try:
								QryMAX 			= "SELECT total_foc FROM hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(max_update_date)+"' and date>='"+str(max_date)+"'"
							except:
								pass
							cursor 	  		= connection.cursor()
							try:
								cursor.execute(QryMAX)
							except:
								pass
							try:
								heating_foc	 	= cursor.fetchall()
							except:
								pass
							sum_overall     = 0
							sum_chp_foc     = 0
							sum_raise_tmp   = 0
							sum_net_res     = 0
							for c in range(0,count_for_chp):
								try:
									raise_temp = (curTemp[c][0]-preTemp[c][0])
									if raise_temp>0:
										raise_tmp = raise_temp
										sum_raise_tmp +=raise_tmp
										chp_foc   = curTemp[c][1]
										sum_chp_foc += chp_foc
										overall   = (chp_foc/raise_tmp)
										net_res   = (overall*raise_tmp*factor_between_DHT_CHP)
										#print '=====',net_res
										sum_net_res +=net_res
										#print sum_net_res
										sum_overall +=overall
								except:
									raise_temp = 0

							sum_of_over_net_result = sum_net_res
							first_factor = (first*diff_next_temp*factor_between_DHT_CHP)
							#print '======',diff_next_temp
							#voyage_data[x]['remark'] = str(row[23])
							# if str(row[23])!="Req. CHP":

							st = (sum_overall+raise_factor+total_other_tmp)
							#print '====',st
							###################################################################################################################################################
							QryHg 			= "SELECT sum(boiler_cargo_heating_foc) FROM hb_dht_head where voyage_id='"+str(voyage_id)+"' and date<='"+str(max_date)+"'"
							cursor 	  		= connection.cursor()
							cursor.execute(QryHg)
							sum_foc		    = cursor.fetchall()
							sum_heating_foc = sum_foc[0][0]
							####################################################################################################################################################
							try:
								con_cal 	= (st+sum_of_over_net_result+first_factor+sum_heating_foc)
							except:
								pass

							voyage_data[x]['con_cal'] = con_cal
						else:
							voyage_data[x]['con_cal'] = 0.0
						x += 1
						s_no+=1

					gl = len(voyage_data[x-1]['grade_data'])
					#print gl
					# print "l = %d, gl = %d" % (l, gl)
					voyage_data[x-1]['grade_data'].append({})
					voyage_data[x-1]['grade_data'][gl]['cargo_grade_name'] = row[12]
					port_name = row[13]
					if port_name==None:
						voyage_data[x-1]['grade_data'][gl]['load_port_name'] = ''
					else:
						voyage_data[x-1]['grade_data'][gl]['load_port_name'] = row[13]

					voyage_data[x-1]['grade_data'][gl]['load_port_etb'] = str(row[3])
					voyage_data[x-1]['grade_data'][gl]['load_port_etd'] = str(row[6])
					voyage_data[x-1]['grade_data'][gl]['discharge_port_name'] = row[14]
					voyage_data[x-1]['grade_data'][gl]['discharge_port_eta'] = str(row[4])
					voyage_data[x-1]['grade_data'][gl]['discharge_port_etd'] = str(row[18])
					temp_actual = row[8]
					if temp_actual==None:
						voyage_data[x-1]['grade_data'][gl]['temp_actual'] = 0
					else:
						voyage_data[x-1]['grade_data'][gl]['temp_actual'] = row[8]
					voyage_data[x-1]['grade_data'][gl]['blue_date'] = str(row[5])
					voyage_data[x-1]['grade_data'][gl]['chp_end_date'] = str(row[28])
					#print 'blue_date::::::::::::',str(row[5])
					# if row[9]:
					# 	a=row[9]
					# 	temp =round(a,2)
					try:
						max_dht_date_list = models.DHT_head.objects.filter(voyage_id=row[20]).exclude(idl=None).order_by('-date').first()
						dht_date_key      = max_dht_date_list.date
						chp_date          = models.InitialReport.objects.filter(voyage = row[20]).order_by('-chp_end_date')[0]
						chp_end_date      = str(chp_date.chp_end_date)[0:20]
						latest_date       = models.CargoHeatingPlan.objects.filter(voyage = row[20],date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
						latest_date       = latest_date.update_date
						sum_chp           = models.CargoHeatingPlan.objects.filter(voyage = row[20],update_date=latest_date,date=dht_date_key)
						temp_projs        = sum_chp[gl].temperature
					except:
						temp_projs        = row[26]

					#temp_projs= row[9]
					if temp_projs==None:
						voyage_data[x-1]['grade_data'][gl]['temp_proj'] = row[26]
					else:
						voyage_data[x-1]['grade_data'][gl]['temp_proj'] = temp_projs

					disch_temp  = row[7]
					if disch_temp!=None:
						voyage_data[x-1]['grade_data'][gl]['discharge_temp'] = disch_temp
					else:
						voyage_data[x-1]['grade_data'][gl]['discharge_temp'] = ''

					voyage_data[x-1]['grade_data'][gl]['voyage_id'] = row[20]
					#/hb/view_hla/?voy_id="+
				if export=="0":
					asr_writeintoxl(voyage_data,"1")
				elif export=="2":
					asr_writeintoxl(voyage_data,"2")
				else:
					pass
			context = {
				'voyage_data' : voyage_data
			}

		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')



import os
from shutil import copyfile
from datetime import datetime
from openpyxl import load_workbook
from openpyxl.styles import Border, Side, Font, Alignment
from openpyxl.utils import get_column_letter

def asr_writeintoxl(voyage_data, flag):
    if flag != '2':
        start_row = 4
    else:
        start_row = 3

    current_row = start_row
    j = 1

    select_dir = os.path.dirname(__file__)
    if flag == "1":
        excel_file = '/static/view_asr.xlsx'
        file_name = 'view_asr.xlsx'
    elif flag == "2":
        excel_file = '/static/view_asr.xlsx'
        file_name = 'asr.xlsx'
    else:
        excel_file = '/static/view_asr.xlsx'
        file_name = 'view_asr.xlsx'

    srcfile = str(select_dir) + str(excel_file)
    dstroot = str(select_dir) + '/' + str(file_name)
    copyfile(srcfile, dstroot)

    my_dir = os.path.dirname(__file__)
    wb = load_workbook(my_dir + '/' + str(file_name))
    ws = wb.get_sheet_by_name("ASR")

    thin_border = Border(
        left=Side(style='thin', color='000000'),
        right=Side(style='thin', color='000000'),
        top=Side(style='thin', color='000000'),
        bottom=Side(style='thin', color='000000')
    )
    font_style = Font(name='Calibri', size=10)
    alignment_center = Alignment(vertical='center', horizontal='center', indent=1)
    alignment_wrap = Alignment(wrap_text=True, vertical='top', horizontal='left')

    def set_cell_style(cell, wrap=False):
        cell.font = font_style
        cell.border = thin_border
        if wrap:
            cell.alignment = alignment_wrap
        else:
            cell.alignment = alignment_center

    def format_date(val):
        if not val:
            return ''
        try:
            if isinstance(val, basestring):
                s = val.strip()
                if len(s) >= 19:
                    s = s[:19]
                    for fmt in ('%Y-%m-%d %H:%M:%S', '%d-%m-%Y %H:%M:%S', '%d/%m/%Y %H:%M:%S'):
                        try:
                            d = datetime.strptime(s, fmt)
                            return d.strftime('%d/%b %Y')
                        except:
                            pass
                s10 = s[:10]
                for fmt in ('%Y-%m-%d', '%d-%m-%Y', '%d/%m/%Y', '%Y/%m/%d'):
                    try:
                        d = datetime.strptime(s10, fmt)
                        return d.strftime('%d/%b %Y')
                    except:
                        pass
                return s
            else:
                return val.strftime('%d/%b %Y')
        except:
            return str(val)

    def merge_and_write(col_num, value, wrap=False):
        grade_count = len(m.get('grade_data', [])) or 1
        top_cell = ws.cell(row=current_row, column=col_num)
        if grade_count > 1:
            ws.merge_cells(start_row=current_row, start_column=col_num,
                           end_row=current_row + grade_count - 1, end_column=col_num)
        top_cell.value = value
        set_cell_style(top_cell, wrap=wrap)
        for r in range(current_row, current_row + grade_count):
            set_cell_style(ws.cell(row=r, column=col_num), wrap=wrap)

    for m in voyage_data:
        grade_count = len(m.get('grade_data', [])) or 1

        if flag != "2":
            merge_and_write(1, j)
            merge_and_write(2, m.get('client_name', ''))
            merge_and_write(3, m.get('ship_name', ''))
            merge_and_write(4, m.get('voyage_no', ''))
            merge_and_write(5, m.get('manager_name', ''))
            merge_and_write(15, m.get('current_dht_foc', ''))
            merge_and_write(16, m.get('current_chp_foc', ''))
            merge_and_write(17, m.get('foc_total_actual', ''))
            merge_and_write(18, m.get('foc_total_proj', ''))
            merge_and_write(19, format_date(m.get('last_dht_update', '')))
            merge_and_write(20, m.get('remark', ''), wrap=True)  # 👈 Word wrap enabled
        else:
            merge_and_write(1, j)
            merge_and_write(2, m.get('ship_name', ''))
            merge_and_write(3, m.get('voyage_no', ''))
            merge_and_write(9, m.get('foc_total_actual', ''))
            merge_and_write(10, m.get('foc_total_proj', ''))

        for g in m.get('grade_data', []) or [{}]:
            row = current_row
            if flag != "2":
                ws.cell(row=row, column=6).value = g.get('cargo_grade_name', '')
                ws.cell(row=row, column=7).value = g.get('load_port_name', '')
                ws.cell(row=row, column=8).value = format_date(g.get('load_port_etd', ''))
                ws.cell(row=row, column=9).value = g.get('discharge_port_name', '')
                ws.cell(row=row, column=10).value = format_date(g.get('discharge_port_eta', ''))
                ws.cell(row=row, column=11).value = format_date(g.get('discharge_port_etd', ''))
                ws.cell(row=row, column=12).value = g.get('temp_actual', '')
                ws.cell(row=row, column=13).value = g.get('temp_proj', '')
                ws.cell(row=row, column=14).value = g.get('discharge_temp', '')
                ws.cell(row=row, column=21).value =  format_date(g.get('chp_end_date', ''))
            else:
                ws.cell(row=row, column=4).value = g.get('cargo_grade_name', '')
                ws.cell(row=row, column=5).value = g.get('discharge_port_name', '')
                ws.cell(row=row, column=6).value = format_date(g.get('discharge_port_eta', ''))
                ws.cell(row=row, column=7).value = g.get('temp_actual', '')
                ws.cell(row=row, column=8).value = g.get('temp_proj', '')

            for col in range(1, 22):
                wrap = (col == 20)
                set_cell_style(ws.cell(row=row, column=col), wrap=wrap)
            current_row += 1

        j += 1

    # Set column width manually for remark column (column 20)
    ws.column_dimensions[get_column_letter(20)].width = 40

    wb.save(my_dir + '/' + file_name)
    return




def download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes


	my_dir 	= os.path.dirname(__file__)
	try:
		flag = int(json.loads(request.GET['flag']))
	except:
		flag = ''

	if flag==2:
		dir_name  = (my_dir+'/asr.xlsx')
		file_name = 'asr.xlsx'
	else:
		dir_name  = (my_dir+'/view_asr.xlsx')
		file_name = 'view_asr.xlsx'

	


	location 	   					= dir_name
	filename 	   					= dir_name # Select your file here.
	download_name  					= file_name
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response

def view_base_dsr(request):
	if check_user_type.check_valid(request.user):
		client_list = models.Client.objects.all()
		return render_to_response("view_dsr.html", { 'client_list' : client_list })
	else:
		return HttpResponseRedirect('/hb/user_login')

def view_base_asr(request):
	if check_user_type.check_valid(request.user):
		client_list = models.Client.objects.all()
		return render_to_response("view_asr.html", { 'client_list' : client_list })
	else:
		return HttpResponseRedirect('/hb/user_login')


#==========================================
#for remote only
def find_remote_temp(dht_tw, total_grades ):
	remote_temp = []
	for i in xrange(0, total_grades):
		temp = 0.0
		qty = 0.0
		name =''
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

					if(min_temp > rec.rt_top and rec.rt_top > 0):
						if rec.rt_top > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_top

					if(min_temp > rec.rt_middle and rec.rt_middle > 0):
					  	if rec.rt_middle > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_middle

					if(min_temp > rec.rt_bottom and rec.rt_bottom > 0):
					  	if rec.rt_bottom > 0:
							convert = ((rec.avg_temp))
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
			'min_temp' : min_temp,
			'cargo_grade_no' : i+1
			})

	return remote_temp

#==========================================
#for manual only
def find_manual_temp(dht_tw, total_grades ):
	print '===='
	manual_temp = []
	for i in xrange(0, total_grades):
		temp = 0.0
		qty = 0.0
		name =''
		min_temp = 500
		for rec in dht_tw:
			try:
				grade_no1 = rec.cargo.cargo_grade_no
				print '==',grade_no1
				if rec.cargo.cargo_grade_no == i+1:
					if (rec.avg_temp > 0):
						convert = ((rec.avg_temp))
						temp += convert * rec.quantity
					else:
						temp += rec.avg_temp * rec.quantity
					qty += rec.quantity
					name = rec.cargo.cargo_grade.cargo_grade_name



					if(min_temp > rec.mn_top and rec.mn_top > 0):
						if rec.mn_top > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_top

					if(min_temp > rec.mn_middle and rec.mn_middle > 0):
					  	if rec.mn_middle > 0:
							convert = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_middle

					if(min_temp > rec.mn_bottom and rec.mn_bottom > 0):
					  	if rec.mn_bottom > 0:
							convert = ((rec.avg_temp))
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
			'min_temp' : min_temp,
			'cargo_grade_no' : i+1
			})

	return manual_temp


def find_grade_temp(dht_tw, total_grades ):
	grade_temp = []
	for i in xrange(0, total_grades): # for($i = 0; $i < total_grades; $i++ )
		temp = 0.0
		qty = 0.0
		name =''
		min_temp = 500
		grade_no=0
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
					# grade_no1 = rec.cargo.cargo_grade_no
					# print '==',grade_no1

					if(min_temp > rec.rt_top and rec.rt_top > 0):
						if rec.rt_top > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_top

					if(min_temp > rec.rt_middle and rec.rt_middle > 0):
					  	if rec.rt_middle > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_middle

					if(min_temp > rec.rt_bottom and rec.rt_bottom > 0):
					  	if rec.rt_bottom > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_bottom

					if(min_temp > rec.mn_top and rec.mn_top > 0):
					  	if rec.mn_top > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_top

					if(min_temp > rec.mn_middle and rec.mn_middle > 0):
					  	if rec.mn_middle > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_middle

					if(min_temp > rec.mn_bottom and rec.mn_bottom > 0):
					  	if rec.mn_bottom > 0:
							convert =  ((rec.avg_temp))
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
			'min_temp' : min_temp,
			'cargo_grade_no' : i+1
			})

	return grade_temp

def getProjFoc(voyage):
	#print voyage
	latest_date = models.CargoHeatingPlan.objects.filter(voyage = voyage).order_by('-update_date')[0]
	latest_date = latest_date.update_date
	chps = models.CargoHeatingPlan.objects.filter(voyage = voyage, update_date = latest_date).order_by('date', 'cargo_id')
	prev_date = chps[0].date
	chp_data = []
	counter = -1
	total_foc = 0
	for chp in chps:
		if chp.date != prev_date or counter == -1:
			total_foc += chp.foc
			counter += 1
	return total_foc

def getActualFoc(voyage):
	dhtheads = models.DHT_head.objects.filter(voyage = voyage)
	total_foc = 0.0
	for dht_head in dhtheads:
		if dht_head.boiler_cargo_heating_foc > 0:
			total_foc += dht_head.boiler_cargo_heating_foc
	return total_foc

def get_temp(voyage_id):
	#for Actual Act Temp
	query 	= "SELECT ID,date from hb_dht_head where voyage_id='"+str(voyage_id)+"' and DATE=(SELECT MAX(DATE) from hb_dht_head where voyage_id='"+str(voyage_id)+"' and id not in (select dht_head_id from hb_dht_tank_wise where quantity is null))"
	cursor 	= connection.cursor()
	cursor.execute(query)
	rows 	= cursor.fetchone()

	dht_tank 	= models.DHT_tank_wise.objects.filter( dht_head_id = rows[0])
	voyage 		= models.Voyage.objects.filter(id=voyage_id)[0]
	grade 		= find_grade_temp(dht_tank,voyage.total_grades)
	for g in grade:
		ir 			= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=g['cargo_grade_no'])[0]
		ir.current_temp_actual = g['avg_temp']
		ir.save()


def get_proj_temp(voyage_id):
	#for Actual Proj Temp
	query 	= "SELECT temperature,voyage_id,cargo_id,update_date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and update_date=( SELECT max(update_date) FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"') group by cargo_id"
	cursor 	= connection.cursor()
	cursor.execute(query)
	rws 	 = cursor.fetchall()
	chp_temp = models.CargoHeatingPlan.objects.filter(update_date=rws[0][3])[0]
	voyage 		= models.Voyage.objects.filter(id=voyage_id)[0]
	grd = voyage.total_grades
	for g in range(0,grd):
		irp 				  = models.InitialReport.objects.filter(voyage=rws[g][1],id=rws[g][2])[0]
		irp.current_temp_proj = rws[g][0]
		irp.save()

def foc_total_actual(voyage_id):
	query   = "SELECT SUM(boiler_cargo_heating_foc) FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"'"
	cursor 	= connection.cursor()
	cursor.execute(query)
	rw 	    = cursor.fetchall()
	ve 		= models.Voyage.objects.filter(id=voyage_id)[0]
	ve.foc_total_actual = rw[0]
	ve.save()

def foc_total_proj(voyage_id):
	query   = "SELECT SUM(foc) FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"'"
	cursor 	= connection.cursor()
	cursor.execute(query)
	rs 	    = cursor.fetchall()
	v 		= models.Voyage.objects.filter(id=voyage_id)[0]
	v.foc_total_proj = rs[0]
	v.save()


def view_hla(request):
	if check_user_type.check_valid(request.user):
		voyage = models.Voyage.objects.filter( id = request.GET['voy_id'] )[0]
		dht_head = models.DHT_head.objects.filter( voyage = voyage ).order_by('date')

		voyage_header_data = {
			'ship_name' : voyage.ship.ship_name,
			'pool'  : voyage.ship.pool,
			'client'  : voyage.ship.pool.client,
			'voyage_no' : voyage.vo
		}
		grades_IR = []
		daily_data = []

		IR = models.InitialReport.objects.filter(voyage = voyage).order_by(cargo_grade_no)
		for ir in IR:
			grades_IR.append({
				'cargo_grade_no' 		: ir.cargo_grade_no,
				'cargo_grade_name' 		: ir.cargo_grade.cargo_grade_name,
				'etb_load_port' 		: ir.etb_load_port,
				'etd_load_port' 		: ir.etd_load_port,
				'eta_discharge_port' 	: ir.eta_discharge_port,
				'etd_discharge_port' 	: ir.etd_discharge_port,
				'load_port' 			: ir.load_port,
				'discharge_port' 		: ir.discharge_port,
				'quantity' 				: ir.quantity,
				'load_temp' 			: ir.load_temp,
				'discharge_temp' 		: ir.discharge_temp,
				'transit_temp_lb' 		: ir.transit_temp_lb,
				'transit_temp_ub' 		: ir.transit_temp_ub,
				'cargo_grade_no' 		: ir.cargo_grade_no,
				'load_temp_txt' 		: ir.load_temp_txt,
				'discharge_temp_txt' 	: ir.discharge_temp_txt,
				'transit_temp_txt' 		: ir.transit_temp_txt,
				'quantity_txt' 			: ir.quantity_txt,
				'blue_date' 			: ir.blue_date,
				'laden_leg_distance' 	: ir.laden_leg_distance,
				})

		for record in dht_head:
			dht_tank = models.DHT_tank_wise.objects.filter( dht_head = record)
			daily_data.append({
				'date'							: str(record.date),
				'sea_temp' 						: record.sea_temp,
				'air_temp' 						: record.air_temp,
				'wind_force' 					: record.wind_force,
				'deck_wetness' 					: record.deck_wetness,
				'wind_direction' 				: record.wind_direction,
				'lat' 							: record.lat,
				'lon' 							: record.lon,
				'vessel_speed' 					: record.vessel_speed,
				'boiler_cargo_heating_foc' 		: record.boiler_cargo_heating_foc,
				'boiler_non_cargo_heating_foc' 	: record.boiler_non_cargo_heating_foc,
				'foc_me_aux' 					: record.foc_me_aux,
				'fo_rob' 						: record.fo_rob,
				'steam_pressure_dm' 			: record.steam_pressure_dm,
				'condensate_temp_dm' 			: record.condensate_temp_dm,
				'steam_temp_dm' 				: record.steam_temp_dm,
				'next_port' 					: record.next_port,
				'eta_next_port' 				: record.eta_next_port,
				'heating_hours' 				: record.heating_hours,
				'ch_FO' 						: record.ch_FO,
				'ch_MGO' 						: record.ch_MGO,
				'ch_LSFO' 						: record.ch_LSFO,
				'ch_LSMGO' 						: record.ch_LSMGO,
				'ch_total_consumption' 			: record.ch_total_consumption,
				'power_FO' 						: record.power_FO,
				'power_MGO' 					: record.power_MGO,
				'power_LSFO' 					: record.power_LSFO,
				'power_LSMGO' 					: record.power_LSMGO,
				'power_total_consumption' 		: record.power_total_consumption,
				'next_port_txt' 				: record.next_port_txt,
				'grades' 						: find_grade_temp( dht_tank, voyage.total_grades)
			})

			dht_grade_wise_data.append(find_grade_temp( dht_tank, voyage.total_grades))

		return render_to_response('data_display/view_hla.html')
	else:
		return HttpResponseRedirect('/hb/user_login')


def total_gradeselecthandler(request):
	if check_user_type.check_valid(request.user):
		voyage_id=request.GET['id']
		voyage=models.Voyage.objects.filter(id=voyage_id)
		voyage_list=[]
		for v in voyage:
			voyage_list.append({
				'tot_grade':v.total_grades
				})
		return HttpResponse(json.dumps(voyage_list))
	else:
		return HttpResponseRedirect('/hb/user_login')

def total_tankselecthandler(request):
	if check_user_type.check_valid(request.user):
		ship_id   		= request.GET['id']
		ship  	  		= models.Ship.objects.filter(id=ship_id)[0]
		voyage_id 		= request.GET['v_id']
		voyage 			= models.Voyage.objects.filter(id=voyage_id)[0]
		num_of_tanks 	= []
		dht_head 		= models.DHT_head.objects.filter(voyage_id=request.GET['v_id']).exclude(idl=None).order_by('-date')
		if dht_head:
			dht_head 		= dht_head[0]
			DHT_tank_wise 	= models.DHT_tank_wise.objects.filter(dht_head = dht_head)
			dht_qty 		= []
			for dt in DHT_tank_wise:
				voyage     = models.Voyage.objects.filter(id=voyage_id).first()
				try:
					tk 		   = models.Tank_Dimension.objects.filter(ship_id=voyage.ship.id,tank_id=dt.tank.id).first()
					meter_cube = tk.volume
					mt 		   = (((meter_cube * dt.cargo.specific_gravity)/100)*105)
					if dt.quantity>mt and mt:
						print '=========DHT',dt.quantity,'====DIM',mt,'---',dt.tank.tank_name
						return HttpResponse(json.dumps('check'))
					else:
						dht_qty.append({
							'tank'		: dt.tank.tank_name,
							'qty'		: dt.quantity,
							'cargo_id'	: dt.cargo.cargo_grade_no,
							'grade'		: dt.cargo.cargo_grade.cargo_grade_name,
							})
				except:
					dht_qty.append({
						'tank'		: dt.tank.tank_name,
						'qty'		: dt.quantity,
						'cargo_id'	: dt.cargo.cargo_grade_no,
						'grade'		: dt.cargo.cargo_grade.cargo_grade_name,
						})
			context= {
				'id'        : ship.id,
				'tot_tanks' : ship.num_of_tanks,
				'tot_grade' : voyage.total_grades,
				'dht_qty'   : dht_qty,
			}
		else:
			context= {
				'id'        : ship.id,
				'tot_tanks' : ship.num_of_tanks,
				'tot_grade' : voyage.total_grades,
				'dht_qty'   : 0,
			}
		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')

def only_tank(request):
	if check_user_type.check_valid(request.user):
		ship_id 	 = request.GET['id']
		ship    	 = models.Ship.objects.filter(id=ship_id)[0]
		num_of_tanks = []
		dim_details  = models.Tank_Dimension.objects.filter(ship_id=ship_id)
		dim_array    = []
		check_dim = models.Tank_Dimension.objects.filter(ship_id=ship_id).count()
		for d in dim_details:
			if d.volume:
				volume = d.volume
			else:
				volume = 0

			if ship.width>45 and ship.depth>22:
				size = 4.50
				dept = 2.25
			else:
				size = 4
				dept = 2

			ship_width = (ship.width-size)/(2)
			ship_dept  = (ship.depth-dept)
			length     = ((volume)/(ship_width*ship_dept))
			#print '_______',ship_width,'_______',ship_dept,'_________',request.user
			dim_array.append({
				'lengths'  : length,
				'breadths' : ship_width, #breadth,
				'heights'  : ship_dept, #height,
				'volume'   : d.volume,
	 			})

		context= {
		'id' 		: ship.id,
		'tot_tanks' : ship.num_of_tanks,
		'dim_array' : dim_array,
		'user'      : str(request.user),
		}

		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')

def dht_base(request):
	if check_user_type.check_valid(request.user):
		pool_list = models.Pool.objects.all()
		ship_list=models.Ship.objects.all()
		arr = []
		for c in ship_list:
			arr.append({
				'ship_name' : c.ship_name,
				'id' 		: c.id,
				'pool_name' : c.pool.pool_name,
			})
		return render_to_response("dht.html",{'ship_list':ship_list,'pool_list':pool_list,'pool_ship_list' : arr})
	else:
		return HttpResponseRedirect('/hb/user_login')

def pool_handler(request):
	if check_user_type.check_valid(request.user):
		pool = models.Pool.objects.all()
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})
		context = {
			'pool_list' : pool_list,

		}
		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')

def ship_handler(request):
	if check_user_type.check_valid(request.user):
		id_pool		=	request.GET['id']
		pool 		=	models.Pool.objects.filter(id=id_pool)
		ship 		=	models.Ship.objects.filter(pool=pool)
		voyno 		= 	models.Voyage.objects.filter(ship=ship)

		ship_list 	=	[]
		for s in ship:
			ship_list.append({
				'ship_id':s.id,
				'ship_name':s.ship_name,
				})

		return HttpResponse(json.dumps(ship_list))
	else:
		return HttpResponseRedirect('/hb/user_login')

# def voyage_handler(request):
# 	if check_user_type.check_valid(request.user):
# 		ship_id 	= request.GET['id']
# 		ship 		= models.Ship.objects.filter(id=ship_id)
# 		voyage_list = models.Voyage.objects.filter(ship=ship).order_by('-id')
# 		voyage 		= []
# 		for v in voyage_list:
# 			voyage.append({
# 				'id'        : v.id,
# 				'voyage_no' : v.voyage_no,
# 				})

# 		return HttpResponse(json.dumps(voyage))
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

def voyage_handler(request):
	if check_user_type.check_valid(request.user):
		ship_id 	= request.GET['id']
		ship 		= models.Ship.objects.filter(id=ship_id)
		voyage_list = models.Voyage.objects.filter(ship=ship).order_by('-id')
		cl_name 	= ship[0].pool.client.client_name
		account_id 	= ship[0].account_id		
		voyage 		= []
		msg = 'done'
		for v in voyage_list:
			if cl_name=='Navig8' or cl_name=='Ultranav':
				if account_id==None:
					msg = 'no'				
				else:
					msg = 'done'

			voyage.append({
				'id'        : v.id,
				'voyage_no' : v.voyage_no,
				'msg'       : msg,
				'merge_voyage' : str(v.voyage_no)+' - '+str(v.id)
				})

		return HttpResponse(json.dumps(voyage))
	else:
		return HttpResponseRedirect('/hb/user_login')

def etherm_voyage_handler(request):
	if check_user_type.check_valid(request.user):
		ship_id 	= request.GET['id']
		ship 		= models.Ship.objects.filter(id=ship_id)
		print('-----',ship_id)
		#voyage_list = models.Voyage.objects.filter(ship=ship,pv_complete_date=None,cancel_voyage=None).order_by('-id')
		if ship_id=='1837':
			voyage_list = models.Voyage.objects.filter(ship='1837',id='6131').order_by('-id')
		else:
			voyage_list = models.Voyage.objects.filter(ship=ship,pv_complete_date=None,cancel_voyage=None).order_by('-id')

		voyage 		= []
		for v in voyage_list:
			voyage.append({
				'id'        : v.id,
				'voyage_no' : v.voyage_no,
				})

		return HttpResponse(json.dumps(voyage))
	else:
		return HttpResponseRedirect('/hb/user_login')

def current_voyage_handler(request):
	if check_user_type.check_valid(request.user):
		ship_id 	= request.GET['id']
		ship 		= models.Ship.objects.filter(id=ship_id)
		voyage_list = models.Voyage.objects.filter(ship=ship).order_by('-id')
		voyage 		= []
		for v in voyage_list:
			voyage.append({
				'id':v.id,
				'voyage_no':v.voyage_no,
				})

		return HttpResponse(json.dumps(voyage))
	else:
		return HttpResponseRedirect('/hb/user_login')


@csrf_exempt
def submit_dht(request):	
	if check_user_type.check_valid(request.user):
		voyage_id 			= request.POST['voyage_id']
		data1 				= json.loads(request.POST['data1']) #dht_trans
		data2 				= json.loads(request.POST['data2']) #dht_head
		data3 				= json.loads(request.POST['data3'])
		data4				= json.loads(request.POST['data4'])
		data5 				= json.loads(request.POST['data5']) #for FO,LSFO,MGO,LSMGO
		data6 				= json.loads(request.POST['data6']) #for ROB
		dht_date 			= json.loads(request.POST['date'])
		#remark			= json.loads(request.POST['remark'])
		idl 				= json.loads(request.POST['idl'])
		remote 				= json.loads(request.POST['remote'])
		manual 				= json.loads(request.POST['manual'])
		faren 				= json.loads(request.POST['faren'])
		blank_dht			= json.loads(request.POST['blank_dht'])
		data_pack 			= json.loads(request.POST['data_pack'])
		data8_rob 			= json.loads(request.POST['data8_rob'])

		for c in range(0,7):
			if data8_rob[c]["type"]=='Onboard Bunker ROB (MT)':
				rob_hsfo1 			= data8_rob[c]["rob_hsfo1"]
				rob_lsfo1 			= data8_rob[c]["rob_lsfo1"]
				rob_vlsfo1 			= data8_rob[c]['rob_vlsfo1']
				rob_ulsfo1  		= data8_rob[c]['rob_ulsfo1']
				rob_mgo1  			= data8_rob[c]['rob_mgo1']
				rob_lsmgo1  		= data8_rob[c]['rob_lsmgo1']
				rob_lsmdo1  		= data8_rob[c]['rob_lsmdo1']

			if data8_rob[c]["type"]=='AE Cons. (MT)':
				ae_hsfo1 			= data8_rob[c]["rob_hsfo1"]
				ae_lsfo1 			= data8_rob[c]["rob_lsfo1"]
				ae_vlsfo1 			= data8_rob[c]['rob_vlsfo1']
				ae_ulsfo1  			= data8_rob[c]['rob_ulsfo1']
				ae_mgo1  			= data8_rob[c]['rob_mgo1']
				ae_lsmgo1  			= data8_rob[c]['rob_lsmgo1']
				ae_lsmdo1  			= data8_rob[c]['rob_lsmdo1']
				print '----------',ae_lsfo1

			if data8_rob[c]["type"]=='ME Cons. (MT)':
				me_hsfo1 			= data8_rob[c]["rob_hsfo1"]
				me_lsfo1 			= data8_rob[c]["rob_lsfo1"]
				me_vlsfo1 			= data8_rob[c]['rob_vlsfo1']
				me_ulsfo1  			= data8_rob[c]['rob_ulsfo1']
				me_mgo1  			= data8_rob[c]['rob_mgo1']
				me_lsmgo1  			= data8_rob[c]['rob_lsmgo1']
				me_lsmdo1  			= data8_rob[c]['rob_lsmdo1']

			if data8_rob[c]["type"]=='Boiler for Heating Cons. (MT)':
				cargo_hsfo1 		= data8_rob[c]["rob_hsfo1"]
				cargo_lsfo1 		= data8_rob[c]["rob_lsfo1"]
				cargo_vlsfo1 		= data8_rob[c]['rob_vlsfo1']
				cargo_ulsfo1  		= data8_rob[c]['rob_ulsfo1']
				cargo_mgo1  		= data8_rob[c]['rob_mgo1']
				cargo_lsmgo1  		= data8_rob[c]['rob_lsmgo1']
				cargo_lsmdo1  		= data8_rob[c]['rob_lsmdo1']

			if data8_rob[c]["type"]=='AE /Rec. for Heating Cons. (MT)':
				power_hsfo1 		= data8_rob[c]["rob_hsfo1"]
				power_lsfo1 		= data8_rob[c]["rob_lsfo1"]
				power_vlsfo1 		= data8_rob[c]['rob_vlsfo1']
				power_ulsfo1  		= data8_rob[c]['rob_ulsfo1']
				power_mgo1  		= data8_rob[c]['rob_mgo1']
				power_lsmgo1  		= data8_rob[c]['rob_lsmgo1']
				power_lsmdo1  		= data8_rob[c]['rob_lsmdo1']

			if data8_rob[c]["type"]=='Cons. in Boiler W/O Heating (MT)':
				boiler_other_hsfo1 	= data8_rob[c]["rob_hsfo1"]
				boiler_other_lsfo1 	= data8_rob[c]["rob_lsfo1"]
				boiler_other_vlsfo1 = data8_rob[c]['rob_vlsfo1']
				boiler_other_ulsfo1 = data8_rob[c]['rob_ulsfo1']
				boiler_other_mgo1  	= data8_rob[c]['rob_mgo1']
				boiler_other_lsmgo1 = data8_rob[c]['rob_lsmgo1']
				boiler_other_lsmdo1 = data8_rob[c]['rob_lsmdo1']

			if data8_rob[c]["type"]=='Others consumption (MT)':
				other_hsfo1 		= data8_rob[c]["rob_hsfo1"]
				other_lsfo1 		= data8_rob[c]["rob_lsfo1"]
				other_vlsfo1 		= data8_rob[c]['rob_vlsfo1']
				other_ulsfo1 		= data8_rob[c]['rob_ulsfo1']
				other_mgo1  		= data8_rob[c]['rob_mgo1']
				other_lsmgo1 		= data8_rob[c]['rob_lsmgo1']
				other_lsmdo1 		= data8_rob[c]['rob_lsmdo1']

		cu_dt 			= datetime.now().strftime ("%Y-%m-%d")
		current_date    = datetime.strptime(str(cu_dt)[0:10], "%Y-%m-%d")+ timedelta(days = 2)
		valid_date 		= datetime.strptime(str(dht_date)[0:10], "%Y-%m-%d")+ timedelta(days = 1)
# 		if str(valid_date)>str(current_date):
# 			return HttpResponse("Invalid Date")
# 		else:
 		dht_date = dht_date

		dht_ID = models.DHT_head.objects.filter(voyage_id=voyage_id,date=dht_date).first()
		if dht_ID==None:
			dht_ID  = models.DHT_head()
		else:
			dht_ID = models.DHT_head.objects.filter(voyage_id=voyage_id,date=dht_date).first()
		plan = models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).count()

		try:
			samenextdht   = models.DHT_head.objects.filter(voyage_id=voyage_id,idl=1,date=dht_date).first()
			repeatnextdht = models.DHT_head.objects.filter(voyage_id=voyage_id,idl=1,date=dht_date).first()
			samedatedht   = samenextdht.date
			repeatdatedht = repeatnextdht.date
			if samedatedht==repeatdatedht:
				return HttpResponse("DHT already Exist")
		except:
			pass

		CHKDate	 = models.DHT_head.objects.filter(voyage_id= voyage_id,date=dht_date).count()
		Tanks    = models.DHT_tank_wise.objects.filter(dht_head_id=dht_ID).count()
		if Tanks!= 0 and idl!=1:
			return HttpResponse("DHT already Exist")
		elif idl==1:
			dht_ID  = models.DHT_head()
		else:
			print ''


		for x in data1:
			if remote==0 and manual==0:
				if x['cargo_qty']!=None:
					if x['cargo_id']=='' and x['cargo_qty']!=None:
						return HttpResponse(json.dumps('check'))
			if remote==1 and manual==0:
				if x['cargo_qty']!=None:
					if x['cargo_id']=='' and x['cargo_qty']!=None:
						return HttpResponse(json.dumps('check'))
			if remote==0 and manual==1:
				if x['cargo_qty']!=None:
					if x['cargo_id']=='' and x['cargo_qty']!=None:
						return HttpResponse(json.dumps('check'))
			if remote==1 and manual==1:
				if x['cargo_qty']!=None:
					if x['cargo_id']=='' and x['cargo_qty']!=None:
						return HttpResponse(json.dumps('check'))

		if plan>0:
			voyage_id 	= request.POST['voyage_id']
			voyage 		= models.Voyage.objects.filter(id = voyage_id).first()
			ship 		= voyage.ship
			CHK_Date	= models.DHT_head.objects.filter(voyage_id= voyage_id,date=dht_date).count()
			Tanks       = models.DHT_tank_wise.objects.filter(dht_head_id=dht_ID).count()
			# if Tanks!= 0 and idl!=1:
			# 	return HttpResponse("DHT already Exist")
			if idl==1:
				dht_ID  = models.DHT_head()
			else:
			 	print ''

			try:
				same_next_ddt   = models.DHT_head.objects.filter(voyage_id=voyage_id,idl=1,date=dht_date)[0]
				repeat_next_ddt = models.DHT_head.objects.filter(voyage_id=voyage_id,idl=1,date=dht_date)[0]
				same_date   	= same_next_ddt.date
				repeat_date 	= repeat_next_ddt.date
				if same_date==repeat_date:
					return HttpResponse("DHT already Exist")
			except:
				pass

			data2_new = {}
			#print data2
			for d in data2:
				data2_new[d['rows']] = d['data']
			dht_ID.date = dht_date
			dht_ID.voyage_id 						 	=	voyage_id
			if data2_new['BC Cargo Heating']:
				dht_ID.boiler_cargo_heating_foc 		=	data2_new['BC Cargo Heating']
			else:
				dht_ID.boiler_cargo_heating_foc 		=	0

			if 	data2_new['BC Non Cargo Heating']:
				dht_ID.boiler_non_cargo_heating_foc	    =	data2_new['BC Non Cargo Heating']
			else:
				dht_ID.boiler_non_cargo_heating_foc	    =	0

			if data2_new['ME & Aux']:
				dht_ID.foc_me_aux						=	data2_new['ME & Aux']
			else:
				dht_ID.foc_me_aux						=	0

			if 	data2_new['FO ROB']:
				dht_ID.fo_rob							=	data2_new['FO ROB']
			else:
				dht_ID.fo_rob							=	0

			if data2_new['Deck Main Steam Pressure']:
				dht_ID.steam_pressure_dm				=	data2_new['Deck Main Steam Pressure']
			else:
				dht_ID.steam_pressure_dm				=	0

			if data2_new['Deck Main Cond Temp']:
				dht_ID.condensate_temp_dm				=	data2_new['Deck Main Cond Temp']
			else:
				dht_ID.condensate_temp_dm				=	0

			if data2_new['Deck Main Steam Temp']:
				dht_ID.steam_temp_dm					=	data2_new['Deck Main Steam Temp']
			else:
				dht_ID.steam_temp_dm					=	0

			if data2_new['Next Port']:
				dht_ID.port_next						=	data2_new['Next Port']
			else:
				dht_ID.port_next						=	0

			if data2_new['ETA Next Disch Port'] and data2_new['ETA Next Disch Port'] is not None:
				dht_ID.eta_next_port				=	data2_new['ETA Next Disch Port']

			if data2_new['Cargo Heating']:
				dht_ID.heating_hours				=	data2_new['Cargo Heating']
			else:
				dht_ID.heating_hours				=	0

			if data2_new['Av Air Temp']:
				dht_ID.air_temp 					=	data2_new['Av Air Temp']
			else:
				dht_ID.air_temp 					=	0

			if data2_new['Av SW Temp']:
				dht_ID.sea_temp 					=	data2_new['Av SW Temp']
			else:
				dht_ID.sea_temp 					=	0

			if data2_new['Wind Force']:
				dht_ID.wind_force 					=	data2_new['Wind Force']
			else:
				dht_ID.wind_force 					=	0

			if data2_new['Deck Wetness']:
				dht_ID.deck_wetness 				=	data2_new['Deck Wetness']
			else:
				dht_ID.deck_wetness 				=	0

			if data2_new['Rel Wind Dir']:
				dht_ID.wind_direction 				=	data2_new['Rel Wind Dir']
			else:
				dht_ID.wind_direction 				=	0

			if data2_new['Latitude']:
				dht_ID.lat 							=	data2_new['Latitude']
			else:
				dht_ID.lat 							=	0

			if data2_new['Longitude']:
				dht_ID.lon 							=	data2_new['Longitude']
			else:
				dht_ID.lon 							=	0

			if data2_new['Av Vessel Speed']:
				dht_ID.vessel_speed 				=	data2_new['Av Vessel Speed']
			else:
				dht_ID.vessel_speed 				=	0
			#print data5[0]['fo']
			if data5[0]['fo']:
				dht_ID.ch_FO 						=	data5[0]['fo']
			else:
				dht_ID.ch_FO   = 0
				data5[0]['fo'] = 0

			if data5[0]['lsfo']:
				dht_ID.ch_LSFO 						=	data5[0]['lsfo']
			else:
				dht_ID.ch_LSFO = 0
				data5[0]['lsfo'] = 0

			if data5[0]['lsmdo']:
				dht_ID.ch_MDO 						=	data5[0]['lsmdo']
			else:
				dht_ID.ch_MDO=0
				data5[0]['lsmdo'] = 0

			if data5[0]['mgo']:
				dht_ID.ch_MGO 						=	data5[0]['mgo']
			else:
				dht_ID.ch_MGO=0
				data5[0]['mgo'] = 0

			if data5[0]['lsmgo']:
				dht_ID.ch_LSMGO 					=	data5[0]['lsmgo']
			else:
				dht_ID.ch_LSMGO=0
				data5[0]['lsmgo'] = 0

			if data5[0]['vlsfo']:
				dht_ID.ch_vlsfo 					=	data5[0]['vlsfo']
			else:
				dht_ID.ch_vlsfo=0
				data5[0]['vlsfo'] = 0

			if data5[0]['ulsfo']:
				dht_ID.ch_ulsfo 					=	data5[0]['ulsfo']
			else:
				dht_ID.ch_ulsfo=0
				data5[0]['ulsfo'] = 0

			###################### POWER PACK ###################################
			if data_pack[0]['fo_pck']:
				dht_ID.power_FO 					=	data_pack[0]['fo_pck']
			else:
				dht_ID.power_FO=0
				data_pack[0]['fo_pck'] = 0

			if data_pack[0]['mgo_pck']:
				dht_ID.power_MGO 					=	data_pack[0]['mgo_pck']
			else:
				dht_ID.power_MGO=0
				data_pack[0]['mgo_pck'] = 0

			if data_pack[0]['lsmgo_pck']:
				dht_ID.power_LSMGO 					=	data_pack[0]['lsmgo_pck']
			else:
				dht_ID.power_LSMGO=0
				data_pack[0]['lsmgo_pck'] = 0

			if data_pack[0]['lsmdo_pck']:
				dht_ID.power_LSMDO 					=	data_pack[0]['lsmdo_pck']
			else:
				dht_ID.power_LSMDO=0
				data_pack[0]['lsmdo_pck'] = 0

			if data_pack[0]['lsfo_pck']:
				dht_ID.power_LSFO 					=	data_pack[0]['lsfo_pck']
			else:
				dht_ID.power_LSFO=0
				data_pack[0]['lsfo_pck'] = 0

			if data_pack[0]['vlsfo_pck']:
				dht_ID.power_vlsfo 					=	data_pack[0]['vlsfo_pck']
			else:
				dht_ID.power_vlsfo=0
				data_pack[0]['vlsfo_pck'] = 0

			if data_pack[0]['ulsfo_pck']:
				dht_ID.power_ulsfo 					=	data_pack[0]['ulsfo_pck']
			else:
				dht_ID.power_ulsfo=0
				data_pack[0]['ulsfo_pck'] = 0
			######################################################################

			if blank_dht!=0:
				dht_ID.blank_dht = blank_dht
			else:
				blank_dht = None
				dht_ID.blank_dht = blank_dht


			ch_total_consumption					=	(float(data5[0]['fo']) + float(data5[0]['lsfo']) + float(data5[0]['lsmdo']) + float(data5[0]['mgo']) + float(data5[0]['lsmgo'])  + float(data5[0]['vlsfo'])  + float(data5[0]['ulsfo']))
			dht_ID.ch_total_consumption 			= 	ch_total_consumption

			power_total_consumption					=	(float(data_pack[0]['fo_pck']) + float(data_pack[0]['lsfo_pck']) + float(data_pack[0]['lsmdo_pck']) + float(data_pack[0]['mgo_pck']) + float(data_pack[0]['lsmgo_pck']) +  float(data_pack[0]['vlsfo_pck'])  + float(data_pack[0]['ulsfo_pck']))
			dht_ID.power_total_consumption 			= 	power_total_consumption

			if data2_new['Remark']:
				dht_ID.remark 						=	data2_new['Remark'] #remark
			else:
				dht_ID.remark 						= None
			#print '===========',data2_new['remark']
			dht_ID.idl 								=	idl
			dht_ID.save()

			##########################LATEST ROB 26 DEC 2023 ######
			rob 						= models.DHT_ROBS()
			rob.dht						= dht_ID

			try:
				rob.rob_hsfo           	= rob_hsfo1
				rob.rob_lsfo           	= rob_lsfo1
				rob.rob_lsmgo           = rob_lsmgo1
				rob.rob_mgo           	= rob_mgo1
				rob.rob_mdo           	= rob_lsmdo1
				rob.rob_ulsfo           = rob_ulsfo1
				rob.rob_vlsfo           = rob_vlsfo1
			except:
				rob.rob_hsfo           	= 0
				rob.rob_lsfo           	= 0
				rob.rob_lsmgo           = 0
				rob.rob_mgo           	= 0
				rob.rob_mdo           	= 0
				rob.rob_ulsfo           = 0
				rob.rob_vlsfo           = 0
			
			try:
				rob.ae_hsfo           	= ae_hsfo1
				rob.ae_lsfo           	= ae_lsfo1
				rob.ae_lsmgo 			= ae_lsmgo1
				rob.ae_mgo           	= ae_mgo1
				rob.ae_mdo           	= ae_lsmdo1
				rob.ae_ulsfo           	= ae_ulsfo1
				rob.ae_vlsfo           	= ae_vlsfo1
			except:
				rob.ae_hsfo           	= 0
				rob.ae_lsfo           	= 0
				rob.ae_lsmgo 			= 0
				rob.ae_mgo           	= 0
				rob.ae_mdo           	= 0
				rob.ae_ulsfo           	= 0
				rob.ae_vlsfo           	= 0
			
			try:
				rob.me_hsfo           	= me_hsfo1
				rob.me_lsfo           	= me_lsfo1
				rob.me_lsmgo         	= me_lsmgo1
				rob.me_mgo           	= me_mgo1
				rob.me_mdo          	= me_lsmdo1
				rob.me_ulsfo        	= me_ulsfo1
				rob.me_vlsfo            = me_vlsfo1
			except:
				rob.me_hsfo           	= 0
				rob.me_lsfo           	= 0
				rob.me_lsmgo         	= 0
				rob.me_mgo           	= 0
				rob.me_mdo          	= 0
				rob.me_ulsfo        	= 0
				rob.me_vlsfo            = 0
			
			try:
				rob.cargo_hsfo          = cargo_hsfo1
				rob.cargo_lsfo          = cargo_lsfo1
				rob.cargo_lsmgo         = cargo_lsmgo1
				rob.cargo_mgo           = cargo_mgo1
				rob.cargo_mdo           = cargo_lsmdo1
				rob.cargo_ulsfo         = cargo_ulsfo1
				rob.cargo_vlsfo         = cargo_vlsfo1
			except:
				rob.cargo_hsfo          = 0
				rob.cargo_lsfo          = 0
				rob.cargo_lsmgo         = 0
				rob.cargo_mgo           = 0
				rob.cargo_mdo           = 0
				rob.cargo_ulsfo         = 0
				rob.cargo_vlsfo         = 0

			try:
				rob.power_hsfo          = power_hsfo1
				rob.power_lsfo          = power_lsfo1
				rob.power_lsmgo         = power_lsmgo1
				rob.power_mgo           = power_mgo1
				rob.power_mdo           = power_lsmdo1
				rob.power_ulsfo         = power_ulsfo1
				rob.power_vlsfo         = power_vlsfo1
			except:
				rob.power_hsfo          = 0
				rob.power_lsfo          = 0
				rob.power_lsmgo         = 0
				rob.power_mgo           = 0
				rob.power_mdo           = 0
				rob.power_ulsfo         = 0
				rob.power_vlsfo         = 0

			try:
				rob.boiler_other_hsfo   = boiler_other_hsfo1
				rob.boiler_other_lsfo   = boiler_other_lsfo1
				rob.boiler_other_lsmgo  = boiler_other_lsmgo1
				rob.boiler_other_mgo    = boiler_other_mgo1
				rob.boiler_other_mdo    = boiler_other_lsmdo1
				rob.boiler_other_ulsfo  = boiler_other_ulsfo1
				rob.boiler_other_vlsfo  = boiler_other_vlsfo1
			except:
				rob.boiler_other_hsfo   = 0
				rob.boiler_other_lsfo   = 0
				rob.boiler_other_lsmgo  = 0
				rob.boiler_other_mgo    = 0
				rob.boiler_other_mdo    = 0
				rob.boiler_other_ulsfo  = 0
				rob.boiler_other_vlsfo  = 0

			try:
				rob.other_hsfo          = other_hsfo1
				rob.other_lsfo          = other_lsfo1
				rob.other_lsmgo         = other_lsmgo1
				rob.other_mgo           = other_mgo1
				rob.other_mdo           = other_lsmdo1
				rob.other_ulsfo         = other_ulsfo1
				rob.other_vlsfo         = other_vlsfo1
			except:
				rob.other_hsfo          = 0
				rob.other_lsfo          = 0
				rob.other_lsmgo         = 0
				rob.other_mgo           = 0
				rob.other_mdo           = 0
				rob.other_ulsfo         = 0
				rob.other_vlsfo         = 0
			rob.save()

		

			##################################
			#rob 	   		= models.DHT_ROBS()
			#rob.dht			= dht_ID
			
			# if data6[0]['rob_hsfo']:
			# 	rob.rob_hsfo  	= data6[0]['rob_hsfo']
			# if data6[0]['rob_lsfo']:
			# 	rob.rob_lsfo  	= data6[0]['rob_lsfo']
			# if data6[0]['rob_vlsfo']:
			# 	rob.rob_vlsfo 	= data6[0]['rob_vlsfo']
			# if data6[0]['rob_ulsfo']:
			# 	rob.rob_ulsfo 	= data6[0]['rob_ulsfo']
			# if data6[0]['rob_mgo']:
			# 	rob.rob_mgo 	= data6[0]['rob_mgo']
			# if data6[0]['rob_lsmgo']:
			# 	rob.rob_lsmgo 	= data6[0]['rob_lsmgo']
			# if data6[0]['rob_lsmdo']:
			# 	rob.rob_mdo 	= data6[0]['rob_lsmdo']

			# if data6[0]['ae_hsfo']:
			# 	rob.ae_hsfo 	= data6[0]['ae_hsfo']
			# if data6[0]['ae_lsfo']:
			# 	rob.ae_lsfo 	= data6[0]['ae_lsfo']
			# if data6[0]['ae_vlsfo']:
			# 	rob.ae_vlsfo 	= data6[0]['ae_vlsfo']
			# if data6[0]['ae_ulsfo']:
			# 	rob.ae_ulsfo 	= data6[0]['ae_ulsfo']
			# if data6[0]['ae_mgo']:
			# 	rob.ae_mgo 		= data6[0]['ae_mgo']
			# if data6[0]['ae_lsmgo']:
			# 	rob.ae_lsmgo	= data6[0]['ae_lsmgo']
			# if data6[0]['ae_lsmdo']:
			# 	rob.ae_mdo 		= data6[0]['ae_lsmdo']

			# if data6[0]['me_hsfo']:
			# 	rob.me_hsfo 	= data6[0]['me_hsfo']
			# if data6[0]['me_lsfo']:
			# 	rob.me_lsfo 	= data6[0]['me_lsfo']
			# if data6[0]['me_vlsfo']:
			# 	rob.me_vlsfo 	= data6[0]['me_vlsfo']
			# if data6[0]['me_ulsfo']:
			# 	rob.me_ulsfo 	= data6[0]['me_ulsfo']
			# if data6[0]['me_mgo']:
			# 	rob.me_mgo 		= data6[0]['me_mgo']
			# if data6[0]['me_lsmgo']:
			# 	rob.me_lsmgo 	= data6[0]['me_lsmgo']
			# if data6[0]['me_lsmdo']:
			# 	rob.me_mdo		= data6[0]['me_lsmdo']

			# if data6[0]['cargo_hsfo']:
			# 	rob.cargo_hsfo	= data6[0]['cargo_hsfo']
			# if data6[0]['cargo_lsfo']:
			# 	rob.cargo_lsfo	= data6[0]['cargo_lsfo']
			# if data6[0]['cargo_vlsfo']:
			# 	rob.cargo_vlsfo 	= data6[0]['cargo_vlsfo']
			# if data6[0]['cargo_ulsfo']:
			# 	rob.cargo_ulsfo 	= data6[0]['cargo_ulsfo']
			# if data6[0]['cargo_mgo']:
			# 	rob.cargo_mgo	= data6[0]['cargo_mgo']
			# if data6[0]['cargo_lsmgo']:
			# 	rob.cargo_lsmgo	= data6[0]['cargo_lsmgo']
			# if data6[0]['cargo_lsmdo']:
			# 	rob.cargo_mdo	= data6[0]['cargo_lsmdo']

			# if data6[0]['power_hsfo']:
			# 	rob.power_hsfo	= data6[0]['power_hsfo']
			# if data6[0]['power_lsfo']:
			# 	rob.power_lsfo	= data6[0]['power_lsfo']
			# if data6[0]['power_vlsfo']:
			# 	rob.power_vlsfo 	= data6[0]['power_vlsfo']
			# if data6[0]['power_ulsfo']:
			# 	rob.power_ulsfo 	= data6[0]['power_ulsfo']
			# if data6[0]['power_mgo']:
			# 	rob.power_mgo	= data6[0]['power_mgo']
			# if data6[0]['power_lsmgo']:
			# 	rob.power_lsmgo	= data6[0]['power_lsmgo']
			# if data6[0]['power_lsmdo']:
			# 	rob.power_mdo	= data6[0]['power_lsmdo']


			# try:
			# 	if data6[0]['tank_hsfo']:
			# 		rob.tank_hsfo	= data6[0]['tank_hsfo']
			# 	if data6[0]['tank_lsfo']:
			# 		rob.tank_lsfo	= data6[0]['tank_lsfo']
			# 	if data6[0]['tank_vlsfo']:
			# 		rob.tank_vlsfo 	= data6[0]['tank_vlsfo']
			# 	if data6[0]['tank_ulsfo']:
			# 		rob.tank_ulsfo 	= data6[0]['tank_ulsfo']
			# 	if data6[0]['tank_mgo']:
			# 		rob.tank_mgo	= data6[0]['tank_mgo']
			# 	if data6[0]['tank_lsmgo']:
			# 		rob.tank_lsmgo	= data6[0]['tank_lsmgo']
			# 	if data6[0]['tank_lsmdo']:
			# 		rob.tank_mdo	= data6[0]['tank_lsmdo']
			# except:
			# 	pass

			# try:
			# 	if data6[0]['blst_hsfo']:
			# 		rob.blst_hsfo	= data6[0]['blst_hsfo']
			# 	if data6[0]['blst_lsfo']:
			# 		rob.blst_lsfo	= data6[0]['blst_lsfo']
			# 	if data6[0]['blst_vlsfo']:
			# 		rob.blst_vlsfo 	= data6[0]['blst_vlsfo']
			# 	if data6[0]['blst_ulsfo']:
			# 		rob.blst_ulsfo 	= data6[0]['blst_ulsfo']
			# 	if data6[0]['blst_mgo']:
			# 		rob.blst_mgo	= data6[0]['blst_mgo']
			# 	if data6[0]['blst_lsmgo']:
			# 		rob.blst_lsmgo	= data6[0]['blst_lsmgo']
			# 	if data6[0]['blst_lsmdo']:
			# 		rob.blst_mdo	= data6[0]['blst_lsmdo']
			# except:
			# 	pass



			# if data6[0]['boiler_other_hsfo']:
			# 	rob.boiler_other_hsfo	= data6[0]['boiler_other_hsfo']
			# if data6[0]['boiler_other_lsfo']:
			# 	rob.boiler_other_lsfo	= data6[0]['boiler_other_lsfo']
			# if data6[0]['boiler_other_vlsfo']:
			# 	rob.boiler_other_vlsfo 	= data6[0]['boiler_other_vlsfo']
			# if data6[0]['boiler_other_ulsfo']:
			# 	rob.boiler_other_ulsfo 	= data6[0]['boiler_other_ulsfo']
			# if data6[0]['boiler_other_mgo']:
			# 	rob.boiler_other_mgo	= data6[0]['boiler_other_mgo']
			# if data6[0]['boiler_other_lsmgo']:
			# 	rob.boiler_other_lsmgo	= data6[0]['boiler_other_lsmgo']
			# if data6[0]['boiler_other_lsmdo']:
			# 	rob.boiler_other_mdo	= data6[0]['boiler_other_lsmdo']


			# if data6[0]['other_hsfo']:
			# 	rob.other_hsfo		= data6[0]['other_hsfo']
			# if data6[0]['other_lsfo']:
			# 	rob.other_lsfo		= data6[0]['other_lsfo']
			# if data6[0]['other_vlsfo']:
			# 	rob.other_vlsfo 	= data6[0]['other_vlsfo']
			# if data6[0]['other_ulsfo']:
			# 	rob.other_ulsfo 	= data6[0]['other_ulsfo']
			# if data6[0]['other_mgo']:
			# 	rob.other_mgo		= data6[0]['other_mgo']
			# if data6[0]['other_lsmgo']:
			# 	rob.other_lsmgo		= data6[0]['other_lsmgo']
			# if data6[0]['other_lsmdo']:
			# 	rob.other_mdo		= data6[0]['other_lsmdo']
			#rob.save()

			for d1 in data1:
				if remote==1 and manual==0:
					if not d1['cargo_qty']:
						d1['cargo_qty'] = 0.0
					if not d1['remote_top']:
						d1['remote_top'] = 0.0
					if not d1['remote_mid']:
						d1['remote_mid'] = 0.0
					if not d1['remote_bottom']:
						d1['remote_bottom']=0.0
					if not d1['manual_top']:
						d1['manual_top']= 0.0
					if not d1['manual_mid']:
						d1['manual_mid']=0.0
					if not d1['manual_bottom']:
						d1['manual_bottom']=0.0
					if not d1['cond_temp']:
						d1['cond_temp']=0.0

					tank_temp=[]
					if d1['remote_top']>0:
						tank_temp.append(d1['remote_top'])
					if d1['remote_mid']>0:
						tank_temp.append(d1['remote_mid'])
					if d1['remote_bottom']>0:
						tank_temp.append(d1['remote_bottom'])
					avg_count = len(tank_temp)
					if avg_count!= 0:
						avg_temp = (float(d1['remote_top']) + float(d1['remote_mid']) + float(d1['remote_bottom']))/avg_count
					else:
						avg_temp = 0
					glen 						= ship.num_of_tanks
					dht_tank 					= models.DHT_tank_wise()
					dht_tank.tank 				= models.Tank.objects.filter(tank_name = d1['tank'])[0]

					if d1['cargo_id']:
				 		IR 							= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no = d1['cargo_id'])[0]
						dht_tank.cargo 				= IR
						dht_tank.dht_head 			= dht_ID
						dht_tank.quantity 			= d1['cargo_qty']


						if faren==1:
					 		if (d1['remote_top'])>0:
					 			dht_tank.rt_top = ((float(d1['remote_top'])-32)*5/9)
					 		else:
					 			dht_tank.rt_top = '0'

					 		if (d1['remote_mid'])>0:
					 			dht_tank.rt_middle 	= ((float(d1['remote_mid'])-32)*5/9)
					 		else:
					 			dht_tank.rt_middle 	= '0'

					 		if (d1['remote_bottom'])>0:
					 			dht_tank.rt_bottom 	= ((float(d1['remote_bottom'])-32)*5/9)
					 		else:
					 			dht_tank.rt_bottom 	= '0'

					 		if (d1['manual_top'])>0:
					 			dht_tank.mn_top 	= ((float(d1['manual_top'])-32)*5/9)
					 		else:
					 			dht_tank.mn_top 	= '0'

					 		if (d1['manual_mid'])>0:
								dht_tank.mn_middle 	= ((float(d1['manual_mid'])-32)*5/9)
							else:
								dht_tank.mn_middle 	= '0'

							if (d1['manual_bottom'])>0:
								dht_tank.mn_bottom 	= ((float(d1['manual_bottom'])-32)*5/9)
							else:
								dht_tank.mn_bottom 	= '0'

							if (d1['cond_temp'])>0:
								dht_tank.condensate_temp = ((float(d1['cond_temp'])-32)*5/9)
							else:
								dht_tank.condensate_temp = '0'
							if avg_temp!=0:
								dht_tank.avg_temp 			= (avg_temp-32)*5/9
						else:
							dht_tank.rt_top   			= (d1['remote_top'])
					 		dht_tank.rt_middle 			= (d1['remote_mid'])
					 		dht_tank.rt_bottom 			= (d1['remote_bottom'])
							dht_tank.mn_top 			= (d1['manual_top'])
							dht_tank.mn_middle 			= (d1['manual_mid'])
							dht_tank.mn_bottom 			= (d1['manual_bottom'])
							dht_tank.condensate_temp 	= (d1['cond_temp'])
							dht_tank.avg_temp 			= avg_temp

						dht_tank.remote 			= remote
						dht_tank.manual 			= manual

						dht_tank.save()

				elif remote==0 and manual==1:
					if not d1['cargo_qty']:
						d1['cargo_qty'] = 0.0
					if not d1['manual_top']:
						d1['manual_top']= 0.0
					if not d1['manual_mid']:
						d1['manual_mid']=0.0
					if not d1['manual_bottom']:
						d1['manual_bottom']=0.0
					if not d1['remote_top']:
						d1['remote_top'] = 0.0
					if not d1['remote_mid']:
						d1['remote_mid'] = 0.0
					if not d1['remote_bottom']:
						d1['remote_bottom']=0.0
					if not d1['cond_temp']:
						d1['cond_temp']=0.0

					tank_temp = []
					if d1['manual_top']>0:
						tank_temp.append(d1['manual_top'])
					if d1['manual_mid']>0:
						tank_temp.append(d1['manual_mid'])
					if d1['manual_bottom']>0:
						tank_temp.append(d1['manual_bottom'])
					avg_count = len(tank_temp)
					if avg_count!= 0:
						avg_temp = (float(d1['manual_top']) + float(d1['manual_mid']) + float(d1['manual_bottom']))/avg_count
					else:
						avg_temp = 0
					glen 		  				= ship.num_of_tanks
					dht_tank 	  				= models.DHT_tank_wise()
					dht_tank.tank  				= models.Tank.objects.filter(tank_name = d1['tank'])[0]
					if d1['cargo_id']:
				 		IR 							= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no = d1['cargo_id'])[0]
						dht_tank.cargo 				= IR
						dht_tank.dht_head 			= dht_ID
						dht_tank.quantity 			= d1['cargo_qty']

				 		if faren==1:
					 		if (d1['remote_top'])>0:
					 			dht_tank.rt_top = ((float(d1['remote_top'])-32)*5/9)
					 		else:
					 			dht_tank.rt_top = '0'

					 		if (d1['remote_mid'])>0:
					 			dht_tank.rt_middle 	= ((float(d1['remote_mid'])-32)*5/9)
					 		else:
					 			dht_tank.rt_middle 	= '0'

					 		if (d1['remote_bottom'])>0:
					 			dht_tank.rt_bottom 	= ((float(d1['remote_bottom'])-32)*5/9)
					 		else:
					 			dht_tank.rt_bottom 	= '0'

					 		if (d1['manual_top'])>0:
					 			dht_tank.mn_top 	= ((float(d1['manual_top'])-32)*5/9)
					 		else:
					 			dht_tank.mn_top 	= '0'

					 		if (d1['manual_mid'])>0:
								dht_tank.mn_middle 	= ((float(d1['manual_mid'])-32)*5/9)
							else:
								dht_tank.mn_middle 	= '0'

							if (d1['manual_bottom'])>0:
								dht_tank.mn_bottom 	= ((float(d1['manual_bottom'])-32)*5/9)
							else:
								dht_tank.mn_bottom 	= '0'

							if (d1['cond_temp'])>0:
								dht_tank.condensate_temp = ((float(d1['cond_temp'])-32)*5/9)
							else:
								dht_tank.condensate_temp = '0'
							if avg_temp!=0:
								dht_tank.avg_temp 			= (avg_temp-32)*5/9
						else:
							dht_tank.rt_top   			= (d1['remote_top'])
					 		dht_tank.rt_middle 			= (d1['remote_mid'])
					 		dht_tank.rt_bottom 			= (d1['remote_bottom'])
							dht_tank.mn_top 			= (d1['manual_top'])
							dht_tank.mn_middle 			= (d1['manual_mid'])
							dht_tank.mn_bottom 			= (d1['manual_bottom'])
							dht_tank.condensate_temp 	= (d1['cond_temp'])
							dht_tank.avg_temp 			= avg_temp

						dht_tank.remote 			= remote
						dht_tank.manual 			= manual
						dht_tank.save()

				elif remote==0 and manual==0:
					if not d1['cargo_qty']:
						d1['cargo_qty'] = 0.0
					if not d1['remote_top']:
						d1['remote_top'] = 0.0
					if not d1['remote_mid']:
						d1['remote_mid'] = 0.0
					if not d1['remote_bottom']:
						d1['remote_bottom']=0.0
					if not d1['manual_top']:
						d1['manual_top']= 0.0
					if not d1['manual_mid']:
						d1['manual_mid']=0.0
					if not d1['manual_bottom']:
						d1['manual_bottom']=0.0
					if not d1['cond_temp']:
						d1['cond_temp']=0.0

					tank_temp=[]
					if d1['remote_top']>0:
						tank_temp.append(d1['remote_top'])
					if d1['remote_mid']>0:
						tank_temp.append(d1['remote_mid'])
					if d1['remote_bottom']>0:
						tank_temp.append(d1['remote_bottom'])
					if d1['manual_top']>0:
						tank_temp.append(d1['manual_top'])
					if d1['manual_mid']>0:
						tank_temp.append(d1['manual_mid'])
					if d1['manual_bottom']>0:
						tank_temp.append(d1['manual_bottom'])

					avg_count = len(tank_temp)
					if avg_count!= 0:
						avg_temp = (float(d1['remote_top']) + float(d1['remote_mid']) + float(d1['remote_bottom']) + float(d1['manual_top']) + float(d1['manual_mid']) +  float(d1['manual_bottom']))/avg_count
					else:
						avg_temp = 0
					glen 						= ship.num_of_tanks
					dht_tank 					= models.DHT_tank_wise()
					dht_tank.tank 				= models.Tank.objects.filter(tank_name = d1['tank'])[0]
					#print '__________',d1['cargo_id']
					if d1['cargo_id']:
				 		IR 							= models.InitialReport.objects.filter(voyage = voyage_id, cargo_grade_no = d1['cargo_id'])[0]
						dht_tank.cargo 				= IR
						dht_tank.dht_head 			= dht_ID
						dht_tank.quantity 			= d1['cargo_qty']
				 		if faren==1:
					 		if (d1['remote_top'])>0:
					 			dht_tank.rt_top = ((float(d1['remote_top'])-32)*5/9)
					 		else:
					 			dht_tank.rt_top = '0'

					 		if (d1['remote_mid'])>0:
					 			dht_tank.rt_middle 	= ((float(d1['remote_mid'])-32)*5/9)
					 		else:
					 			dht_tank.rt_middle 	= '0'

					 		if (d1['remote_bottom'])>0:
					 			dht_tank.rt_bottom 	= ((float(d1['remote_bottom'])-32)*5/9)
					 		else:
					 			dht_tank.rt_bottom 	= '0'

					 		if (d1['manual_top'])>0:
					 			dht_tank.mn_top 	= ((float(d1['manual_top'])-32)*5/9)
					 		else:
					 			dht_tank.mn_top 	= '0'

					 		if (d1['manual_mid'])>0:
								dht_tank.mn_middle 	= ((float(d1['manual_mid'])-32)*5/9)
							else:
								dht_tank.mn_middle 	= '0'

							if (d1['manual_bottom'])>0:
								dht_tank.mn_bottom 	= ((float(d1['manual_bottom'])-32)*5/9)
							else:
								dht_tank.mn_bottom 	= '0'

							if (d1['cond_temp'])>0:
								dht_tank.condensate_temp = ((float(d1['cond_temp'])-32)*5/9)
							else:
								dht_tank.condensate_temp = '0'
							if avg_temp!=0:
								dht_tank.avg_temp 			= (avg_temp-32)*5/9
						else:
							dht_tank.rt_top   			= (d1['remote_top'])
					 		dht_tank.rt_middle 			= (d1['remote_mid'])
					 		dht_tank.rt_bottom 			= (d1['remote_bottom'])
							dht_tank.mn_top 			= (d1['manual_top'])
							dht_tank.mn_middle 			= (d1['manual_mid'])
							dht_tank.mn_bottom 			= (d1['manual_bottom'])
							dht_tank.condensate_temp 	= (d1['cond_temp'])
							dht_tank.avg_temp 			= avg_temp

						dht_tank.remote 			= remote
						dht_tank.manual 			= manual
						dht_tank.save()

				elif remote==1 and manual==1:
					if not d1['cargo_qty']:
						d1['cargo_qty'] = 0.0
					if not d1['remote_top']:
						d1['remote_top'] = 0.0
					if not d1['remote_mid']:
						d1['remote_mid'] = 0.0
					if not d1['remote_bottom']:
						d1['remote_bottom']=0.0
					if not d1['manual_top']:
						d1['manual_top']= 0.0
					if not d1['manual_mid']:
						d1['manual_mid']=0.0
					if not d1['manual_bottom']:
						d1['manual_bottom']=0.0
					if not d1['cond_temp']:
						d1['cond_temp']=0.0

					tank_temp=[]
					if d1['remote_top']>0:
						tank_temp.append(d1['remote_top'])
					if d1['remote_mid']>0:
						tank_temp.append(d1['remote_mid'])
					if d1['remote_bottom']>0:
						tank_temp.append(d1['remote_bottom'])
					if d1['manual_top']>0:
						tank_temp.append(d1['manual_top'])
					if d1['manual_mid']>0:
						tank_temp.append(d1['manual_mid'])
					if d1['manual_bottom']>0:
						tank_temp.append(d1['manual_bottom'])

					avg_count = len(tank_temp)
					if avg_count!= 0:
						avg_temp = (float(d1['remote_top']) + float(d1['remote_mid']) + float(d1['remote_bottom']) + float(d1['manual_top']) + float(d1['manual_mid']) +  float(d1['manual_bottom']))/avg_count
					else:
						avg_temp = 0
					glen 						= ship.num_of_tanks
					dht_tank 					= models.DHT_tank_wise()
					dht_tank.tank 				= models.Tank.objects.filter(tank_name = d1['tank'])[0]
					if d1['cargo_id']:
				 		IR 							= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no = d1['cargo_id'])[0]
						dht_tank.cargo 				= IR
						dht_tank.dht_head 			= dht_ID
						dht_tank.quantity 			= d1['cargo_qty']
				 		if faren==1:
					 		if (d1['remote_top'])>0:
					 			dht_tank.rt_top = ((float(d1['remote_top'])-32)*5/9)
					 		else:
					 			dht_tank.rt_top = '0'

					 		if (d1['remote_mid'])>0:
					 			dht_tank.rt_middle 	= ((float(d1['remote_mid'])-32)*5/9)
					 		else:
					 			dht_tank.rt_middle 	= '0'

					 		if (d1['remote_bottom'])>0:
					 			dht_tank.rt_bottom 	= ((float(d1['remote_bottom'])-32)*5/9)
					 		else:
					 			dht_tank.rt_bottom 	= '0'

					 		if (d1['manual_top'])>0:
					 			dht_tank.mn_top 	= ((float(d1['manual_top'])-32)*5/9)
					 		else:
					 			dht_tank.mn_top 	= '0'

					 		if (d1['manual_mid'])>0:
								dht_tank.mn_middle 	= ((float(d1['manual_mid'])-32)*5/9)
							else:
								dht_tank.mn_middle 	= '0'

							if (d1['manual_bottom'])>0:
								dht_tank.mn_bottom 	= ((float(d1['manual_bottom'])-32)*5/9)
							else:
								dht_tank.mn_bottom 	= '0'

							if (d1['cond_temp'])>0:
								dht_tank.condensate_temp = ((float(d1['cond_temp'])-32)*5/9)
							else:
								dht_tank.condensate_temp = '0'
							if avg_temp!=0:
								dht_tank.avg_temp 			= (avg_temp-32)*5/9
						else:
							dht_tank.rt_top   			= (d1['remote_top'])
					 		dht_tank.rt_middle 			= (d1['remote_mid'])
					 		dht_tank.rt_bottom 			= (d1['remote_bottom'])
							dht_tank.mn_top 			= (d1['manual_top'])
							dht_tank.mn_middle 			= (d1['manual_mid'])
							dht_tank.mn_bottom 			= (d1['manual_bottom'])
							dht_tank.condensate_temp 	= (d1['cond_temp'])
							dht_tank.avg_temp 			= avg_temp

						dht_tank.remote 			= remote
						dht_tank.manual 			= manual
						dht_tank.save()
			#for Actual Act Temp
			dht_heads 			= models.DHT_head.objects.filter(voyage = voyage).select_related('next_port').exclude(lat=None).order_by('date')
			dht_trans 			= models.DHT_tank_wise.objects.filter( dht_head = dht_heads).select_related('tank', 'cargo__cargo_grade')
			counter = 0
			for dht_head in dht_heads:
				#print dht_head.date
				dh_data = {
					'url' 							: 	"/hb/view_dht/?dht_id="+str(dht_head.id),
					'date'							:	(dht_head.date),
					'air_temp'						:	dht_head.air_temp,
					'sea_temp'						:	dht_head.sea_temp,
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
					'eta_next_port'					:	dht_head.eta_next_port,
					'heating_hours'					:	dht_head.heating_hours,
					'ch_FO'							:	dht_head.ch_FO,
					'ch_MGO'						:	dht_head.ch_MGO,
					'ch_LSFO'						:	dht_head.ch_LSFO,
					'ch_LSMGO'						:	dht_head.ch_LSMGO,
					'ch_vlsfo'						: 	dht_head.ch_vlsfo,
					'ch_ulsfo'						: 	dht_head.ch_ulsfo,
					'ch_total_consumption'			:	dht_head.ch_total_consumption,
					'power_FO'						:	dht_head.power_FO,
					'power_MGO'						:	dht_head.power_MGO,
					'power_LSFO'					:	dht_head.power_LSFO,
					'power_LSMGO'					:	dht_head.power_LSMGO,
					'power_total_consumption'		:	dht_head.power_total_consumption,
					'port_next'						:	dht_head.port_next,
					'remark'						:	dht_head.remark,
					'idl'							:	dht_head.idl
				}

			DHT_tank_wise = []
			for dt in dht_trans:
				if dt.dht_head_id == dht_head.id:
					DHT_tank_wise.append(dt)


			dht_trans_data=[]
			dht_grade_wise_data=[]
			for dht_id in DHT_tank_wise:
				dht_trans_data.append({
					'tank'				:	dht_id.tank.tank_name,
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
					'manual' 			:	dht_id.manual,
				})

			if remote==1 and manual==0:
				dht_grade_wise_data = find_remote_temp(DHT_tank_wise, dht_head.voyage.total_grades)
				#print 'remote wala'

			elif remote==0 and manual==0:
				dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)
				#print 'default wala'

			elif remote==0 and manual==1:
				dht_grade_wise_data = find_manual_temp(DHT_tank_wise, dht_head.voyage.total_grades)
				#print 'manual wala'

			voyage_id 	= voyage.id
			query 		= "SELECT ID,date from hb_dht_head where voyage_id='"+str(voyage_id)+"' and DATE='"+str(dht_date)+"' and lat is not null"
			cursor 		= connection.cursor()
			cursor.execute(query)
			rows 		= cursor.fetchall()
			dhtdate 	= rows[0][1]
			dht_tank 	= models.DHT_tank_wise.objects.filter(dht_head_id = rows[0])
			voyage 		= models.Voyage.objects.filter(id=voyage_id)[0]
			grade 		= find_grade_temp(dht_tank,voyage.total_grades)
			for g in grade:
				if g['avg_temp']!=0:
					ir 						= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=g['cargo_grade_no'])[0]
					ir.current_temp_actual  = round(g['avg_temp'],2)
					ir.save()

			# #for checking MAX update Date from hb_cargoheatingplan
			qy_Dnt  	= "SELECT date from hb_cargoheatingplan where voyage_id= '"+str(voyage_id)+"' and temperature<>'0' and date='"+str(dht_date)+"' and update_date=(SELECT MAX(update_date) FROM hb_cargoheatingplan where voyage_id= '"+str(voyage_id)+"' AND temperature<>'0')"
			cursor  	= connection.cursor()
			cursor.execute(qy_Dnt)
			proj_date   = cursor.fetchone()
			try:
				projdate  = proj_date[0]
			except:
				projdate  = None

			# #for checking MAX update Date from hb_cargoheatingplan
			qy_Cnt   = "SELECT date from hb_cargoheatingplan where voyage_id= '"+str(voyage_id)+"'"
			cursor   = connection.cursor()
			cursor.execute(qy_Cnt)
			chp_date = cursor.fetchone()
			try:
				chpdate  = chp_date[0]
			except:
				chpdate  = None

			query 	= "SELECT ID,date from hb_dht_head where voyage_id='"+str(voyage_id)+"' and DATE='"+str(dht_date)+"' and lat is not null"
			cursor 	= connection.cursor()
			cursor.execute(query)
			rows 	= cursor.fetchone()[1]
			dhtdate = rows
			if dhtdate==projdate:
				dhtdate=dht_date
			else:
				dhtdate = projdate

			compldate   = "SELECT pv_complete_date FROM hb_voyage WHERE id='"+str(voyage_id)+"'"
			cursor 	= connection.cursor()
			cursor.execute(compldate)
			complete_date 	= cursor.fetchone()[0]
			if chpdate==None and rows==None and complete_date==None:
				remark = 'Req. DHT'
			elif chpdate==None and rows!="" and complete_date==None:
				remark = 'Req. CHP'
			elif chpdate!='' and rows!="" and complete_date==None:
				remark = 'CHP Updated'
			elif chpdate!='' and rows!="" and complete_date!="":
				remark = 'PV Completed'

			remqry   		= "SELECT id,remark FROM hb_voyage WHERE id='"+str(voyage_id)+"'"
			cursor 			= connection.cursor()
			cursor.execute(remqry)
			rem 			= cursor.fetchone()[0]
			remdb 		 	= models.Voyage.objects.filter(id=rem)[0]
			remdb.remark 	= remark
			remdb.save()

			# #for Actual Proj Temp
			query 	= "SELECT temperature,voyage_id,cargo_id,date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date='"+str(dht_date)+"' group by cargo_id"
			cursor 	= connection.cursor()
			cursor.execute(query)
			rws 	 = cursor.fetchall()
			if rws:
				chp_temp = models.CargoHeatingPlan.objects.filter(date=rws[0][3])[0]
				voyage 	 = models.Voyage.objects.filter(id=voyage_id)[0]
				grd = voyage.total_grades
				for g in range(0,grd):
					irp 				  = models.InitialReport.objects.filter(voyage=rws[g][1],id=rws[g][2])[0]
					try:
						irp.current_temp_proj = round(rws[g][0],2)
					except:
						irp.current_temp_proj = 0
					irp.save()

			query   	= "SELECT SUM(boiler_cargo_heating_foc),voyage_id FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"'"
			cursor 		= connection.cursor()
			cursor.execute(query)
			rw 	       	= cursor.fetchall()
			voyage_id  	= rw[0][1]
			foc_db	   	= models.Voyage.objects.filter(id=voyage_id)[0]
			if rw[0]:
				foc_db.foc_total_actual = round(rw[0][0],2)
			else:
				foc_db.foc_total_actual = 0
			foc_db.save()

			chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
			chp_end_date = str(chp_date.chp_end_date)[0:20]
			latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
			latest_date  = latest_date.update_date

			query   	= "SELECT SUM(foc),voyage_id FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"'"
			cursor 		= connection.cursor()
			cursor.execute(query)
			rs 	       	= cursor.fetchall()
			voyage_id  	= rs[0][1]
			v 		   	= models.Voyage.objects.filter(id=voyage_id)[0]
			v.foc_total_proj = round(rs[0][0],2)
			v.save()
			#print '______###',query

			#for checking updated DHT Date and CHP Date
			QryDate    			= "SELECT MAX(date) as date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and update_date=(SELECT MAX(update_date) FROM hb_cargoheatingplan where voyage_id= '"+str(voyage_id)+"')"
			cursor 	   			= connection.cursor()
			cursor.execute(QryDate)
			compDate   			= cursor.fetchall()
			cte   				= models.Voyage.objects.filter(id=voyage_id)[0]
			cte.chp_update_date = compDate[0][0]
			cte.dht_update_date = dht_date

			cte.save()

			return HttpResponse(json.dumps('ok'))

		else:
			if dht_date =='':
				return HttpResponse(json.dumps("Please Select DHT Date!!!... Kripya Date daalne ke poorva hi button dabaye..."))

			voyage_id 	= request.POST['voyage_id']
			voyage 		= models.Voyage.objects.filter(id = voyage_id)[0]
			ship 		= voyage.ship
			CHK_Date	= models.DHT_head.objects.filter(voyage_id= voyage_id,date=dht_date).count()
			Tanks       = models.DHT_tank_wise.objects.filter(dht_head_id=dht_ID).count()
			if CHK_Date!= 0 and idl!=1:
				dht = models.DHT_head.objects.filter(voyage_id= voyage_id,date=dht_date).first()
				#return HttpResponse("DHT already Exist")
			else:
				dht  = models.DHT_head() #for calling DHT Head


			data2_new = {}
			for d in data2:
				data2_new[d['rows']] = d['data']


			dht.date 								=	dht_date
			dht.voyage_id 							=	voyage_id
			if data2_new['BC Cargo Heating']:
				dht.boiler_cargo_heating_foc 		=	data2_new['BC Cargo Heating']
			else:
				dht.boiler_cargo_heating_foc 		=	0

			if 	data2_new['BC Non Cargo Heating']:
				dht.boiler_non_cargo_heating_foc	=	data2_new['BC Non Cargo Heating']
			else:
				dht.boiler_non_cargo_heating_foc	=	0

			if data2_new['ME & Aux']:
				dht.foc_me_aux						=	data2_new['ME & Aux']
			else:
				dht.foc_me_aux						=	0

			if 	data2_new['FO ROB']:
				dht.fo_rob							=	data2_new['FO ROB']
			else:
				dht.fo_rob							=	0

			if data2_new['Deck Main Steam Pressure']:
				dht.steam_pressure_dm				=	data2_new['Deck Main Steam Pressure']
			else:
				dht.steam_pressure_dm				=	0

			if data2_new['Deck Main Cond Temp']:
				dht.condensate_temp_dm				=	data2_new['Deck Main Cond Temp']
			else:
				dht.condensate_temp_dm				=	0

			if data2_new['Latitude']:
				dht.lat  							= data2_new['Latitude']
			else:
				dht.lat 							= 0

			if data2_new['Longitude']:
				dht.lon  							= data2_new['Longitude']
			else:
				dht.lon 							= 0

			if data2_new['Deck Main Steam Temp']:
				dht.steam_temp_dm					=	data2_new['Deck Main Steam Temp']
			else:
				dht.steam_temp_dm					=	0

			if data2_new['Next Port']:
				dht.port_next						=	data2_new['Next Port']
			else:
				dht.port_next						=	0

			if data2_new['ETA Next Disch Port'] and data2_new['ETA Next Disch Port'] is not None:
				dht.eta_next_port					=	data2_new['ETA Next Disch Port']
			# else:
			# 	dht.eta_next_port					=	0
			# else:
			# 	return HttpResponse(json.dumps("Please enter ETA next disch. Port"))
			if data2_new['Cargo Heating']:
				dht.heating_hours					=	data2_new['Cargo Heating']
			else:
				dht.heating_hours					=	0

			if data2_new['Av Air Temp']:
				dht.air_temp 						=	data2_new['Av Air Temp']
			else:
				dht.air_temp 						=	0

			if data2_new['Av SW Temp']:
				dht.sea_temp 						=	data2_new['Av SW Temp']
			else:
				dht.sea_temp 						=	0

			if data2_new['Wind Force']:
				dht.wind_force 						=	data2_new['Wind Force']
			else:
				dht.wind_force 						=	0

			if data2_new['Deck Wetness']:
				dht.deck_wetness 					=	data2_new['Deck Wetness']
			else:
				dht.deck_wetness 					=	0

			if data2_new['Rel Wind Dir']:
				dht.wind_direction 					=	data2_new['Rel Wind Dir']
			else:
				dht.wind_direction 					=	0

			if data2_new['Latitude']:
				dht.lat 							=	data2_new['Latitude']
			else:
				dht.lat 							=	0

			if data2_new['Longitude']:
				dht.lon 							=	data2_new['Longitude']
			else:
				dht.lon 							=	0

			if data2_new['Av Vessel Speed']:
				dht.vessel_speed 					=	data2_new['Av Vessel Speed']
			else:
				dht.vessel_speed 					=	0

			if data5[0]['fo']:
				dht.ch_FO 							=	data5[0]['fo']
			else:
				dht.ch_FO   = 0
				data5[0]['fo'] = 0

			if data5[0]['lsfo']:
				dht.ch_LSFO 						=	data5[0]['lsfo']
			else:
				dht.ch_LSFO =0
				data5[0]['lsfo'] = 0

			if data5[0]['lsmdo']:
				dht.ch_MDO 							=	data5[0]['lsmdo']
			else:
				dht.ch_MDO=0
				data5[0]['lsmdo'] = 0

			if data5[0]['mgo']:
				dht.ch_MGO 							=	data5[0]['mgo']
			else:
				dht.ch_MGO=0
				data5[0]['mgo'] = 0

			if data5[0]['lsmgo']:
				dht.ch_LSMGO 						=	data5[0]['lsmgo']
			else:
				dht.ch_LSMGO=0
				data5[0]['lsmgo'] = 0


			if data5[0]['vlsfo']:
				dht.ch_vlsfo 						=	data5[0]['vlsfo']
			else:
				dht.ch_vlsfo=0
				data5[0]['vlsfo'] = 0

			if data5[0]['ulsfo']:
				dht.ch_ulsfo 						=	data5[0]['ulsfo']
			else:
				dht.ch_ulsfo = 0
				data5[0]['ulsfo'] = 0

			# if blank_dht!=0:
			# 	blank_dht = 1
			# 	dht_ID.blank_dht = blank_dht
			# else:
			# 	blank_dht = None
			# 	dht_ID.blank_dht = blank_dht


			ch_total_consumption	 =	(float(data5[0]['fo']) + float(data5[0]['lsfo']) + float(data5[0]['lsmdo']) + float(data5[0]['mgo']) + float(data5[0]['lsmgo']) + float(data5[0]['vlsfo']) + float(data5[0]['ulsfo']))
			dht.ch_total_consumption = 	ch_total_consumption
			#dht.remark 				 =	remark
			if data2_new['Remark']:
				dht.remark 			 =	data2_new['Remark'] #"Remark"
			else:
				dht.remark 			 =	None

			dht.idl 				 =	idl
			dht.save()

			rob 						= models.DHT_ROBS()
			rob.dht						= dht

			try:
				rob.rob_hsfo           	= rob_hsfo1
				rob.rob_lsfo           	= rob_lsfo1
				rob.rob_lsmgo           = rob_lsmgo1
				rob.rob_mgo           	= rob_mgo1
				rob.rob_mdo           	= rob_lsmdo1
				rob.rob_ulsfo           = rob_ulsfo1
				rob.rob_vlsfo           = rob_vlsfo1
			except:
				rob.rob_hsfo           	= 0
				rob.rob_lsfo           	= 0
				rob.rob_lsmgo           = 0
				rob.rob_mgo           	= 0
				rob.rob_mdo           	= 0
				rob.rob_ulsfo           = 0
				rob.rob_vlsfo           = 0
			
			try:
				rob.ae_hsfo           	= ae_hsfo1
				rob.ae_lsfo           	= ae_lsfo1
				rob.ae_lsmgo 			= ae_lsmgo1
				rob.ae_mgo           	= ae_mgo1
				rob.ae_mdo           	= ae_lsmdo1
				rob.ae_ulsfo           	= ae_ulsfo1
				rob.ae_vlsfo           	= ae_vlsfo1
			except:
				rob.ae_hsfo           	= 0
				rob.ae_lsfo           	= 0
				rob.ae_lsmgo 			= 0
				rob.ae_mgo           	= 0
				rob.ae_mdo           	= 0
				rob.ae_ulsfo           	= 0
				rob.ae_vlsfo           	= 0
			
			try:
				rob.me_hsfo           	= me_hsfo1
				rob.me_lsfo           	= me_lsfo1
				rob.me_lsmgo         	= me_lsmgo1
				rob.me_mgo           	= me_mgo1
				rob.me_mdo          	= me_lsmdo1
				rob.me_ulsfo        	= me_ulsfo1
				rob.me_vlsfo            = me_vlsfo1
			except:
				rob.me_hsfo           	= 0
				rob.me_lsfo           	= 0
				rob.me_lsmgo         	= 0
				rob.me_mgo           	= 0
				rob.me_mdo          	= 0
				rob.me_ulsfo        	= 0
				rob.me_vlsfo            = 0
			
			try:
				rob.cargo_hsfo          = cargo_hsfo1
				rob.cargo_lsfo          = cargo_lsfo1
				rob.cargo_lsmgo         = cargo_lsmgo1
				rob.cargo_mgo           = cargo_mgo1
				rob.cargo_mdo           = cargo_lsmdo1
				rob.cargo_ulsfo         = cargo_ulsfo1
				rob.cargo_vlsfo         = cargo_vlsfo1
			except:
				rob.cargo_hsfo          = 0
				rob.cargo_lsfo          = 0
				rob.cargo_lsmgo         = 0
				rob.cargo_mgo           = 0
				rob.cargo_mdo           = 0
				rob.cargo_ulsfo         = 0
				rob.cargo_vlsfo         = 0

			try:
				rob.power_hsfo          = power_hsfo1
				rob.power_lsfo          = power_lsfo1
				rob.power_lsmgo         = power_lsmgo1
				rob.power_mgo           = power_mgo1
				rob.power_mdo           = power_lsmdo1
				rob.power_ulsfo         = power_ulsfo1
				rob.power_vlsfo         = power_vlsfo1
			except:
				rob.power_hsfo          = 0
				rob.power_lsfo          = 0
				rob.power_lsmgo         = 0
				rob.power_mgo           = 0
				rob.power_mdo           = 0
				rob.power_ulsfo         = 0
				rob.power_vlsfo         = 0

			try:
				rob.boiler_other_hsfo   = boiler_other_hsfo1
				rob.boiler_other_lsfo   = boiler_other_lsfo1
				rob.boiler_other_lsmgo  = boiler_other_lsmgo1
				rob.boiler_other_mgo    = boiler_other_mgo1
				rob.boiler_other_mdo    = boiler_other_lsmdo1
				rob.boiler_other_ulsfo  = boiler_other_ulsfo1
				rob.boiler_other_vlsfo  = boiler_other_vlsfo1
			except:
				rob.boiler_other_hsfo   = 0
				rob.boiler_other_lsfo   = 0
				rob.boiler_other_lsmgo  = 0
				rob.boiler_other_mgo    = 0
				rob.boiler_other_mdo    = 0
				rob.boiler_other_ulsfo  = 0
				rob.boiler_other_vlsfo  = 0

			try:
				rob.other_hsfo          = other_hsfo1
				rob.other_lsfo          = other_lsfo1
				rob.other_lsmgo         = other_lsmgo1
				rob.other_mgo           = other_mgo1
				rob.other_mdo           = other_lsmdo1
				rob.other_ulsfo         = other_ulsfo1
				rob.other_vlsfo         = other_vlsfo1
			except:
				rob.other_hsfo          = 0
				rob.other_lsfo          = 0
				rob.other_lsmgo         = 0
				rob.other_mgo           = 0
				rob.other_mdo           = 0
				rob.other_ulsfo         = 0
				rob.other_vlsfo         = 0
			rob.save()

			# rob.rob_hsfo  				= hsfo_rob
			# rob.rob_lsfo  				= lsfo_rob
			# rob.rob_lsmgo  				= lsmgo_rob
			# rob.rob_mgo  				= mgo_rob
			# rob.rob_mdo  				= lsmdo_rob
			# rob.rob_ulsfo  				= ulsfo_rob
			# rob.rob_vlsfo  				= vlsfo_rob
			
			# rob.ae_hsfo  				= ae_hsfo_rob
			# rob.ae_lsfo  				= ae_lsfo_rob
			# rob.ae_lsmgo  				= ae_lsmgo_rob
			# rob.ae_mgo  				= ae_mgo_rob 
			# rob.ae_mdo  				= ae_lsmdo_rob
			# rob.ae_ulsfo  				= ae_ulsfo_rob
			# rob.ae_vlsfo  				= ae_vlsfo_rob
			
			# rob.me_hsfo  				= me_hsfo_rob
			# rob.me_lsfo  				= me_lsfo_rob
			# rob.me_lsmgo  				= me_lsmgo_rob
			# rob.me_mgo  				= me_mgo_rob
			# rob.me_mdo  				= me_lsmdo_rob
			# rob.me_ulsfo  				= me_ulsfo_rob
			# rob.me_vlsfo  				= me_vlsfo_rob
			
			
			# rob.boiler_hsfo_rob	 		= boiler_hsfo_rob
			# rob.boiler_lsfo_rob	 		= boiler_lsfo_rob
			# rob.boiler_vlsfo_rob	 	= boiler_vlsfo_rob
			# rob.boiler_ulsfo_rob	 	= boiler_ulsfo_rob
			# rob.boiler_mgo_rob	 		= boiler_mgo_rob
			# rob.boiler_lsmgo_rob	 	= boiler_lsmgo_rob
			# rob.boiler_lsmdo_rob	 	= boiler_lsmdo_rob
			
			# rob.power_hsfo	 			= rec_hsfo_rob
			# rob.power_lsfo	 			= rec_lsfo_rob
			# rob.power_lsmgo	 			= rec_lsmgo_rob
			# rob.power_mgo	 			= rec_mgo_rob
			# rob.power_mdo	 			= rec_lsmdo_rob
			# rob.power_ulsfo	 			= rec_ulsfo_rob
			# rob.power_vlsfo	 			= rec_vlsfo_rob

			# rob.boiler_other_hsfo	 	= without_hsfo_rob
			# rob.boiler_other_lsfo	 	= without_lsfo_rob
			# rob.boiler_other_lsmgo	 	= without_vlsfo_rob
			# rob.boiler_other_mgo	 	= without_ulsfo_rob
			# rob.boiler_other_mdo	 	= without_mgo_rob
			# rob.boiler_other_ulsfo	 	= without_lsmgo_rob
			# rob.boiler_other_vlsfo	 	= without_lsmdo_rob
			
			# rob.boiler_other_hsfo		= other_hsfo_rob
			# rob.boiler_other_lsfo		= other_lsfo_rob
			# rob.boiler_other_lsmgo	 	= other_lsmgo_rob
			# rob.boiler_other_mgo	 	= other_mgo_rob
			# rob.boiler_other_mdo		= other_lsmdo_rob
			# rob.boiler_other_ulsfo	 	= other_ulsfo_rob
			# rob.boiler_other_vlsfo	 	= other_vlsfo_rob

			# rob.cargo_hsfo 				= boiler_hsfo_rob
			# rob.cargo_lsfo 				= boiler_lsfo_rob
			# rob.cargo_lsmgo 			= boiler_lsmgo_rob
			# rob.cargo_mgo 				= boiler_mgo_rob
			# rob.cargo_mdo 				= boiler_lsmdo_rob
			# rob.cargo_ulsfo 			= boiler_ulsfo_rob
			# rob.cargo_vlsfo 			= boiler_vlsfo_rob

			# rob.other_hsfo  			= other_hsfo_rob
			# rob.other_lsfo  			= other_lsfo_rob
			# rob.other_lsmgo  			= other_lsmgo_rob
			# rob.other_mgo  				= other_lsmdo_rob
			# rob.other_mdo  				= other_mgo_rob
			# rob.other_ulsfo  			= other_ulsfo_rob
			# rob.other_vlsfo  			= other_vlsfo_rob
			# rob.save()
			# rob 	   		= models.DHT_ROBS()
			# rob.dht			= dht
			# if data6[0]['rob_hsfo']:
			# 	rob.rob_hsfo  	= data6[0]['rob_hsfo']
			# if data6[0]['rob_lsfo']:
			# 	rob.rob_lsfo  	= data6[0]['rob_lsfo']
			# if data6[0]['rob_vlsfo']:
			# 	rob.rob_vlsfo 	= data6[0]['rob_vlsfo']
			# if data6[0]['rob_ulsfo']:
			# 	rob.rob_ulsfo 	= data6[0]['rob_ulsfo']
			# if data6[0]['rob_mgo']:
			# 	rob.rob_mgo 	= data6[0]['rob_mgo']
			# if data6[0]['rob_lsmgo']:
			# 	rob.rob_lsmgo 	= data6[0]['rob_lsmgo']
			# if data6[0]['rob_lsmdo']:
			# 	rob.rob_mdo 	= data6[0]['rob_lsmdo']

			# #print '========..',data6,'=======...', data6[0]['ae_hsfo']
			# if data6[0]['ae_hsfo']:
			# 	rob.ae_hsfo 	= data6[0]['ae_hsfo']
			# if data6[0]['ae_lsfo']:
			# 	rob.ae_lsfo 	= data6[0]['ae_lsfo']
			# if data6[0]['ae_vlsfo']:
			# 	rob.ae_vlsfo 	= data6[0]['ae_vlsfo']
			# if data6[0]['ae_ulsfo']:
			# 	rob.ae_ulsfo 	= data6[0]['ae_ulsfo']
			# if data6[0]['ae_mgo']:
			# 	rob.ae_mgo 		= data6[0]['ae_mgo']
			# if data6[0]['ae_lsmgo']:
			# 	rob.ae_lsmgo	= data6[0]['ae_lsmgo']
			# if data6[0]['ae_lsmdo']:
			# 	rob.ae_mdo 		= data6[0]['ae_lsmdo']




			# if data6[0]['me_hsfo']:
			# 	rob.me_hsfo 	= data6[0]['me_hsfo']
			# if data6[0]['me_lsfo']:
			# 	rob.me_lsfo 	= data6[0]['me_lsfo']
			# if data6[0]['me_vlsfo']:
			# 	rob.me_vlsfo 	= data6[0]['me_vlsfo']
			# if data6[0]['me_ulsfo']:
			# 	rob.me_ulsfo 	= data6[0]['me_ulsfo']
			# if data6[0]['me_mgo']:
			# 	rob.me_mgo 		= data6[0]['me_mgo']
			# if data6[0]['me_lsmgo']:
			# 	rob.me_lsmgo 	= data6[0]['me_lsmgo']
			# if data6[0]['me_lsmdo']:
			# 	rob.me_mdo		= data6[0]['me_lsmdo']


			# if data6[0]['cargo_hsfo']:
			# 	rob.cargo_hsfo	= data6[0]['cargo_hsfo']
			# if data6[0]['cargo_lsfo']:
			# 	rob.cargo_lsfo	= data6[0]['cargo_lsfo']
			# if data6[0]['cargo_vlsfo']:
			# 	rob.cargo_vlsfo 	= data6[0]['cargo_vlsfo']
			# if data6[0]['cargo_ulsfo']:
			# 	rob.cargo_ulsfo 	= data6[0]['cargo_ulsfo']
			# if data6[0]['cargo_mgo']:
			# 	rob.cargo_mgo	= data6[0]['cargo_mgo']
			# if data6[0]['cargo_lsmgo']:
			# 	rob.cargo_lsmgo	= data6[0]['cargo_lsmgo']
			# if data6[0]['cargo_lsmdo']:
			# 	rob.cargo_mdo	= data6[0]['cargo_lsmdo']

			# if data6[0]['power_hsfo']:
			# 	rob.power_hsfo	= data6[0]['power_hsfo']
			# if data6[0]['power_lsfo']:
			# 	rob.power_lsfo	= data6[0]['power_lsfo']
			# if data6[0]['power_vlsfo']:
			# 	rob.power_vlsfo 	= data6[0]['power_vlsfo']
			# if data6[0]['power_ulsfo']:
			# 	rob.power_ulsfo 	= data6[0]['power_ulsfo']
			# if data6[0]['power_mgo']:
			# 	rob.power_mgo	= data6[0]['power_mgo']
			# if data6[0]['power_lsmgo']:
			# 	rob.power_lsmgo	= data6[0]['power_lsmgo']
			# if data6[0]['power_lsmdo']:
			# 	rob.power_mdo	= data6[0]['power_lsmdo']




			# try:
			# 	if data6[0]['tank_hsfo']:
			# 		rob.tank_hsfo	= data6[0]['tank_hsfo']
			# 	if data6[0]['tank_lsfo']:
			# 		rob.tank_lsfo	= data6[0]['tank_lsfo']
			# 	if data6[0]['tank_vlsfo']:
			# 		rob.tank_vlsfo 	= data6[0]['tank_vlsfo']
			# 	if data6[0]['tank_ulsfo']:
			# 		rob.tank_ulsfo 	= data6[0]['tank_ulsfo']
			# 	if data6[0]['tank_mgo']:
			# 		rob.tank_mgo	= data6[0]['tank_mgo']
			# 	if data6[0]['tank_lsmgo']:
			# 		rob.tank_lsmgo	= data6[0]['tank_lsmgo']
			# 	if data6[0]['tank_lsmdo']:
			# 		rob.tank_mdo	= data6[0]['tank_lsmdo']
			# except:
			# 	pass

			# try:
			# 	if data6[0]['blst_hsfo']:
			# 		rob.blst_hsfo	= data6[0]['blst_hsfo']
			# 	if data6[0]['blst_lsfo']:
			# 		rob.blst_lsfo	= data6[0]['blst_lsfo']
			# 	if data6[0]['blst_vlsfo']:
			# 		rob.blst_vlsfo 	= data6[0]['blst_vlsfo']
			# 	if data6[0]['blst_ulsfo']:
			# 		rob.blst_ulsfo 	= data6[0]['blst_ulsfo']
			# 	if data6[0]['blst_mgo']:
			# 		rob.blst_mgo	= data6[0]['blst_mgo']
			# 	if data6[0]['blst_lsmgo']:
			# 		rob.blst_lsmgo	= data6[0]['blst_lsmgo']
			# 	if data6[0]['blst_lsmdo']:
			# 		rob.blst_mdo	= data6[0]['blst_lsmdo']
			# except:
			# 	pass


			# if data6[0]['boiler_other_hsfo']:
			# 	rob.boiler_other_hsfo	= data6[0]['boiler_other_hsfo']
			# if data6[0]['boiler_other_lsfo']:
			# 	rob.boiler_other_lsfo	= data6[0]['boiler_other_lsfo']
			# if data6[0]['boiler_other_vlsfo']:
			# 	rob.boiler_other_vlsfo 	= data6[0]['boiler_other_vlsfo']
			# if data6[0]['boiler_other_ulsfo']:
			# 	rob.boiler_other_ulsfo 	= data6[0]['boiler_other_ulsfo']
			# if data6[0]['boiler_other_mgo']:
			# 	rob.boiler_other_mgo	= data6[0]['boiler_other_mgo']
			# if data6[0]['boiler_other_lsmgo']:
			# 	rob.boiler_other_lsmgo	= data6[0]['boiler_other_lsmgo']
			# if data6[0]['boiler_other_lsmdo']:
			# 	rob.boiler_other_mdo	= data6[0]['boiler_other_lsmdo']

			# if data6[0]['other_hsfo']:
			# 	rob.other_hsfo		= data6[0]['other_hsfo']
			# if data6[0]['other_lsfo']:
			# 	rob.other_lsfo		= data6[0]['other_lsfo']
			# if data6[0]['other_vlsfo']:
			# 	rob.other_vlsfo 	= data6[0]['other_vlsfo']
			# if data6[0]['other_ulsfo']:
			# 	rob.other_ulsfo 	= data6[0]['other_ulsfo']
			# if data6[0]['other_mgo']:
			# 	rob.other_mgo		= data6[0]['other_mgo']
			# if data6[0]['other_lsmgo']:
			# 	rob.other_lsmgo		= data6[0]['other_lsmgo']
			# if data6[0]['other_lsmdo']:
			# 	rob.other_mdo		= data6[0]['other_lsmdo']
			# rob.save()

			for d1 in data1:
				# print remote,"remotava"
				# print manual,"manualava"
				# print faren,"Faren"
				if remote==1 and manual==0:
					if not d1['cargo_qty']:
						d1['cargo_qty'] = 0.0
					if not d1['remote_top']:
						d1['remote_top'] = 0.0
					if not d1['remote_mid']:
						d1['remote_mid'] = 0.0
					if not d1['remote_bottom']:
						d1['remote_bottom']=0.0
					if not d1['manual_top']:
						d1['manual_top']= 0.0
					if not d1['manual_mid']:
						d1['manual_mid']=0.0
					if not d1['manual_bottom']:
						d1['manual_bottom']=0.0
					if not d1['cond_temp']:
						d1['cond_temp']=0.0

					tank_temp=[]
					if d1['remote_top']>0:
						tank_temp.append(d1['remote_top'])
					if d1['remote_mid']>0:
						tank_temp.append(d1['remote_mid'])
					if d1['remote_bottom']>0:
						tank_temp.append(d1['remote_bottom'])
					avg_count = len(tank_temp)
					if avg_count!= 0:
						avg_temp = (float(d1['remote_top']) + float(d1['remote_mid']) + float(d1['remote_bottom']))/avg_count
					else:
						avg_temp = 0
					glen 						= ship.num_of_tanks
					dht_tank 					= models.DHT_tank_wise()
					dht_tank.tank 				= models.Tank.objects.filter(tank_name = d1['tank'])[0]
					#print d1['cargo_id']
					if d1['cargo_id']:

				 		IR 							= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no = d1['cargo_id'])[0]
						dht_tank.cargo 				= IR
						dht_tank.dht_head 			= dht
						dht_tank.quantity 			= d1['cargo_qty']

						if faren==1:
					 		if (d1['remote_top'])>0:
					 			dht_tank.rt_top = ((float(d1['remote_top'])-32)*5/9)
					 		else:
					 			dht_tank.rt_top = '0'

					 		if (d1['remote_mid'])>0:
					 			dht_tank.rt_middle 	= ((float(d1['remote_mid'])-32)*5/9)
					 		else:
					 			dht_tank.rt_middle 	= '0'

					 		if (d1['remote_bottom'])>0:
					 			dht_tank.rt_bottom 	= ((float(d1['remote_bottom'])-32)*5/9)
					 		else:
					 			dht_tank.rt_bottom 	= '0'

					 		if (d1['manual_top'])>0:
					 			dht_tank.mn_top 	= ((float(d1['manual_top'])-32)*5/9)
					 		else:
					 			dht_tank.mn_top 	= '0'

					 		if (d1['manual_mid'])>0:
								dht_tank.mn_middle 	= ((float(d1['manual_mid'])-32)*5/9)
							else:
								dht_tank.mn_middle 	= '0'

							if (d1['manual_bottom'])>0:
								dht_tank.mn_bottom 	= ((float(d1['manual_bottom'])-32)*5/9)
							else:
								dht_tank.mn_bottom 	= '0'

							if (d1['cond_temp'])>0:
								dht_tank.condensate_temp = ((float(d1['cond_temp'])-32)*5/9)
							else:
								dht_tank.condensate_temp = '0'
							if avg_temp!=0:
								dht_tank.avg_temp 			= (avg_temp-32)*5/9
						else:
							dht_tank.rt_top   			= (d1['remote_top'])
					 		dht_tank.rt_middle 			= (d1['remote_mid'])
					 		dht_tank.rt_bottom 			= (d1['remote_bottom'])
							dht_tank.mn_top 			= (d1['manual_top'])
							dht_tank.mn_middle 			= (d1['manual_mid'])
							dht_tank.mn_bottom 			= (d1['manual_bottom'])
							dht_tank.condensate_temp 	= (d1['cond_temp'])
							dht_tank.avg_temp 			= avg_temp

						dht_tank.remote 			= remote
						dht_tank.manual 			= manual

						dht_tank.save()

				elif remote==0 and manual==1:
					if not d1['cargo_qty']:
						d1['cargo_qty'] = 0.0
					if not d1['manual_top']:
						d1['manual_top']= 0.0
					if not d1['manual_mid']:
						d1['manual_mid']=0.0
					if not d1['manual_bottom']:
						d1['manual_bottom']=0.0
					if not d1['remote_top']:
						d1['remote_top'] = 0.0
					if not d1['remote_mid']:
						d1['remote_mid'] = 0.0
					if not d1['remote_bottom']:
						d1['remote_bottom']=0.0
					if not d1['cond_temp']:
						d1['cond_temp']=0.0

					tank_temp = []
					if d1['manual_top']>0:
						tank_temp.append(d1['manual_top'])
					if d1['manual_mid']>0:
						tank_temp.append(d1['manual_mid'])
					if d1['manual_bottom']>0:
						tank_temp.append(d1['manual_bottom'])
					avg_count = len(tank_temp)
					if avg_count!= 0:
						avg_temp = (float(d1['manual_top']) + float(d1['manual_mid']) + float(d1['manual_bottom']))/avg_count
					else:
						avg_temp = 0
					glen 		  				= ship.num_of_tanks
					dht_tank 	  				= models.DHT_tank_wise()
					dht_tank.tank  				= models.Tank.objects.filter(tank_name = d1['tank'])[0]
					if d1['cargo_id']:
				 		IR 							= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no = d1['cargo_id'])[0]
						dht_tank.cargo 				= IR
						dht_tank.dht_head 			= dht
						dht_tank.quantity 			= d1['cargo_qty']

				 		if faren==1:
					 		if (d1['remote_top'])>0:
					 			dht_tank.rt_top = ((float(d1['remote_top'])-32)*5/9)
					 		else:
					 			dht_tank.rt_top = '0'

					 		if (d1['remote_mid'])>0:
					 			dht_tank.rt_middle 	= ((float(d1['remote_mid'])-32)*5/9)
					 		else:
					 			dht_tank.rt_middle 	= '0'

					 		if (d1['remote_bottom'])>0:
					 			dht_tank.rt_bottom 	= ((float(d1['remote_bottom'])-32)*5/9)
					 		else:
					 			dht_tank.rt_bottom 	= '0'

					 		if (d1['manual_top'])>0:
					 			dht_tank.mn_top 	= ((float(d1['manual_top'])-32)*5/9)
					 		else:
					 			dht_tank.mn_top 	= '0'

					 		if (d1['manual_mid'])>0:
								dht_tank.mn_middle 	= ((float(d1['manual_mid'])-32)*5/9)
							else:
								dht_tank.mn_middle 	= '0'

							if (d1['manual_bottom'])>0:
								dht_tank.mn_bottom 	= ((float(d1['manual_bottom'])-32)*5/9)
							else:
								dht_tank.mn_bottom 	= '0'

							if (d1['cond_temp'])>0:
								dht_tank.condensate_temp = ((float(d1['cond_temp'])-32)*5/9)
							else:
								dht_tank.condensate_temp = '0'
							if avg_temp!=0:
								dht_tank.avg_temp 			= (avg_temp-32)*5/9
						else:
							dht_tank.rt_top   			= (d1['remote_top'])
					 		dht_tank.rt_middle 			= (d1['remote_mid'])
					 		dht_tank.rt_bottom 			= (d1['remote_bottom'])
							dht_tank.mn_top 			= (d1['manual_top'])
							dht_tank.mn_middle 			= (d1['manual_mid'])
							dht_tank.mn_bottom 			= (d1['manual_bottom'])
							dht_tank.condensate_temp 	= (d1['cond_temp'])
							dht_tank.avg_temp 			= avg_temp

						dht_tank.remote 			= remote
						dht_tank.manual 			= manual
				 		#dht_tank.avg_temp 			= avg_temp
						dht_tank.save()

				elif remote==0 and manual==0:
					if not d1['cargo_qty']:
						d1['cargo_qty'] = 0.0
					if not d1['remote_top']:
						d1['remote_top'] = 0.0
					if not d1['remote_mid']:
						d1['remote_mid'] = 0.0
					if not d1['remote_bottom']:
						d1['remote_bottom']=0.0
					if not d1['manual_top']:
						d1['manual_top']= 0.0
					if not d1['manual_mid']:
						d1['manual_mid']=0.0
					if not d1['manual_bottom']:
						d1['manual_bottom']=0.0
					if not d1['cond_temp']:
						d1['cond_temp']=0.0

					tank_temp=[]
					if d1['remote_top']>0:
						tank_temp.append(d1['remote_top'])
					if d1['remote_mid']>0:
						tank_temp.append(d1['remote_mid'])
					if d1['remote_bottom']>0:
						tank_temp.append(d1['remote_bottom'])
					if d1['manual_top']>0:
						tank_temp.append(d1['manual_top'])
					if d1['manual_mid']>0:
						tank_temp.append(d1['manual_mid'])
					if d1['manual_bottom']>0:
						tank_temp.append(d1['manual_bottom'])

					avg_count = len(tank_temp)
					if avg_count!= 0:
						avg_temp = (float(d1['remote_top']) + float(d1['remote_mid']) + float(d1['remote_bottom']) + float(d1['manual_top']) + float(d1['manual_mid']) +  float(d1['manual_bottom']))/avg_count
					else:
						avg_temp = 0
					glen 						= ship.num_of_tanks
					dht_tank 					= models.DHT_tank_wise()
					dht_tank.tank 				= models.Tank.objects.filter(tank_name = d1['tank'])[0]
					#print '__________....',d1['cargo_id']
					if d1['cargo_id']:
				 		IR 							= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no = d1['cargo_id'])[0]
						dht_tank.cargo 				= IR
						dht_tank.dht_head 			= dht
						dht_tank.quantity 			= d1['cargo_qty']
				 		if faren==1:
					 		if (d1['remote_top'])>0:
					 			dht_tank.rt_top = ((float(d1['remote_top'])-32)*5/9)
					 		else:
					 			dht_tank.rt_top = '0'

					 		if (d1['remote_mid'])>0:
					 			dht_tank.rt_middle 	= ((float(d1['remote_mid'])-32)*5/9)
					 		else:
					 			dht_tank.rt_middle 	= '0'

					 		if (d1['remote_bottom'])>0:
					 			dht_tank.rt_bottom 	= ((float(d1['remote_bottom'])-32)*5/9)
					 		else:
					 			dht_tank.rt_bottom 	= '0'

					 		if (d1['manual_top'])>0:
					 			dht_tank.mn_top 	= ((float(d1['manual_top'])-32)*5/9)
					 		else:
					 			dht_tank.mn_top 	= '0'

					 		if (d1['manual_mid'])>0:
								dht_tank.mn_middle 	= ((float(d1['manual_mid'])-32)*5/9)
							else:
								dht_tank.mn_middle 	= '0'

							if (d1['manual_bottom'])>0:
								dht_tank.mn_bottom 	= ((float(d1['manual_bottom'])-32)*5/9)
							else:
								dht_tank.mn_bottom 	= '0'

							if (d1['cond_temp'])>0:
								dht_tank.condensate_temp = ((float(d1['cond_temp'])-32)*5/9)
							else:
								dht_tank.condensate_temp = '0'
							if avg_temp!=0:
								dht_tank.avg_temp 			= (avg_temp-32)*5/9
						else:
							dht_tank.rt_top   			= (d1['remote_top'])
					 		dht_tank.rt_middle 			= (d1['remote_mid'])
					 		dht_tank.rt_bottom 			= (d1['remote_bottom'])
							dht_tank.mn_top 			= (d1['manual_top'])
							dht_tank.mn_middle 			= (d1['manual_mid'])
							dht_tank.mn_bottom 			= (d1['manual_bottom'])
							dht_tank.condensate_temp 	= (d1['cond_temp'])
							dht_tank.avg_temp 			= avg_temp

						dht_tank.remote 			= remote
						dht_tank.manual 			= manual
				 		#dht_tank.avg_temp 			= avg_temp
						dht_tank.save()
				elif remote==1 and manual==1:
					print '===========remote=1 manual =1'
					if not d1['cargo_qty']:
						d1['cargo_qty'] = 0.0
					if not d1['remote_top']:
						d1['remote_top'] = 0.0
					if not d1['remote_mid']:
						d1['remote_mid'] = 0.0
					if not d1['remote_bottom']:
						d1['remote_bottom']=0.0
					if not d1['manual_top']:
						d1['manual_top']= 0.0
					if not d1['manual_mid']:
						d1['manual_mid']=0.0
					if not d1['manual_bottom']:
						d1['manual_bottom']=0.0
					if not d1['cond_temp']:
						d1['cond_temp']=0.0

					tank_temp=[]
					if d1['remote_top']>0:
						tank_temp.append(d1['remote_top'])
					if d1['remote_mid']>0:
						tank_temp.append(d1['remote_mid'])
					if d1['remote_bottom']>0:
						tank_temp.append(d1['remote_bottom'])
					if d1['manual_top']>0:
						tank_temp.append(d1['manual_top'])
					if d1['manual_mid']>0:
						tank_temp.append(d1['manual_mid'])
					if d1['manual_bottom']>0:
						tank_temp.append(d1['manual_bottom'])

					avg_count = len(tank_temp)
					if avg_count!= 0:
						avg_temp = (float(d1['remote_top']) + float(d1['remote_mid']) + float(d1['remote_bottom']) + float(d1['manual_top']) + float(d1['manual_mid']) +  float(d1['manual_bottom']))/avg_count
					else:
						avg_temp = 0
					glen 						= ship.num_of_tanks
					dht_tank 					= models.DHT_tank_wise()
					dht_tank.tank 				= models.Tank.objects.filter(tank_name = d1['tank'])[0]
					if d1['cargo_id']:
				 		IR 							= models.InitialReport.objects.filter(voyage = voyage, cargo_grade_no = d1['cargo_id'])[0]
						dht_tank.cargo 				= IR
						dht_tank.dht_head 			= dht
						dht_tank.quantity 			= d1['cargo_qty']
				 		if faren==1:
					 		if (d1['remote_top'])>0:
					 			dht_tank.rt_top = ((float(d1['remote_top'])-32)*5/9)
					 		else:
					 			dht_tank.rt_top = '0'

					 		if (d1['remote_mid'])>0:
					 			dht_tank.rt_middle 	= ((float(d1['remote_mid'])-32)*5/9)
					 		else:
					 			dht_tank.rt_middle 	= '0'

					 		if (d1['remote_bottom'])>0:
					 			dht_tank.rt_bottom 	= ((float(d1['remote_bottom'])-32)*5/9)
					 		else:
					 			dht_tank.rt_bottom 	= '0'

					 		if (d1['manual_top'])>0:
					 			dht_tank.mn_top 	= ((float(d1['manual_top'])-32)*5/9)
					 		else:
					 			dht_tank.mn_top 	= '0'

					 		if (d1['manual_mid'])>0:
								dht_tank.mn_middle 	= ((float(d1['manual_mid'])-32)*5/9)
							else:
								dht_tank.mn_middle 	= '0'

							if (d1['manual_bottom'])>0:
								dht_tank.mn_bottom 	= ((float(d1['manual_bottom'])-32)*5/9)
							else:
								dht_tank.mn_bottom 	= '0'

							if (d1['cond_temp'])>0:
								dht_tank.condensate_temp = ((float(d1['cond_temp'])-32)*5/9)
							else:
								dht_tank.condensate_temp = '0'
							if avg_temp!=0:
								dht_tank.avg_temp 			= (avg_temp-32)*5/9
						else:
							dht_tank.rt_top   			= (d1['remote_top'])
					 		dht_tank.rt_middle 			= (d1['remote_mid'])
					 		dht_tank.rt_bottom 			= (d1['remote_bottom'])
							dht_tank.mn_top 			= (d1['manual_top'])
							dht_tank.mn_middle 			= (d1['manual_mid'])
							dht_tank.mn_bottom 			= (d1['manual_bottom'])
							dht_tank.condensate_temp 	= (d1['cond_temp'])
							dht_tank.avg_temp 			= avg_temp

						dht_tank.remote 			= remote
						dht_tank.manual 			= manual
				 		#dht_tank.avg_temp 			= avg_temp

						dht_tank.save()

		#==========================for inserting ASR=============================================================================
			dht_heads 			= models.DHT_head.objects.filter(voyage = voyage).select_related('next_port').order_by('date')
			dht_trans 			= models.DHT_tank_wise.objects.filter( dht_head = dht_heads).select_related('tank', 'cargo__cargo_grade')
			counter = 0
			for dht_head in dht_heads:
				#print dht_head.date
				dh_data = {
					'url' 							: 	"/hb/view_dht/?dht_id="+str(dht_head.id),
					'date'							:	(dht_head.date),
					'air_temp'						:	dht_head.air_temp,
					'sea_temp'						:	dht_head.sea_temp,
					#'wind_force'					:	validate_wind_force(dht_head.wind_force),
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
					#'next_port'						:	find_port(dht_head.next_port,dht_head.next_port_txt),
					'eta_next_port'					:	dht_head.eta_next_port,
					'heating_hours'					:	dht_head.heating_hours,
					'ch_FO'							:	dht_head.ch_FO,
					'ch_MGO'						:	dht_head.ch_MGO,
					'ch_MDO'						:	dht_head.ch_MDO,
					'ch_LSFO'						:	dht_head.ch_LSFO,
					'ch_LSMGO'						:	dht_head.ch_LSMGO,
					'ch_ulsfo' 						: 	dht_head.ch_ulsfo,
					'ch_vlsfo'						: 	dht_head.ch_vlsfo,
					'ch_total_consumption'			:	dht_head.ch_total_consumption,
					'power_FO'						:	dht_head.power_FO,
					'power_MGO'						:	dht_head.power_MGO,
					'power_LSFO'					:	dht_head.power_LSFO,
					'power_LSMGO'					:	dht_head.power_LSMGO,
					'power_total_consumption'		:	dht_head.power_total_consumption,
					'port_next'						:	dht_head.port_next,
					'remark'						:	dht_head.remark,
					'idl'							:	dht_head.idl
				}

			DHT_tank_wise = []
			for dt in dht_trans:
				if dt.dht_head_id == dht_head.id:
					DHT_tank_wise.append(dt)


			dht_trans_data=[]
			dht_grade_wise_data=[]
			for dht_id in DHT_tank_wise:
				dht_trans_data.append({
					'tank'				:	dht_id.tank.tank_name,
					#'cargo'				:	find_cargo_grade(dht_id.cargo)[0],
					#'grade_no'			: 	find_cargo_grade(dht_id.cargo)[1],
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
					'manual' 			:	dht_id.manual,
				})

			if remote==1 and manual==0:
				dht_grade_wise_data = find_remote_temp(DHT_tank_wise, dht_head.voyage.total_grades)
				#print 'remote wala'

			elif remote==0 and manual==0:
				dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)
				#print 'default wala'

			elif remote==0 and manual==1:
				dht_grade_wise_data = find_manual_temp(DHT_tank_wise, dht_head.voyage.total_grades)
				#print 'manual wala'


			##################################################################################################################
			#for Actual Act Temp
			voyage_id 	= voyage.id
			query 		= "SELECT ID,date from hb_dht_head where voyage_id='"+str(voyage_id)+"' and DATE='"+str(dht_date)+"'"
			cursor 		= connection.cursor()
			cursor.execute(query)

			rows 		= cursor.fetchall()
			dhtdate 	= rows[0][1]
			dht_tank 	= models.DHT_tank_wise.objects.filter(dht_head_id = rows[0])
			voyage 		= models.Voyage.objects.filter(id=voyage_id)[0]
			grade 		= find_grade_temp(dht_tank,voyage.total_grades)
			for g in grade:
				ir 			= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=g['cargo_grade_no'])[0]
				ir.current_temp_actual = round(g['avg_temp'],2)
				ir.save()

			# #for checking MAX update Date from hb_cargoheatingplan
			qy_Dnt  = "SELECT date from hb_cargoheatingplan where voyage_id= '"+str(voyage_id)+"' and temperature<>'0' and date='"+str(dht_date)+"' and update_date=(SELECT MAX(update_date) FROM hb_cargoheatingplan where voyage_id= '"+str(voyage_id)+"' AND temperature<>'0')"
			cursor  = connection.cursor()
			cursor.execute(qy_Dnt)
			proj_date = cursor.fetchone()
			try:
				projdate  = proj_date[0]
			except:
				projdate   = None


			query 	= "SELECT ID,date from hb_dht_head where voyage_id='"+str(voyage_id)+"' and DATE='"+str(dht_date)+"'"
			cursor 	= connection.cursor()
			cursor.execute(query)
			rows 	= cursor.fetchone()[1]
			dhtdate = rows
			if dhtdate==projdate:
				dhtdate=dht_date
			else:
				dhtdate = projdate

			compldate   = "SELECT pv_complete_date FROM hb_voyage WHERE id='"+str(voyage_id)+"'"
			cursor 	= connection.cursor()
			cursor.execute(compldate)
			complete_date 	= cursor.fetchone()[0]
			if projdate==None and rows==None and complete_date==None:
				remark = 'Req. DHT'
			elif projdate==None and rows!="" and complete_date==None:
				remark = 'Req. CHP'
			elif projdate!='' and rows!="" and complete_date==None:
				remark = 'CHP Updated'
			elif projdate!='' and rows!="" and complete_date!="":
				remark = 'PV Completed'

			remqry   		= "SELECT id,remark FROM hb_voyage WHERE id='"+str(voyage_id)+"'"
			cursor 			= connection.cursor()
			cursor.execute(remqry)
			rem 			= cursor.fetchone()[0]
			remdb 		 	= models.Voyage.objects.filter(id=rem)[0]
			remdb.remark 	= remark
			remdb.save()

			# #for Actual Proj Temp
			query 	= "SELECT temperature,voyage_id,cargo_id,date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date='"+str(dht_date)+"' group by cargo_id"
			cursor 	= connection.cursor()
			cursor.execute(query)
			rws 	 = cursor.fetchall()
			if rws:
				chp_temp = models.CargoHeatingPlan.objects.filter(date=rws[0][3])[0]
				voyage 	 = models.Voyage.objects.filter(id=voyage_id)[0]
				grd = voyage.total_grades
				for g in range(0,grd):
					irp 				  = models.InitialReport.objects.filter(voyage=rws[g][1],id=rws[g][2])[0]
					try:
						irp.current_temp_proj = round(rws[g][0],2)
					except:
						irp.current_temp_proj = 0
					irp.save()

			query   	= "SELECT SUM(boiler_cargo_heating_foc),voyage_id FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"'"
			cursor 		= connection.cursor()
			cursor.execute(query)
			rw 	       	= cursor.fetchall()
			voyage_id  	= rw[0][1]
			foc_db	   	= models.Voyage.objects.filter(id=voyage_id)[0]
			if rw[0]:
				foc_db.foc_total_actual = round(rw[0][0],2)
			else:
				foc_db.foc_total_actual = 0
			foc_db.save()

			yunt = models.CargoHeatingPlan.objects.filter(voyage_id=voyage.id).count()
			if yunt>0:
				chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
				chp_end_date = str(chp_date.chp_end_date)[0:20]
				latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
				latest_date  = latest_date.update_date

				query   	= "SELECT SUM(foc),voyage_id FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"'"
				cursor 		= connection.cursor()
				cursor.execute(query)
				rs 	       	= cursor.fetchall()
				voyage_id  	= rs[0][1]
				v 		   	= models.Voyage.objects.filter(id=voyage_id)[0]
				v.foc_total_proj = round(rs[0][0],2)
				v.save()
				#print '______###',query
			else:
				v 		   		 = models.Voyage.objects.filter(id=voyage.id)[0]
				v.foc_total_proj = 0
				v.save()

			#for checking updated DHT Date and CHP Date
			QryDate    			= "SELECT MAX(date) as date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and update_date=(SELECT MAX(update_date) FROM hb_cargoheatingplan where voyage_id= '"+str(voyage_id)+"')"
			cursor 	   			= connection.cursor()
			cursor.execute(QryDate)
			compDate   			= cursor.fetchall()
			cte   				= models.Voyage.objects.filter(id=voyage_id)[0]
			cte.chp_update_date = compDate[0][0]
			cte.dht_update_date = dht_date

			cte.save()
			return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def dim_base(request):
	if check_user_type.check_valid(request.user):
		ship_list=models.Ship.objects.all()
		pend_ship=[]
		for s in ship_list:
			dim=models.Tank_Dimension.objects.filter(ship=s).first()
			if not dim:
				pend_ship.append({
				'ship_id'	:	s.id,
				'ship_name'	:	s.ship_name,
				'pool_name' : s.pool.pool_name,
				})
		return render_to_response("data_entry/dimension.html",{'ship_list':ship_list,'pend_ship':pend_ship})
	else:
		return HttpResponseRedirect('/hb/user_login')

def submit_dim(request):
	if check_user_type.check_valid(request.user):
		dat1 		= json.loads(request.GET['data1'])
		ship_id		= json.loads(request.GET['ship_id'])
		counter     = models.Tank_Dimension.objects.filter(ship_id=ship_id).count()

		if counter>0:
		 	dim = models.Tank_Dimension.objects.filter(ship_id=ship_id).delete()
		else:
			dim     	= models.Tank_Dimension()
		for d in dat1:
			dim     	= models.Tank_Dimension()
			if d['length']:
				dim.length 	= float(d['length'])
			else:
				dim.length  = 0
			if d['breadth']:
				dim.breadth = float(d['breadth'])
			else:
				dim.breadth = 0
			if d['height']:
				dim.height	= float(d['height'])
			else:
				dim.height 	= 0
			if d['volume']:
				dim.volume	= float(d['volume'])
			else:
				dim.volume 	= 0

			tankid 		= d['tank']
			tankID 		= models.Tank.objects.filter(tank_name= tankid)[0]
			dim.ship_id = (ship_id)
			dim.tank_id = tankID.id
			dim.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def submit_technical_spec(request):
	if check_user_type.check_valid(request.user):
		for f in request.FILES:
			ship_id  = int(request.POST['ship_id'])
			doc 	 = request.POST['ship_particular']
			if ship_id==0 or doc==0:
				return HttpResponse(json.dumps('Please Select Ship'))
			if doc!='Other':
				rt   = models.uploader.objects.filter(types=doc,ship=ship_id).all()
				if rt:
					print "yha"
					rt.delete()
			temp_file 		 = models.uploader()
			temp_file.ship 	 = int(request.POST['ship_id'])
			temp_file.types  = request.POST['ship_particular']
			temp_file.save()
			temp_file.docQ88 = request.FILES[f]
			temp_file.save()
		return HttpResponse(json.dumps('Done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def list(request):
	if check_user_type.check_valid(request.user):
	    #Handle file upload
	    ship_list = models.Ship.objects.all()
	    if request.method == 'POST':
	    	doc 	= request.POST['plan_list']
	    	ship_id = request.POST['ship_list']

	    	form = DocumentForm(request.POST, request.FILES)
	    	rt   = models.uploader.objects.filter(types=doc,ship=ship_id).first()

	    	print rt
	    	#err = models.uploader.objects.filter(types=doc,ship=ship_id)
	    	if rt:
		        if rt.types!="Other":
		        	rt.delete()

	        if form.is_valid():
	            newdoc 		 = models.uploader()
	            newdoc.ship  = request.POST['ship_list']
	            newdoc.types = request.POST['plan_list']
	            ship_id 	 = request.POST['ship_list']
		    newdoc.save()
	            newdoc.docQ88 = request.FILES['docfile']
	            newdoc.save()
	            ship_id 	  = request.POST['ship_list']
	            #print '_________',ship_id
	            # Redirect to the document list after POST
	            return HttpResponseRedirect(reverse('list'),{'ship_id':	ship_id})
	    else:
	        form = DocumentForm() # A empty, unbound form
	        ship_id = 0

	    # Load documents for the list page
	    documents = models.uploader.objects.all()
	    selected  = models.selected.objects.all().first()
	    if selected:
	    	selected_id=selected.name_id
	    else:
	    	selected_id=0

	    # Render list page with the documents and the form
	    return render_to_response(
	        'list.html',
	        {'documents': documents, 'form': form,'ship_list':ship_list,'ship_id' : selected_id},
	        context_instance=RequestContext(request)
	    )
	else:
		return HttpResponseRedirect('/hb/user_login')

def ship_ss(request):
	if check_user_type.check_valid(request.user):
		ship_id=request.GET['ship_id']
		select=models.selected.objects.all().first()
		if select:
			select.delete()
			select.name_id=ship_id
			select.save()
		else:
			select=models.selected()
			select.name_id=ship_id
			select.save()
		return HttpResponse(json.dumps("done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def doc_view(request):
	if check_user_type.check_valid(request.user):
		ship = request.GET['ship']
		doc_type  = models.uploader.objects.filter(ship=ship)
		type_name = []
		for e in doc_type:
			type_name.append({
				'docQ88'	 : str(e.docQ88)[3:],
				'type_name'	 : e.types

				})
		return HttpResponse(json.dumps(type_name))
	else:
		return HttpResponseRedirect('/hb/user_login')

def get_heating_log(request):
	if check_user_type.check_valid(request.user):
		ship_id		= request.GET['ship_id']
		pool_id 	= request.GET['id']
		client_id   = request.GET['client_id']
		coil_flag 	= models.Ship.objects.filter(id=ship_id,pool__client_id=client_id,pool_id=pool_id).first()
		ship_array  = []
		msg 		= ''
		ship_label 	= ''
		color       = ''
		try:
			if coil_flag.heating_coil_flag==True:
				ship_label 	= "Heating Coils"
				msg 		= ""
				color 		= "green"
			elif coil_flag.deck_mounted_flag==True:
				ship_label 	= "Deck Heater"
				msg 		= ""
				color 		= "orange"
			else:
		 		ship_label 	= ''
		 		msg 		= 'First find out whether it is vessel Heating Coil or Deck Heater,then fill correctly'
		 		color 		= "black"
		except:
			pass



		ship_array.append({
			'msg' 		 : msg,
			'ship_label' : ship_label,
			'color'      : color
			})


		return HttpResponse(json.dumps(ship_array))
	else:
		return HttpResponseRedirect('/hb/user_login')

def del_other(request):
	if check_user_type.check_valid(request.user):
		del_id   = request.GET['del_id']
		uploader = models.uploader.objects.filter(id=del_id).first()
		if uploader:
			uploader.delete()
		return HttpResponse(json.dumps("Done"))
	else:
		return HttpResponseRedirect('/hb/user_login')

def all_doc(request):
	if check_user_type.check_valid(request.user):
		client = models.Client.objects.all()
		cl_list=[]
		for c in client:
			cl_list.append({
				'id'		  : c.id,
				'client_name' : c.client_name,
				})

			# cl_list.append({
			# 'cl_list'		 : cl_list,
			# })

		return render_to_response("all_doc.html",{'cl_list':cl_list})
	else:
		return HttpResponseRedirect('/hb/user_login')

def call_client_list(request):
	if check_user_type.check_valid(request.user):
		client 		= request.GET['client']
		client_list = models.Client.objects.filter(id=client).first()
		pool_list   = models.Pool.objects.filter(client=client_list.id)
		ship_list   = models.Ship.objects.filter(pool=pool_list)

		type_list 	= []
		s_no 		= 1
		for w in ship_list:
			ship_id   		= w.id
			ship_name 		= w.ship_name
			chk_q88 		= models.uploader.objects.filter(ship=ship_id,types='Q88').count()
			chk_capacity 	= models.uploader.objects.filter(ship=ship_id,types='Capacity').count()
			chk_heat 		= models.uploader.objects.filter(ship=ship_id,types='HeatCharts').count()
			chk_other		= models.uploader.objects.filter(ship=ship_id,types='Other').count()
			if chk_q88!=0:
				logo = 'right'
				tag = '<i class="fa fa-check-circle-o fa-1x">'
			else:
				logo = 'wrong'
				tag = '<i class="fa fa-times-circle wrong fa-1x"></i>'

			if chk_capacity!=0:
				logo = 'right'
				tag = '<i class="fa fa-check-circle-o fa-1x">'
			else:
				logo = 'wrong'
				tag = '<i class="fa fa-times-circle wrong fa-1x"></i>'

			if chk_heat!=0:
				logo = 'right'
				tag = '<i class="fa fa-check-circle-o fa-1x">'
			else:
				logo = 'wrong'
				tag = '<i class="fa fa-times-circle wrong fa-1x"></i>'

			if chk_other!=0:
				logo = 'right'
				tag = '<i class="fa fa-check-circle-o fa-1x">'
			else:
				logo = 'wrong'
				tag = '<i class="fa fa-times-circle wrong fa-1x"></i>'



			try:
				chk_link_q88  = models.uploader.objects.filter(ship=ship_id,types='Q88').first()
				static_folder = str(chk_link_q88.docQ88).split("/documents/")
				link_only_q88 = '/static/documents/'+str(static_folder[1])
				#print '________',link_only_q88
			except:
				link_only_q88 = None

			try:
				chk_link_cap  = models.uploader.objects.filter(ship=ship_id,types='Capacity').first()
				#link_only_cap = (chk_link_cap.docQ88)
				static_folder = str(chk_link_cap.docQ88).split("/documents/")
				link_only_cap = '/static/documents/'+str(static_folder[1])
				#print '________',link_only_cap
				#print link_only_cap
			except:
				link_only_cap = None

			try:
				chk_link_heat  = models.uploader.objects.filter(ship=ship_id,types='HeatCharts').first()
				#link_only_heat = (chk_link_heat.docQ88)
				static_folder  = str(chk_link_heat.docQ88).split("/documents/")
				link_only_heat = '/static/documents/'+str(static_folder[1])
				#print '________',link_only_heat
				#print link_only_heat
			except:
				link_only_heat = None

			try:
				chk_link_other  = models.uploader.objects.filter(ship=ship_id,types='Other').first()
				#link_only_other = (chk_link_other.docQ88)
				static_folder  = str(chk_link_other.docQ88).split("/documents/")
				link_only_other = '/static/documents/'+str(static_folder[1])
				#print '________',link_only_other
				#print link_only_other
			except:
				link_only_other = None

			client = models.Client.objects.all()
			cl_list=[]
			for c in client:
				cl_list.append({
					'id'		  : c.id,
					'client_name' : c.client_name,
					})


			type_list.append({
			's_no'  		 : s_no,
			's_id'			 :	w.id,
			'ship_name' 	 : ship_name,
			'chk_q88' 		 : chk_q88,
			'chk_capacity'	 : chk_capacity,
			'chk_heat'		 : chk_heat,
			'chk_other'		 : chk_other,
			'link_only_q88'  : link_only_q88,
			'link_only_other': link_only_other,
			'link_only_heat' : link_only_heat,
			'link_only_cap'  : link_only_cap,
			'logo'			 : logo,
			'tag'			 : tag,
			})

			s_no+=1

		return HttpResponse(json.dumps(type_list))
	else:
		return HttpResponseRedirect('/hb/user_login')



def other_list(request):
	if check_user_type.check_valid(request.user):
		ship_id   = request.GET['id']
		others    = models.uploader.objects.filter(ship=ship_id,types='Other')
		view_list = []
		i=1
		for x in others:
			view_list.append({
				'id'    : x.id,
				'doc'   : '/'+str(x.docQ88)[3:],
				'types' : x.types,
				'ship'  : x.ship,
				'doc_name':'DOC No.'+str(i)
				})
			i+=1
			context={
			'view_list' : view_list
			}

		return HttpResponse(json.dumps(view_list))
	else:
		return HttpResponseRedirect('/hb/user_login')


def MasterReportEEOI_from_heatsolc(request):
	if check_user_type.check_valid(request.user):
		import MySQLdb
		import connection
		conn = connection.get_connection()
		cursor = conn.cursor(MySQLdb.cursors.DictCursor)

		try:
			year = request.GET['year']
		except:
			pass

		if year=='2015':
			start_date = '2015-01-01'
			end_date   = '2015-04-30'
		elif year=='2014':
			start_date = year+'-'+'07-01' # July
			end_date   = year+'-'+'09-30' # Sept
		else:
			start_date = year+'-'+'01-01'
			end_date   = year+'-'+'12-31'
		Qry  = "SELECT ee.*,ir.grade_no as cg_no FROM eeoi ee left join chp_trans ir on  ee.chp_id=ir.chp_id WHERE ee.pv_complete_date BETWEEN '"+str(start_date)+"' and '"+str(end_date)+"' and ee.vessel='' and ir.qty=ee.qty order by ee.chp_id"
		#print Qry
		cursor.execute(Qry)
		mr   = cursor.fetchall()
		master_array = []
		nwheat_array = []
		for x in mr:
			try:
				disch_temp  = x['dish_temp']
			except:
				disch_temp  = 0
			#print "aghgfvsgAVGYA",x['dish_temp']
			vess_name 		     = x['vess_name']
			voyage_no 		     = x['voyage_no']
			old_qty 	  		 = x['quantity']+'.0'
			day       		     = x['no_of_day_cargo']
			check_act_maintain   = x['actual_maintain']
			old_bench_maintain   = x['bench_maintain']
			old_bench_toraise    = x['bench_toraise']
			old_bench_total      = x['bench_total']


			master_array.append({

				})

			from django.db import connection
			cursor2			= connection.cursor()
			query  			= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,ir.cargo_grade_no from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id Where vg.pv_complete_date BETWEEN '"+str(start_date)+"' and '"+str(end_date)+"' and ir.cargo_grade_no='"+str(x['cg_no'])+"' and sh.ship_name='"+str(vess_name)+"' and vg.voyage_no='"+str(voyage_no)+"'"
			cursor2.execute(query)
			new_heatbank    = cursor2.fetchall()

			# for _new in new_heatbank:
			try:
				shipname = new_heatbank[0][0]
			except:
				pass
			try:
				voy_no  = new_heatbank[0][4]
			except:
				pass
			try:
				total_grade  = new_heatbank[0][3]
			except:
				pass

			try:
				quantity    = new_heatbank[0][11]
			except:
				pass

			try:
				load_temp   = new_heatbank[0][12]
			except:
				pass

			try:
				trans_temp =  new_heatbank[0][13]
			except:
				pass

			try:
				new_disch_temp  = new_heatbank[0][14]
			except:
				pass

			try:
				no_of_day  = new_heatbank[0][15]
			except:
				pass

			try:
				act_maint   = new_heatbank[0][16]
			except:
				pass

			try:
				act_total  = new_heatbank[0][17]
			except:
				pass

			try:
				proj_maint  = new_heatbank[0][18]
			except:
				pass

			try:
				proj_total  = new_heatbank[0][19]
			except:
				pass

			try:
				bench_maint = new_heatbank[0][20]
			except:
				pass

			try:
				bench_raise = new_heatbank[0][21]
			except:
				pass

			try:
				bench_total = new_heatbank[0][22]
			except:
				pass

			try:
				mtday_act  = new_heatbank[0][23]
			except:
				pass

			try:
				mtday_proj  = new_heatbank[0][24]
			except:
				pass

			try:
				mtday_bnch = new_heatbank[0][25]
			except:
				pass

			try:
				mamb_temp   = new_heatbank[0][26]
			except:
				pass

			try:
				wind_temp  = new_heatbank[0][27]
			except:
				pass

			try:
				deck_wet 	= new_heatbank[0][28]
			except:
				pass

			try:
				net_fuel = new_heatbank[0][29]
			except:
				pass

			try:
				pro_act =  new_heatbank[0][30]
			except:
				pass

			try:
				pro_proj =  new_heatbank[0][31]
			except:
				pass

			try:
				gms_day  = 	 new_heatbank[0][32]
			except:
				pass

			try:
				eeoi	=  new_heatbank[0][33]
			except:
				pass

			try:
				total_pi =  new_heatbank[0][34]
			except:
				pass

			try:
				voyage_id =  new_heatbank[0][35]
			except:
				pass
			try:
				cargo_grade_no =  new_heatbank[0][37]
			except:
				pass

			#===================================================
			if day!=no_of_day:
				check_day = 'red'
				days = no_of_day
			else:
				check_day =  'green'
				days = no_of_day

			if act_maint!=check_act_maintain:
				check_act = 'red'
				check_act_value = check_act_maintain
			else:
				check_act = 'green'
				check_act_value = check_act_maintain

			if bench_maint!=old_bench_maintain:
				check_bench_maint = 'red'
				check_bench_maint_value = bench_maint
			else:
				check_bench_maint = 'green'
				check_bench_maint_value = bench_maint

			if bench_raise!=old_bench_toraise:
				check_bench_raise = 'red'
				check_bench_raise_value = bench_raise
			else:
				check_bench_raise = 'green'
				check_bench_raise_value = bench_raise

			if bench_total!=old_bench_total:
				check_bench_total = 'red'
				check_bench_total_value = bench_total
			else:
				check_bench_total = 'green'
				check_bench_total_value = bench_total

			if old_qty!=quantity:
				check_qty = 'red'
				check_qty_value = quantity
			else:
				check_qty = 'green'
				check_qty_value = quantity
			QyFuel = "SELECT net_fuel FROM eeoi WHERE chp_id='"+str(x['chp_id'])+"' and vessel<>'' order by pv_complete_date DESC;"
			cursor.execute(QyFuel)
			fuel   = cursor.fetchall()
			for f in fuel:
				old_net_fuels = f['net_fuel']
				#print '======',old_net_fuels
			try:
				check_quantity=quantity-float(x['qty'])
			except:
				check_quantity=0.0
			if check_quantity>-0.5 and check_quantity<0.5:
				check_valid_qty='green'
			else:
				check_valid_qty='red'
			try:
				check_trans=trans_temp-float(x['transit_temp'])
			except:
				check_trans=0.0
			if check_trans>-0.5 and check_trans<0.5:
				check_valid_trans='green'
			else:
				check_valid_trans='red'

			try:
				check_load=load_temp-float(x['load_temp'])
			except:
				check_load=0.0
			if check_load>-0.5 and check_load<0.5:
				check_valid_load='green'
			else:
				check_valid_load='red'

			try:
				check_disch=new_disch_temp-float(disch_temp)
			except:
				check_disch=0.0
			if check_disch>-0.5 and check_disch<0.5:
				check_valid_disch='green'
			else:
				check_valid_disch='red'

			try:
				check_day=no_of_day-float(x['no_of_day_cargo'])
			except:
				check_day=0.0
			if check_day>-0.5 and check_day<0.5:
				check_valid_day='green'
			else:
				check_valid_day='red'

			try:
				check_maintain=act_maint-float(x['actual_maintain'])
			except:
				check_maintain=0.0
			if check_maintain>-0.5 and check_maintain<0.5:
				check_valid_maintain='green'
			else:
				check_valid_maintain='red'

			try:
				check_act_total=act_total-float(x['actual_total'])
			except:
				check_act_total=0.0
			if check_act_total>-0.5 and check_act_total<0.5:
				check_valid_total='green'
			else:
				check_valid_total='red'

			try:
				check_proj_maintain=proj_maint-float(x['proj_maintain'])
			except:
				check_proj_maintain=0.0
			if check_proj_maintain>-0.5 and check_proj_maintain<0.5:
				check_valid_proj_maintain='green'
			else:
				check_valid_proj_maintain='red'

			try:
				check_proj_total=proj_total-float(x['proj_total'])
			except:
				check_proj_total=0.0
			if check_proj_total>-0.5 and check_proj_total<0.5:
				check_valid_proj_total='green'
			else:
				check_valid_proj_total='red'

			try:
				check_bench_toraise=bench_raise-float(x['bench_toraise'])
			except:
				check_bench_toraise=0.0
			if check_bench_toraise>-0.5 and check_bench_toraise<0.5:
				check_valid_bench_toraise='green'
			else:
				check_valid_bench_toraise='red'

			try:
				check_bench_total=bench_total-float(x['bench_total'])
			except:
				check_bench_total=0.0
			if check_bench_total>-0.5 and check_bench_total<0.5:
				check_valid_bench_total='green'
			else:
				check_valid_bench_total='red'

			try:
				check_mtday_act=mtday_act-float(x['mtday_actual'])
			except:
				check_mtday_act=0.0
			if check_mtday_act>-0.5 and check_mtday_act<0.5:
				check_valid_mtday_act='green'
			else:
				check_valid_mtday_act='red'

			try:
				check_net_fuel=net_fuel-float(old_net_fuels)
			except:
				check_net_fuel=0.0
			if check_net_fuel>-0.5 and check_net_fuel<0.5:
				check_valid_net_fuel='green'
			else:
				check_valid_net_fuel='red'




			nwheat_array.append({
				'vessel_name' 			: str(x['vess_name']),
				'voy_no' 				: str(x['voyage_no']),
				'chp_id'				: str(x['chp_id']),
				'old_cargo_grade_no' 	: str(x['grade_no']),
				'grade_name'			: str(x['grade_name']),
				'load_port'				: str(x['load_port']),
				'load_date'				: str(x['load_date']),
				'disch_port'			: str(x['disch_port']),
				'disch_date'			: str(x['disch_date']),
				'old_qty'				: str(x['qty']+'.0'),
				'old_load_temp'			: str(x['load_temp']),
				'old_trans_temp'		: str(x['transit_temp']),
				'old_disch_temp'		: disch_temp,
				'old_no_of_day'			: str(x['no_of_day_cargo']),
				'old_act_maint'			: str(x['actual_maintain']),
				'old_act_total'			: str(x['actual_total']),
				'old_proj_maint'		: str(x['proj_maintain']),
				'old_proj_total'		: str(x['proj_total']),
				'old_bench_maint'		: str(x['bench_maintain']),
				'old_bench_raise'		: str(x['bench_toraise']),
				'old_bench_total'		: str(x['bench_total']),
				'old_mtday_act'			: str(x['mtday_actual']),
				'old_mtday_proj'		: str(x['mtday_proj']),
				'old_mtday_bnch'		: str(x['mtday_bench']),
				'old_amb_temp'			: str(x['weather_amt']),
				'old_wind_temp'			: str(x['weather_wind']),
				'old_deck_wet'			: str(x['weather_deck']),
				'old_net_fuel'			: round(old_net_fuels,2),
				'old_pro_act'			: str(x['prorated_actual']),
				'old_pro_proj'			: str(x['prorated_proj']),
				'old_gms_mday'			: str(x['gms_mday']),
				'old_distance'			: str(x['distance']),
				'old_eeoi'				: str(x['eeoi_result']),
				'old_total_pi'			: str(x['pi_total']),
				'ship_name'   			: shipname,
				'voyage_no'   			: voy_no,
				'total_grade' 			: total_grade,
				'new_cargo_grade_no'	: cargo_grade_no,
				'new_qty'    			: quantity,
				'new_load_temp'   		: load_temp, #new_heatbank[0][12],
				'new_trans_temp'  		: trans_temp, #new_heatbank[0][13],
				'new_disch_temp'  		: new_disch_temp, #new_heatbank[0][14],
				'new_no_of_day'   		: no_of_day, #new_heatbank[0][15],
				'new_act_maint'   		: act_maint, #new_heatbank[0][16],
				'new_act_total'   		: act_total, #new_heatbank[0][17],
				'new_proj_maint'  		: proj_maint, #new_heatbank[0][18],
				'new_proj_total'  		: proj_total, #new_heatbank[0][19],
				'new_bench_maint' 		: bench_maint, #new_heatbank[0][20],
				'new_bench_raise' 		: bench_raise, #new_heatbank[0][21],
				'new_bench_total' 		: bench_total, #new_heatbank[0][22],
				'new_mtday_act'		   	: mtday_act, #new_heatbank[0][23],
				'new_mtday_proj'  		: mtday_proj, #new_heatbank[0][24],
				'new_mtday_bnch'  		: mtday_bnch, #new_heatbank[0][25],
				'new_amb_temp'   		: mamb_temp, #new_heatbank[0][26],
				'new_wind_temp'   		: wind_temp, #new_heatbank[0][27],
				'new_deck_wet' 	  		: deck_wet, #new_heatbank[0][28],
				'new_net_fuel' 	  		: net_fuel, #new_heatbank[0][29],
				'new_pro_act' 	  		: pro_act, #new_heatbank[0][30],
				'new_pro_proj' 	  		: pro_proj, #new_heatbank[0][31],
				'new_gms_day' 	  		: gms_day, #new_heatbank[0][32],
				'new_eeoi'		  		: eeoi, #new_heatbank[0][33],
				'new_total_pi'	  		: total_pi, #new_heatbank[0][34],
				'voy_id'	  			: voyage_id,
				'check_qty'				: check_valid_qty,
				'check_trans'			: check_valid_trans,
				'check_load'			: check_valid_load,
				'check_disch'			: check_valid_disch,
				'check_day'				: check_valid_day,
				'check_actaul_maintain'	: check_valid_maintain,
				'check_actual_total'	: check_valid_total,
				'check_proj_maintain'	: check_valid_proj_maintain,
				'check_proj_total'		:	check_valid_proj_total,
				'check_bench_raise'		:	check_valid_bench_toraise,
				'check_bench_total'		:	check_valid_bench_total,
				'check_mtday_act'		:	check_valid_mtday_act,
				'check_net_fuel'		:	check_valid_net_fuel,

				})


			context={
				'master_array' : master_array,
				'nwheat_array' : nwheat_array,
				}


		return render_to_response("from_heatsolc.html",context)
	else:
		return HttpResponseRedirect('/hb/user_login')


def pool_master(request):
	if check_user_type.check_valid(request.user):
		client_list = models.Client.objects.all().order_by('id')
		pool_list   = models.Pool.objects.filter(client_id=client_list)
		return render_to_response("pool_master.html",{'client_list' : client_list,'pool_list' : pool_list})
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_pool(request):
	if check_user_type.check_valid(request.user):
		id_client  		 = request.GET['id']
		pool     		 = models.Pool.objects.filter(id=id_client)[0]
		pool.pool_name   = request.GET['pool_name']
		pool.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def submit_pool(request):
	if check_user_type.check_valid(request.user):
		client_id 	    = request.GET['client_id']
		pool_name 		= request.GET['pool_name']
		if client_id=='0' or  pool_name=='':
			return HttpResponse(json.dumps('Please enter Pool Name'))

		chk 			= models.Pool.objects.filter(client_id=client_id,pool_name=pool_name).count()
		if chk>0:
			return HttpResponse(json.dumps('Already updated'))
		else:
			pool 			= models.Pool()
			pool.pool_name  = pool_name
			pool.e_date 	= datetime.now().strftime("%Y-%m-%d")
			pool.client_id  = client_id
			pool.save()
			return HttpResponse(json.dumps('Pool successfully updated'))
	else:
		return HttpResponseRedirect('/hb/user_login')


def port_master(request):
	if check_user_type.check_valid(request.user):
		port_list  = models.Port.objects.all().order_by('port_name')
		country_list = 	 models.Country.objects.all().order_by('country_name')
		return render_to_response("port_master.html",{'port_list' : port_list,'country_list' : country_list})
	else:
		return HttpResponseRedirect('/hb/user_login')

def submit_port(request):
	if check_user_type.check_valid(request.user):
		port_name 		= request.GET['portname']
		country_id 		= request.GET['selected_country']
		check 			= models.Port.objects.filter(port_name=port_name).count()
		if check>0:
			return HttpResponse(json.dumps('Already updated'))
		port 			= models.Port()
		port.port_name 	= port_name
		#port.source 	= source
		port.country_id = country_id
		port.save()
		return HttpResponse(json.dumps('Port successfully inserted'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_port(request):
	if check_user_type.check_valid(request.user):
		port_id  	= request.GET['id']
		portname 	= request.GET['port_name']
		country_id 	= request.GET['country_id']
		update_port 			= models.Port.objects.filter(id=port_id)[0]
		update_port.port_name 	= portname
		update_port.country_id 	= country_id
		update_port.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def bunker(request):
	if check_user_type.check_valid(request.user):
		pool = models.Pool.objects.all()
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})
		return render_to_response("bunker_pg.html",{'pool_list' : pool_list})
	else:
		return HttpResponseRedirect('/hb/user_login')

# def entry_bunker(request):
# 	if check_user_type.check_valid(request.user):
# 		voy_id 			= json.loads(request.GET['voy_id'])[0]
# 		date   = request.GET['date']
# 		bunker_details=json.loads(request.GET['bunker-data'])
# 		check = models.bunker_details.objects.filter(voyage_id=voy_id,date=date).count()
# 		if check>0:
# 			return HttpResponse(json.dumps('Already updated.'))

# 		for b in bunker_details:
# 			bunker_det=models.bunker_details()
# 			bunker_det.voyage_id=voy_id
# 			bunker_det.date=date
# 			bunker_det.hsfo=b['rob_hsfo']
# 			bunker_det.lsfo=b['rob_lsfo']
# 			bunker_det.lsmgo=b['rob_lsmgo']
# 			bunker_det.mgo=b['rob_mgo']
# 			bunker_det.mdo=b['rob_mdo']
# 			bunker_det.save()
# 		return HttpResponse(json.dumps('done'))
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

def entry_bunker(request):
	if check_user_type.check_valid(request.user):
		voy_id 			= json.loads(request.GET['voy_id'])[0]
		date   = request.GET['date']
		bunker_details=json.loads(request.GET['bunker-data'])
		check = models.bunker_details.objects.filter(voyage_id=voy_id,date=date).count()
		if check>0:
			return HttpResponse(json.dumps('Already updated.'))

		for b in bunker_details:
			bunker_det = models.bunker_details()
			bunker_det.voyage_id = voy_id
			bunker_det.date 	 = date
			bunker_det.hsfo 	 = b['rob_hsfo']
			bunker_det.lsfo 	 = b['rob_lsfo']
			bunker_det.lsmgo 	 = b['rob_lsmgo']
			bunker_det.lsmgo 	 = b['rob_lsmgo']
			bunker_det.mgo 		 = b['rob_mgo']
			bunker_det.mdo 		 = b['rob_mdo']
			bunker_det.vlsfo 	 = b['rob_vlsfo']
			bunker_det.ulsfo 	 = b['rob_ulsfo']
			bunker_det.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')



def bunker_details(request):
	if check_user_type.check_valid(request.user):
		voy_id = json.loads(request.GET['voy_id'])[0]
		bunker_array =[]
		bunker_details = models.bunker_details.objects.filter(voyage_id=voy_id)
		vg_details  = models.Voyage.objects.filter(id=voy_id).first()
		i = 1
		vessel_name = vg_details.ship.ship_name
		voyage_no   = vg_details.voyage_no
		for c in bunker_details:
			_date 	= str(c.date)[0:10]
	 		bunker_date = datetime.strptime(_date, "%Y-%m-%d").strftime('%d-%b-%Y')
			bunker_array.append({
				'id'    : c.id,
				'date'  : str(bunker_date),
				'hsfo'  : c.hsfo,
				'lsfo'  : c.lsfo,
				'vlsfo' : c.vlsfo,
				'ulsfo' : c.ulsfo,
				'mgo'   : c.mgo,
				'lsmgo' : c.lsmgo,
				'mdo'   : c.mdo,
				's_no'  : i,
				})
			i+=1
		context={
		'bunker_array' : bunker_array,
		'vessel_name'  : vessel_name,
		'voyage_no'	   : voyage_no,
		}

		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')

def delete_bunker(request):
	if check_user_type.check_valid(request.user):
		getID = request.GET['id']
		DEL   = models.bunker_details.objects.filter(id=getID).delete()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def appo_db(request):
	if check_user_type.check_valid(request.user):
		ship_list=models.Ship.objects.all()
		ship_li=[]
		for sh in ship_list:
			ship_li.append({
			'ship_name'	: sh.ship_name,
			'id'		: sh.id,
			'pool_name' : sh.pool.pool_name,
			})
		pool = models.Pool.objects.all()
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})
		context = {
			'voyage_header_data'	: 0,
			'voyage_id'   			: 0,
			'grades_IR' 			: 0,
			'all_grades' 			: 0,
			'all_grades_json' 		: 0,
			'all_load_port'			: 0,
			'all_disch_port'		: 0,
			'all_load_json'			: 0,
			'all_disch_json'		: 0,
			'blank'					: 0,
			'ship_list'				: ship_li,
			'pool_list' 			: pool_list,
		}
		return render_to_response('appo_save_in_db.html', context)
	else:
		return HttpResponseRedirect('/hb/user_login')

def apportionment_func(request):
	if check_user_type.check_valid(request.user):
		ship_list=models.Ship.objects.all()
		ship_li=[]
		for sh in ship_list:
			ship_li.append({
			'ship_name'	: sh.ship_name,
			'id'		: sh.id,
			'pool_name' : sh.pool.pool_name,
			})
		pool = models.Pool.objects.all()
		pool_list = []
		for p in pool:
			pool_list.append({
				'id':p.id,
				'pool_name':p.pool_name
				})
		context = {
			'voyage_header_data'	: 0,
			'voyage_id'   			: 0,
			'grades_IR' 			: 0,
			'all_grades' 			: 0,
			'all_grades_json' 		: 0,
			'all_load_port'			: 0,
			'all_disch_port'		: 0,
			'all_load_json'			: 0,
			'all_disch_json'		: 0,
			'blank'					: 0,
			'ship_list'				: ship_li,
			'pool_list' 			: pool_list,
		}

		return render_to_response('apportionment_page.html', context)
	else:
		return HttpResponseRedirect('/hb/user_login')

##############################################################################
def login_user(request):
	if request.method == 'POST':
		username 	= json.loads(request.POST['user_name'])
		password 	= json.loads(request.POST['password'])
		user 		= authenticate(username = username, password = password)
		if user:
			if user.is_active:
				login(request, user)
				return HttpResponse(json.dumps('loggedin'))
			else:
				return HttpResponse(json.dumps("account disabled"))
		else:
			return HttpResponse(json.dumps("invalid"))
	else:
		if request.user.is_authenticated():
			return HttpResponseRedirect('/hb/welcome')
		return render_to_response('login/auth.html',  RequestContext(request, {}))


def user_logout(request):
	logout(request)
	return HttpResponseRedirect('/hb/user_login')


def delete_dimension(request):
	if check_user_type.check_valid(request.user):
		shipID   = json.loads(request.GET['shipID'])
		dele     = models.Tank_Dimension.objects.filter(ship_id=shipID).delete()
		tot_tank = json.loads(request.GET['tank'])
		for x in range(1,int(tot_tank)+1):
			tank = models.Tank_Dimension()
			tank.tank_id = x
			tank.ship_id = shipID
			tank.save()

		return HttpResponse(json.dumps('delete'))
	else:
		return HttpResponseRedirect('/hb/user_login')


import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import CargoHeatingPlan, Voyage


import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import CargoHeatingPlan, Voyage


from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from datetime import datetime
import json

from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from datetime import datetime
import json



from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.utils import timezone
from .models import CargoHeatingPlan  
import traceback



from django.http import JsonResponse
from django.utils import timezone
import json
import traceback
from .models import CargoHeatingPlan

from django.http import JsonResponse
from django.utils import timezone
from .models import CargoHeatingPlan
import json
import traceback
from datetime import date
from django.views.decorators.csrf import csrf_exempt


# -*- coding: utf-8 -*-
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import traceback
from django.utils import timezone

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import traceback
from django.utils import timezone
from .models import CargoHeatingPlan, Voyage, InitialReport

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import traceback
from .models import CargoHeatingPlan, InitialReport

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import traceback
from .models import CargoHeatingPlan, InitialReport


@csrf_exempt
def save_chp(request):
	try:
		body 		 	= json.loads(request.body)       
		chp_id 		 	= body.get("id")
		voyage_id 	 	= body.get("voyage_id")
		row_date 	 	= body.get("row_date")
		field 		 	= body.get("field")
		value 		 	= body.get("value")
		cargo_num 	 	= body.get("cargo_id")
		get_cargo_id 	= models.InitialReport.objects.filter(voyage_id=voyage_id,cargo_grade_no=cargo_num).first()
		changeHP    	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id,cargo_id=get_cargo_id,id=int(chp_id)+1)
		first_id 	 	= changeHP.first()
    	
		
		for c in changeCHP:
			if field=='total_foc':
				c.total_foc = value
				c.save()      
			if field=='temperature': 
				c.temperature = value
			c.cargo_id    = get_cargo_id.id
			c.save()      
		return HttpResponse(json.dumps('done'))
	except:
		return HttpResponse(json.dumps('alert'))