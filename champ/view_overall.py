from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
import pprint
import os
import time
from collections import Counter
import numpy as np
from django.shortcuts import render_to_response
from django.contrib.auth import authenticate, login
from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import HttpResponseRedirect
from django.core.urlresolvers import reverse
from champ.forms import DocumentForm
from django.contrib.auth.models import User
import math
import urllib2
import urlparse
from django.views.decorators.csrf import csrf_exempt
from decimal import *
import json
from operator import itemgetter

def gradewise_graph(request):
	if request.user.is_authenticated():
		user = models.Users.objects.filter(user=request.user)[0]
		user_type = user.user_type
		grd = models.Cargo_Grade.objects.all().exclude(cargo_grade_name=1).exclude(cargo_grade_name=2).exclude(cargo_grade_name='')
		return render_to_response('champ/data_display/view_overall/gradewise_graph.html',{'grd' :grd})
	else:
		return HttpResponseRedirect('/champ/user_login')

def get_cargo_details(request):
	if request.user.is_authenticated():
		user       = models.Users.objects.filter(user=request.user)[0]
		user_type  = user.user_type
		cargo_id   = request.GET['grade_id']
		grade_list = models.Cargo_Grade.objects.filter(id=cargo_id).first()
		cargo      = {}

		check_load_temp      = models.InitialReport.objects.filter(cargo_grade_id=cargo_id).values('load_temp').annotate(Count('load_temp')).exclude(load_temp=0).exclude(load_temp=None).order_by('load_temp')
		check_discharge_temp = models.InitialReport.objects.filter(cargo_grade_id=cargo_id).values('discharge_temp').annotate(Count('discharge_temp')).exclude(discharge_temp=0).exclude(discharge_temp=None).order_by('discharge_temp')
		check_trans_temp     = models.InitialReport.objects.filter(cargo_grade_id=cargo_id).values('trans_temp').annotate(Count('trans_temp')).exclude(trans_temp=None).exclude(trans_temp=0).order_by('trans_temp')
		load_temp      = []
		discharge_temp = []
		trans_temp     = []
		count_load_temp      = models.InitialReport.objects.filter(cargo_grade_id=cargo_id).values('load_temp').annotate(Count('load_temp')).exclude(load_temp=0).exclude(load_temp=None).order_by('load_temp').count()
		#print '___________',count_load_temp
		if count_load_temp==0:
			return HttpResponse(json.dumps('no'))
		for r in check_load_temp:
			#print '______',r['load_temp'],'________',r['load_temp__count']
			load_temp.append({
				'load_temp'	: r['load_temp'],
				'count'		: r['load_temp__count']
				})
		for r2 in check_discharge_temp:
			#print '______',r2['discharge_temp'],'________',r2['discharge_temp__count']
			discharge_temp.append({
				'discharge_temp' : r2['discharge_temp'],
				'count'		     : r2['discharge_temp__count']
				})
		for r3 in check_trans_temp:
			#print '______',r3['trans_temp'],'________',r3['trans_temp__count']
			trans_temp.append({
				'trans_temp' : r3['trans_temp'],
				'count'		 : r3['trans_temp__count']
				})
		cargo={
			'grade_name'		: grade_list.cargo_grade_name,
			'load_temp'			: load_temp,
			'discharge_temp'	: discharge_temp,
			'trans_temp'		: trans_temp,
			}

		return HttpResponse(json.dumps(cargo))
	else:
		return HttpResponseRedirect('/champ/user_login')

def port_details(request):
	if request.user.is_authenticated():
		user      = models.Users.objects.filter(user=request.user).first()
		user_type = user.user_type
		port      = models.Port.objects.all()
		return render_to_response('champ/data_display/view_overall/views_port.html',{'port' : port})
	else:
		return HttpResponseRedirect('/champ/user_login')

def get_port_details(request):
	if request.user.is_authenticated():
		user       = models.Users.objects.filter(user=request.user)[0]
		user_type  = user.user_type

		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		port_list  = models.Port.objects.all().first()
		port 	   = {}

		check_load_trading_port   = models.InitialReport.objects.values('loading_port').annotate(Count('loading_port')).exclude(loading_port=0).order_by('loading_port')
		check_disch_trading_port  = models.InitialReport.objects.values('discharging_port').annotate(Count('discharging_port')).exclude(discharging_port=0).order_by('discharging_port')

		cnt=0
		ports_count = {}
		#print "*"*20
		for c in check_load_trading_port:
			if c['loading_port']:
				country_name=''
				lp_country = models.Port.objects.filter(port_name=c['loading_port']).exclude(country_id=None)
				if lp_country:
					if lp_country[0].country!=None and lp_country[0].country.country_name!=None:
						country_name=lp_country[0].country.country_name
				if not(country_name):
					continue
				if country_name!="":
					cntry=country_name.split("/")
				else:
					continue
				if c['loading_port']!="":
					prt=c['loading_port'].split("/")
					prts=[]
					for i in prt:
						prts.append(i.strip())
					#print prts
				else:
					continue

				#####################
				if len(prts)==1:
					if prts[0] in ports_count:
						(ports_count[prts[0]])[0]+=c['loading_port__count']
					else:
						temp=[]
						temp.append(int(c['loading_port__count']))
						temp.append(cntry[0])
						ports_count[prts[0]]=temp
				else:
					if len(cntry)==1:
						for i in prts:
							if i in ports_count:
								(ports_count[i])[0]+=c['loading_port__count']
							else:
								temp=[]
								temp.append(int(c['loading_port__count']))
								temp.append(cntry[0])
								ports_count[i]=temp
					else:
						j=0
						l_c=len(cntry)
						l_p=len(prts)
						for i in prts:
							if i in ports_count:
								(ports_count[i])[0]+=c['loading_port__count']
							else:
								temp=[]
								temp.append(int(c['loading_port__count']))
								temp.append(cntry[j])
								ports_count[i]=temp
							j+=1
							if j==l_c:
								break
		# print "%"*20
		l=len(ports_count)
		discharge_list=[]
		dd=1
		#json.dump(ports_count, open("c.txt",'w'))
		################################################################

		for d in check_disch_trading_port:
			# print "for loop #",dd

			if d['discharging_port']:
				# print d['discharging_port']
				country_name=''
				lp_country = models.Port.objects.filter(port_name=d['discharging_port']).exclude(country_id=None).first()
				if lp_country:
					# print "in lp_country"
					if lp_country.country_id!=0:
						# print lp_country,lp_country.country_id
						if lp_country.country.country_name!=None:
							# print "country name acquired"
							country_name=lp_country.country.country_name
							# print country_name
						else:
							# print "no name corresponding country id"
							continue
					else:
						# print "0**********"
						continue
						# if lp_country.country.country_name!=None:
						# 	country_name=lp_country.country.country_name
				else:
					# print "no port"
					continue
				if country_name!="":
					cntry=country_name.split("/")
				else:
					continue
				if d['discharging_port']!="":
					prt=d['discharging_port'].split("/")
					# print prt
					# break
					prts=[]
					for i in prt:
						prts.append(i.strip())
				else:
					continue
				# prts=d['discharging_port'].split("/")
				# print prts
				if len(prts)==1:
					# print"one port"
					if prts[0] in ports_count:
						# print "only one port, found!!!! : ",d['discharging_port']
						(ports_count[prts[0]])[0]+=d['discharging_port__count']
					else:
						# print prts[0]
						# print "only one port, not found!!!! : ",d['discharging_port']
						temp=[]
						temp.append(int(d['discharging_port__count']))
						temp.append(cntry[0])
						ports_count[d['discharging_port']]=temp
				else:
					if len(cntry)==1:
						for i in prts:
							if i in ports_count:
								# print "multiple port, one country, found!!!! : ",i
								(ports_count[i])[0]+=d['discharging_port__count']
							else:
								# print "multiple port, one country, not found!!!! : ",i
								temp=[]
								temp.append(int(d['discharging_port__count']))
								if cntry[0]:
									temp.append(cntry[0])
								else:
									# print "no country found"
									continue
								ports_count[i]=temp
					else:
						j=0
						l_c=len(cntry)
						l_p=len(prts)
						for i in prts:
							if i in ports_count:
								# print "multiple port, multiple country, found!!!! : ",i
								(ports_count[i])[0]+=d['discharging_port__count']
							else:
								# print "multiple port, multiple country, not found!!!! : ",i
								temp=[]
								temp.append(int(d['discharging_port__count']))
								temp.append(cntry[j])
								ports_count[i]=temp
							j+=1
							if j==l_c:
								break

			dd+=1
			# elif d['discharging_port']:
			# 	ports_count[d['discharging_port']]=d['discharging_port__count'],dp_country_name
		'''
		ind=[]
		l1=0
		for c in ports_count:
			if c not in discharge_list:
				ind.append(c)
				l1+=1
		for i in ind:
			#print "deleting = ",ports_count[i]
			#print "key is = ",i
			ports_count.pop(i)
		#print "deleted ",l1," ports"
		'''
		port={
		 'ports_count' : ports_count,
		 }
		# pprint.pprint(ports_count)
		#json.dump(ports_count, open("d.txt",'w'))
		return HttpResponse(json.dumps(ports_count))
	else:
		return HttpResponseRedirect('/champ/user_login')

