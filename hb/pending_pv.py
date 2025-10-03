from django.shortcuts import render
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
import decimal
import models
from django.template import RequestContext
import json
import datetime
from datetime import timedelta,datetime
from django.db import connection
import warnings
import calculators as cl
from django.db.models import Sum
from datetime import date
from hb import check_user_type

#####################################################################################

warnings.filterwarnings("ignore")

def get_pending_pv(request):
	if check_user_type.check_valid(request.user):
		current_date   = datetime.now().date()
		get_pending_pv = models.Voyage.objects.filter(pv_status=1)
		pv_array 	   = []
		tot = 0
		for x in get_pending_pv:
			#try:
				#print '----',current_date,'-----',x.max_etd_discharge
				#if current_date>x.max_etd_discharge:					
			valid_eeoi = models.eeoi.objects.filter(voyage_id=x.id).count()
			if valid_eeoi<1:
				check_eeoi = models.eeoi.objects.filter(voyage_id=x.id).count()
				if check_eeoi>0:
					eeoi 	 = 'none'
					eeoi_url = ''
				else:
					eeoi     = ''
					eeoi_url = '/hb/EEOI/?voyage='+str(x.id)

				if x.avg_maintain!=None:
					pv = 'none'
					pv_url = ''
				else:
					pv = ""
					pv_url = '/hb/view_pv/?voyage='+str(x.id)

				url = '/hb/view_pv/?voyage='+str(x.id)
				tot+=1

				try:
					last_dht_date = models.DHT_head.objects.filter(voyage_id=x.id).last()
					get_last_dht_dte = last_dht_date.date.date()
				except:
					last_dht_date = None
					get_last_dht_dte = ''
				
				pv_array.append({
				    'client_name'		: x.ship.pool.client.client_name,
					'ship_name' 		: x.ship.ship_name,
					'voyage_no' 		: x.voyage_no,
					'etd_disch_date' 	: x.max_etd_discharge,
					'eeoi'				: eeoi,
					'pv'				: pv,
					'url' 				: url,
					'pv_url'			: pv_url,
					'eeoi_url' 			: eeoi_url,
					'nomination_date'   : x.nomination_date,
					'last_dht_date'     : get_last_dht_dte,
					})
			# except:
			# 	pv_array.append({
			# 	    'client_name'		: x.ship.pool.client.client_name,
			# 		'ship_name' 		: x.ship.ship_name,
			# 		'voyage_no' 		: x.voyage_no,
			# 		'etd_disch_date' 	: x.max_etd_discharge,
			# 		'eeoi'				: eeoi,
			# 		'pv'				: pv,
			# 		'url' 				: url,
			# 		'pv_url'			: pv_url,
			# 		'eeoi_url' 			: eeoi_url,
			# 		})
		print '------',tot

		context={
			'pv_array' : pv_array,
			'total_pv' : tot,
		}
		return render_to_response('data_display/pending_pv.html',context)
	else:
		return HttpResponseRedirect('/hb/user_login')
