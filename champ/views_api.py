from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from datetime import date,timedelta,datetime
#for uploading
from django.template import RequestContext
from django.http import HttpResponseRedirect
##############################################
import os
import time
from datetime import datetime
################################################


def get_voyage_data(request):
	result={}
	# result['response']={}
	if 'key' not in request.GET:
		result['response']="NO API KEY"
		return HttpResponse(json.dumps(result))
	else:
		key_finder=models.api_key.objects.filter(key=request.GET['key']).first()
		if key_finder:
			# req_key=models.request_count.objects.filter(key=key_finder)
			# if req_key:

			# 	req_key=req_key.order_by('-req_date').first()
			# 	current_month=datetime.now().date().month
			# 	if req_key.req_date.month==current_month and req_key.frequency>=500:


			if 'start_date' and 'end_date' not in request.GET:
				result['response']="NO DATE RANGE PROVIDED"
			else:
				# result['response']={}
				current_month=datetime.now().date().month

				result['client_name']=key_finder.user_id.client_name
				result['start_date']=request.GET['start_date']
				result['end_date']=request.GET['end_date']
				try:
					start_date=datetime.strptime(result['start_date'],'%Y-%m-%d')
					start_date=start_date.replace(tzinfo=None)
				except:
					result={}
					result['response']="Start date is in invalid format"
					return HttpResponse(json.dumps(result))
				try:
					end_date=datetime.strptime(result['end_date'],'%Y-%m-%d')
					end_date=end_date.replace(tzinfo=None)
				except:
					result={}
					result['response']="End date is in invalid format"
					return HttpResponse(json.dumps(result))

				if update_request_frequency(key_finder)==0:
					result={}
					result['response']="API Req. Frequency Reached 8000 Per month. For renewal please contact Blue Water Trade Winds or mail us at champ@bwesglobal.com"
					return HttpResponse(json.dumps(result))
				if 'imo' in request.GET:
					imo=request.GET['imo']
					result['details']=get_details_for_api(key_finder.user_id,key_finder.user_type,imo,start_date,end_date)
				else:
					result['details']=get_details_for_api(key_finder.user_id,key_finder.user_type,None,start_date,end_date)
			# result['response']
			return HttpResponse(json.dumps(result))
		else:
			result['response']="API KEY EXPIRED OR NOT AVAILABLE"
			return HttpResponse(json.dumps(result))


def get_details_for_api(client_id,user_type,imo,start_date,end_date):
	pool_details=models.Pool.objects.filter(client_id=client_id)
	all_voy_det=[]
	for pl in pool_details:
		if imo:
			ship_details=models.Ship.objects.filter(pool_id=pl.id,imo_number=imo)
			if not ship_details:
				print "--jbasdbs"
				continue
		else:
			ship_details=models.Ship.objects.filter(pool_id=pl.id)
		for sh in ship_details:
			voyage_details=models.Voyage.objects.filter(ship=sh)
			print voyage_details
			for v in voyage_details:
				voyage_det={}
				if not v.pv_complete_date:
					continue
				if v.max_etd_discharge:
					print "voyage_id-------",v.max_etd_discharge,v.id
					v.max_etd_discharge=v.max_etd_discharge.replace(tzinfo=None)
					if v.max_etd_discharge > start_date and v.max_etd_discharge < end_date:
						voyage_det['ship_name']=sh.ship_name
						voyage_det['voy_no']=v.voyage_no
						if sh.imo_number or sh.imo_number!=0:
							voyage_det['imo']=sh.imo_number
						else:
							voyage_det['imo']="N.A."
						voyage_det['discharge_date']=str(v.max_etd_discharge)[0:10]
						act_fo_total,proj_fo_total=get_total_act_proj(v)
						variance=((act_fo_total-proj_fo_total)/proj_fo_total)*100
						voyage_det['actual_foc']=round(act_fo_total,2)
						voyage_det['proj_foc']=round(proj_fo_total,2)
						voyage_det['variance']=round(variance,1)

						all_voy_det.append(voyage_det)
					else:
						continue
	return all_voy_det


def get_total_act_proj(voyage):
	eeoi=models.eeoi.objects.filter(voyage=voyage)
	proj_fo_total=0.0
	act_fo_total=0.0
	if eeoi:
		for e in eeoi:
			act_fo_total+=e.actual_total
			proj_fo_total+=e.proj_total
	return act_fo_total,proj_fo_total

def update_request_frequency(key):
	current_month=datetime.now().date().month
	print datetime.now()
	request_in_db=models.request_count.objects.filter(key=key).first()
	if request_in_db:
		month=models.request_count.objects.filter(key=key).order_by('-req_date').first().req_date.month
		#print "month============>",month,current_month
		if month==current_month:
			if request_in_db.frequency>8000:
				return 0
			request_in_db.frequency+=1
			request_in_db.req_date=datetime.now().date()
			request_in_db.save()
		else:
			new_entry=models.request_count()
			new_entry.key=key
			new_entry.frequency=1
			new_entry.req_date=datetime.now().date()
			new_entry.save()
	else:
		new_entry=models.request_count()
		new_entry.key=key
		new_entry.frequency=1
		new_entry.req_date=datetime.now().date()
		new_entry.save()
	return 1