@csrf_exempt
def write_json_data(request):
	if request.user.is_authenticated():
		user      = models.Users.objects.filter(user=request.user)[0]
		user_type = user.user_type
		json_data = json.loads(request.POST['list_dict'])
		dir_select = os.path.dirname(__file__)
		open_file = dir_select
		print open_file


		with open(open_file+'/templates/data_display/view_overall/data.json', 'w') as f:
			json.dump(json_data, f)

		# Reading data back
		with open(open_file+'/templates/data_display/view_overall/data.json', 'r') as f:
			data = json.load(f)

		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/champ/user_login')

def read_json_data(request):
	if request.user.is_authenticated():
		user      = models.Users.objects.filter(user=request.user)[0]
		user_type = user.user_type
		dir_select = os.path.dirname(__file__)
		open_file = dir_select
		try:
			with open(open_file+'/templates/data_display/view_overall/data.json', 'r') as f:
				if f:
					data = json.load(f)
				else:
					pass
		except:
			pass
		return HttpResponse(json.dumps(data))
	else:
		return HttpResponseRedirect('/champ/user_login')

def vm_perf(voyage_id,vmID,user_type):
	ct = 0
	sum_actual_total 	= 0
	sum_projected_total = 0
	etd  = 0
	eeoi_array    = {}
	actual_foc=0.0
	proj_foc=0.0
	total_variance=0.0
	ee_details = models.eeoi.objects.filter(voyage_id=voyage_id)
	for e in ee_details:
		counter_completed=e.total_pi
		sum_actual_total+=e.actual_total
		sum_projected_total+=e.proj_total
	ct+=1
	for_completed_voyages 	= ct
	for_total_actual_foc 	= sum_actual_total
	for_projected_foc	 	= sum_projected_total


	query 	= "SELECT SUM(actual_total),sum(proj_total) FROM hb_eeoi  WHERE voyage_id='"+str(voyage_id)+"'"
	cursor  = connection.cursor()
	cursor.execute(query)
	sum_act	= cursor.fetchall()

	ir_deta = models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('-etd_discharge_port')
	for c in sum_act:
		if c[0]:
	 		actual_foc = round(c[0],1)
	 	if c[1]:
	 		proj_foc   = round(c[1],1)
	 	etd_dish_port  = ir_deta[etd].etd_discharge_port
	 	voyage_det 	   = models.Voyage.objects.filter(id=voyage_id)
	 	for i in voyage_det:
	 		current_details 		 = models.Voyage.objects.filter(voyage_manager_id=vmID,pv_complete_date=None,cancel_voyage=None)
	 		for_total_current_vessel = len(current_details)

	if user_type== 'client':
		clients = models.Client.objects.filter(id=vmID).first()
		cl  = clients.client_name
	elif user_type == 'voyage_manager':
		vm_details = models.Voyage_Manager.objects.filter(id=vmID).first()
		cl         = vm_details.client_id
		client     = models.Client.objects.filter(id=cl).first()
		cl         = client.client_name

	elif user_type == 'pool':
		vm_details = models.Ship.objects.filter(pool_id=vmID).first()
		cl         = vm_details.pool.client_id
		client     = models.Client.objects.filter(id=cl).first()
		cl         = client.client_name

	if proj_foc:
		total_variance = round((actual_foc-proj_foc)/proj_foc*100,1)
		if total_variance:
			total_variance = total_variance
		else:
			total_variance = 0
	vessel_voyage_no = [i.ship.ship_name,i.voyage_no]
	eeoi_array={
	'act_total'    			: actual_foc,
	'projected_total' 		: proj_foc,
	'voyage_no'				: i.voyage_no,
	'ship_name' 			: i.ship.ship_name,
	'voyage_id' 			: voyage_id,
	'etd_dish_port' 		: str(etd_dish_port),
	'variance'              : total_variance,
	'usertype' 				: cl,
	'user'					: user_type,
	'vm_name' 				: i.voyage_manager.vm_name,
	'vessel_voyage_no'      : vessel_voyage_no,
	}


	etd+=1
	return eeoi_array

