from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
import decimal
#for uploading
from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import HttpResponseRedirect
from django.core.urlresolvers import reverse
##############################################
import os
import time
from django.views.decorators.csrf import csrf_exempt
################################################
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login



def intermediate(request):
	pools=models.Pool.objects.all()
	pool_list=[]
	for p in pools:
		pool_list.append({
			'id':p.id,
			'pool_name':p.pool_name
			})

	return render_to_response('intermediate.html',{'pool_list':pool_list})

def get_port_details(request):
	voyage_id=request.GET['voyage_id']
	ports_interm=models.intermediate_port.objects.filter(voyage_id=voyage_id)
	interm_ports_data=[]
	if ports_interm:
		ports_interm=ports_interm.order_by('eta')
		for p in ports_interm:

			interm_ports_data.append({
				'id'			:		p.id,
				'port_name'		:		p.port.port_name,
				'type'			:		p.port_type,
				'eta'			:		str(p.eta),
				'etd'			: 		str(p.etd)
				})
		return HttpResponse(json.dumps(interm_ports_data))
	else:
		ir=models.InitialReport.objects.filter(voyage_id=voyage_id).order_by('etb_load_port')
		print ir
		load_list=[]
		disch_list=[]
		# interm_ports_data
		for ind,item in enumerate(ir):
			if ind==0:
				first_load_port=item.load_port
				first_discharge_port=item.discharge_port
				load_list.append(first_load_port)
				disch_list.append(first_discharge_port)
				interm_ports_data.append({
					'id'			:		0,
					'port_name'		:		first_load_port.port_name,
					'type'			:		'load',
					'eta'			:		str(item.etb_load_port),
					'etd'			: 		str(item.etd_load_port)
					})
				interm_ports_data.append({
					'id'			:		0,
					'port_name'		:		first_discharge_port.port_name,
					'type'			:		'discharge',
					'eta'			:		str(item.eta_discharge_port),
					'etd'			: 		str(item.etd_discharge_port)
					})
			else:
				if item.load_port not in load_list:
					load_list.append(item.load_port)
					interm_ports_data.append({
						'id'			:		0,
						'port_name'		:		item.load_port.port_name,
						'type'			:		'load',
						'eta'			:		str(item.etb_load_port),
						'etd'			: 		str(item.etd_load_port)
						})
				if item.discharge_port not in disch_list:
					disch_list.append(item.discharge_port)
					interm_ports_data.append({
						'id'			:		0,
						'port_name'		:		item.discharge_port.port_name,
						'type'			:		'discharge',
						'eta'			:		str(item.eta_discharge_port),
						'etd'			: 		str(item.etd_discharge_port)
						})
		print interm_ports_data
		return HttpResponse(json.dumps(interm_ports_data))

@csrf_exempt
def save_interm_port(request):
	data=json.loads(request.POST['interm_data'])
	voyage_id=request.POST['voyage_id']
	if models.intermediate_port.objects.filter(voyage_id=voyage_id):
		models.intermediate_port.objects.filter(voyage_id=voyage_id).delete()
	for d in data:
		if d['port_name']:
			print '--------',d['port_name']
			port=models.Port.objects.filter(port_name=d['port_name']).first()
			interm=models.intermediate_port()
			interm.voyage_id=voyage_id
			interm.port=port
			interm.port_type=d['type']
			interm.eta=d['eta']
			interm.etd=d['etd']
			interm.save()
	return HttpResponse(json.dumps('done'))


def find_sea_and_port_cons(voyage):
	interm_port=models.intermediate_port.objects.filter(voyage_id=voyage).order_by('eta')
	print interm_port
	dates_done=[]
	ports_data=[]
	total_ports_foc=0.0
	total_voyage_cons=0.0
	for i in interm_port:
		eta_etd_arr=[i.eta,i.etd]
		# ports_data[i]={}
		foc=0.0
		if eta_etd_arr not in dates_done:
			dates_done.append([i.eta,i.etd])
			days=(i.etd-i.eta).days
			days+=1
			for j in xrange(0,days):
				date=i.eta+timedelta(days=j)
				# ports_data[date]={}
				date=str(date)[0:10]+' 00:00:00+00:00'
				# date=datetime.strptime(date,'%Y-%m-%d %H:%M:%S')
				# print date
				# date=date.replace(tzinfo=None)
				dht_head=models.DHT_head.objects.filter(date=date,voyage_id=voyage).first()
				if dht_head:
					if dht_head.boiler_cargo_heating_foc:

						foc+=dht_head.boiler_cargo_heating_foc
						if i.port_type!='at sea':
							total_ports_foc+=dht_head.boiler_cargo_heating_foc
		if days!=0:
			per_day_foc=foc/days
		else:
			per_day_foc=0.0
		if i.port_type=="at sea":
			ports_data.append({
					'port_name'	: '-',
					'eta'		: str(i.eta)[0:16],
					'etd'		: str(i.etd)[0:16],
					'port_type'	: i.port_type,
					'foc'		: foc,
					'per_day_foc'	: per_day_foc
				})
		else:
			ports_data.append({
				'port_name'		: i.port.port_name,
				'eta'			: str(i.eta)[0:16],
				'etd'			: str(i.etd)[0:16],
				'port_type'		: i.port_type,
				'foc'			: foc,
				'per_day_foc'	: per_day_foc
				})
	dht_heads=models.DHT_head.objects.filter(voyage_id=voyage)
	for d in dht_heads:
		if d.boiler_cargo_heating_foc:
			total_voyage_cons+=d.boiler_cargo_heating_foc
	sea_cons=total_voyage_cons-total_ports_foc
	return total_ports_foc,sea_cons,ports_data

def get_interm_details(request):
	voy_id=request.GET['voyage_id']
	port_foc,sea_cons,ports_data=find_sea_and_port_cons(voy_id)
	print ports_data
	ir_data=[]
	cargo_grade=models.InitialReport.objects.filter(voyage_id=voy_id).order_by('cargo_grade_no')
	for c in cargo_grade:
		ir_data.append({
			'grade_name': c.cargo_grade.cargo_grade_name,
			'load_temp'	: c.load_temp,
			'disch_temp': c.discharge_temp,
			'quantity'	: c.quantity
			})
	return HttpResponse(json.dumps({'ports_data':ports_data,'port_foc':port_foc,'sea_cons':sea_cons,'ir_data':ir_data}))

def do_it(voyage_id):
	print find_sea_and_port_cons(voyage_id)