def voyage_manager_details(request):
	if request.user.is_authenticated():
		user      = models.Users.objects.filter(user=request.user).first()
		user_type = user.user_type
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		pool_id   = user.pool_id
		date11 	  = datetime.now() - timedelta(days=120)
		date1  	  = date11.strftime('%Y-%m-%d')
		if 	user_type == 'client':
			eeoi_array    = []
			client_details	= models.Client.objects.filter(id=cl_id).first()
			vmID 			= client_details.id
			client 			= client_details.client_name
			pool_details  	= models.Pool.objects.filter(client_id=vmID)
			etd  = 0
			ct   = 0
 			sum_actual_total 	= 0
 			sum_projected_total = 0
 			a  = 0
 			vm = []
 			for_completed_voyages = 0
			for_total_actual_foc  = 0
			for_projected_foc     = 0
			variance = 0
			for pl in pool_details:
				ship_details = models.Ship.objects.filter(pool_id=pl.id)
				for sp in ship_details:
					voyage_details = models.Voyage.objects.filter(ship_id=sp.id,pv_complete_date__gte=date1,cancel_voyage=None)
					for x in voyage_details:
						voyage_id = x.id
						eeoi_array.append(vm_perf(voyage_id,vmID,user_type))
						ee_details = models.eeoi.objects.filter(voyage_id=voyage_id)
						for e in ee_details:
							#print '_________',e.actual_total,'______',e.voyage.ship.ship_name
							counter_completed=e.total_pi
							sum_actual_total+=e.actual_total
							sum_projected_total+=e.proj_total
						ct+=1
						if x.voyage_manager.vm_name not in vm:
							vm.append(x.voyage_manager.vm_name)

						for_completed_voyages 	= ct
						for_total_actual_foc 	= sum_actual_total
						for_projected_foc	 	= sum_projected_total
						variance 				= ((for_total_actual_foc-for_projected_foc)/(for_projected_foc)*100)
						voyage_det 	   			= models.Voyage.objects.filter(id=voyage_id)
						#print '_______',for_total_actual_foc,'_______',for_projected_foc,'__________',variance
					 	for i in voyage_det:
					 		current_details 		 = models.Voyage.objects.filter(ship_id=sp.id,pv_complete_date=None,cancel_voyage=None)
					 		for_total_current_vessel = len(current_details)
				 			if for_total_current_vessel>0:
				 				a+=for_total_current_vessel
			single_vm = vm
			c = 0
			vm_array = []
			for x in single_vm:
				vm_id = models.Voyage_Manager.objects.filter(vm_name=x).first()
				query = "SELECT count(voyage_no) from hb_voyage where voyage_manager_id='"+str(vm_id)+"' AND pv_complete_date>='"+str(date1)+"' AND pv_complete_date is not null"
				cursor  = connection.cursor()
				cursor.execute(query)
				check_total_voyages	= cursor.fetchall()
				voy_details = models.Voyage.objects.filter(voyage_manager_id=vm_id,pv_complete_date__gte=date1).exclude(pv_complete_date=None)
				ce  = 0
				cu  = 0
				#if voy_details:
				for vi in voy_details:
					sum_act_total  = 0
					sum_proj_total = 0
					c = 0


				 	quey    	= "SELECT sum(actual_total),sum(proj_total) from hb_eeoi where voyage_id='"+str(vi)+"'"
					cursor  	= connection.cursor()
					cursor.execute(quey)
					ee	    	= cursor.fetchall()
					actual_foc  = ee[0][0]
					proj_foc    = ee[0][1]
					if actual_foc:
						ce+=actual_foc
					if proj_foc:
						cu +=proj_foc
				sum_of_actual_foc = ce
				sum_of_proj_foc   = cu

				if sum_of_proj_foc:
					total_variance    = ((sum_of_actual_foc-sum_of_proj_foc)/(sum_of_proj_foc)*100)

				else:
					total_variance    = ''

				for v in check_total_voyages:
					vm_array.append({
					'single_name'       : x,
					'count_for_voyage'  : v[0],
					'sum_of_actual_foc' : sum_of_actual_foc,
					'sum_of_proj_foc'   : sum_of_proj_foc,
					'total_variance'    : total_variance,
					'ce'  				: ce,
					'cu'  				: cu,
					'vm_id' 			: vm_id,
					'client' 			: client,
					})

			for_total_current_vessel = a


		if user_type == 'voyage_manager':
			vm_details		= models.Voyage_Manager.objects.filter(id=vm_id).first()
			vmID			= vm_id
			voyage_details  = models.Voyage.objects.filter(voyage_manager_id=vmID,pv_complete_date__gte=date1)
			etd  = 0
			ct   = 0
			eeoi_array    			  = []
 			sum_actual_total 		  = 0
 			sum_projected_total 	  = 0
 			for_completed_voyages 	  = 0
			for_total_actual_foc  	  = 0
			for_projected_foc     	  = 0
			for_total_current_vessel  = 0
			vm_array = []
			variance = 0
			for x in voyage_details:
				voyage_id  = x.id
				eeoi_array.append(vm_perf(voyage_id,vmID,user_type))
				ee_details = models.eeoi.objects.filter(voyage_id=voyage_id)
				for e in ee_details:
					counter_completed=e.total_pi
					sum_actual_total+=e.actual_total
					sum_projected_total+=e.proj_total
				ct+=1

				for_completed_voyages 	= ct
				for_total_actual_foc 	= sum_actual_total
				for_projected_foc	 	= sum_projected_total

				variance = ((for_total_actual_foc-for_projected_foc)/(for_projected_foc)*100)
				voyage_det = models.Voyage.objects.filter(id=voyage_id)
			 	for i in voyage_det:
			 		current_details 		 = models.Voyage.objects.filter(voyage_manager_id=vmID,pv_complete_date=None,cancel_voyage=None)
			 		for_total_current_vessel = len(current_details)
			 	vm_array   = ''

		if user_type == 'pool':
			vm_details		= models.Ship.objects.filter(pool_id=pool_id).first()
			vmID			= pool_id
			voyage_details  = models.Voyage.objects.filter(ship__pool_id=pool_id,pv_complete_date__gte=date1)

			etd  = 0
			ct   = 0
			eeoi_array    			  = []
 			sum_actual_total 		  = 0
 			sum_projected_total 	  = 0
 			for_completed_voyages 	  = 0
			for_total_actual_foc  	  = 0
			for_projected_foc     	  = 0
			for_total_current_vessel  = 0
			vm_array = []
			variance = 0
			for x in voyage_details:
				voyage_id  = x.id
				eeoi_array.append(vm_perf(voyage_id,vmID,user_type))
				ee_details = models.eeoi.objects.filter(voyage_id=voyage_id)
				for e in ee_details:
					counter_completed=e.total_pi
					sum_actual_total+=e.actual_total
					sum_projected_total+=e.proj_total
				ct+=1

				for_completed_voyages 	= ct
				for_total_actual_foc 	= sum_actual_total
				for_projected_foc	 	= sum_projected_total

				variance = ((for_total_actual_foc-for_projected_foc)/(for_projected_foc)*100)
				voyage_det = models.Voyage.objects.filter(id=voyage_id)
			 	for i in voyage_det:
			 		current_details 		 = models.Voyage.objects.filter(voyage_manager_id=vmID,pv_complete_date=None,cancel_voyage=None)
			 		for_total_current_vessel = len(current_details)
			 	vm_array   = ''



		context={
		'eeoi_array' 				: json.dumps(eeoi_array),
		'for_completed_voyages' 	: for_completed_voyages,
		'for_total_current_vessel' 	: for_total_current_vessel,
		'for_total_actual_foc' 		: for_total_actual_foc,
		'for_projected_foc' 		: for_projected_foc,
		'variance'					: json.dumps(variance),
		'vm_array'					: vm_array,
		}

		return render_to_response('champ/data_display/view_overall/voyage_manager_det.html',context)

	else:
		return HttpResponseRedirect('/champ/user_login')

def get_vm_details(request):
	vmID 	= request.GET['vm_id']
	date11 	= datetime.now() - timedelta(days=120)
	date1  	= date11.strftime('%Y-%m-%d')
	vm 		= models.Voyage.objects.filter(voyage_manager_id=vmID,pv_complete_date__gte=date1).exclude(pv_complete_date=None)
	vm_manager  = models.Voyage_Manager.objects.filter(id=vmID).first()
	voyage_manager_name = vm_manager.vm_name
	client = vm_manager.vm_name
	m_array = []
	for x in vm:
	 	quey    	 = "SELECT sum(actual_total),sum(proj_total) from hb_eeoi where voyage_id='"+str(x)+"'"
		cursor  	 = connection.cursor()
		cursor.execute(quey)
	 	ee	         = cursor.fetchall()
	 	actual_fo    = ee[0][0]
	 	projected_fo = ee[0][1]
	 	voyage_id    = x
	 	if projected_fo:
	 	    variance     = (actual_fo-projected_fo)/(projected_fo)*100
	 	else:
	 	    variance = 0

	 	try:
	 	    actual_fo = round(actual_fo,1)
	 	    projected_fo = round(projected_fo,1)

	 	except:
	 	    actual_fo = 0
	 	    projected_fo = 0

	 	m_array.append({
 		'actual_fo'    		 : actual_fo,
		'projected_fo' 		 : projected_fo,
		'voyage_no'    		 : x.voyage_no,
		'vessel_name'  		 : x.ship.ship_name,
		'voyage_manager_name': voyage_manager_name,
		'voy_id'  			 : str(voyage_id),
		'variance' 			 : round(variance,1),
		'client'  			 : client,
 		})

 	context ={
 		'm_array' : m_array,
 	}

	return HttpResponse(json.dumps(m_array))

# def vessel_performance(request):
# 	if request.user.is_authenticated():
# 		user      = models.Users.objects.filter(user=request.user).first()
# 		user_type = user.user_type
# 		vm_id     = user.voyage_manager_id
# 		shp_id    = user.ship_id
# 		cl_id     = user.client_id
# 		pool_id   = user.pool_id
# 		if user_type=='client':
# 			if cl_id==1:
# 				date11 	  = datetime.now() - timedelta(days=365)
# 				date1  	  = date11.strftime('%Y-%m-%d')
# 			else:
# 				date11 	  = datetime.now() - timedelta(days=120)
# 				date1  	  = date11.strftime('%Y-%m-%d')

# 		if user_type == 'voyage_manager':
# 			client_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
# 			clientID 	   = client_details.voyage_manager.client.id
# 			if clientID==1:
# 				date11 	  = datetime.now() - timedelta(days=365)
# 				date1  	  = date11.strftime('%Y-%m-%d')
# 			else:
# 				date11 	  = datetime.now() - timedelta(days=120)
# 				date1  	  = date11.strftime('%Y-%m-%d')

# 		if user_type == 'pool':
# 			client_details = models.Ship.objects.filter(pool_id=pool_id).first()
# 			clientID = client_details.pool.client_id

# 			#client_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
# 			#clientID 	   = client_details.voyage_manager.client.id
# 			if clientID==1:
# 				date11 	  = datetime.now() - timedelta(days=365)
# 				date1  	  = date11.strftime('%Y-%m-%d')
# 			else:
# 				date11 	  = datetime.now() - timedelta(days=120)
# 				date1  	  = date11.strftime('%Y-%m-%d')

# 		ship_wise = []
# 		if user_type == 'client':
# 			client_details	= models.Client.objects.filter(id=cl_id).first()
# 			vmID 			= client_details.id
# 			client          = client_details.client_name
# 			try:
# 				ship_wise = ship_details(vmID,user_type)
# 			except:
# 				pass

# 		if user_type == 'voyage_manager':
# 			voyage_details	= models.Voyage.objects.filter(voyage_manager_id=vm_id,pv_complete_date__gte=date1)
# 			for v in voyage_details:
# 				vmID   = v.voyage_manager.client.id
# 				client = v.voyage_manager.client.client_name
# 				try:
# 					ship_wise = ship_details(vmID,user_type)
# 				except:
# 					pass

# 		if user_type == 'pool':
# 			voyage_details	= models.Voyage.objects.filter(ship__pool_id=pool_id,pv_complete_date__gte=date1)
# 			for v in voyage_details:
# 				vmID   = v.ship.pool.id
# 				client = v.ship.pool.client.client_name
# 				try:
# 					ship_wise = ship_details(vmID,user_type)
# 				except:
# 					pass

# 		context={
# 		'ship_wise'    : ship_wise,
# 		'ship_details' : json.dumps(ship_wise),
# 		'client'       : client,
# 		}
# 		return render_to_response('data_display/view_overall/vessel_performance.html',context)
# 	else:
# 	 	return HttpResponseRedirect('/hb/user_login')


# def ship_details(vmID,user):
# 	if user=='client':
# 		if vmID==1:
# 			date11 	 = datetime.now() - timedelta(days=365)
# 			date1  	 = date11.strftime('%Y-%m-%d')
# 		else:
# 			date11 	 = datetime.now() - timedelta(days=120)
# 			date1  	 = date11.strftime('%Y-%m-%d')
# 	if user == 'voyage_manager':
# 		client_details = models.Voyage.objects.filter(voyage_manager_id=vmID).first()
# 		clientID = client_details.voyage_manager.client.id
# 		if clientID==1:
# 			date11 	 = datetime.now() - timedelta(days=365)
# 			date1  	 = date11.strftime('%Y-%m-%d')
# 		else:
# 			date11 	 = datetime.now() - timedelta(days=120)
# 			date1  	 = date11.strftime('%Y-%m-%d')

# 	if user == 'pool':
# 		client_details = models.Ship.objects.filter(pool_id=vmID).first()
# 		clientID = client_details.pool.client_id
# 		if clientID==1:
# 			date11 	 = datetime.now() - timedelta(days=365)
# 			date1  	 = date11.strftime('%Y-%m-%d')
# 		else:
# 			date11 	 = datetime.now() - timedelta(days=120)
# 			date1  	 = date11.strftime('%Y-%m-%d')

# 	pool_details    = models.Pool.objects.filter(id=vmID)

# 	ship_wise    = []
# 	for pl in pool_details:
# 		ship_details = models.Ship.objects.filter(pool_id=pl.id)
# 		for sp in ship_details:
# 			voyage_details 	= models.Voyage.objects.filter(ship_id=sp.id,pv_complete_date__gte=date1)
# 			ship_det  		= []
# 			actual_fo 		= 0
# 			proj_fo   		= 0
# 			avg_pi    		= 0
# 			for x in voyage_details:
# 				ee_det 		= models.eeoi.objects.filter(voyage_id=x.id)
# 				voyage_no 	= x.voyage_no
# 				for ee in ee_det:
# 					if ee.total_pi:
# 						avg_pi+=ee.total_pi
# 					actual_fo+= ee.actual_total
# 					proj_fo+= ee.proj_total
# 				actual    = actual_fo
# 				projected = proj_fo
# 				pi        = avg_pi

# 				if x.ship_id not in ship_det:
# 					ship_det.append(x.ship_id)

# 			get_single_ship = ship_det
# 			if get_single_ship:
# 				single_ship_id = str(get_single_ship[0])
# 				ax = models.Voyage.objects.filter(ship_id=single_ship_id,pv_complete_date__gte=date1).values('ship_id').annotate(Count('ship_id'))
# 				for xx in ax:
# 					shipID      = xx['ship_id']
# 					ship_detail = models.Ship.objects.filter(id=shipID).first()
# 					both 		= [ship_detail.ship_name]
# 					avg_pi 		= pi/xx['ship_id__count']
# 					if actual_fo!=0:
# 						ship_wise.append({
# 						'total_voyages' : xx['ship_id__count'],
# 						'ship_name'     : ship_detail.ship_name,
# 						'both'     		: both,
# 						'actual'        : round(actual,1),
# 						'projected'	   	: round(projected,1),
# 						'pi'		    : avg_pi,
# 						'ship_id'       : xx['ship_id'],
# 						'user' 			: user,
# 						'vmID' 			: vmID,
# 						})


# 	ship_wise = sorted(ship_wise, key=itemgetter('pi'))
# 	context = {
# 	'ship_wise'    : ship_wise,
# 	'ship_details' : json.dumps(ship_wise),
# 	}
# 	return ship_wise

def vessel_performance(request):
	if request.user.is_authenticated():
		user      = models.Users.objects.filter(user=request.user).first()
		user_type = user.user_type
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		pool_id   = user.pool_id
		date11 	  = datetime.now() - timedelta(days=365)
		date1  	  = date11.strftime('%Y-%m-%d')
		ship_wise = []
		if user_type == 'client':
			client_details	= models.Client.objects.filter(id=cl_id).first()
			vmID 			= client_details.id
			client          = client_details.client_name
			#try:
			ship_wise = ship_details(vmID,'client')
			#except:
			#	pass

		if user_type == 'voyage_manager':
			voyage_details	= models.Voyage.objects.filter(voyage_manager_id=vm_id,pv_complete_date__gte=date1)
			for v in voyage_details:
				vmID   = v.voyage_manager.client.id
				client = v.voyage_manager.client.client_name
				try:
					ship_wise = ship_details(vmID,'vm')
				except:
					pass

		if user_type == 'pool':
			voyage_details	= models.Voyage.objects.filter(ship__pool_id=pool_id,pv_complete_date__gte=date1)
			for v in voyage_details:
				vmID   = pool_id
				client = v.ship.pool.pool_name
				try:
					ship_wise = ship_details(vmID,'pool')
				except:
					pass
		context={
		'ship_wise'    : ship_wise,
		'ship_details' : json.dumps(ship_wise),
		'client'       : client,
		}
		return render_to_response('champ/data_display/view_overall/vessel_performance.html',context)
	else:
	 	return HttpResponseRedirect('/champ/user_login')


def ship_details(vmID,user):
	date11 = datetime.now() - timedelta(days=120)
	date1  = date11.strftime('%Y-%m-%d')
	if user=='pool':
		pool_details    = models.Pool.objects.filter(id=vmID)
	elif user=='vm' or user=='client':
		pool_details    = models.Pool.objects.filter(client_id=vmID)

	ship_wise  = []
	for pl in pool_details:
		ship_details = models.Ship.objects.filter(pool_id=pl.id)
		for sp in ship_details:
			voyage_details 	= models.Voyage.objects.filter(ship_id=sp.id,pv_complete_date__gte=date1)
			ship_det  		= []
			actual_fo 		= 0
			proj_fo   		= 0
			avg_pi    		= 0
			for x in voyage_details:
				ee_det 		= models.eeoi.objects.filter(voyage_id=x.id)
				voyage_no 	= x.voyage_no
				for ee in ee_det:
					if ee.total_pi:
						avg_pi+=ee.total_pi
					actual_fo+= ee.actual_total
					proj_fo+= ee.proj_total
				actual    = actual_fo
				projected = proj_fo
				pi        = avg_pi

				if x.ship_id not in ship_det:
					ship_det.append(x.ship_id)
			get_single_ship = ship_det
			if get_single_ship:
				single_ship_id = str(get_single_ship[0])
				ax = models.Voyage.objects.filter(ship_id=single_ship_id,pv_complete_date__gte=date1).values('ship_id').annotate(Count('ship_id'))
				for xx in ax:
					shipID      = xx['ship_id']
					ship_detail = models.Ship.objects.filter(id=shipID).first()
					both 		= [ship_detail.ship_name]
					avg_pi 		= pi/xx['ship_id__count']
					if actual_fo!=0:
						ship_wise.append({
						'total_voyages' : xx['ship_id__count'],
						'ship_name'     : ship_detail.ship_name,
						'both'     		: both,
						'actual'        : round(actual,1),
						'projected'	   	: round(projected,1),
						'pi'		    : avg_pi,
						'ship_id'       : xx['ship_id'],
						})


	ship_wise = sorted(ship_wise, key=itemgetter('pi'))
	context = {
	'ship_wise' : ship_wise,
	'ship_details' :  json.dumps(ship_wise),
	}
	return ship_wise


def get_ship_details(request):
	ship_id   	= request.GET['shipID']
	vmID   		= request.GET['vmID']
	user_type  	= request.GET['user_type']
	if user_type == 'voyage_manager':
		client_details = models.Voyage.objects.filter(voyage_manager_id=vmID).first()
		clientID = client_details.voyage_manager.client.id
		if clientID==1:
			date11 	= datetime.now() - timedelta(days=365)
			date1  	= date11.strftime('%Y-%m-%d')
		else:
			date11 	= datetime.now() - timedelta(days=120)
			date1  	= date11.strftime('%Y-%m-%d')

	if user_type == 'client':
		if vmID ==1:
			date11 	= datetime.now() - timedelta(days=365)
			date1  	= date11.strftime('%Y-%m-%d')
		else:
			date11 	= datetime.now() - timedelta(days=120)
			date1  	= date11.strftime('%Y-%m-%d')

	if user_type == 'pool':
		if vmID ==1:
			date11 	= datetime.now() - timedelta(days=365)
			date1  	= date11.strftime('%Y-%m-%d')
		else:
			date11 	= datetime.now() - timedelta(days=120)
			date1  	= date11.strftime('%Y-%m-%d')

	voyage_wise 	= []
	voyage_details 	= models.Voyage.objects.filter(ship_id=ship_id,pv_complete_date__gte=date1)
	for y in voyage_details:
		ee_det = models.eeoi.objects.filter(voyage_id=y.id)
		actual_fo	= 0
		proj_fo 	= 0
		avg_pi		= 0
		for ee in ee_det:
			if ee.total_pi:
				avg_pi+= ee.total_pi
			actual_fo+= ee.actual_total
			proj_fo+= ee.proj_total
		act_foc  = actual_fo
		proj_foc = proj_fo
		pi_list  = avg_pi

		voyage_wise.append({
			'voyage_no' : y.voyage_no,
			'voyage_id' : y.id,
			'ship_name' : y.ship.ship_name,
			'act_foc'	: round(act_foc,1),
			'proj_foc'	: round(proj_foc,1),
			'pi_list'   : round(pi_list,1),
			})

	return HttpResponse(json.dumps(voyage_wise))

def fleet_performance(request):
	if request.user.is_authenticated():
		user      = models.Users.objects.filter(user=request.user).first()
		user_type = user.user_type
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		pool_id   = user.pool_id
		date11 	  = datetime.now() - timedelta(days=120)
		date1  	  = date11.strftime('%Y-%m-%d')
		ship_wise = []
		total_saving = 0.0
		cox1 		 = 0.0
		nox2 		 = 0.0
		sox3 		 = 0.0
		_saving      = 0.0
		log 		 = ''
		if user_type == 'client':
			client_details	= models.Client.objects.filter(id=cl_id).first()
			vmID 			= client_details.id
			cli 			= models.Client.objects.filter(id=cl_id).first()
			log 			= cli.client_name
			total_saving = 0.0
			cox1 = 0.0
			nox2 = 0.0
			sox3 = 0.0
			_saving =  0.0

			try:
				ship_wise = eeoi_details(vmID,'client')
				for x in range(0,len(ship_wise)):
					saving = ship_wise[x]['net_save']
					total_saving+=saving
				_saving = total_saving
				cox1 = (total_saving*3.11)
				nox2 = (total_saving*0.057)
				sox3 = (total_saving*0.02)
			except:
				pass

		if user_type == 'voyage_manager':
			voyage_details	= models.Voyage.objects.filter(voyage_manager_id=vm_id,pv_complete_date__gte=date1)
			for v in voyage_details:
				vmID  = v.voyage_manager.client.id
				cli   = models.Voyage_Manager.objects.filter(id=vm_id).first()
				log   = cli.vm_name
				total_saving = 0.0
				cox1 = 0.0
				nox2 = 0.0
				sox3 = 0.0
				_saving =  0.0
				try:
					ship_wise = eeoi_details(vmID,'vm')
					for x in range(0,len(ship_wise)):
						saving = ship_wise[x]['net_save']
						total_saving+=saving
					_saving = total_saving
					cox1 = (total_saving*3.11)
					nox2 = (total_saving*0.057)
					sox3 = (total_saving*0.02)
				except:
					pass

		if user_type == 'pool':
			voyage_details	= models.Voyage.objects.filter(ship__pool_id=pool_id,pv_complete_date__gte=date1)
			for v in voyage_details:
				vmID    = pool_id
				cli     = models.Pool.objects.filter(id=pool_id).first()
				log     = cli.pool_name
				total_saving = 0.0
				cox1    = 0.0
				nox2    = 0.0
				sox3    = 0.0
				_saving = 0.0
				try:
					ship_wise = eeoi_details(vmID,'pool')
					for x in range(0,len(ship_wise)):
						saving = ship_wise[x]['net_save']
						total_saving+=saving
					_saving = total_saving
					cox1 = (total_saving*3.11)
					nox2 = (total_saving*0.057)
					sox3 = (total_saving*0.02)
				except:
					pass

		context={
		'ship_wise'    : ship_wise,
		'eeoi_details' : json.dumps(ship_wise),
		'total_saving' : total_saving,
		'cox1'  	   : cox1,
		'nox2'  	   : nox2,
		'sox3'  	   : sox3,
		'log'          : log,
		}
		return render_to_response('champ/data_display/view_overall/fleet_performance.html',context)
	else:
	 	return HttpResponseRedirect('/champ/user_login')

def eeoi_details(vmID,user):
	date11 = datetime.now() - timedelta(days=120)
	date1  = date11.strftime('%Y-%m-%d')
	if user=='pool':
		pool_details    = models.Pool.objects.filter(id=vmID)
	elif user=='vm' or user=='client':
		pool_details    = models.Pool.objects.filter(client_id=vmID)
	ship_wise       = []
	all_fuel        = 0
	for pl in pool_details:
		ship_details = models.Ship.objects.filter(pool_id=pl.id)
		for sp in ship_details:
			voyage_details 	= models.Voyage.objects.filter(ship_id=sp.id,pv_complete_date__gte=date1)
			ship_det  		= []
			actual_fo 		= 0
			proj_fo   		= 0
			avg_pi    		= 0
			net_saving 		= 0
			total_saving    = 0
			for x in voyage_details:
				ee_det 		= models.eeoi.objects.filter(voyage_id=x.id)
				voyage_no 	= x.voyage_no
				sum_of_net_saving = 0
				for ee in ee_det:
					if ee.total_pi:
						avg_pi+=ee.total_pi
					actual_fo+= ee.actual_total
					if ee.net_fuel:
						net_saving+= ee.net_fuel
						all_fuel+=net_saving
						check_total_fuel = net_saving
					proj_fo+= ee.proj_total
				actual    = actual_fo
				projected = proj_fo
				pi        = avg_pi
				net_save  = net_saving
				cox = (net_save*3.11)
				nox = (net_save*0.057)
				sox = (net_save*0.02)
				sum_of_fuel = all_fuel
				if x.ship_id not in ship_det:
					ship_det.append(x.ship_id)
			get_single_ship = ship_det
			if get_single_ship:
				single_ship_id   = str(get_single_ship[0])
				get_single_ship  = ship_det
				ax = models.Voyage.objects.filter(ship_id=single_ship_id,pv_complete_date__gte=date1).values('ship_id').annotate(Count('ship_id'))
				for xx in ax:
					shipID      = xx['ship_id']
					ship_detail = models.Ship.objects.filter(id=shipID).first()
					both 		= [ship_detail.ship_name]
					avg_pi 		= pi/xx['ship_id__count']
					if actual_fo!=0:
						ship_wise.append({
						'total_voyages'     : xx['ship_id__count'],
						'ship_name'         : ship_detail.ship_name,
						'both'     	   	    : both,
						'actual'            : round(actual,1),
						'projected'	   	    : round(projected,1),
						'pi'		        : avg_pi,
						'ship_id'           : xx['ship_id'],
						'net_save'          : round(net_save,1),
						'voyage_id'         : ee.voyage_id,
						'total_net_saving'  : sum_of_fuel,
						'check_total_fuel'  : check_total_fuel,
						'cox' 				: round(cox,1),
						'nox' 				: round(nox,1),
						'sox' 				: round(sox,1),
						})


	context = {
	'ship_wise'        : ship_wise,
	'eeoi_details'     : json.dumps(ship_wise),
	}

	return ship_wise


def get_cox_nox_sox_details(request):
	ship_id   		= request.GET['shipID']
	date11 	  		= datetime.now() - timedelta(days=120)
	date1  	  		= date11.strftime('%Y-%m-%d')
	coxnosox 	    = []
	voyage_details 	= models.Voyage.objects.filter(ship_id=ship_id,pv_complete_date__gte=date1)
	for y in voyage_details:
		ee_det = models.eeoi.objects.filter(voyage_id=y.id)
		actual_fo	= 0
		proj_fo 	= 0
		avg_pi		= 0
		cox  		= 0
		nox  		= 0
		sox  		= 0
		eeoi 		= 0
		net_save    = 0
		for ee in ee_det:
			if ee.total_pi:
				avg_pi+= ee.total_pi
				eeoi += ee.eeoi
				net_save += ee.net_fuel
				cox = (net_save*3.11)
           		nox = (net_save*0.057)
           		sox = (net_save*0.02)
			actual_fo+= ee.actual_total
			proj_fo+= ee.proj_total
		act_foc  = actual_fo
		proj_foc = proj_fo
		pi_list  = avg_pi
		cox 	 = cox
		nox 	 = nox
		sox 	 = sox
		net_oil  = net_save

		coxnosox.append({
			'voyage_no' : y.voyage_no,
			'voyage_id' : y.id,
			'ship_name' : y.ship.ship_name,
			'act_foc'	: round(act_foc,1),
			'proj_foc'	: round(proj_foc,1),
			'pi_list'   : round(pi_list,1),
			'cox' 		: round(cox,1),
			'nox' 		: round(nox,1),
			'sox' 		: round(sox,1),
			'net_oil'   : round(net_oil,1),
			})

	return HttpResponse(json.dumps(coxnosox))

def get_variance_report(request):
	if request.user.is_authenticated():
		return render_to_response('champ/data_display/view_overall/variance_report.html',{})
	else:
		return HttpResponseRedirect('/champ/user_login')


def get_voyage_no_details(request):
	if request.user.is_authenticated():
		user      = models.Users.objects.filter(user=request.user).first()
		user_type = user.user_type
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		pool_id   = user.pool_id

		if user_type == 'client':
			if cl_id==1:
				date11 	 = datetime.now() - timedelta(days=365)
				date1  	 = date11.strftime('%Y-%m-%d')
			else:
				date11 	 = datetime.now() - timedelta(days=120)
				date1  	 = date11.strftime('%Y-%m-%d')

		if user_type == 'voyage_manager':
			client_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			clientID = client_details.voyage_manager.client.id
			if clientID==1:
				date11 	 = datetime.now() - timedelta(days=365)
				date1  	 = date11.strftime('%Y-%m-%d')
			else:
				date11 	 = datetime.now() - timedelta(days=120)
				date1  	 = date11.strftime('%Y-%m-%d')

		if user_type == 'pool':
			# client_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			# clientID = client_details.voyage_manager.client.id
			client_details = models.Ship.objects.filter(pool_id=pool_id).first()
			clientID 	   = client_details.pool.client_id
			if clientID==1:
				date11 	 = datetime.now() - timedelta(days=365)
				date1  	 = date11.strftime('%Y-%m-%d')
			else:
				date11 	 = datetime.now() - timedelta(days=120)
				date1  	 = date11.strftime('%Y-%m-%d')


		shipID    		= request.GET['shipID']
		if user_type == 'voyage_manager':
			cls = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			client_details = cls.voyage_manager_id.client.id
		if user_type == 'client':
			client_details = cl_id
		if user_type == 'pool':
			client_details = pool_id

		if user_type == 'voyage_manager':
			userID = vm_id
			voyage_details 	= models.Voyage.objects.filter(ship_id=shipID,pv_complete_date__gte=date1,voyage_manager_id=vm_id,cancel_voyage=None,voyage__voyage_manager_id__client_id=client_details).exclude(chp_update_date=None).exclude(pv_complete_date=None)
		elif user_type == 'client':
			#print '______',shipID
			voyage_details 	= models.Voyage.objects.filter(ship_id=shipID,pv_complete_date__gte=date1,cancel_voyage=None,voyage__voyage_manager_id__client_id=client_details).exclude(chp_update_date=None).exclude(pv_complete_date=None)
		elif user_type == 'pool':
			voyage_details 	= models.Voyage.objects.filter(ship_id=shipID,pv_complete_date__gte=date1,cancel_voyage=None,voyage__ship_id__pool_id=client_details).exclude(chp_update_date=None).exclude(pv_complete_date=None)


		voyage_array    = []
		for vg in voyage_details:
			eeoi_details 	= models.eeoi.objects.filter(voyage_id=vg.id)
			actual_total	= 0
			projected_total	= 0
			for e in eeoi_details:
				actual_total+=e.actual_total
				projected_total+=e.proj_total
				dht = models.DHT_head.objects.filter(voyage_id=vg.id)
				for dt in dht:
					check = models.apportionment_export.objects.filter(dht_head_id=dt.id).count()
					if check>0:
						log 	= '/champ/apportion_final/?voyage_id='+str(vg.id)
						heading = 'LOG'
						show 	= 'block'
					else:
						log 	= ''
						heading = ''
						show 	= 'none'
			voyage_array.append({
				'voyage_no'  : vg.voyage_no,
				'act_total'  : round(actual_total,1),
				'proj_total' : round(projected_total,1),
				'log' 		 : log,
				'heading'    : heading,
				'show' 		 : show,
				})

		return HttpResponse(json.dumps(voyage_array))
	else:
		return HttpResponseRedirect('/champ/user_login')


def get_date_selection(request):
	if request.user.is_authenticated():
		user 	    = models.Users.objects.filter(user=request.user)[0]
		user_type   = user.user_type
		user_ID     = user.user_id
		vm_id       = user.voyage_manager_id
		shp_id      = user.ship_id
		cl_id       = user.client_id
		pool_id     = user.pool_id

		if user_type=='client':
			if cl_id==1:
				date11 	  	= datetime.now() - timedelta(days=365)
				date1  	  	= date11.strftime('%Y-%m-%d')
			else:
				date11 	 = datetime.now() - timedelta(days=120)
				date1  	 = date11.strftime('%Y-%m-%d')

		if user_type == 'voyage_manager':
			client_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			clientID = client_details.voyage_manager.client.id
			if clientID=='1':
				date11 	 = datetime.now() - timedelta(days=365)
				date1  	 = date11.strftime('%Y-%m-%d')
			else:
				date11 	 = datetime.now() - timedelta(days=120)
				date1  	 = date11.strftime('%Y-%m-%d')

		if user_type == 'pool':
			client_details = models.Ship.objects.filter(pool_id=pool_id).first()
			clientID 	   = client_details.pool.client_id
			if clientID=='1':
				date11 	 = datetime.now() - timedelta(days=365)
				date1  	 = date11.strftime('%Y-%m-%d')
			else:
				date11 	 = datetime.now() - timedelta(days=120)
				date1  	 = date11.strftime('%Y-%m-%d')

		current   	= datetime.now().date()
		start_date 	= request.GET['start_date']
		end_date   	= request.GET['end_date']

		vm_report_wise   = []
		date_report_wise = []
		vmreport_wise    = []
		if user_type == 'voyage_manager':
			if start_date=='NaN-NaN-NaN' and end_date=='NaN-NaN-NaN':
				start_date = date1
				end_date   = current
			else:
				start_date = start_date
				end_date   = end_date

			client_details 	= models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			clID   			= client_details.voyage_manager.client.id
			client 			= client_details.voyage_manager.vm_name
			vm_details 		= vm_manager_variance(vm_id,start_date,end_date,clID)

			for vm in vm_details:
				vm_report_wise.append({
					'total_voyages'     : vm['total_voyages'],
					'both'     	   	    : vm['both'],
					'total_actual_foc'  : vm['total_actual_foc'],
					'total_proj_foc'	: vm['total_proj_foc'],
					'vessel'            : vm['vessel'],
					'voyage_id'         : vm['voyage_id'],
					'variance'          : vm['variance'],
					's_no' 				: vm['s_no'],
					'ship_id'			: vm['ship_id'],
					'href' 				: vm['href'],
					'vm_name' 			: vm['vm_name'],
					'client' 			: client,
					})
		elif user_type == 'pool':
			if start_date=='NaN-NaN-NaN' and end_date=='NaN-NaN-NaN':
				start_date = date1
				end_date   = current
			else:
				start_date = start_date
				end_date   = end_date

			client_details 	= models.Pool.objects.filter(id=pool_id).first()
			clID   			= client_details.id
			client 			= client_details.client.id
			client_name     = client_details.pool_name
			vm_details 		= vm_variance(clID,start_date,end_date,client,'pool')

			for vm in vm_details:
				vmreport_wise.append({
					'total_voyages'     : vm['total_voyages'],
					'both'     	   	    : vm['both'],
					'total_actual_foc'  : vm['total_actual_foc'],
					'total_proj_foc'	: vm['total_proj_foc'],
					'vessel'            : vm['vessel'],
					'voyage_id'         : vm['voyage_id'],
					'variance'          : vm['variance'],
					's_no' 				: vm['s_no'],
					'ship_id'			: vm['ship_id'],
					'href' 				: vm['href'],
					'vm_name' 			: client_name,
					'client' 			: client_name,
					})

		elif user_type == 'client':
			if start_date=='NaN-NaN-NaN' and end_date=='NaN-NaN-NaN':
				start_date = date1
				end_date   = current
			else:
				start_date = start_date
				end_date   = end_date

			_client  		= cl_id
			client_details	= models.Client.objects.filter(id=_client).first()
			client 			= cl_id
			pool_details    = models.Pool.objects.filter(client_id=client)
			s_no = 1
			for pl in pool_details:
				ship_details = models.Ship.objects.filter(pool_id=pl.id)
				for sp in ship_details:
					voyage_details 	= models.Voyage.objects.filter(ship_id=sp.id,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,cancel_voyage=None).exclude(pv_complete_date=None).exclude(max_etd_discharge=None)
					ship_det  		= []
					actual_fo 		= 0
					proj_fo   		= 0
					tot_variance    = 0
					for x in voyage_details:
						ee_det 		= models.eeoi.objects.filter(voyage_id=x.id)
						voyage_no 	= x.voyage_no
						sum_of_net_saving = 0
						for ee in ee_det:
							actual_fo+=ee.actual_total
							proj_fo+=ee.proj_total
							if proj_fo:
								tot_variance  = ((actual_fo-proj_fo)/(proj_fo)*100)
							else:
								tot_variance  = 0
						actual    = actual_fo
						projected = proj_fo
						if x.ship_id not in ship_det:
							ship_det.append(x.ship_id)
					get_single_ship = ship_det
					if get_single_ship:
						single_ship_id   = str(get_single_ship[0])
						get_single_ship  = ship_det
						ax_details 		 = models.Voyage.objects.filter(ship_id=single_ship_id,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,cancel_voyage=None,voyage_manager_id__client_id=cl_id).values('ship_id').annotate(Count('ship_id')).exclude(pv_complete_date=None).exclude(chp_update_date=None)
						#ax_details 		 = models.Voyage.objects.filter(ship_id=single_ship_id,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,cancel_voyage=None).values('ship_id').annotate(Count('ship_id')).exclude(pv_complete_date=None).exclude(max_etd_discharge=None)
						for xx in ax_details:
							if ee.actual_total:
								shipID      = xx['ship_id']
								ship_detail = models.Ship.objects.filter(id=shipID).first()
								both 		= [ship_detail.ship_name]

								date_report_wise.append({
								'total_voyages'     : xx['ship_id__count'],
								'both'     	   	    : both,
								'total_actual_foc'  : round(actual,1),
								'total_proj_foc'	: round(projected,1),
								'vessel'            : ship_detail.ship_name,
								'voyage_id'         : ee.voyage_id,
								'variance'          : round(tot_variance,1),
								's_no' 				: s_no,
								'ship_id'			: ship_detail.id,
								'href' 				: '/champ/voyage_details/?ship='+str(ship_detail.id)+'&start_date='+str(start_date)+'&end_date='+str(end_date),
								'vm_name' 			: x.ship.pool.client.client_name,
								})
							s_no+=1


		if user_type == 'client':
			data_report = date_report_wise
		elif user_type == 'voyage_manager':
			data_report = vm_report_wise
		elif user_type == 'pool':
			data_report = vmreport_wise

		return HttpResponse(json.dumps(data_report))
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')

def voyage_details(request):
	if request.user.is_authenticated():
		return render_to_response('champ/data_display/view_overall/voyage_details.html',{})
	else:
		return HttpResponseRedirect('/champ/user_login')


def load_voyage_details(request):
	if request.user.is_authenticated():
		user 	    = models.Users.objects.filter(user=request.user)[0]
		user_type   = user.user_type
		user_ID     = user.user_id
		vm_id       = user.voyage_manager_id
		shp_id      = user.ship_id
		cl_id       = user.client_id
		pool_id     = user.pool_id
		start_date  = json.loads(request.GET['st_date'])[0]
		end_date    = json.loads(request.GET['e_date'])[0]

		if user_type=='client':
			if cl_id==1:
				date11 	   = datetime.now() - timedelta(days=365)
				date1  	   = date11.strftime('%Y-%m-%d')
			else:
				date11 	   = datetime.now() - timedelta(days=120)
				date1  	   = date11.strftime('%Y-%m-%d')

		if user_type == 'voyage_manager':
			client_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			clientID1 = client_details.voyage_manager.client.id
			if clientID1==1:
				date11 	   = datetime.now() - timedelta(days=365)
				date1  	   = date11.strftime('%Y-%m-%d')
			else:
				date11 	   = datetime.now() - timedelta(days=120)
				date1  	   = date11.strftime('%Y-%m-%d')

		if user_type == 'pool':
			client_details = models.Ship.objects.filter(pool_id=pool_id).first()
			clientID 	   = client_details.pool.client_id
			if clientID==1:
				date11 	   = datetime.now() - timedelta(days=365)
				date1  	   = date11.strftime('%Y-%m-%d')
			else:
				date11 	   = datetime.now() - timedelta(days=120)
				date1  	   = date11.strftime('%Y-%m-%d')

		if user_type == 'voyage_manager':
			clients 	   = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			client_details = clients.voyage_manager.client.id
		if user_type == 'client':
			client_details = cl_id
		if user_type == 'pool':
			client_details = pool_id

		shipID     = json.loads(request.GET['shipID'])[0]
		if user_type == 'voyage_manager':
			vm_id = vm_id
			voyage_details = models.Voyage.objects.filter(ship_id=shipID,voyage_manager_id=vm_id,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,cancel_voyage=None,voyage_manager_id__client_id=client_details).exclude(pv_complete_date=None).exclude(max_etd_discharge=None).exclude(chp_update_date=None)
		elif user_type == 'client':
			voyage_details = models.Voyage.objects.filter(ship_id=shipID,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,cancel_voyage=None,voyage_manager_id__client_id=client_details).exclude(pv_complete_date=None).exclude(max_etd_discharge=None).exclude(chp_update_date=None)
		elif user_type == 'pool':
			voyage_details = models.Voyage.objects.filter(ship_id=shipID,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,cancel_voyage=None,ship__pool_id=client_details).exclude(pv_complete_date=None).exclude(max_etd_discharge=None).exclude(chp_update_date=None)

		voyage_array   = []
		s_no 		   = 0
		log 		   = ''
		heading 	   = ''
		show  		   = ''
		hla 		   = ''
		pv 			   = ''
		hlahead 	   = ''
		pv_head 	   = ''
		variance 	   = ''
		disch_date 	   = ''

		for vg in voyage_details:
			if user_type == 'pool':
				eeoi_details 	= models.eeoi.objects.filter(voyage_id=vg.id,voyage__max_etd_discharge__gte=start_date,voyage__max_etd_discharge__lte=end_date,voyage__ship__pool_id=pool_id)
			elif user_type == 'client':
				eeoi_details 	= models.eeoi.objects.filter(voyage_id=vg.id,voyage__voyage_manager_id__client_id=client_details,voyage__max_etd_discharge__gte=start_date,voyage__max_etd_discharge__lte=end_date)
			actual_total	= 0
			projected_total	= 0
			for e in eeoi_details:
				if e.actual_total:
					try:
						start_date 			= e.cargo.etd_discharge_port
						format_startdate  	= str(start_date)[0:10]
						format_start_date	= datetime.strptime(format_startdate, "%Y-%m-%d").strftime('%d-%b-%Y')
						disch_date 			= format_start_date
					except:
						pass
					actual_total+=e.actual_total
					projected_total+=e.proj_total


					if projected_total:
						variance  = ((actual_total-projected_total)/(projected_total)*100)
					else:
						variance  = 0
					dht = models.DHT_head.objects.filter(voyage_id=vg.id)

					for dt in dht:
						hla     = '/champ/view_hla/?voy_id='+str(vg.id)
						pv      = '/champ/PV_View/?voy_id='+str(vg.id)
						cl_IDD  = vg.voyage_manager.client.id
						if cl_IDD==1:
							log 	= '/champ/log_details/?voyage_id='+str(vg.id)
							show 	= ''
						else:
							log  = ''
							show = 'none'

						hlahead = 'HLA'
						pv_head = 'PV'
						heading = 'LOG'

						check = models.apportionment_export.objects.filter(dht_head_id=dt.id).count()
						if check>0:
							#log 	= '/hb/log_details/?voyage_id='+str(vg.id)
							#heading = 'LOG'
							show2 	= 'block'
						else:
							#log 	= ''
							#heading = ''
							show2 	= 'none'
			s_no+=1
			if variance:
				variance = round(variance,1)
			else:
				variance = 0

			voyage_array.append({
				'voyage_no'  : vg.voyage_no,
				'act_total'  : round(actual_total,1),
				'proj_total' : round(projected_total,1),
				'log' 		 : log,
				'heading'    : heading,
				'show' 		 : show,
				'hla'		 : hla,
				'pv'		 : pv,
				'hlahead'	 : hlahead,
				'pv_head'	 : pv_head,
				's_no'   	 : s_no,
				'ship_name'  : voyage_details[0].ship.ship_name,
				'vessel_voy' : 'Voyage No : '+ str(vg.voyage_no),
				'variance'   : variance,
				'disch_date' : disch_date,
				'client'     : vg.voyage_manager.client.client_name
				})

		return HttpResponse(json.dumps(voyage_array))
	else:
		return HttpResponseRedirect('/champ/user_login')

def vm_variance(vm_id,start_date,end_date,client_id,user):
	ship_det 	   = []
	vmreport_wise  = []
	current   	   = datetime.now().date()
	voyage_details = models.Voyage.objects.filter(ship__pool_id=vm_id,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,cancel_voyage=None).exclude(pv_complete_date=None).exclude(chp_update_date=None)

	for v in voyage_details:
		if v.ship_id not in ship_det:
			ship_det.append(v.ship_id)

	get_single_ship = ship_det
	if get_single_ship:
		single_ship_id = str(get_single_ship[0])
		count 		   = len(get_single_ship)
		for i in range(0,count):
			single_ship  = ship_det[i]
			if start_date=='NaN-NaN-NaN' and end_date=='NaN-NaN-NaN':
				start_date = date1
				end_date   = current
				ax 		   = models.Voyage.objects.filter(ship_id=single_ship,ship__pool_id=vm_id,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,cancel_voyage=None,voyage_manager_id__client_id=client_id).values('ship_id').annotate(Count('ship_id')).exclude(pv_complete_date=None).exclude(chp_update_date=None)
			else:
				start_date = start_date
				end_date   = end_date
				ax 		   = models.Voyage.objects.filter(ship_id=single_ship,ship__pool_id=vm_id,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,cancel_voyage=None,voyage_manager_id__client_id=client_id).values('ship_id').annotate(Count('ship_id')).exclude(pv_complete_date=None).exclude(chp_update_date=None)
			for xx in ax:
				shipID      = xx['ship_id']
				ship_detail = models.Ship.objects.filter(id=shipID).first()
				both 		= [ship_detail.ship_name]
				ee_det 		= models.eeoi.objects.filter(voyage__ship_id=shipID,voyage__max_etd_discharge__gte=start_date,voyage__max_etd_discharge__lte=end_date,voyage__cancel_voyage=None).exclude(voyage__pv_complete_date=None).exclude(voyage__chp_update_date=None).exclude(voyage__max_etd_discharge=None)
				voyage_no 	= v.voyage_no
				sum_of_net_saving = 0
				actual_fo 		  = 0
				proj_fo   		  = 0
				tot_variance      = 0
				s_no 			  = 1
				sum_of_net_saving = 0
				vm_report_wise    = []
				actual    		  = 0
				projected 		  = 0
				for ee in ee_det:
					actual_fo+=ee.actual_total
					proj_fo+=ee.proj_total
					if proj_fo:
						tot_variance  = ((actual_fo-proj_fo)/(proj_fo)*100)
					else:
						tot_variance  = 0

				actual    = actual_fo
				projected = proj_fo
				vmreport_wise.append({
				'total_voyages'     : xx['ship_id__count'],
				'both'     	   	    : both,
				'total_actual_foc'  : round(actual,1),
				'total_proj_foc'	: round(projected,1),
				'vessel'            : ship_detail.ship_name,
				'voyage_id'         : ee.voyage_id,
				'variance'          : round(tot_variance,1),
				's_no' 				: s_no,
				'ship_id'			: ship_detail.id,
				'href' 				: '/champ/voyage_details/?ship='+str(ship_detail.id)+'&start_date='+str(start_date)+'&end_date='+str(end_date),
				'vm_name'           : v.ship.pool.pool_name
				})
			s_no+=1
		return vmreport_wise

def vm_manager_variance(vm_id,start_date,end_date,client_id):
	voyage_details 	= models.Voyage.objects.filter(voyage_manager_id=vm_id,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,voyage_manager__client_id=client_id,cancel_voyage=None).exclude(pv_complete_date=None).exclude(chp_update_date=None)

	ship_det  		= []
	for x in voyage_details:
		if x.ship_id not in ship_det:
			ship_det.append(x.ship_id)

	get_single_ship = ship_det
	if get_single_ship:
		single_ship_id   = str(get_single_ship[0])
		count = len(get_single_ship)
		for i in range(0,count):
		 	get_single_ship  = ship_det[i]
			if start_date=='NaN-NaN-NaN' and end_date=='NaN-NaN-NaN':
				start_date = date1
				end_date   = current
				ax 		   = models.Voyage.objects.filter(ship_id=single_ship_id,voyage_manager_id=vm_id,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,cancel_voyage=None,voyage_manager_id__client_id=client_id).values('ship_id').annotate(Count('ship_id')).exclude(pv_complete_date=None).exclude(chp_update_date=None)
			else:
				start_date = start_date
				end_date   = end_date
				ax 		   = models.Voyage.objects.filter(ship_id=single_ship_id,voyage_manager_id=vm_id,max_etd_discharge__gte=start_date,max_etd_discharge__lte=end_date,cancel_voyage=None,voyage_manager_id__client_id=client_id).values('ship_id').annotate(Count('ship_id')).exclude(pv_complete_date=None).exclude(chp_update_date=None)

			for xx in ax:
				shipID      = xx['ship_id']
				ship_detail = models.Ship.objects.filter(id=shipID).first()
				both 		= [ship_detail.ship_name]
				ee_det 		= models.eeoi.objects.filter(voyage__ship_id=shipID,voyage__max_etd_discharge__gte=start_date,voyage__max_etd_discharge__lte=end_date,voyage__cancel_voyage=None).exclude(voyage__pv_complete_date=None).exclude(voyage__chp_update_date=None).exclude(voyage__max_etd_discharge=None)
				voyage_no 	= x.voyage_no
				sum_of_net_saving = 0
				actual_fo 		= 0
				proj_fo   		= 0
				tot_variance    = 0
				s_no 			= 1
				sum_of_net_saving = 0
				vm_report_wise    = []
				actual    = 0
				projected = 0
				for ee in ee_det:
					actual_fo+=ee.actual_total
					proj_fo+=ee.proj_total
					if proj_fo:
						tot_variance  = ((actual_fo-proj_fo)/(proj_fo)*100)
					else:
						tot_variance  = 0

				actual    = actual_fo
				projected = proj_fo

				vm_report_wise.append({
				'total_voyages'     : xx['ship_id__count'],
				'both'     	   	    : both,
				'total_actual_foc'  : round(actual,1),
				'total_proj_foc'	: round(projected,1),
				'vessel'            : ship_detail.ship_name,
				'voyage_id'         : ee.voyage_id,
				'variance'          : round(tot_variance,1),
				's_no' 				: s_no,
				'ship_id'			: ship_detail.id,
				'href' 				: '/champ/get_variance_report',#'/hb/voyage_details/?ship='+str(ship_detail.id)+'&start_date='+str(start_date)+'&end_date='+str(end_date),
				'vm_name'           : x.voyage_manager.vm_name
				})
			s_no+=1
		return vm_report_wise