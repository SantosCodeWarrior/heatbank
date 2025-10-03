from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime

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
from hb.forms import DocumentForm
from django.contrib.auth.models import User
import math
import urllib2
import urlparse
from django.views.decorators.csrf import csrf_exempt
from decimal import *
from champ import validate_foc as vf
from champ import daily_benchmark
from champ import views_intermediate

###################################################################################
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
from openpyxl.styles import Border
from django.db.models import Avg
from django.views.decorators.csrf import csrf_exempt

from openpyxl.drawing.image import Image
from openpyxl.styles import colors
from openpyxl.styles import Font, Color
from openpyxl.styles import colors
#####################################################################################



# Create your views here.
def home(request):
	if request.user.is_authenticated():
		user = models.Users.objects.filter(user=request.user)[0]
		user_type = user.user_type
		if user_type == 'admin':
			return render_to_response('champ/view_admin.html')
	else:
		return HttpResponseRedirect('/champ/user_login')



def pi_doc(request):
    return render_to_response('champ/data_display/pi_doc.html',{})

def current_voyage(request):
	if request.user.is_authenticated():
		user = models.Users.objects.filter(user=request.user)[0]
		user_type = user.user_type
		if user_type == 'admin':
			#return render_to_response('data_display/admin/view_current_vessel.html')
			return HttpResponseRedirect("/champ/view_current_vessel")
		user_ID   = user.user_id
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		pool_id   = user.pool_id

# 		date 	  = datetime.now().strftime('%Y-%m-%d')
# 		date11 = datetime.now() - timedelta(days=120) #120 day
# 		date22 = datetime.now() - timedelta(days=60) #60 day
# 		date1 = date11.strftime('%Y-%m-%d')
# 		date2 = date22.strftime('%Y-%m-%d')

		if user_type == 'client':
			if cl_id==1:
				date 	= datetime.now().strftime('%Y-%m-%d')
				date11  = datetime.now() - timedelta(days=365) #120 day
				date22  = datetime.now() - timedelta(days=60) #60 day
				date1   = date11.strftime('%Y-%m-%d')
				date2   = date22.strftime('%Y-%m-%d')
				tag     = 'Best Performers over the last 1 year'
				tag1 	= 'Savings over the last 1 year'
			else:
				date    = datetime.now().strftime('%Y-%m-%d')
				date11  = datetime.now() - timedelta(days=120) #120 day
				date22  = datetime.now() - timedelta(days=60) #60 day
				date1   = date11.strftime('%Y-%m-%d')
				date2   = date22.strftime('%Y-%m-%d')
				tag     = 'Best Performers over the last 4 months'
				tag1 	= 'Savings over the last 4 months'

		if user_type == 'voyage_manager':
			client_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			clientID = client_details.voyage_manager.client.id
			if clientID==1:
				date   = datetime.now().strftime('%Y-%m-%d')
				date11 = datetime.now() - timedelta(days=365) #120 day
				date22 = datetime.now() - timedelta(days=365) #60 day
				date1  = date11.strftime('%Y-%m-%d')
				date2  = date22.strftime('%Y-%m-%d')
				tag    = 'Best Performers over the last 1 year'
				tag1   = 'Savings over the last 1 year'
			else:
				date   = datetime.now().strftime('%Y-%m-%d')
				date11 = datetime.now() - timedelta(days=120) #120 day
				date22 = datetime.now() - timedelta(days=60) #60 day
				date1  = date11.strftime('%Y-%m-%d')
				date2  = date22.strftime('%Y-%m-%d')
				tag    = 'Best Performers over the last 4 months'
				tag1   = 'Savings over the last 4 months'

		if user_type == 'pool':
			client_details = models.Ship.objects.filter(pool_id=pool_id).first()
			clientID = client_details.pool.client_id
			if clientID==1:
				date   = datetime.now().strftime('%Y-%m-%d')
				date11 = datetime.now() - timedelta(days=365) #120 day
				date22 = datetime.now() - timedelta(days=365) #60 day
				date1  = date11.strftime('%Y-%m-%d')
				date2  = date22.strftime('%Y-%m-%d')
				tag    = 'Best Performers over the last 1 year'
				tag1   = 'Savings over the last 1 year'
			else:
				date   = datetime.now().strftime('%Y-%m-%d')
				date11 = datetime.now() - timedelta(days=120) #120 day
				date22 = datetime.now() - timedelta(days=60) #60 day
				date1  = date11.strftime('%Y-%m-%d')
				date2  = date22.strftime('%Y-%m-%d')
				tag    = 'Best Performers over the last 4 months'
				tag1   = 'Savings over the last 4 months'


		if user_type == 'voyage_manager':
			vm 			= models.Voyage_Manager.objects.filter(id=vm_id)[0]
			vm 			= vm.vm_name
			vmID 		= vm_id
			Query 		= "SELECT v.id,sh.ship_name,v.voyage_no,ir.loading_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,v.id,v.voyage_manager_id,v.ship_id FROM hb_initialreport ir, hb_ship sh,hb_voyage v,hb_voyage_manager vm WHERE (v.ship_id=sh.id) AND (v.id=ir.voyage_id) AND v.voyage_manager_id='"+str(vm_id)+"' and (v.cancel_voyage is null) and (v.pv_complete_date is null) GROUP BY v.id"
			Qry_Cnt     = "SELECT count(distinct(v.id)) FROM hb_initialreport ir, hb_ship sh,hb_voyage v,hb_voyage_manager vm,hb_client cl WHERE v.pv_complete_date>='"+str(date)+"' AND (v.ship_id=sh.id) AND (v.id=ir.voyage_id) AND v.voyage_manager_id='"+str(vm_id)+"' AND (vm.client_id=cl.id) AND (v.voyage_manager_id=vm.id)"
			Qry_Cat     = "SELECT ee.bench_total,ee.total_act_total,sh.ship_name,vg.voyage_no,ee.net_fuel,ee.total_pi from hb_initialreport ir  join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id  join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id  join hb_eeoi ee on ee.cargo_id=ir.id WHERE vg.voyage_manager_id='"+str(vm_id)+"'  and ee.total_pi<='4.5' and vg.pv_complete_date>='"+str(date1)+"' and ee.total_pi<>''  order by ee.total_pi limit 2"
			Qry_Pret    = "SELECT sum(ee.actual_total),sum(ee.total_bench_total),sum(ee.net_fuel),sh.ship_name,vg.voyage_no,ee.net_fuel,ee.total_pi,vg.id,vg.total_bench,ee.no_of_day from hb_initialreport ir  join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id  join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id  join hb_eeoi ee on ee.cargo_id=ir.id WHERE vg.voyage_manager_id='"+str(vm_id)+"' and vg.pv_complete_date>='"+str(date2)+"' and vg.pv_complete_date<='"+str(date2)+"' and ee.total_pi<>'' AND (vg.cancel_voyage is null)"
			Qry_Both    = "SELECT sum(ee.actual_total),sum(ee.total_bench_total),sum(ee.net_fuel),sh.ship_name,vg.voyage_no,ee.net_fuel,ee.total_pi,vg.id,vg.total_bench,ee.no_of_day from hb_initialreport ir  join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id  join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id  join hb_eeoi ee on ee.cargo_id=ir.id WHERE vg.voyage_manager_id='"+str(vm_id)+"' AND vg.pv_complete_date>='"+str(date2)+"'  AND (vg.cancel_voyage is null)"
			pool_details  = models.Pool.objects.filter(client_id=vmID)
			counter =0
			counter1 =0
			voyage_details = models.Voyage.objects.filter(voyage_manager_id=vmID,pv_complete_date__gte=date2)

			for v in voyage_details:
				eeoi_deta = models.eeoi.objects.filter(voyage_id=v.id)
				z  = 0
				ct = 0
				zz = 0
				sums = 0
				avg_of_day = 0
				for e in eeoi_deta:
					if eeoi_deta>0:
						ct+=1
					if e.no_of_day:
					    z+=e.no_of_day
					zz+=e.bench_to_raise
				sum_of_bench_raise = zz
				if ct:
				    avg_of_day = (z/ct)
				total_benchmark = ((avg_of_day*v.total_bench)+sum_of_bench_raise)
				counter+=total_benchmark
			sum_of_total_benchmark = counter


			counter1 =0
			voyage_details1 = models.Voyage.objects.filter(voyage_manager_id=vmID,pv_complete_date__gte=date1,pv_complete_date__lte=date2)
			for v in voyage_details1:
				eeoi_deta1 = models.eeoi.objects.filter(voyage_id=v.id).exclude(no_of_day=None).exclude(no_of_day=0)
				z1  = 0
				ct1 = 0
				zz1 = 0
				sums1 = 0
				for e in eeoi_deta1:
					if eeoi_deta1>0:
						ct1+=1
					if e.no_of_day:
					    z1+=e.no_of_day
					zz1+=e.bench_to_raise
				sum_of_bench_raise1 = zz1
				if ct1:
				    avg_of_day1 = (z1/ct1)
				total_benchmark1 = ((avg_of_day1*v.total_bench)+sum_of_bench_raise1)
				#print total_benchmark1,'_',v.id

				counter1+=total_benchmark1
			sum_of_total_benchmark1 = counter1

		if 	user_type == 'client':
			vm 			= models.Client.objects.filter(id=cl_id)[0]
			vm 			= vm.client_name
			vmID		= cl_id
			Query 		= "SELECT v.id,sh.ship_name,v.voyage_no,ir.loading_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,v.id,v.voyage_manager_id,v.ship_id,vm.client_id FROM hb_initialreport ir, hb_ship sh,hb_voyage v,hb_voyage_manager vm,hb_client cl WHERE (v.ship_id=sh.id) AND (v.id=ir.voyage_id) AND vm.client_id='"+str(cl_id)+"' AND (vm.client_id=cl.id) AND (v.voyage_manager_id=vm.id) AND (v.cancel_voyage is null) AND v.pv_complete_date is null GROUP BY v.id"
			Qry_Cnt     = "SELECT count(distinct(v.id)) FROM hb_initialreport ir, hb_ship sh,hb_voyage v,hb_voyage_manager vm,hb_client cl WHERE ir.blue_date>='"+str(date)+"' AND (v.ship_id=sh.id) AND (v.id=ir.voyage_id) AND vm.client_id='"+str(cl_id)+"' AND (vm.client_id=cl.id) AND (v.voyage_manager_id=vm.id)"
			Qry_Cat     = "SELECT ee.bench_total,ee.total_act_total,sh.ship_name,vg.voyage_no,ee.net_fuel,ee.total_pi from hb_initialreport ir  join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id  join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id  join hb_eeoi ee on ee.cargo_id=ir.id WHERE vm.client_id='"+str(cl_id)+"' and ee.total_pi<='4.5' and vg.pv_complete_date>='"+str(date1)+"' and ee.total_pi<>'' order by ee.total_pi limit 2"
			Qry_Pret    = "SELECT sum(ee.actual_total),sum(ee.total_bench_total),sum(ee.net_fuel),sh.ship_name,vg.voyage_no,ee.net_fuel,ee.total_pi,vg.id,vg.total_bench,ee.no_of_day from hb_initialreport ir  join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id  join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id  join hb_eeoi ee on ee.cargo_id=ir.id WHERE vm.client_id='"+str(cl_id)+"' and vg.pv_complete_date>='"+str(date1)+"' and vg.pv_complete_date<='"+str(date2)+"' AND (vg.cancel_voyage is null)"
			Qry_Both    = "SELECT sum(ee.actual_total),sum(ee.total_bench_total),sum(ee.net_fuel),sh.ship_name,vg.voyage_no,ee.net_fuel,ee.total_pi,vg.id,vg.total_bench,ee.no_of_day from hb_initialreport ir  join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id  join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id  join hb_eeoi ee on ee.cargo_id=ir.id WHERE vm.client_id='"+str(cl_id)+"' AND vg.pv_complete_date>='"+str(date2)+"'  AND (vg.cancel_voyage is null)"
			pool_details  = models.Pool.objects.filter(client_id=vmID)
			counter =0
			counter1 =0
			for pl in pool_details:
				ship_details = models.Ship.objects.filter(pool_id=pl.id)
				for sp in ship_details:
					voyage_details = models.Voyage.objects.filter(ship_id=sp.id,pv_complete_date__gte=date2)
					for v in voyage_details:
						eeoi_deta = models.eeoi.objects.filter(voyage_id=v.id)
						z  = 0
						ct = 0
						zz = 0
						sums = 0
						avg_of_day = 0
						for e in eeoi_deta:
							if eeoi_deta>0:
								ct+=1
							if e.no_of_day:
							    z+=e.no_of_day
							zz+=e.bench_to_raise

						sum_of_bench_raise = zz
						if ct:
						    avg_of_day = (z/ct)
						total_benchmark = ((avg_of_day*v.total_bench)+sum_of_bench_raise)

						counter+=total_benchmark
			sum_of_total_benchmark = counter

			pool_details1  = models.Pool.objects.filter(client_id=vmID)
			counter1 =0
			for pl in pool_details1:
				ship_details1 = models.Ship.objects.filter(pool_id=pl.id)
				for sp in ship_details1:
					voyage_details1 = models.Voyage.objects.filter(ship_id=sp.id,pv_complete_date__gte=date1,pv_complete_date__lte=date2)
					for v in voyage_details1:
						eeoi_deta1 = models.eeoi.objects.filter(voyage_id=v.id).exclude(no_of_day=None).exclude(no_of_day=0)
						z1  = 0
						ct1 = 0
						zz1 = 0
						sums1 = 0
						avg_of_day1 = 0
						for e in eeoi_deta1:
							if eeoi_deta1>0:
								ct1+=1
							if e.no_of_day:
							    z1+=e.no_of_day
							zz1+=e.bench_to_raise
						sum_of_bench_raise1 = zz1
						if ct1:
						    avg_of_day1 = (z1/ct1)
						total_benchmark1 = ((avg_of_day1*v.total_bench)+sum_of_bench_raise1)

						counter1+=total_benchmark1
			sum_of_total_benchmark1 = counter1


		if 	user_type == 'pool':
			vm_details  = models.Pool.objects.filter(id=pool_id)[0]
			vm 			= vm_details.pool_name
			vmID 		= pool_id
			cliID 		= vm_details.client_id
			Query 		= "SELECT v.id,sh.ship_name,v.voyage_no,ir.loading_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,v.id,v.voyage_manager_id,v.ship_id,vm.client_id FROM hb_initialreport ir, hb_ship sh,hb_voyage v,hb_voyage_manager vm,hb_client cl WHERE (v.ship_id=sh.id) AND (v.id=ir.voyage_id) AND sh.pool_id='"+str(pool_id)+"' AND (vm.client_id=cl.id) AND (v.voyage_manager_id=vm.id) AND (v.cancel_voyage is null) AND v.pv_complete_date is null GROUP BY v.id"
			Qry_Cnt     = "SELECT count(distinct(v.id)) FROM hb_initialreport ir, hb_ship sh,hb_voyage v,hb_voyage_manager vm,hb_client cl WHERE ir.blue_date>='"+str(date)+"' AND (v.ship_id=sh.id) AND (v.id=ir.voyage_id) AND sh.pool_id='"+str(pool_id)+"' AND (vm.client_id=cl.id) AND (v.voyage_manager_id=vm.id)"
			Qry_Cat     = "SELECT ee.bench_total,ee.total_act_total,sh.ship_name,vg.voyage_no,ee.net_fuel,ee.total_pi from hb_initialreport ir  join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id  join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id  join hb_eeoi ee on ee.cargo_id=ir.id WHERE sh.pool_id='"+str(pool_id)+"' and ee.total_pi<='4.5' and vg.pv_complete_date>='"+str(date1)+"' and ee.total_pi<>'' order by ee.total_pi limit 2"
			Qry_Pret    = "SELECT sum(ee.actual_total),sum(ee.total_bench_total),sum(ee.net_fuel),sh.ship_name,vg.voyage_no,ee.net_fuel,ee.total_pi,vg.id,vg.total_bench,ee.no_of_day from hb_initialreport ir  join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id  join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id  join hb_eeoi ee on ee.cargo_id=ir.id WHERE sh.pool_id='"+str(pool_id)+"' and vg.pv_complete_date>='"+str(date1)+"' and vg.pv_complete_date<='"+str(date2)+"' AND (vg.cancel_voyage is null)"
			Qry_Both    = "SELECT sum(ee.actual_total),sum(ee.total_bench_total),sum(ee.net_fuel),sh.ship_name,vg.voyage_no,ee.net_fuel,ee.total_pi,vg.id,vg.total_bench,ee.no_of_day from hb_initialreport ir  join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id  join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id  join hb_eeoi ee on ee.cargo_id=ir.id WHERE sh.pool_id='"+str(pool_id)+"' AND vg.pv_complete_date>='"+str(date2)+"'  AND (vg.cancel_voyage is null)"
			pool_details  = models.Pool.objects.filter(client_id=cliID)
			counter  = 0
			counter1 = 0

			voyage_details = models.Voyage.objects.filter(ship__pool_id=vmID,pv_complete_date__gte=date2)
			for v in voyage_details:
				eeoi_deta = models.eeoi.objects.filter(voyage_id=v.id)
				z  = 0
				ct = 0
				zz = 0
				sums = 0
				avg_of_day = 0
				for e in eeoi_deta:
					if eeoi_deta>0:
						ct+=1
					if e.no_of_day:
					    z+=e.no_of_day

					zz+=e.bench_to_raise

				sum_of_bench_raise = zz
				if ct:
				    avg_of_day = (z/ct)
				total_benchmark = ((avg_of_day*v.total_bench)+sum_of_bench_raise)

				counter+=total_benchmark
			sum_of_total_benchmark = counter

			voyage_details1 = models.Voyage.objects.filter(ship_id=vmID,pv_complete_date__gte=date1,pv_complete_date__lte=date2)
			for v in voyage_details1:
				eeoi_deta1 = models.eeoi.objects.filter(voyage_id=v.id).exclude(no_of_day=None).exclude(no_of_day=0)
				z1  = 0
				ct1 = 0
				zz1 = 0
				sums1 = 0
				for e in eeoi_deta1:
					if eeoi_deta1>0:
						ct1+=1
					if e.no_of_day:
					    z1+=e.no_of_day
					zz1+=e.bench_to_raise
				sum_of_bench_raise1 = zz1
				if ct1:
				    avg_of_day1 = (z1/ct1)
				total_benchmark1 = ((avg_of_day1*v.total_bench)+sum_of_bench_raise1)

				counter1+=total_benchmark1
			sum_of_total_benchmark1 = counter1


		try:
			cursor  = connection.cursor()
			cursor.execute(Query)
			curr_ir	= cursor.fetchall()
			current_ship_total = len(curr_ir)

			cursor.execute(Qry_Cnt)
			current_ship = cursor.fetchall()
			cou = []
			for c in current_ship:
				cou.append({
					'cou':c[0]
					})

			cursor.execute(Qry_Cat)
			net_fuel = cursor.fetchall()
			net=[]
			sum_actual =0
			for n in net_fuel:
			    sum_actual+=n[1]
			    if n[1]:
			        tot_ben=n[1]
			    if n[4]:
			        net_save = n[4]
				net.append({
					'actual_total' 	: tot_ben+net_save,#n[0],
					'total_bench'  	: n[1],
					'ship_name' 	: n[2],
					'voyage_no' 	: n[3],
					'net' 			: n[4],
					'pi_total'		: n[5],
					'vm'			: vm,
					'sum_actual'    : sum_actual,
					})


			###############################################################################################

			###############################################################################################
			date11 = datetime.now() - timedelta(days=120) #120 day
			date12 = datetime.now() - timedelta(days=60) #60 day
			#for sum of actual_total, bench_total
			cursor.execute(Qry_Pret)
			sum_all = cursor.fetchall()
			bt = []
			ct = 0
			z  = 0
			zz = 0

			for f in sum_all:
			    if f[2]:
			        net_save = f[2]
			    if f[0]:
			        act_total = f[0]
				bt.append({
					'sum_actual_total' 	: act_total,#f[0],
					'sum_total_bench'  	: f[1],
					'sum_net' 			: net_save,#f[2],
					'pv_date'			: date12,
					'pv_start_date'		: date11,
					'pv_end_date'		: date12,
					'sum_of_total_benchmark1' : sum_of_total_benchmark1,
					'diff_becnhmark1'   : (net_save+act_total),
					})

			#for sum of actual_total, bench_total from date2 and date1
			cursor.execute(Qry_Both)
			sum_total = cursor.fetchall()
			xx=[]
			for gt in sum_total:
			    if gt[2]:
			        net_fuel = gt[2]
			    if gt[0]:
			        act_tot = gt[0]
				xx.append({
					'sum_actual' 		: gt[0],
					'sum_bench'  		: gt[1],
					'sum_net_fuel'		: gt[2],
					'pv_date'			: date12,
					'pv_start_date'		: date11,
					'pv_end_date'		: date12,
					'sum_of_total_benchmark' :sum_of_total_benchmark,
					'diff_becnhmark'        : (net_fuel+act_tot),#(gt[2]+gt[0]),
					})

			#============================================================================================
			ir = []
			s_no=1
			for curr in curr_ir:
				check_chp   = models.CargoHeatingPlan.objects.filter(voyage_id=curr[7]).count()
				check_route = models.route_weather.objects.filter(voyage_id=curr[7]).count()
				if check_chp>1 and check_route>1:
					link_view_current_chp = "/champ/create_chp/?voy_id="+str(curr[7])
					icon_chp = "fa fa-hand-pointer-o"
				else:
					link_view_current_chp = ""
					icon_chp = ""
				ir.append({
					'ship_name' 			: curr[1],
					'voyage_no' 			: curr[2],
					'loading_port' 			: curr[3],
					'discharging_port'		: curr[4],
					'eta_discharge_port'	: curr[5],
					'voyage_manager_id'		: curr[8],
					's_no'				  	: s_no,
					'link' 					: "/champ/view_hla/?voy_id="+ str(curr[7]),
					'link_chp'				: link_view_current_chp,
					'icon_chp' 				: icon_chp,
					'voyage_id'  			: curr[7],
					})
				s_no+=1

			QryCnt 		= "SELECT v.id,sh.ship_name,v.voyage_no,ir.loading_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,v.id,v.voyage_manager_id,v.ship_id,vm.client_id FROM hb_initialreport ir, hb_ship sh,hb_voyage v,hb_voyage_manager vm,hb_client cl WHERE (v.ship_id=sh.id) AND (v.id=ir.voyage_id) AND vm.client_id='"+str(cl_id)+"' AND (vm.client_id=cl.id) AND (v.voyage_manager_id=vm.id) and (v.cancel_voyage is null) and v.pv_complete_date is null GROUP BY v.id"
			cursor      = connection.cursor()
			cursor.execute(QryCnt)
			able	    = cursor.fetchall()
			if able!='':
				context={
					'ir' : ir,
					'current_ship'  : cou,
					'net_fuel' 	 	: net,
					'vm' 			: vm,
					'bt' 			: bt,
					'xx' 			: xx,
					'current_ship_total' : current_ship_total,
					'tag'     : tag,
					'tag1'    : tag1,
				}

				return render_to_response('champ/data_display/current_voyage.html',context)
				#return render_to_response('data_display/admin/view_current_vessel.html',context)
			else:
				context={
					'ir' : 0,
					'current_ship'  	 : 0,
					'net_fuel' 	 		 : 0,
					'vm' 				 : 0,
					'bt' 				 : 0,
					'xx' 				 : 0,
					'current_ship_total' : 0,
					'tag1'    : '',
					'tag1'    : '',
				}
				return render_to_response('champ/data_display/current_voyage.html',context)
		except:
			return HttpResponseRedirect('/hb/user_login')
	else:
		return HttpResponseRedirect('/champ/user_login')

def view_hla(request):
	if request.user.is_authenticated():
		print "========================================, yahi "
		ship_list     = models.Ship.objects.all()
		curr_user_all = models.Users.objects.filter(user = request.user)[0]
		curr_user     = curr_user_all.user_type
		x 			  = 1
		voy_id 		  = request.GET['voy_id']
		till_date_proj_foc=''
		add_foc= ''
		total_boiler_cargo_heating_foc=''
		sum_of_total_foc_add_foc = 0
		if x==1:
			if curr_user == 'admin':
				ship_list = models.Ship.objects.all()

			elif curr_user == 'ship':
				ship_list = [ models.Users.objects.filter(user = request.user)[0].ship ]
				voyage    = models.Voyage.objects.filter(ship = ship_list,id=voy_id)
				if not voyage:
					return HttpResponseRedirect("/champ/current_voyage")

			elif curr_user == 'client':
				client    = models.Users.objects.filter(user = request.user)[0].client
				pools     = models.Pool.objects.filter(client = client)
				ship_list = models.Ship.objects.filter(pool = pools)
				voyage    = models.Voyage.objects.filter(ship = ship_list,id=voy_id)
				if not voyage:
					return HttpResponseRedirect("/champ/current_voyage")

			elif curr_user == 'voyage_manager':
				ship_list      = models.Ship.objects.all()
				voyage_manager = models.Users.objects.filter(user = request.user)[0].voyage_manager
				voyages        = models.Voyage.objects.filter(voyage_manager = voyage_manager,ship_id=ship_list,id=voy_id)

			elif curr_user == 'pool':
				ship_list      = models.Ship.objects.all()
				pool_list      = models.Users.objects.filter(user = request.user)[0].pool
				voyages        = models.Voyage.objects.filter(ship__pool_id = pool_list,ship_id=ship_list,id=voy_id)

				if not voyages:
					return HttpResponseRedirect("/champ/current_voyage")

				ship_list = []
				for voyage in voyages:
					if voyage.ship in ship_list:
						pass
					else:
						ship_list.append(voyage.ship)
			else:
				pass

			if 'voy_id' in request.GET:
				voyage 		= models.Voyage.objects.filter(id = request.GET['voy_id'])[0]
				dht_head 	= models.DHT_head.objects.filter(voyage = voyage).order_by('date')
				voyage_header_data = {
				    'id'                : voyage.id,
					'ship_name' 		: voyage.ship.ship_name,
					'pool'  			: voyage.ship.pool,
					'client'  			: voyage.ship.pool.client.client_name,
					'voyage_no' 		: voyage.voyage_no,
					'heating_system'	: voyage.heating_system,
					'total_grades' 		: voyage.total_grades
				}

				grades_IR 				= []
				daily_data 				= []
				daily_grade_data 		= []
				daily_grade_data_proj 	= []

				for i in xrange(0, voyage.total_grades):
					daily_grade_data.append([])
					daily_grade_data_proj.append([])

				chpdata = None
				try:
					chpdata = getChpDataForHla(voyage)
				except:
					pass

				IR = models.InitialReport.objects.filter(voyage = voyage).order_by('cargo_grade_no')
				for ir in IR:
					grades_IR.append({
						'cargo_grade_no' 		: ir.cargo_grade_no,
						'cargo_grade_name' 		: ir.cargo_grade.cargo_grade_name,
						'pour_point' 			: find_cargo_props(ir.cargo_grade)['pour_point'],
						'cloud_point' 			: find_cargo_props(ir.cargo_grade)['cloud_point'],
						'specific_gravity' 		: find_cargo_props(ir.cargo_grade)['specific_gravity'],
						'etb_load_port' 		: ir.etb_load_port,
						'etd_load_port' 		: ir.etd_load_port,
						'eta_discharge_port' 	: ir.eta_discharge_port,
						'etd_discharge_port' 	: ir.etd_discharge_port,
						'load_port' 			: find_port(ir.load_port, ''),
						'discharge_port' 		: find_port(ir.discharge_port, ''),
						'quantity' 				: ir.quantity,
						'load_temp' 			: find_load_discharge_temp(ir)['load_temp'],
						'discharge_temp' 		: find_load_discharge_temp(ir)['discharge_temp'],
						'cargo_grade_no' 		: ir.cargo_grade_no,
						'load_temp_txt' 		: ir.load_temp_txt,
						'discharge_temp_txt' 	: ir.discharge_temp_txt,
						'trans_temp'		    : ir.trans_temp,
						'quantity_txt' 			: ir.quantity_txt,
						'blue_date' 			: ir.blue_date,
						'laden_leg_distance' 	: ir.laden_leg_distance,
						'loading_port'			: ir.loading_port,
						'discharging_port'		: ir.discharging_port,
						})

				total_actual_foc 			= 0
				counter 					= 0
				total_foc_till_date 		= 0
				total_foc_till_date_proj 	= 0
				sum_fo 						= 0
				sum_lsfo 					= 0
				sum_mgo 					= 0
				sum_lsmgo					= 0
				total_bench_till_date 		= 0
				total_bench_vef_till_date 	= 0
				flag_maintain 				= False
				flag_maintain_2=False
				for record in dht_head:
					dht_tank 	= models.DHT_tank_wise.objects.filter(dht_head = record)
					proj_data 	= models.CargoHeatingPlan.objects.filter(voyage = voyage, date = record.date).order_by('-update_date', 'cargo')
					remote   	= models.DHT_tank_wise.objects.filter(remote=1,dht_head = record)
					manual 		= models.DHT_tank_wise.objects.filter(manual=1,dht_head = record)
					default 	= models.DHT_tank_wise.objects.filter(remote=0, manual=0,dht_head = record)
					len_remote 	= len(remote)
					len_manual  = len(manual)
					len_default = len(default)
					date_dht 	= record.date - timedelta(days = 1)
					bunker_check = models.bunker_details.objects.filter(voyage_id=voyage,date=date_dht)
					if bunker_check:
					    bunker_valid = 3
					else:
					    bunker_valid = 0

					#Projected Temp across old and new Chps
					for i in xrange(0, voyage.total_grades):
						flag_is_done = False
						try:
							for pj in proj_data:
								if pj.cargo.cargo_grade_no == i + 1:
									if flag_is_done:
										break
									flag_is_done = True
									try:
										daily_grade_data_proj[i].append({ 'temp' : pj.temperature})
									except:
										daily_grade_data_proj[i].append({ 'temp' : None})
						except:
							pass

						if flag_is_done == False:
							daily_grade_data_proj[ i ].append({ 'temp' : None})


					proj_data = models.CargoHeatingPlan.objects.filter(voyage = voyage, date = record.date)

					# PROJECTED FOC
					proj_foc= 0
					proj_heating_hours = 0
					heating_hours = 0
					proj_sea_temp 		= ''
					proj_air_temp 		= ''
					proj_wind_force 	= ''
					proj_wind_dir 		= ''
					rec_hours 			= ''
					flag_date = False
					if chpdata!=None:
						for chp in chpdata['chp_table']:
							if chp['date']==record.date:
								flag_date = True
								try:
									for hh in chp['heating_hours']:
										proj_heating_hours = hh
									for fc in chp['grade_foc']:
										proj_foc = fc
										#print 'Temp:',proj_foc
									for st in chp['sea_temp']:
										proj_sea_temp = st
									for at in chp['air_temp']:
										proj_air_temp = at
									for wf in chp['wind_force']:
										proj_wind_force = wf
									for wd in chp['wind_dir']:
										proj_wind_dir   = wd
									for hr in chp['rec_hours']:
										rec_hours = hr
								except:
									pass
					else:
						proj_heating_hours=None
						proj_foc=''

					try:
						total_foc_till_date_proj += proj_foc
						total_foc_till_date +=record.boiler_cargo_heating_foc
					except:
						pass


					if flag_date == False:
						proj_foc = None

					if record.port_next==None:
					    port_next = record.next_port_txt
					else:
					    port_next = record.port_next

					bench_cons,flag_maintain=daily_benchmark.get_benchmark_cons_for_day(record,flag_maintain,'normal')
					bench_vef_cons,flag_maintain_2=daily_benchmark.get_benchmark_cons_for_day(record,flag_maintain_2,'vef')


					total_bench_till_date +=bench_cons
					total_bench_vef_till_date +=bench_vef_cons


					daily_data.append({
						'date' 							: (record.date),
        				'sea_temp' 						: record.sea_temp,
        				'air_temp' 						: record.air_temp,
        				'wind_force' 					: record.wind_force,
        				'deck_wetness' 					: record.deck_wetness,
        				'wind_direction' 				: record.wind_direction,
        				'lat' 							: record.lat,
        				'lon'							: record.lon,
        				'id'							: record.id,
        				'vessel_speed' 					: record.vessel_speed,
        				'boiler_cargo_heating_foc' 		: record.boiler_cargo_heating_foc,
        				'boiler_non_cargo_heating_foc' 	: record.boiler_non_cargo_heating_foc,
        				'foc_me_aux' 					: record.foc_me_aux,
        				'fo_rob' 						: record.fo_rob,
        				'steam_pressure_dm' 			: record.steam_pressure_dm,
        				'condensate_temp_dm'			: record.condensate_temp_dm,
        				'steam_temp_dm' 				: record.steam_temp_dm,
        				'next_port' 					: record.next_port,
        				'eta_next_port' 				: record.eta_next_port,
        				'heating_hours' 				: record.heating_hours,
        				'ch_FO' 						: record.ch_FO,
        				'ch_MGO'						: record.ch_MGO,
        				'ch_LSFO'						: record.ch_LSFO,
        				'ch_LSMGO' 						: record.ch_LSMGO,
        				'ch_total_consumption' 			: record.ch_total_consumption,
        				'power_FO' 						: record.power_FO,
        				'power_MGO' 					: record.power_MGO,
        				'power_LSFO' 					: record.power_LSFO,
        				'power_LSMGO' 					: record.power_LSMGO,
        				'power_total_consumption' 		: record.power_total_consumption,
        				'next_port_txt' 				: record.next_port_txt,
        				'port_next'                     : port_next,
        				'proj_foc' 						: proj_foc,
        				'proj_heating_hours'			: proj_heating_hours,
        				'total_foc_till_date'			: total_foc_till_date,
        				'total_foc_till_date_proj' 		: total_foc_till_date_proj,
        				'remark' 						: record.remark,
        				'total_bench_till_date'  		: total_bench_till_date,
        				'benchmark_vef'					: bench_vef_cons,
			    	    'total_bench_vef_till_date' 	: total_bench_vef_till_date,
        				'benchmark'						: bench_cons,
        				'bunker_valid'					: bunker_valid,
        				'proj_sea_temp'					: proj_sea_temp,
						'proj_air_temp'					: proj_air_temp,
						'proj_wind_force'				: proj_wind_force,
						'proj_wind_dir'					: proj_wind_dir,
						'rec_hours' 					: rec_hours,

					})

					if counter!=0:
						# if daily_data[counter]['valid']==0:
						daily_data[counter]['valid']=vf.validate_foc(daily_data[counter-1]['id'],record.id,record.voyage_id)
						if daily_data[counter]['valid']!=0:
							daily_data[counter]['valid']=daily_data[counter]['valid']['final_valid']
							if bunker_valid==3:
								daily_data[counter]['valid'] = bunker_valid
								#print '_______',bunker_valid
						else:
							daily_data[counter]['valid']='2'
					else:
						daily_data[counter]['valid'] = '2'

					if record.ch_FO:
						sum_fo 		+= record.ch_FO
					else:
						sum_fo+=0
					if record.ch_LSFO:
						sum_lsfo 	+= record.ch_LSFO
					else:
						sum_lsfo+=0
					if record.ch_MGO:
						sum_mgo 	+= record.ch_MGO
					else:
						sum_mgo+=0
					if record.ch_LSMGO:
						sum_lsmgo	+= record.ch_LSMGO
					else:
						sum_lsmgo+=0

					if len_remote!=0:
						grades = find_remote_temp(dht_tank, voyage.total_grades)
					elif len_default!=0:
						grades = find_grade_temp(dht_tank, voyage.total_grades)
					elif len_manual!=0:
						grades = find_manual_temp(dht_tank, voyage.total_grades)
					else:
						grades = find_grade_temp(dht_tank,voyage.total_grades)

					for i in xrange(0, voyage.total_grades):
						grades[i]['proj_temp'] = daily_grade_data_proj[i][counter]['temp']
						daily_grade_data[i].append( grades[i])

					if record.boiler_cargo_heating_foc:
						total_actual_foc += record.boiler_cargo_heating_foc
					counter += 1

					############FOC CONS.
					dht_dd  = models.DHT_head.objects.filter(voyage_id=voyage).order_by('date')
					dd_date = dht_dd[0].date
					total_boiler_cargo_heating_foc=0.0
					for dd in dht_dd:
						check = models.eeoi.objects.filter(voyage_id=voyage).count()
						if check>0:
							dd_date=dd.date
							dht_head_to_look_for = dd.id
							total_boiler_cargo_heating_foc+=dd.boiler_cargo_heating_foc
						else:
							if dd.lat!=None:
								dd_date=dd.date
								dht_head_to_look_for = dd.id
								total_boiler_cargo_heating_foc+=dd.boiler_cargo_heating_foc



				# 	try:
				# 		chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date').first()
				# 		chp_end_date = str(chp_date.chp_end_date)[0:20]

				# 		if chp_date.chp_end_date:
				# 			latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date').first()
				# 			latest_date  = latest_date.update_date
				# 			#print '_____',latest_date,'____',row[20]
				# 			QyE 		 = "SELECT SUM(foc) FROM hb_cargoheatingplan WHERE date<='"+str(dd_date)+"' and voyage_id='"+str(voyage)+"' and update_date='"+str(latest_date)+"'"
				# 			cursor       = connection.cursor()
				# 			cursor.execute(QyE)
				# 			proj_foc       = cursor.fetchall()


				# 			#voyage_data[x]['till_date_proj_foc'] = proj_foc[0][0]

				# 			if proj_foc[0][0]!=None or proj_foc[0][0]!='' or proj_foc[0][0]!=0:
				# 			#if proj_foc[0][0]:
				# 				till_date_proj_foc = round(proj_foc[0][0],1)
				# 			else:
				# 				till_date_proj_foc = ''
				# 			if not proj_foc:
				# 				till_date_proj_foc = ''
				# 		else:
				# 			till_date_proj_foc =''
				# 	except:
				# 		pass
				try:
					chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
					chp_end_date = str(chp_date.chp_end_date)[0:20]
					latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
					latest_date  = latest_date.update_date
					chpaa 	     = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__gt=chp_date.chp_end_date).order_by('date', 'cargo_id')
					total_foc    = 0
					chpt         = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date,update_date=latest_date).order_by('date', 'cargo_id')
					for cht in chpt:
						if cht.foc is None:
							cht.foc=0
						total_foc += cht.foc
						counter += 1

					add_foc 	 = 0
					for ch in chpaa:
						if ch.foc is None:
							ch.foc=0
						add_foc +=ch.foc
				except:
					add_foc = ''

				try:
					sum_of_total_foc_add_foc = (total_foc+add_foc)
				except:
					pass

				try:
					chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
					chp_end_date = str(chp_date.chp_end_date)[0:20]
					latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
					latest_date  = latest_date.update_date
					chpaa 	     = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__gt=chp_date.chp_end_date).order_by('date', 'cargo_id')

					add_foc 	 = 0
					for ch in chpaa:
						if ch.foc is None:
							ch.foc=0
						add_foc +=ch.foc
					# print add_foc
				except:
					add_foc = ''


				client_details  = voyage.ship.pool.client.client_name
				#print '__________',client_details
				if client_details!='Shell' and client_details!='Demo':
					display = 'none'
				else:
					display = ''


				context= {
					'voyage_header_data' 	: voyage_header_data,
					'grades_IR' 			: grades_IR,
					'daily_data' 			: daily_data,
					'chpdata' 				: chpdata,
					'total_actual_foc' 		: total_actual_foc,
					'daily_grade_data' 		: daily_grade_data,
					'json_temp' 			: json.dumps(daily_grade_data),
					'daily_grade_data_proj' : daily_grade_data_proj,
					'blank'					: 1,
					'sum_fo'				: sum_fo,
					'sum_lsfo'				: sum_lsfo,
					'sum_mgo'				: sum_mgo,
					'sum_lsmgo'				: sum_lsmgo,
					'till_date_proj_foc'    : sum_of_total_foc_add_foc,#till_date_proj_foc+add_foc,
					'total_boiler_cargo_heating_foc' : total_boiler_cargo_heating_foc,
					'display' 				: display,
				}
				return render_to_response('champ/data_display/view_hla.html', context)
			else:
				context = {
					'voyage_header_data' : 0,
					'blank'				 : 0,

				}
				return render_to_response('champ/data_display/view_hla.html', context)
		else:
			return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')
		#return HttpResponse(daily_grade_data_proj)


def getChpDataForHla(voyage):
	chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
	chp_end_date = str(chp_date.chp_end_date)[0:20]
	latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
	latest_date  = latest_date.update_date
	#print '___________',latest_date
	chps         = models.CargoHeatingPlan.objects.filter(voyage = voyage,update_date__gte=latest_date).exclude(total_foc=None).order_by('date', 'cargo_id')
	chpt         = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date,update_date=latest_date).order_by('date', 'cargo_id')
	chpa 	     = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__gt=chp_date.chp_end_date).order_by('date', 'cargo_id')

	add_foc 	 = 0
	for ch in chpa:
		if ch.foc is None:
			ch.foc=0
		add_foc +=ch.foc

	prev_date 	= chps[0].date
	today 		= date.today()
	chp_data 	= []
	counter 	= -1
	total_foc 	= 0
	for chp in chps:
		if chp.sea_temp:
			sea_temp = chp.sea_temp
		else:
			sea_temp = ''
		if chp.air_temp:
			air_temp = chp.air_temp
		else:
			air_temp = ''
		if chp.wind_force:
			wind_force = chp.wind_force
		else:
			wind_force = ''
		if chp.wind_dir:
			wind_dir = chp.wind_dir
		else:
			wind_dir = ''
		if chp.rec_heating_hours:
			rec_hours = chp.rec_heating_hours
		else:
			rec_hours = ''
		chp_data.append({
			'date' 					: chp.date,
			'grade_temp' 			: [chp.temperature],
			'grade_foc' 			: [chp.total_foc],
			'grade_condensate_temp' : [chp.condensate_temp],
			'heating_hours' 		: [chp.heating_hours],
			'sea_temp' 				: [sea_temp],
			'air_temp' 				: [air_temp],
			'wind_dir'				: [wind_dir],
			'wind_force' 			: [wind_force],
			'rec_hours' 			: [rec_hours],
		})
	# for ca in chpa:

	# 	chp_data.append({
	# 		'date'					:	ca.date,
	# 		'grade_temp'			:	[ca.temperature],
	# 		'grade_foc' 			: 	[ca.total_foc],
	# 		'grade_condensate_temp' : 	[ca.condensate_temp],
	# 		'heating_hours' 		: 	[ca.heating_hours,]
	# 		})

	for cht in chpt:
		if cht.foc is None:
			cht.foc=0
		total_foc += cht.foc
		counter += 1
	sum_of_total_foc_add_foc = (total_foc+add_foc)
	return {
		'total_foc' : total_foc,
		'chp_table' : chp_data,
		'add_foc'	: add_foc,
		'sum_of_total_foc_add_foc' : sum_of_total_foc_add_foc
	}

def get_fuel_detail(request):
	dhtID  		= request.GET['current_id']
	prevID 		= request.GET['prev_dht_id']
	voyage_id   = request.GET['voyage_id']
	fo_details  = vf.validate_foc(prevID,dhtID,voyage_id)
	# print fo_details

	dht_head=models.DHT_head.objects.filter(id=dhtID).first()
	initial_robs=get_initial_rob(dht_head.voyage)
	dhts=models.DHT_head.objects.filter(voyage=dht_head.voyage).order_by('date')
	flag_maintain=False
	flag_maintain_2=False

	total_benchmark={
		'hsfo' : 0.0,
		'lsfo' : 0.0,
		'lsmgo' : 0.0,
		'mgo' : 0.0,
		'mdo' : 0.0,
		'hsfo_vef' : 0.0,
		'lsfo_vef' : 0.0,
		'lsmgo_vef' : 0.0,
		'mgo_vef' : 0.0,
		'mdo_vef' : 0.0,
	}
	bunkering_details,total_bunkering=get_bunkering_before(dht_head,initial_robs['initial_rob_date'])
	bench_today=0.0
	bench_today_vef=0.0
	current_total_hsfo=0.0
	current_total_lsfo=0.0
	current_total_lsmgo=0.0
	current_total_mgo=0.0
	current_total_mdo=0.0
	for d in dhts:

		if d.date<=dht_head.date:
			if d.date<dht_head.date:
				dht_current_rob=models.DHT_ROBS.objects.filter(dht=d).first()
				if dht_current_rob:
					current_total_hsfo+=dht_current_rob.me_hsfo+dht_current_rob.ae_hsfo+dht_current_rob.tank_hsfo+dht_current_rob.blst_hsfo+dht_current_rob.boiler_other_hsfo
					current_total_lsfo+=dht_current_rob.me_lsfo+dht_current_rob.ae_lsfo+dht_current_rob.tank_lsfo+dht_current_rob.blst_lsfo+dht_current_rob.boiler_other_lsfo
					current_total_lsmgo+=dht_current_rob.me_lsmgo+dht_current_rob.ae_lsmgo+dht_current_rob.tank_lsmgo+dht_current_rob.blst_lsmgo+dht_current_rob.boiler_other_lsmgo
					current_total_mgo+=dht_current_rob.me_mgo+dht_current_rob.ae_mgo+dht_current_rob.tank_mgo+dht_current_rob.blst_mgo+dht_current_rob.boiler_other_mgo
					current_total_mdo+=dht_current_rob.me_mdo+dht_current_rob.ae_mdo+dht_current_rob.tank_mdo+dht_current_rob.blst_mdo+dht_current_rob.boiler_other_mdo
				benchmark,flag_maintain=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain,'normal')
				benchmark=split_bench_mark(d,benchmark)
				benchmark_vef,flag_maintain_2=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain_2,'vef')
				benchmark_vef=split_bench_mark(d,benchmark_vef)
				if benchmark:
					total_benchmark['hsfo'] += benchmark['hsfo']
					total_benchmark['lsfo'] += benchmark['lsfo']
					total_benchmark['lsmgo'] += benchmark['lsmgo']
					total_benchmark['mgo'] += benchmark['mgo']
					total_benchmark['mdo'] += benchmark['mdo']
				if benchmark_vef:
					total_benchmark['hsfo_vef'] += benchmark_vef['hsfo']
					total_benchmark['lsfo_vef'] += benchmark_vef['lsfo']
					total_benchmark['lsmgo_vef'] += benchmark_vef['lsmgo']
					total_benchmark['mgo_vef'] += benchmark_vef['mgo']
					total_benchmark['mdo_vef'] += benchmark_vef['mdo']
			elif d.date==dht_head.date:
				bench_today,flag_maintain=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain,'normal')
				bench_today_vef,flag_maintain_2=daily_benchmark.get_benchmark_cons_for_day(d,flag_maintain_2,'vef')
	hsfo_rob_prev_bench=initial_robs['initial_rob_hsfo']-total_benchmark['hsfo']-current_total_hsfo+total_bunkering['bunker_hsfo']
	lsfo_rob_prev_bench=initial_robs['initial_rob_lsfo']-total_benchmark['lsfo']-current_total_lsfo+total_bunkering['bunker_lsfo']
	lsmgo_rob_prev_bench=initial_robs['initial_rob_lsmgo']-total_benchmark['lsmgo']-current_total_lsmgo+total_bunkering['bunker_lsmgo']
	mgo_rob_prev_bench=initial_robs['initial_rob_mgo']-total_benchmark['mgo']-current_total_mgo+total_bunkering['bunker_mgo']
	mdo_rob_prev_bench=initial_robs['initial_rob_mdo']-total_benchmark['mdo']-current_total_mdo+total_bunkering['bunker_mdo']
	# print "total_benchmark",total_benchmark
	hsfo_rob_prev_bench_vef=initial_robs['initial_rob_hsfo']-total_benchmark['hsfo_vef']-current_total_hsfo+total_bunkering['bunker_hsfo']
	lsfo_rob_prev_bench_vef=initial_robs['initial_rob_lsfo']-total_benchmark['lsfo_vef']-current_total_lsfo+total_bunkering['bunker_lsfo']
	lsmgo_rob_prev_bench_vef=initial_robs['initial_rob_lsmgo']-total_benchmark['lsmgo_vef']-current_total_lsmgo+total_bunkering['bunker_lsmgo']
	mgo_rob_prev_bench_vef=initial_robs['initial_rob_mgo']-total_benchmark['mgo_vef']-current_total_mgo+total_bunkering['bunker_mgo']
	mdo_rob_prev_bench_vef=initial_robs['initial_rob_mdo']-total_benchmark['mdo_vef']-current_total_mdo+total_bunkering['bunker_mdo']


	#---------------------------------------------------------------------#
	fo_details['hsfo_rob_prev_bench']=hsfo_rob_prev_bench
	fo_details['lsfo_rob_prev_bench']=lsfo_rob_prev_bench
	fo_details['lsmgo_rob_prev_bench']=lsmgo_rob_prev_bench
	fo_details['mgo_rob_prev_bench']=mgo_rob_prev_bench
	fo_details['mdo_rob_prev_bench']=mdo_rob_prev_bench
	#---------------------------------------------------------------------#
	fo_details['hsfo_rob_prev_bench_vef']=hsfo_rob_prev_bench_vef
	fo_details['lsfo_rob_prev_bench_vef']=lsfo_rob_prev_bench_vef
	fo_details['lsmgo_rob_prev_bench_vef']=lsmgo_rob_prev_bench_vef
	fo_details['mgo_rob_prev_bench_vef']=mgo_rob_prev_bench_vef
	fo_details['mdo_rob_prev_bench_vef']=mdo_rob_prev_bench_vef


	bench_today=split_bench_mark(dht_head,bench_today)
	bench_today_vef=split_bench_mark(dht_head,bench_today_vef)
	# #---------------------------------------------------------------------#
	fo_details['hsfo_bench_now']=fo_details['hsfo_total_now']-fo_details['cargo_hsfo']+bench_today['hsfo']
	fo_details['lsfo_bench_now']=fo_details['lsfo_total_now']-fo_details['cargo_lsfo']+bench_today['lsfo']
	fo_details['lsmgo_bench_now']=fo_details['lsmgo_total_now']-fo_details['cargo_lsmgo']+bench_today['lsmgo']
	fo_details['mgo_bench_now']=fo_details['mgo_total_now']-fo_details['cargo_mgo']+bench_today['mgo']
	fo_details['mdo_bench_now']=fo_details['mdo_total_now']-fo_details['cargo_mdo']+bench_today['mdo']

	#---------------------------------------------------------------------------
	fo_details['hsfo_bench_vef_now']=fo_details['hsfo_total_now']-fo_details['cargo_hsfo']+bench_today_vef['hsfo']
	fo_details['lsfo_bench_vef_now']=fo_details['lsfo_total_now']-fo_details['cargo_lsfo']+bench_today_vef['lsfo']
	fo_details['lsmgo_bench_vef_now']=fo_details['lsmgo_total_now']-fo_details['cargo_lsmgo']+bench_today_vef['lsmgo']
	fo_details['mgo_bench_vef_now']=fo_details['mgo_total_now']-fo_details['cargo_mgo']+bench_today_vef['mgo']
	fo_details['mdo_bench_vef_now']=fo_details['mdo_total_now']-fo_details['cargo_mdo']+bench_today_vef['mdo']


	fo_details['current_hsfo_bench_rob']=fo_details['hsfo_rob_prev_bench']-fo_details['hsfo_bench_now']
	fo_details['current_lsfo_bench_rob']=fo_details['lsfo_rob_prev_bench']-fo_details['lsfo_bench_now']
	fo_details['current_lsmgo_bench_rob']=fo_details['lsmgo_rob_prev_bench']-fo_details['lsmgo_bench_now']
	fo_details['current_mgo_bench_rob']=fo_details['mgo_rob_prev_bench']-fo_details['mgo_bench_now']
	fo_details['current_mdo_bench_rob']=fo_details['mdo_rob_prev_bench']-fo_details['mdo_bench_now']

	fo_details['current_hsfo_bench_vef_rob']=fo_details['hsfo_rob_prev_bench_vef']-fo_details['hsfo_bench_vef_now']
	fo_details['current_lsfo_bench_vef_rob']=fo_details['lsfo_rob_prev_bench_vef']-fo_details['lsfo_bench_vef_now']
	fo_details['current_lsmgo_bench_vef_rob']=fo_details['lsmgo_rob_prev_bench_vef']-fo_details['lsmgo_bench_vef_now']
	fo_details['current_mgo_bench_vef_rob']=fo_details['mgo_rob_prev_bench_vef']-fo_details['mgo_bench_vef_now']
	fo_details['current_mdo_bench_vef_rob']=fo_details['mdo_rob_prev_bench_vef']-fo_details['mdo_bench_vef_now']

	fo_details['bench_today_vef_hsfo']=bench_today_vef['hsfo']
	fo_details['bench_today_vef_lsfo']=bench_today_vef['lsfo']
	fo_details['bench_today_vef_lsmgo']=bench_today_vef['lsmgo']
	fo_details['bench_today_vef_mgo']=bench_today_vef['mgo']
	fo_details['bench_today_vef_mdo']=bench_today_vef['mdo']

	fo_details['bench_today_hsfo']=bench_today['hsfo']
	fo_details['bench_today_lsfo']=bench_today['lsfo']
	fo_details['bench_today_lsmgo']=bench_today['lsmgo']
	fo_details['bench_today_mgo']=bench_today['mgo']
	fo_details['bench_today_mdo']=bench_today['mdo']

	fo_details['bunker_details']=bunkering_details

	return HttpResponse(json.dumps(fo_details))


def split_bench_mark(dht, benchmark_total):
	dht_robs=models.DHT_ROBS.objects.filter(dht=dht).first()
	if dht_robs:
		cargo_hsfo = dht_robs.cargo_hsfo
		cargo_lsfo = dht_robs.cargo_lsfo
		cargo_lsmgo = dht_robs.cargo_lsmgo
		cargo_mgo = dht_robs.cargo_mgo
		cargo_mdo = dht_robs.cargo_mdo
		total_actual_foc = cargo_hsfo + cargo_lsfo + cargo_lsmgo + cargo_mgo + cargo_mdo
		if total_actual_foc > 0:
			benchmark = {
				'hsfo' : (cargo_hsfo/total_actual_foc) * benchmark_total,
				'lsfo' : (cargo_lsfo/total_actual_foc) * benchmark_total,
				'lsmgo' : (cargo_lsmgo/total_actual_foc) * benchmark_total,
				'mgo' : (cargo_mgo/total_actual_foc) * benchmark_total,
				'mdo' : (cargo_mdo/total_actual_foc) * benchmark_total,
			}
		else:
			benchmark={
				'hsfo' : benchmark_total,
				'lsfo' : 0.0,
				'lsmgo' : 0.0,
				'mgo' : 0.0,
				'mdo' : 0.0,
			}
		return benchmark
	else:
		return None

def get_initial_rob(voyage):
	initial_dht=models.DHT_head.objects.filter(voyage=voyage).order_by('date').first()
	dht_robs=models.DHT_ROBS.objects.filter(dht__voyage=voyage).order_by('dht__date')
	initial_rob = None
	for dht_rob in dht_robs:
		if dht_rob.rob_hsfo + dht_rob.rob_lsfo+dht_rob.rob_lsmgo+dht_rob.rob_mgo+dht_rob.rob_mdo > 0.2:
			initial_rob = dht_rob
			break
	dht_robs = initial_rob

	if dht_robs:
		# print "dhtttttttt intital",dht_robs.dht.date,dht_robs.rob_hsfo
		initial_rob_hsfo=dht_robs.rob_hsfo+dht_robs.cargo_hsfo
		initial_rob_lsfo=dht_robs.rob_lsfo+dht_robs.cargo_lsfo
		initial_rob_lsmgo=dht_robs.rob_lsmgo+dht_robs.cargo_lsmgo
		initial_rob_mgo=dht_robs.rob_mgo+dht_robs.cargo_mgo
		initial_rob_mdo=dht_robs.rob_mdo+dht_robs.cargo_mdo
		initial_robs={
			'initial_rob_hsfo'		:	initial_rob_hsfo,
			'initial_rob_lsfo'		:	initial_rob_lsfo,
			'initial_rob_lsmgo'		:	initial_rob_lsmgo,
			'initial_rob_mgo'		:	initial_rob_mgo,
			'initial_rob_mdo'		:	initial_rob_mdo,
			'initial_rob_date'		:	dht_robs.dht.date
		}
	return initial_robs

def get_bunkering_before(dht,initial_date):
	bunkering_details=models.bunker_details.objects.filter(date__lt=dht.date,date__gte=initial_date,voyage=dht.voyage)
	bunkering_det=[]
	total_bunkering = {
		'bunker_hsfo'	:	0.0,
		'bunker_lsfo'	:	0.0,
		'bunker_lsmgo'	:	0.0,
		'bunker_mgo'	:	0.0,
		'bunker_mdo'	:	0.0
	}
	if bunkering_details:
		for b in bunkering_details:
			total_bunkering['bunker_hsfo']+=b.hsfo
			total_bunkering['bunker_lsfo']+=b.lsfo
			total_bunkering['bunker_lsmgo']+=b.lsmgo
			total_bunkering['bunker_mgo']+=b.mgo
			total_bunkering['bunker_mdo']+=b.mdo
			bunkering_det.append({
			'date'			:   str(b.date),
			'hsfo'	:	b.hsfo,
			'lsfo'	:	b.lsfo,
			'lsmgo'	:	b.lsmgo,
			'mgo'	:	b.mgo,
			'mdo'	:	b.mdo
			})
	return bunkering_det,total_bunkering



def dht_select(request):
	dht_head=models.DHT_head.objects.filter(voyage_id=request.GET['voy_id']).order_by('-date')
	if dht_head:
		dht_head=dht_head[0]
		DHT_tank_wise = models.DHT_tank_wise.objects.filter(dht_head = dht_head)
		dht_qty=[]
		for dt in DHT_tank_wise:
			dht_qty.append({
				'tank'		: dt.tank.tank_name,
				'qty'		: dt.quantity,
				'cargo_id'	: dt.cargo.cargo_grade_no
				})
		return HttpResponse(json.dumps(dht_qty))
	else:
		return HttpResponse(json.dumps("No DHT FOUND"))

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

def find_grade_temp(dht_tw, total_grades ):
	grade_temp = []
	for i in xrange(0, total_grades):
		temp  	 = 0.0
		qty   	 = 0.0
		name  	 = ''
		drop  	 = 0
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
							convert  = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_top

					if(min_temp > rec.rt_middle and rec.rt_middle > 0):
					  	if rec.rt_middle > 0:
							convert  = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_middle

					if(min_temp > rec.rt_bottom and rec.rt_bottom > 0):
					  	if rec.rt_bottom > 0:
							convert  = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_bottom

					if(min_temp > rec.mn_top and rec.mn_top > 0):
					  	if rec.mn_top > 0:
							convert  = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_top

					if(min_temp > rec.mn_middle and rec.mn_middle > 0):
					  	if rec.mn_middle > 0:
							convert  = ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_middle

					if(min_temp > rec.mn_bottom and rec.mn_bottom > 0):
					  	if rec.mn_bottom > 0:
							convert  = ((rec.avg_temp))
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
			})

	return grade_temp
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
			'min_temp' : min_temp
			})

	return manual_temp



def view_dht(request):
	dht_head        = models.DHT_head.objects.filter(id = request.GET['dht_id'])[0]
	DHT_tank_wise   = models.DHT_tank_wise.objects.filter(dht_head = dht_head)
	count 			= models.DHT_tank_wise.objects.filter(dht_head= dht_head).count()
	remote 			= models.DHT_tank_wise.objects.filter(dht_head=dht_head,remote=1)
	manual 			= models.DHT_tank_wise.objects.filter(dht_head=dht_head,manual=1)
	default 		= models.DHT_tank_wise.objects.filter(dht_head=dht_head,remote=0, manual=0)
	len_remote 		= len(remote)
	len_manual      = len(manual)
	len_default     = len(default)
	ship_name 		= dht_head.voyage.ship.ship_name
	tank 			= dht_head.voyage.ship.num_of_tanks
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

	dht_trans_data=[]
	dht_head_data= {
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
		'fo_total'						:	dht_head.boiler_cargo_heating_foc,
		'only_total'					: 	dht_head.boiler_cargo_heating_foc

	}
	#dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)
	if len_remote==count:
		dht_grade_wise_data = find_remote_temp(DHT_tank_wise, dht_head.voyage.total_grades)

	elif len_default==count:
		dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)

	elif len_manual==count:
		dht_grade_wise_data = find_manual_temp(DHT_tank_wise, dht_head.voyage.total_grades)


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
		'voy_no'				: voy_no,
		'tank'					: tank,
		'dht_grade_wise_data' 	: dht_grade_wise_data
	}
	return render_to_response('champ/data_display/View_DHT.html', contest)
	return HttpResponse(json.dumps(contest))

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

def view_ir(request):
	ir_details	= models.InitialReport.objects.filter(id = request.GET['voyage'])
	ir_trans_data = []


	for view in ir_details:
		ir_trans_data.append({
			'cargo_grade' 			:	view.cargo_grade.cargo_grade_name,
			'etb_load_port' 		:	view.etb_load_port,
			'etd_load_port'			:	view.etd_load_port,
			'eta_discharge_port'	:	view.eta_discharge_port,
			'etd_discharge_port'	:	view.etd_discharge_port,
			'load_port'				:	view.load_port.port_name,
			'discharge_port'		:	view.discharge_port.port_name,
			'quantity'				:	view.quantity,
			'load_temp'				:	view.load_temp,
			'discharge_temp'		:	view.discharge_temp,
			'transit_temp_lb'		:	view.transit_temp_lb,
			'transit_temp_ub'		:	view.transit_temp_ub,
			'cargo_grade_no'		:	view.cargo_grade_no,
			'load_temp_txt'			:	view.load_temp_txt,
			'discharge_temp_txt'	:	view.discharge_temp_txt,
			'transit_temp_txt'		:	view.transit_temp_txt,
			'quantity_txt'			:	view.quantity_txt,
			'blue_date'				:	view.blue_date,
			'laden_leg_distance'	:	view.laden_leg_distance,
			'loading_port'			:	view.loading_port,
			'discharging_port'		:	view.discharging_port,
			'remark'				:	view.remark,
		})
	return HttpResponse((ir_trans_data))

def view_base_chp(request):
	vessel_list = models.Ship.objects.all()
	return render_to_response("champ/data_display/view_chp.html", { 'vessel_list' : vessel_list })


def voyage_selecthandler_chp(request):
	id_ship =  request.GET['ship_id']
	voyages = models.Voyage.objects.filter(ship_id=id_ship)
	voyage_list = []
	for vg in voyages:
		voyage_list.append({
			'voy_id': vg.id,
			'voy_no': vg.voyage_no,
			})

	return HttpResponse(json.dumps(voyage_list))

def tc( voy_id ):
	voyage = models.Voyage.objects.filter( id = voy_id )
	lud = models.CargoHeatingPlan.objects.filter( voyage = voyage ).order_by('-update_date')[0].update_date
	chp = models.CargoHeatingPlan.objects.filter( voyage = voyage, update_date  = lud).order_by('date').select_related('cargo')
	counter = -1
	chp_data = []
	prev_date = chp[0].date
	start_time = time.time()
	for ch in chp:
		if ch.date == prev_date or counter == -1:
			chp_data.append({
				'date'  : ch.date,
				'qty'   : ch.cargo_qty,
				'temp'  : {ch.cargo.cargo_grade_no : ch.temperature},
				'foc'   : {ch.cargo.cargo_grade_no : ch.foc}
				})
			counter += 1
		else:
			chp_data[counter]['temp'][ch.cargo.cargo_grade_no] = ch.temperature
			chp_data[counter]['foc'][ch.cargo.cargo_grade_no] = ch.foc
			prev_date = ch.date
	# print("--- %s seconds ---" % (time.time() - start_time))
	# print chp_data

def view_chp(request):
	voy_id = request.GET['id']
	voyage = models.Voyage.objects.filter( id = voy_id )
	lud = models.CargoHeatingPlan.objects.filter( voyage = voyage ).order_by('-update_date')[0].update_date
	ced = models.InitialReport.objects.filter( voyage = voyage ).order_by('-chp_end_date')[0].chp_end_date
	#print 'fyfy',lud
	chp = models.CargoHeatingPlan.objects.filter( voyage = voyage, update_date = lud,date__lt=ced).order_by('date').select_related('cargo')
	IR = models.InitialReport.objects.filter(voyage = voyage)[0]
	counter = -1
	chp_data = []
	grade_data = []
	prev_date = chp[0].date
	prev_cargo_no = []
	#start_time = time.time()
	for ch in chp:
		if ch.cargo.cargo_grade_no not in prev_cargo_no:
			prev_cargo_no.append(ch.cargo.cargo_grade_no)
			grade_data.append({
				'cargo_grade_name' 		: ch.cargo.cargo_grade.cargo_grade_name,
				'load_port' 			: IR.loading_port,
				'etb_load_port' 		: str(ch.cargo.etb_load_port)[0:10],
				'etd_load_port' 		: str(ch.cargo.etd_load_port)[0:10],
				'discharge_port' 		: IR.discharging_port,
				'eta_discharge_port' 	: str(ch.cargo.eta_discharge_port)[0:10],
				'etd_discharge_port' 	: str(ch.cargo.etd_discharge_port)[0:10],
				'distance' 				: ch.cargo.laden_leg_distance,
				'quantity' 				: ch.cargo.quantity,
				'specific_gravity' 		: ch.cargo.cargo_grade.specific_gravity,
				'pour_point' 			: ch.cargo.cargo_grade.pour_point,
				'cloud_point' 			: ch.cargo.cargo_grade.cloud_point,
				'load_temp' 			: ch.cargo.load_temp,
				'transit_temp_lb' 		: ch.cargo.transit_temp_lb,
				'transit_temp_ub' 		: ch.cargo.transit_temp_ub,
				'trans_temp'			: IR.trans_temp,
				'discharge_temp' 		: ch.cargo.discharge_temp,
				'cgn' 					: ch.cargo.cargo_grade_no
				})

		if ch.date != prev_date or counter == -1:
			chp_data.append({
				'date' : str(ch.date)[0:10],
				'qty' : ch.cargo_qty,
				'condensate_temp' : ch.condensate_temp,
				'heat_from' : ch.heat_from,
				'heat_to' : ch.heat_to,
				'boiler_load' : ch.boiler_load,
				'boiler_eff' : ch.boiler_eff,
				'heating_hours' : ch.heating_hours,
				'temp' : {ch.cargo.cargo_grade_no : ch.temperature},
				'foc' : {ch.cargo.cargo_grade_no : ch.foc}
				})
			counter += 1

		else:
			chp_data[counter]['temp'][ch.cargo.cargo_grade_no] = ch.temperature
			chp_data[counter]['foc'][ch.cargo.cargo_grade_no] = ch.foc
		prev_date = ch.date

	context = {
		'grade_data' : grade_data,
		'chp_data' : chp_data
	}
	#print("--- %s seconds ---" % (time.time() - start_time))
	return HttpResponse(json.dumps(context))

#First we have to select all gathered information from IR,CHP and Total DHT
def view_pv(request):
	ship_list 		=   models.Ship.objects.all()
	ship_li = []
	for sh in ship_list:
		ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})
	if 'voyage' in request.GET:
		cursor          =	connection.cursor()
		voyage_id		=	request.GET['voyage']
		voyage 			=	models.Voyage.objects.filter( id = voyage_id)[0]
		IR_status		=	models.InitialReport.objects.filter(voyage = voyage)
		pv_complete 	=	models.Voyage.objects.filter(id=voyage_id)[0]
		total_grades	=	voyage.total_grades
		ship_list 		=	models.Ship.objects.all()
		voyage_header_data = {
			'ship_name'			:	voyage.ship.ship_name,
			'pool'				:	voyage.ship.pool,
			'client'			:	voyage.ship.pool.client.client_name,
			'voyage_no'			:	voyage.voyage_no,
			'heating_system'	:	voyage.heating_system,
			'total_grades'		:	voyage.total_grades
		}

		Query 			=	"SELECT max(update_date) as update_date from hb_cargoheatingplan where voyage_id='"+voyage_id+"'"
		cursor.execute(Query)
		latest_date 	=	cursor.fetchone()[0]
		#pass the latest date of CHP_Plan
		Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' group by cargo_id"
		cursor.execute(Qry_Dnt)
		focs = cursor.fetchall()
		#sum of quantity
		Qry_Cnt			=	"SELECT sum(quantity) as quantity from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
		cursor.execute(Qry_Cnt)
		qty = cursor.fetchone()[0]
		#to get END DATE from Initital Report
		Query_CHP		=	"SELECT max(chp_end_date) as end_date from hb_initialreport where voyage_id='"+voyage_id+"'"
		cursor.execute(Query_CHP)
		end_date 		=	cursor.fetchone()[0]
		end_date        =	end_date
		#sum of total grade wise FOC from hb_cargoheatingplan
		Qry_Pnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' and date<='"+str(end_date)+"'"
		cursor.execute(Qry_Pnt)
		total_foc 		=	cursor.fetchone()[0]
		#sum of Additional FOC from CHP
		Qry_Adt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' and date>'"+str(end_date)+"'"
		cursor.execute(Qry_Adt)
		Adt_foc 		=	cursor.fetchone()[0]
		if Adt_foc:
			Adt_foc = Adt_foc
		else:
			Adt_foc = 0
		#print 'Additional:',Adt_foc
		#subtract of grade wise eta_load_date and etd_discharge_date from hb_initialreport
		Qry_Dct			=	"SELECT DATEDIFF(etd_discharge_port,default_etd_load_port)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
		cursor.execute(Qry_Dct)
		date_wise 		=	cursor.fetchall()
		#sum of Boiler_cargo_heating_foc from DHT Head
		Qry_Cat			=	"SELECT sum(Boiler_cargo_heating_foc) as Boiler_cargo_heating_foc from hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' limit 1"
		cursor.execute(Qry_Cat)
		sum_cargo_heating =	cursor.fetchone()[0]
		#difference between Start Date and End Date of CHP
		Qry_Dt			=	"SELECT DATEDIFF(chp_end_date,chp_start_date)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
		cursor.execute(Qry_Dt)
		chp_date_wise 		=	cursor.fetchall()
		#Average of sea_temp and air_temp from DHT_Head
		Qry_Tny		 =	"SELECT AVG(sea_temp) as avg_sea_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and (sea_temp<>'' or sea_temp<>0)"
		cursor.execute(Qry_Tny)
		avg_sea_temp = cursor.fetchone()[0]
		#for additional FO
		Qry_Apt			=	"SELECT additional_FO from hb_initialreport where voyage_id='"+str(voyage_id)+"' limit 1"
		cursor.execute(Qry_Apt)
		add_sum 		=	cursor.fetchone()[0]
		#print amb_temp
		Qry_Wny			=	"SELECT AVG(air_temp) as avg_air_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and (air_temp<>0 or air_temp<>'')"
		cursor.execute(Qry_Wny)
		avg_air_temp 	=	cursor.fetchone()[0]

		amb_temp 		=	(avg_sea_temp + avg_air_temp)/2
		sum_cargo 		= 	sum_cargo_heating

		#Calculation for PV and DHT
		Qry_Lst			=	"SELECT SUM(ch_FO) as sum_ch_FO, SUM(ch_MGO) as sum_ch_MGO, SUM(ch_LSFO) as sum_ch_LSFO, SUM(ch_LSMGO) as sum_ch_LSMGO from hb_dht_head where voyage_id='"+str(voyage_id)+"'"
		cursor.execute(Qry_Lst)
		sum_ch_FO 		=	cursor.fetchall()
		fo    			=   sum_ch_FO[0][0]
		mgo   			=   sum_ch_FO[0][1]
		lsfo  			=   sum_ch_FO[0][2]
		lsmgo 			=   sum_ch_FO[0][3]

		act_fo=fo+mgo+lsfo+lsmgo

		chp_fo=total_foc*(fo/act_fo)
		chp_mgo=total_foc*(mgo/act_fo)
		chp_lsfo=total_foc*(lsfo/act_fo)
		chp_lsmgo=total_foc*(lsmgo/act_fo)
		# print "====================================1",chp_fo
		# print "====================================2",chp_mgo
		# print "====================================3",chp_lsfo
		# print "====================================4",chp_lsmgo





		#for checking client name
		#print voyage.ship.pool.client.client_name
		if(voyage.ship.pool.client.client_name=="Navig8 Chemical" or voyage.ship.pool.client.client_name=="Stena Weco"):
			pv_cal = cl.Benchmark_VEG
		elif(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
			pv_cal=cl.Benchmark

		else:
			pv_cal=cl.Benchmark

		#
		ir_details 			= []
		counter 			= 0
		ctm_days_sum 		= 0
		sum_cargo_heating 	= 0
		totalbench 			= 0
		for ir in IR_status:
			fact = 1
			if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
				fact = 0.75
			else:
				fact = 1
			if ir.trans_temp is None:
				pv = 0
			else:
				if ir.actual_benchmark is None:
					pv = pv_cal(ir.trans_temp,amb_temp,ir.quantity)
					pv=pv*fact;
				else:
					pv=ir.actual_benchmark

			#print pv
			pv_pass_data = {
				'cargo_grade'			:	ir.cargo_grade.cargo_grade_name,
				'quantity'				:	ir.quantity,
				'load_temp'				:	ir.load_temp,
				'discharge_temp'		:	ir.discharge_temp,
				'trans_temp'			:	ir.trans_temp,
				'etd_load_port'			:	ir.default_etd_load_port,
				'etd_discharge_port'	:	ir.etd_discharge_port,
				'chp_start_from'		:  	ir.chp_start_date,
				'chp_end_to'			: 	ir.chp_end_date,
				'foc'					:	focs[counter][0],
				'date_wise'				:	date_wise[counter][0],
				'chp_date_wise'			:	chp_date_wise[counter][0]
			}

			ctm_days_data = cl.GenPV1(pv_pass_data)
			ctm_days_sum += ctm_days_data['ctm_act_days']

			sum_data_cargo		=	cl.GenPV1(pv_pass_data)
			sum_cargo_heating   =   sum_cargo_heating+sum_data_cargo['actual_raised']
			#
			ir_details.append({
				'cargo_grade'		:	ir.cargo_grade.cargo_grade_name,
				'quantity'			:	ir.quantity,
				'load_temp'			:	ir.load_temp,
				'discharge_temp'	:	ir.discharge_temp,
				'trans_temp'		:	ir.trans_temp,
				'etd_load_port'		:	ir.default_etd_load_port,
				'etd_discharge_port':	ir.etd_discharge_port,
				'chp_start_from'	:	ir.chp_start_date,
				'chp_end_to'		: 	ir.chp_end_date,
				'foc'				:	focs[counter][0],
				'date_wise'			:	date_wise[counter][0],
				'chp_date_wise'		: 	chp_date_wise[counter][0],
				'pv'				:	1.0*pv,
				'pv_calc_fields'	: 	cl.GenPV1(pv_pass_data),
				'grade_no'			:	ir.cargo_grade_no,
				'pv_cal'			:	pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact,
				'raise'				:	ctm_days_data['actual_raised']
				})
			if ir.actual_benchmark is None:
				bench	 = (1.0*pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact)
				totalbench += bench
			else:
				bench=ir.actual_benchmark
				totalbench += bench

			counter+=1
		diff_raise = (sum_cargo-sum_cargo_heating)
		for ir in ir_details:

			if add_sum ==  None:
				add_sum = 0

			ir['factor'] 		 = ir['pv_calc_fields']['ctm_act_days']/ctm_days_sum
			ir['raise_maintain'] = ir['factor']*diff_raise
			ir['total_actual']	 = ir['raise_maintain'] + ir['pv_calc_fields']['actual_raised']
			ir['actual_per_day'] = ir['raise_maintain']/ir['date_wise']
			ir['new_maintain']	 = ir['factor'] * ((total_foc + add_sum) - sum_cargo_heating) #for calling from PV to EEOI
			ir['total_new_proj'] = ir['pv_calc_fields']['actual_raised'] + ir['new_maintain'] #for calling from PV to EEOI

			ir_db=models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=ir['grade_no'])[0]
			ir_db.raise_temp=ir['raise']
			ir_db.maintain_temp=ir['raise_maintain']
			ir_db.save()
			# ir.raise_temp=ir['raise_maintain']
			# ir.maintain_temp=ir['raise']
			# ir.save()
			#print ir['pv']
			#print ir['raise_maintain']
			#ir_actual_bench	=	models.InitialReport.objects.filter(voyage = voyage)[0]
			#check_total     =   totalbench
			#if ir_actual_bench.actual_benchmark:
			#	voyage.total_bench = request.GET['total_bench']
			#else:
			# voyage.total_bench = totalbench
			# voyage.save()
			if voyage.total_bench is None or voyage.total_bench==0:
				totalbench=totalbench
			else:
				totalbench=voyage.total_bench
		context = {
			'ir_details'			:	ir_details,
			'total_grades'			:	total_grades,
			'qty'					:	qty,
			'total_foc'				:	total_foc,
			'voyage_header_data'	:	voyage_header_data,
			'sum_cargo'				:	sum_cargo,
			'sum_cargo_heating'		:	sum_cargo_heating,
			'diff_raise'			:	(sum_cargo-sum_cargo_heating),
			'ctm_days_sum'			:	ctm_days_sum,
			'total_bench'			:	totalbench,
			'additional_FO'			:	(total_foc + add_sum),
			'total_maintain'		:	((total_foc + add_sum) - sum_cargo_heating),
			'eeoi' 					:	"/champ/EEOI/?voyage="+ str(voyage_id),
			'hla' 					:	"/champ/view_hla/?voy_id="+ str(voyage_id),
			'ir'					:	"/champ/view_edit_ir/?voy_id="+ str(voyage_id),
			'view_chp'				:	"/champ/view_chp/?voyage="+ str(voyage_id),
			'ship_list'				:   ship_li,
			'blank'					:   1,
			'pv_date'				:	pv_complete.pv_complete_date,
			'remark'				:	pv_complete.remark,
			'chp_fo' 				:	chp_fo,
			'chp_mgo' 				:	chp_mgo,
			'chp_lsfo' 				:	chp_lsfo,
			'chp_lsmgo' 			:	chp_lsmgo
		}

		return render_to_response("champ/data_display/view_pv.html",context)
	else:
		ship_list = models.Ship.objects.all()
		ship_li = []
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})
		context = {
			'ir_details'         : 0,
			'voyage_header_data' : 0,
			'blank'				 : 0,
			'ship_list'	         : ship_li
		}

	return render_to_response("champ/data_display/view_pv.html",context)
	#return HttpResponse(json.dumps(pv_details))


def EEOI(request):
	ship_list 		=	models.Ship.objects.all()
	ship_li 		=	[]
	for sh in ship_list:
		ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})
	if 'voyage' in request.GET:
		ship_list = models.Ship.objects.all()
		ship_li = []
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})
		cursor 			= connection.cursor()
		voyage_id		= request.GET['voyage']
		voyage 			= models.Voyage.objects.filter( id = voyage_id )[0]
		ir_eeoi 		= []
		ir_details_eeoi = models.InitialReport.objects.filter(voyage = voyage).select_related('cargo_grade')
		ir_sum_qty		= models.InitialReport.objects.filter(voyage = voyage).aggregate(Sum('quantity'))
		#
		cursor 			=	connection.cursor()
		#voyage_id		=	request.GET['voyage']
		voyage 			=	models.Voyage.objects.filter( id = voyage_id)[0]
		IR_status		=	models.InitialReport.objects.filter(voyage = voyage)
		total_grades	=	voyage.total_grades
		#getting client name from Voyage
		voyage_header_data = {
			'ship_name'			:	voyage.ship.ship_name,
			'pool'				:	voyage.ship.pool,
			'client'			:	voyage.ship.pool.client.client_name,
			'voyage_no'			:	voyage.voyage_no,
			'heating_system'	:	voyage.heating_system,
			'total_grades'		:	voyage.total_grades,
		}

		Query 			=	"SELECT max(update_date) as update_date from hb_cargoheatingplan where voyage_id='"+voyage_id+"'"
		cursor.execute(Query)
		latest_date 	=	cursor.fetchone()[0]

		Query_CHP		=	"SELECT max(chp_end_date) as end_date from hb_initialreport where voyage_id='"+voyage_id+"'"
		cursor.execute(Query_CHP)
		end_date 		=	cursor.fetchone()[0]
		end_date        =	end_date
		#pass the latest date of CHP_Plan
		Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' group by cargo_id"
		cursor.execute(Qry_Dnt)
		focs = cursor.fetchall()
		#print 'FOC :',focs
		#sum of quantity
		Qry_Cnt			=	"SELECT sum(quantity) as quantity from hb_initialreport where voyage_id='"+str(voyage_id)+"'"
		cursor.execute(Qry_Cnt)
		qty = cursor.fetchone()[0]
		#sum of total grade wise FOC from hb_cargoheatingplan
		Qry_Pnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' and date<='"+str(end_date)+"'"
		cursor.execute(Qry_Pnt)
		total_foc 		=	cursor.fetchone()[0]
		#sum of Additional FOC from CHP
		Qry_Adt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(latest_date)+"' and date>'"+str(end_date)+"'"
		cursor.execute(Qry_Adt)
		Adt_foc 		=	cursor.fetchone()[0]
		if Adt_foc:
			Adt_foc = Adt_foc
		else:
			Adt_foc = 0
		#subtract of grade wise eta_load_date and etd_discharge_date from hb_initialreport
		Qry_Dct			=	"SELECT DATEDIFF(etd_discharge_port,default_etd_load_port)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
		cursor.execute(Qry_Dct)
		date_wise 		=	cursor.fetchall()
		#sum of Boiler_cargo_heating_foc from DHT Head
		Qry_Cat			=	"SELECT sum(Boiler_cargo_heating_foc) as Boiler_cargo_heating_foc from hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' limit 1"
		cursor.execute(Qry_Cat)
		sum_cargo_heating =	cursor.fetchone()[0]
		#difference between Start Date and End Date of CHP
		Qry_Dt			=	"SELECT DATEDIFF(chp_end_date,chp_start_date)+1 as total_act_day from hb_initialreport where voyage_id='"+str(voyage_id)+"' group by cargo_grade_no"
		cursor.execute(Qry_Dt)
		chp_date_wise 		=	cursor.fetchall()
		#Average of sea_temp and air_temp from DHT_Head
		Qry_Tny		 =	"SELECT AVG(sea_temp) as avg_sea_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and sea_temp<>''"
		cursor.execute(Qry_Tny)
		avg_sea_temp = cursor.fetchone()[0]
		#for additional FO
		Qry_Apt			=	"SELECT additional_FO from hb_initialreport where voyage_id='"+str(voyage_id)+"' limit 1"
		cursor.execute(Qry_Apt)
		add_sum 		=	cursor.fetchone()[0]
		#print amb_temp
		Qry_Wny			=	"SELECT AVG(air_temp) as avg_air_temp from hb_dht_head where voyage_id='"+str(voyage_id)+"' and air_temp<>''"
		cursor.execute(Qry_Wny)
		avg_air_temp 	=	cursor.fetchone()[0]
		amb_temp 		=	(avg_sea_temp + avg_air_temp)/2
		#print 'Ambient Temp:',amb_temp
		#Average for Wind Force
		Qry_WnF			=	"SELECT AVG(wind_force) as avg_wind_force from hb_dht_head where voyage_id='"+str(voyage_id)+"' and wind_force<>''"
		cursor.execute(Qry_WnF)
		avg_wind_force 	=	cursor.fetchone()[0]
		#print avg_wind_force
		#Average for Deck Wetness
		Qry_DwS			=	"SELECT AVG(deck_wetness) as avg_deck_wetness from hb_dht_head where voyage_id='"+str(voyage_id)+"' and deck_wetness<>''"
		cursor.execute(Qry_DwS)
		avg_deck_wetness 	=	cursor.fetchone()[0]
		######
		sum_cargo = sum_cargo_heating
		#linking for HLA,CHP,EEOI

		#for checking client name
		if(voyage.ship.pool.client.client_name=="Navig8 Chemical" or voyage.ship.pool.client.client_name=="Stena Weco"):
			pv_cal = cl.Benchmark_VEG
		elif(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
			pv_cal=cl.Benchmark

		else:
			pv_cal=cl.Benchmark

		ir_details 				=	[]
		counter 				=	0
		ctm_days_sum 			=	0
		sum_cargo_heating 		=	0
		totalbench 				=	0
		sum_of_act				=	0
		count 					=	0
		sum_maintain 			=	0
		sum_raise				=	0
		sum_actual_total		=	0
		sum_act_day_bench		=	0
		sum_proj_mday			=	0
		sum_actual_mday			=	0
		sum_pv					=	0
		benchmark_to_maintain 	=	0

		e =	models.eeoi.objects.filter(voyage=voyage).delete()
		for ir in IR_status:
			fact = 1
			if(voyage.ship.pool.client.client_name=="Teekay" or voyage.ship.pool.client.client_name=="Gemini Tanker"):
				fact = 0.75
			else:
				fact = 1
			pv_pass_data = {
				'cargo_grade'			:	ir.cargo_grade.cargo_grade_name,
				'quantity'				:	ir.quantity,
				'load_temp'				:	ir.load_temp,
				'discharge_temp'		:	ir.discharge_temp,
				'transit_temp_txt'		:	ir.transit_temp_txt,
				'etd_load_port'			:	ir.default_etd_load_port,
				'etd_discharge_port'	:	ir.etd_discharge_port,
				'chp_start_from'		:  	ir.chp_start_date,
				'chp_end_to'			: 	ir.chp_end_date,
				'foc'					:	focs[counter][0],
				'date_wise'				:	date_wise[counter][0],
				'chp_date_wise'			: 	chp_date_wise[counter][0],
				'pv'					:	ir.actual_benchmark,
			}

			ctm_days_data 		= cl.GenPV1(pv_pass_data)
			ctm_days_sum+=ctm_days_data['ctm_act_days']
			sum_data_cargo		=	cl.GenPV1(pv_pass_data)
			sum_cargo_heating 	=	sum_cargo_heating+ir.raise_temp
			#
			ir_details.append({
				'grade_id'				:	ir.id,
				'cargo_grade'			:	ir.cargo_grade.cargo_grade_name,
				'quantity'				:	ir.quantity,
				'load_temp'				:	ir.load_temp,
				'discharge_temp'		:	ir.discharge_temp,
				'transit_temp_txt'		:	ir.transit_temp_txt,
				'etd_load_port'			:	ir.etd_load_port,
				'etd_discharge_port'	:	ir.etd_discharge_port,
				'load_port'				:	ir.loading_port,
				'load_date'				:	ir.etd_load_port,
				'disch_port'			:	ir.discharging_port,
				'disch_date'			:	ir.etd_discharge_port,
				'quantity'				:	ir.quantity,
				'load_temp'				:	ir.load_temp,
				'trans_temp_lb'			:	ir.transit_temp_lb,
				'trans_temp_ub'			:	ir.transit_temp_ub,
				'trans_temp'			:	ir.trans_temp,
				'disch_temp'			:	ir.discharge_temp,
				'chp_start_from'		:	ir.chp_start_date,
				'chp_end_to'			:	ir.chp_end_date,
				'distance'				:	ir.laden_leg_distance,
				'foc'					:	focs[counter][0],
				'date_wise'				:	date_wise[counter][0],
				'chp_date_wise'			:	chp_date_wise[counter][0],
				'pv'					:	1.0*ir.actual_benchmark,
				'pv_calc_fields'		:	cl.GenPV1(pv_pass_data),
				'act_day'				:	((ir.etd_discharge_port-ir.default_etd_load_port) + timedelta(days = 1)).days,
				'maintain_db'			:	ir.maintain_temp,
				'raise_db'				:	ir.raise_temp

				})

			sum_of_act 	+= ((ir.etd_discharge_port-ir.default_etd_load_port) + timedelta(days = 1)).days
			count 		+= 1.0
			avg_act 	 = sum_of_act/count
			bench	     = (1.0*pv_cal(ir.trans_temp,amb_temp,ir.quantity)*fact)
			totalbench   = voyage.total_bench
			e 						= models.eeoi()
			e.voyage 				= voyage
			e.cargo 				= ir
			e.no_of_day 		  	= ((ir.etd_discharge_port-ir.default_etd_load_port) + timedelta(days = 1)).days
			e.actual_to_maintain  	= ir.maintain_temp
			e.actual_total        	= ir.maintain_temp+ir.raise_temp
			e.proj_projected 		= e.actual_total-ir.raise_temp
			e.mtday_bench 			= ir.actual_benchmark

			e.save()

			counter+=1

		#print sum_cargo_heating, "chalega"
		diff_raise = (sum_cargo-sum_cargo_heating)
		for ir in ir_details:

			if add_sum ==  None:
				add_sum = 0
			#print ir['raise_db']
			ir['factor'] 		 = ir['pv_calc_fields']['ctm_act_days']/ctm_days_sum
			ir['raise_maintain'] = ir['factor']*diff_raise
			ir['total_actual']	 = ir['maintain_db'] + ir['raise_db']
			ir['actual_per_day'] = ir['raise_maintain']/ir['date_wise']
			ir['new_maintain']	 = ir['factor'] * ((total_foc + add_sum) - sum_cargo_heating) #for calling from PV to EEOI
			ir['total_new_proj'] = ir['raise_db'] + ir['new_maintain'] #for calling from PV to EEOI
			ir['actual_total']	 = ir['total_new_proj'] #moved to EEOI
			ir['maintain_eeoi']	 = ir['total_actual'] #moved to EEOI
			ir['raise'] 		 = ir['raise_db']
			ir['diff_main']		 = ir['maintain_db'] # from db
			ir['diff_proj']		 = ir['actual_total'] - ir['raise'] #for calculating Project Maintain
			ir['act_day_bench']	 = ir['date_wise'] * ir['pv'] #for calculating Maintain Benchmark
			ir['bench_total']	 = ir['act_day_bench'] + ir['raise']
			ir['actual_mday']	 = ir['diff_main']/ir['date_wise']
			ir['proj_mday']		 = ir['diff_proj']/ir['date_wise']

			sum_maintain += ir['maintain_eeoi']
			sum_raise += ir['raise']
			sum_actual_total += ir['actual_total']
			sum_act_day_bench += ir['act_day_bench']
			sum_proj_mday += ir['proj_mday']
			sum_actual_mday += ir['actual_mday']
			sum_pv += ir['pv']
			distance = ir['distance']
			#for saving from eeoi
			e=models.eeoi.objects.filter(voyage=voyage,cargo=ir['grade_id'])[0]
			e.proj_projected= ir['diff_proj']
			e.proj_total=ir['actual_total']
			e.bench_to_maintain=ir['act_day_bench']
			e.bench_to_raise=ir['raise']
			e.bench_total=ir['bench_total']
			e.mtday_actual=ir['actual_mday']
			e.mtday_proj=ir['proj_mday']



			e.save()
		e=models.eeoi.objects.filter(voyage=voyage)[0]
		e.amb_temp 				= amb_temp
		e.wind_temp 			= avg_wind_force
		e.deck_wetness 			= avg_deck_wetness
		e.net_fuel 				= ((avg_act * totalbench) + sum_raise)-sum_maintain
		e.prorated_actual		= ((sum_maintain/qty)*80000)
		e.prorated_proj			= ((sum_actual_total/qty)*80000)
		e.gms_day 				= ((sum_actual_mday/qty) * 1000)
		e.eeoi 					= ((sum_maintain)/(distance * qty))
		e.total_pi 				= sum_maintain/((avg_act * totalbench) + sum_raise)*5
		e.save()
		context = {
			'ir_details'			:	ir_details,
			'total_grades'			:	total_grades,
			'qty'					:	qty,
			'total_foc'				:	total_foc,
			'voyage_header_data'	:	voyage_header_data,
			'sum_cargo'				:	sum_cargo,
			'sum_cargo_heating'		:	sum_cargo_heating,
			'diff_raise'			:	(sum_cargo-sum_cargo_heating),
			'ctm_days_sum'			:	ctm_days_sum,
			'total_bench'			:	totalbench,
			'additional_FO'			:	(total_foc + add_sum),
			'total_maintain'		:	((total_foc + add_sum) - sum_cargo_heating),
			'eeoi' 					:	"/champ/EEOI/?voyage="+ str(voyage_id),
			'hla' 					:	"/champ/view_hla/?voy_id="+ str(voyage_id),
			'voyage'				:	voyage,
			'ship_name' 			:	voyage.ship.ship_name,
		 	'total_grades' 			:	voyage.total_grades,
		 	'voyage_no' 			:	voyage.voyage_no,
		 	'ir_sum_qty'			: 	ir_sum_qty['quantity__sum'],
		 	'avg_act'				: 	avg_act,
		 	'sum_maintain'			:	sum_maintain,
		 	'sum_raise'				:	sum_raise,
		 	'diff_maintain'			:	(sum_maintain - sum_raise),
		 	'sum_actual_total'		:	sum_actual_total,
		 	'project_maintain'		:	(sum_actual_total - sum_raise),
		 	'sum_act_day_bench'		:	sum_act_day_bench,
		 	'ben_total'				:	((avg_act * totalbench) + sum_raise),#(sum_act_day_bench + sum_raise),
		 	'sum_proj_mday'			:	sum_proj_mday,
		 	'sum_actual_mday'		:	sum_actual_mday,
		 	'sum_pv'				:	totalbench,
		 	'net_fuel'				:	((avg_act * totalbench) + sum_raise)-sum_maintain,
		 	'distance'				:	distance,
		 	'eeoi_result'			:	((sum_maintain)/(distance * qty)),
		 	'amb_temp'				:	amb_temp,
		 	'wind_force'			:	avg_wind_force,
		 	'deck_wetness'			:	avg_deck_wetness,
		 	'prorated_actual'		:	((sum_maintain/qty)*80000),
		 	'prorated_proj'			:	((sum_actual_total/qty)*80000),
		 	'gms_per_day'			:	((sum_actual_mday/qty) * 1000),
		 	'benchmark_to_maintain'	:	sum_act_day_bench,
		 	'view_pv' 				:	"/champ/view_pv/?voyage="+ str(voyage_id),
		 	'pi_total'				:	sum_maintain/((avg_act * totalbench) + sum_raise)*5,
		 	'ship_list'	         	: 	ship_li,
		 	'blank'					:	1
		}

		return render_to_response("champ/data_display/EEOI.html",context)
	else:
		ship_list = models.Ship.objects.all()
		ship_li = []
		for sh in ship_list:
			ship_li.append({
			'ship_name' : sh.ship_name,
			'id'		: sh.id
			})

		context = {
			'ir_details'         	: 	0,
			'voyage_header_data' 	: 	0,
			'blank'				 	: 	0,
			'ship_list'	         	: 	ship_li,
			'ir_details'			:	0,
			'voyage_header_data'	:	0,
		}
		return render_to_response("champ/data_display/EEOI.html",context)

def pool_selecthandler_ir(request):
	id_client=request.GET['id']
	# print request.POST['id']
	client=models.Client.objects.filter(id=id_client)
	pool=models.Pool.objects.filter(client=client)
	vms = models.Voyage_Manager.objects.filter(client = client)
	#print vms
	vm_list =[]
	pool_list = []
	for p in pool:
		pool_list.append({
			'pool_id':p.id,
			'pool_name':p.pool_name
			})

	for vm in vms:
		vm_list.append({
			'vm_id':vm.id,
			'vm_name':vm.vm_name
			})

	#print vm_list
	context = {
		'pool_list' : pool_list,
		'vm_list' : vm_list
	}
	return HttpResponse(json.dumps(context))

def ship_selecthandler(request):
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		id_pool=request.GET['id']

		pool=models.Pool.objects.filter(id=id_pool)
		ship=models.Ship.objects.filter(pool=pool)
		ship_list=[]
		for s in ship:
			ship_list.append({
				'ship_id':s.id,
				'ship_name':s.ship_name
				})
		return HttpResponse(json.dumps(ship_list))
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')

def master_report(request):
    if request.user.is_authenticated():
	    return render_to_response("data_display/master_report.html",{})
    elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
    else:
		return HttpResponseRedirect('/champ/user_login')

def master_data(request):
	if request.user.is_authenticated():
		user 	    = models.Users.objects.filter(user=request.user)[0]
		user_type   = user.user_type
		user_ID     = user.user_id
		vm_id       = user.voyage_manager_id
		shp_id      = user.ship_id
		cl_id       = user.client_id
		pool_id     = user.pool_id
		date 	    = datetime.now().strftime('%Y-%m-%d')
		client 	    = cl_id
		start_date  = request.GET['start_date']
		end_date 	= request.GET['end_date']
		report 		= request.GET['report']
		if report!='':
		    day = 365
		else:
		    day = 120
		#pool 	  = int(request.GET['pool'])
		# id_used=user.voyage_manager_id
		# id_used=user.client_id
		#print user_type
		voyage_data=[]

		if user_type == 'client':
			if cl_id==1:
				date1 	= datetime.now() - timedelta(days=365)
				date1 	= date1.strftime('%Y-%m-%d')
			else:
				date1 	= datetime.now() - timedelta(days=day)
				date1 	= date1.strftime('%Y-%m-%d')

		if user_type == 'voyage_manager':
			vm_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			client_id  = vm_details.voyage_manager.client.id
			if client_id==1:
				date1 	= datetime.now() - timedelta(days=365)
				date1 	= date1.strftime('%Y-%m-%d')
			else:
				date1 	= datetime.now() - timedelta(days=day)
				date1 	= date1.strftime('%Y-%m-%d')

		if user_type == 'pool':
			client_details = models.Ship.objects.filter(pool_id=pool_id).first()
			clientID 	   = client_details.pool.client_id
			if clientID==1:
				date1 	= datetime.now() - timedelta(days=365)
				date1 	= date1.strftime('%Y-%m-%d')
			else:
				date1 	= datetime.now() - timedelta(days=day)
				date1 	= date1.strftime('%Y-%m-%d')

		# if start_date=='' and end_date=='':
		# 	end_date=datetime.now().strftime('%Y-%m-%d')
		# 	start_date= (datetime.now() - timedelta(days=120)).strftime('%Y-%m-%d')

		if user_type=='client':
			if cl_id==1:
				if start_date=='' and end_date=='':
					end_date=datetime.now().strftime('%Y-%m-%d')
					start_date= (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
				tag = 'NOTE : For accessing data older than 1 year please contact champ@bwesglobal.com'
			else:
				if start_date=='' and end_date=='':
					end_date=datetime.now().strftime('%Y-%m-%d')
					start_date= (datetime.now() - timedelta(days=day)).strftime('%Y-%m-%d')
				tag = 'NOTE : For accessing data older than 4 months please contact champ@bwesglobal.com'




			data=calc(start_date,end_date,'client',cl_id)
			selected_user = cl_id
			c_name = models.Client.objects.filter(id=selected_user).first()
			client_names = c_name.client_name
			user = 'client'
			vm = selected_user
			if data:
				voyage_data=data

		if user_type=='voyage_manager':
			vm_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			client_id  = vm_details.voyage_manager.client.id

			if client_id == 1:
				if start_date=='' and end_date=='':
					end_date=datetime.now().strftime('%Y-%m-%d')
					start_date= (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
				tag = 'NOTE : For accessing data older than 1 year please contact champ@bwesglobal.com'
			else:
				if start_date=='' and end_date=='':
					end_date=datetime.now().strftime('%Y-%m-%d')
					start_date= (datetime.now() - timedelta(days=day)).strftime('%Y-%m-%d')
				tag = 'NOTE : For accessing data older than 4 months please contact champ@bwesglobal.com'

			data=calc(start_date,end_date,'voyage_manager',vm_id)
			selected_user = vm_id
			vm_names = models.Voyage_Manager.objects.filter(id=selected_user).first()
			client_names = vm_names.vm_name
			user = 'vm'
			if data:
				voyage_data=data

		##################################################################################
		if user_type=='pool':
			client_details = models.Ship.objects.filter(pool_id=pool_id).first()
			client_id = client_details.pool.client_id

			if client_id == 1:
				if start_date=='' and end_date=='':
					end_date=datetime.now().strftime('%Y-%m-%d')
					start_date= (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
				tag = 'NOTE : For accessing data older than 1 year please contact champ@bwesglobal.com'
			else:
				if start_date=='' and end_date=='':
					end_date=datetime.now().strftime('%Y-%m-%d')
					start_date= (datetime.now() - timedelta(days=day)).strftime('%Y-%m-%d')
				tag = 'NOTE : For accessing data older than 4 months please contact champ@bwesglobal.com'

			data=calc(start_date,end_date,'pool',pool_id)
			selected_user = pool_id
			vm_names = models.Pool.objects.filter(id=selected_user).first()
			client_names = vm_names.client.client_name
			user = 'pool'
			if data:
				voyage_data=data


		###################################################################################

		if user_type=='voyage_manager':
			vm_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			client_id  = vm_details.voyage_manager.client.id
			if client_id == 1:
				if start_date<(datetime.now()-timedelta(days=365)).strftime('%Y-%m-%d'):
					context={
					'voyage_data':[],
					'vms' : 0,
		 			}
					return HttpResponse(json.dumps(context))
			else:
				if start_date<(datetime.now()-timedelta(days=day)).strftime('%Y-%m-%d'):
					context={
					'voyage_data':[],
					'vms' : 0,
		 			}
					return HttpResponse(json.dumps(context))

		if user_type=='client':
			if cl_id == 1:
				if start_date<(datetime.now()-timedelta(days=365)).strftime('%Y-%m-%d'):
					context={
					'voyage_data':[],
					'vms' : 0,
		 			}
					return HttpResponse(json.dumps(context))
			else:
				if start_date<(datetime.now()-timedelta(days=day)).strftime('%Y-%m-%d'):
					context={
					'voyage_data':[],
					'vms' : 0
		 			}
					return HttpResponse(json.dumps(context))

		if user_type=='pool':
			client_details = models.Ship.objects.filter(pool_id=pool_id).first()
			client_id = client_details.pool.client_id
			if client_id == 1:
				if start_date<(datetime.now()-timedelta(days=365)).strftime('%Y-%m-%d'):
					context={
					'voyage_data':[],
					'vms' : 0,
		 			}
					return HttpResponse(json.dumps(context))
			else:
				if start_date<(datetime.now()-timedelta(days=day)).strftime('%Y-%m-%d'):
					context={
					'voyage_data':[],
					'vms' : 0
		 			}
					return HttpResponse(json.dumps(context))


		context={
			'voyage_data':voyage_data,
			'vms' : client_names,
			'tag' : tag,

			}

		writeintoxl(voyage_data,start_date,end_date,selected_user,user)

		return HttpResponse(json.dumps(context))
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')

def calc(start_date,end_date,user_type,id_calc):
	import pytz
	utc=pytz.UTC
	voyage_data=[]
	s_no=1
	start_date = datetime.strptime(start_date, '%Y-%m-%d').replace(tzinfo=utc)
	end_date   = datetime.strptime(end_date, '%Y-%m-%d')+timedelta(days=1)
	end_date=end_date.replace(tzinfo=utc)
	#print start_date,end_date
	end_date  = end_date.replace(tzinfo=utc)
	voyage=[]
	disch_date=models.Voyage.objects.all()
	for d in disch_date:
		if d.max_etd_discharge:
			d.max_etd_discharge=d.max_etd_discharge.replace(tzinfo=utc)
			d.max_etd_discharge=str(d.max_etd_discharge)[0:10]
			d.max_etd_discharge = datetime.strptime(d.max_etd_discharge, '%Y-%m-%d').replace(tzinfo=utc)
			# print d.max_etd_discharge,start_date,end_date
			if d.max_etd_discharge>=start_date and d.max_etd_discharge<=end_date:
				if user_type == 'voyage_manager':

					if int(d.voyage_manager.id)==int(id_calc):
						voyage.append(d)
				elif user_type == 'client':
					if int(d.ship.pool.client.id) ==int(id_calc):
						print '---',user_type,d.id
						voyage.append(d)
				elif user_type == 'pool':
					#print '______',id_calc
					if int(d.ship.pool.id)==int(id_calc):
						#print '_______',d.ship.pool.id,'________',id_calc
						voyage.append(d)
	#print '----------',len(voyage)


	for v in voyage:
		if v.cancel_voyage:
		    continue
		    # return None
		#print '-------------',v.id
		query="SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,pl.pool_name,vg.avg_maintain from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id left join hb_eeoi ee on ee.cargo_id=ir.id Where vg.id='"+str(v.id)+"' order by vg.max_etd_discharge,ee.id"
		cursor 		= connection.cursor()
		cursor.execute(query)
		rows   		= cursor.fetchall()
		if rows:
		    voyage_data.append(get_combined_report_data(rows,s_no))
		    s_no+=1
	# except:
	# 	pass

	return voyage_data

def get_combined_report_data(rows,s_no):
	gl = 0
	counter    = len(rows)+1
	quantity   = 0
	act_total  = 0
	proj_tot   = 0
	tot_bench  = 0
	# s_no = 1

	voyage_data={}
	voyage_data['grade_data'] = []
	x=0
	for row in rows:
		# if row[35] not in voyages:
		# 	voyages.append(row[35])
		if x==0:
			voyage_data['bench_to_maintain'] 	= row[40]
			voyage_data['ship_name']				= row[0]
			voyage_data['client_name']			= row[2]
			voyage_data['total_grades']			= row[3]
			voyage_data['voyage_no']				= row[4]
			voyage_data['total_bench']			= row[37]
			voyage_data['laden_leg_distance']	= row[38]
			voyage_data['avg_mul']				= row[41]
			port_cons,sea_cons,ports_detail=views_intermediate.find_sea_and_port_cons(row[35])
			voyage_data['at_sea_cons']			= sea_cons
			voyage_data['at_port_cons']			= port_cons
			if row[39]:
				voyage_data['pv_complete_date']     = row[39].strftime('%Y-%m-%d')
			else:
				voyage_data['pv_complete_date']= None

			if row[26]:
				a1=row[26]
				amb =round(a1,2)
				voyage_data['amb_temp']			= amb
			else:
				voyage_data['amb_temp']			= 0

			if row[27]:
				a2=row[27]
				wind =round(a2,2)
				voyage_data['wind_temp']			= wind

			if row[28]:
				a3=row[28]
				deck =round(a3,2)
				voyage_data['deck_wetness']		= deck
			else:
				voyage_data['deck_wetness']		= '-'

			if row[29]:
				a4=row[29]
				net =round(a4,2)
				voyage_data['net_fuel']			= net
			else:
				voyage_data['net_fuel']	 = 0


			if row[30]:
				a5=row[30]
				act =round(a5,2)
				voyage_data['prorate_actual']	= act

			if row[31]:
				a6=row[31]
				proj =round(a6,2)
				voyage_data['prorated_proj']	= proj

			if row[32]:
				a7=row[32]
				gms =round(a7,2)
				voyage_data['gms_day']		= gms
			else:
				voyage_data['gms_day']		= 0


			if row[33]:
				a8=row[33]
				ee =("%.10f" % a8)
				voyage_data['eeoi']			= ee
			else:
				voyage_data['eeoi']			= '-'

			if row[34]:
				a9=row[34]
				pi =round(a9,2)
				voyage_data['total_pi']		= pi
			else:
			    voyage_data['total_pi']		= 0


			if row[35]:
				voyage_data['id']			= row[35]

			if row[40]:
				voyage_data['pool_name']		= row[40]


			voyage_data['voyage_id'] = row[35]

			voyage_data['s_no'] = s_no

			quantity  = 0
			act_total = 0
			proj_tot  = 0
			tot_bench = 0
			bench_maintain_total = 0
			t_bench = 0
		# x+=1
		# s_no+=1

		# gl 			= len(voyage_data[x-1]['grade_data'])
		avg_mul		= voyage_data['avg_mul']
		try:
		    quantity	= quantity+row[11]
		except:
		    quantity  = 0
		if row[17]:
			act_total  	= act_total+row[17]
		else:
			act_total=act_total+0

		try:
			proj_tot = proj_tot+row[19]
		except:
			pass
		try:
			c	   	  = models.eeoi.objects.filter(voyage_id=row[35]).aggregate(Avg('no_of_day'))
			avg_day   = c['no_of_day__avg']
			bench_man = (avg_day*row[37])
			t_bench   = t_bench+row[21]
			tot_bench = (t_bench+(avg_day*row[37]))
			if tot_bench==0:
				ct 		   	 	= models.eeoi.objects.filter(voyage_id=row[35]).aggregate(Avg('no_of_day'))
				avg_no_day  	= ct['no_of_day__avg']
				mil_gaya_bench 	= (row[37]*avg_no_day)
				tot_bench 		= mil_gaya_bench
			else:
				tot_bench = tot_bench
		except:
			pass

		voyage_data['tot_bench'] 								= tot_bench
		voyage_data['tot_proj']								= proj_tot
		voyage_data['tot_actual_total']						= act_total
		voyage_data['tot_quantity'] 							= quantity
		voyage_data['grade_data'].append({})
		voyage_data['grade_data'][gl]['cargo_grade_name']		= row[5]
		#print row[5]
		voyage_data['grade_data'][gl]['loading_port']			= row[6]
		#print row[6]
		voyage_data['grade_data'][gl]['etd_load_port']			= str(row[7])
		#print row[7]
		voyage_data['grade_data'][gl]['discharging_port']		= row[8]
		#print row[8]
		voyage_data['grade_data'][gl]['etd_discharge_port']	= str(row[9])
		#print row[9]
		voyage_data['grade_data'][gl]['quantity']				= row[11]
		#print row[11]
		voyage_data['grade_data'][gl]['load_temp']				= row[12]
		#print row[12]
		voyage_data['grade_data'][gl]['trans_temp']			= row[13]
		#print row[13]
		voyage_data['grade_data'][gl]['discharge_temp']		= row[14]
		#print row[14]
		if row[15]!=None:
			nofday= row[15]
		else:
			nofday = 0
		voyage_data['grade_data'][gl]['no_of_day']				= nofday
		#voyage_data[x-1]['grade_data'][gl]['no_of_day']			= row[15]
		#print row[15]
		try:
			if row[16]:
				b1=row[16]
				maint = round(b1,2)
			else:
				maint = 0
			voyage_data['grade_data'][gl]['actual_to_maintain'] 	= maint
		except:
				voyage_data['grade_data'][gl]['actual_to_maintain'] 	= 0

		#print row[16]

		try:
			if row[17]:
				b2 		= row[17]
				act_tot = round(b2,2)
			else:
				act_tot = 0
			voyage_data['grade_data'][gl]['actual_total']		= act_tot
		except:
				voyage_data['grade_data'][gl]['actual_total']  =  0
		#print row[17]

		try:
			if row[18]:
				b2 = row[18]
				pp = round(b2,2)
			else:
				pp = 0
			voyage_data['grade_data'][gl]['proj_projected']		= pp

		except:
				voyage_data['grade_data'][gl]['proj_projected']	= 0
		#print '_____',row[18]

		try:
			if row[19]:
				b3 = row[19]
				pt = 	round(b3,2)
			else:
				pt= 0
			voyage_data['grade_data'][gl]['proj_total']			= pt
		except:
			voyage_data['grade_data'][gl]['proj_total']			= 0
		#print row[19]

		try:
			if row[20]:
				b4 = row[20]
				btm = round(b4,2)
			else:
				btm = 0
			# print "----------------------"
			# print "bench to maitain",btm
			bench_maintain_total=bench_maintain_total+btm
			voyage_data['grade_data'][gl]['bench_to_maintain'] 	= btm
		except:
			voyage_data['grade_data'][gl]['bench_to_maintain'] 	= 0
		#print row[20]

		try:
			if row[21]:
				b5  = row[21]
				btr = round(b5,2)
			else:
				btr = 0
			voyage_data['grade_data'][gl]['bench_to_raise']		= btr
		except:
			voyage_data['grade_data'][gl]['bench_to_raise']		= 0
		#print row[21]

		try:
			if row[22]:
				b6 = row[22]
				bt = round(b6,2)
			else:
				bt = 0
			voyage_data['grade_data'][gl]['bench_total']			= bt
		except:
			voyage_data['grade_data'][gl]['bench_total']			= 0
		#print row[22]

		try:
			if row[23]:
				b7 		= row[23]
				mtact 	= round(b7,2)
			else:
				mtact = 0
			voyage_data['grade_data'][gl]['mtday_actual'] 			= mtact
		except:
			voyage_data['grade_data'][gl]['mtday_actual'] 			= 0
		#print row[23]

		try:
			if row[24]:
				b8=row[24]
				mtproj = round(b8,2)
			else:
				mtproj = 0
			voyage_data['grade_data'][gl]['mtday_proj']			= mtproj
		except:
			voyage_data['grade_data'][gl]['mtday_proj']			= 0
		#print row[24]

		if row[25]:
			b9 	 = row[25]
			mtdb = round(b9,2)
		else:
			mtdb = 0
		try:
			voyage_data['grade_data'][gl]['mtday_bench']  = mtdb
		except:
			voyage_data['grade_data'][gl]['mtday_bench']  = 0
		#print row[25]

		voyage_data['grade_data'][gl]['cargo_grade_no']		= row[36]
		#print row[36]
		voyage_data['grade_data'][gl]['voyage_id'] = row[35]
		#print voyage_data[x-1]['grade_data'][gl]['voyage_id']
		voyage_data['bench_maintain_tot'] = bench_maintain_total
		vm = models.Voyage.objects.filter(id=row[35]).first()

		voyage_data['client_name'] = row[2]
		voyage_data['vm']   = vm.voyage_manager.vm_name
		voyage_data['pool'] = vm.ship.pool.pool_name
		if row[2]=='Shell':
			voyage_data['display'] = ''
		else:
			voyage_data['display']='none'

		gl+=1
		x+=1
	return voyage_data

def writeintoxl(voyage_data,start_date,end_date,selected_user,user):
	i = 10
	j = 1
	select_dir  = os.path.dirname(__file__)[:19]
	print select_dir
	srcfile     = select_dir+'hb/static/champ_static/template/master_report.xlsx' #template
	dstroot     = select_dir+'/master_report.xlsx'
	copyfile(srcfile, dstroot)
	my_dir 	    = os.path.dirname(__file__)
	location    = (my_dir+'/master_report.xlsx')
	wb 	   	    = load_workbook(my_dir+'/master_report.xlsx')
	ws     	    = wb.get_sheet_by_name("Voyage Summary")
	thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
	my_style    = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border)
	align_style = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
 	img_path	= select_dir+'hb/static/champ_static/img/bw.png'
 	img 		= Image(img_path)
 	ws.add_image(img, 'A1')
 	##############################################################################################
	try:
		start_date 			= start_date
		format_startdate  	= str(start_date)[0:10]
		format_start_date	= datetime.strptime(format_startdate, "%Y-%m-%d").strftime('%d/%b/%Y')
		#ws.cell('A4').value = format_start_date
		end_date 			= end_date
		format_enddate  	= str(end_date)[0:10]
		format_end_date		= datetime.strptime(format_enddate, "%Y-%m-%d").strftime('%d/%b/%Y')
		ws.cell('A4').value = str(format_start_date)+' to '+str(format_end_date)
	except:
		pass
	##############################################################################################
	try:
		client_id 			= selected_user
		cl_nm  				= models.Client.objects.filter(id=client_id)[0]
		client_name 		= cl_nm.client_name
		ws.cell('N4').value = client_name
	except:
		pass
	##############################################################################################
 	quantity    = 0
 	qty 		= 0
	actual_tot  = 0
	tot_proj    = 0
	tot_bench   = 0
	a 			= 0
	for v in voyage_data:
		if v['net_fuel']:
			thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
			my_style    = Style(font=Font(name='Arial', size=8,bold=False),border=thin_border)
			_row_style  = Style(font=Font(name='Arial', size=8,bold=True),border=thin_border)
			align_style = Style(font=Font(name='Arial', size=8, bold=False),border=thin_border,alignment=Alignment(horizontal='center'))
			ws.cell('A'+str(i)).value = j
			ws.cell('B'+str(i)).value = v['ship_name']
			ws.cell('C'+str(i)).value = v['voyage_no']
			try:
				ws.cell('O'+str(i)).value = v['net_fuel']
			except:
				pass
			try:
				ws.cell('P'+str(i)).value = v['total_pi']
			except:
				pass
			ws.cell('P'+str(i)).style = _row_style
			ws.cell('A'+str(i)).style = align_style
			ws.cell('B'+str(i)).style = align_style
			ws.cell('C'+str(i)).style = align_style
			ws.cell('O'+str(i)).style = _row_style
			#ws.cell('S'+str(i)).style = _row_style
			ws.cell('D'+str(i)).style = align_style
			ws.cell('E'+str(i)).style = align_style
			ws.cell('F'+str(i)).style = align_style
			ws.cell('G'+str(i)).style = align_style

			ws.cell('H'+str(i)).style = align_style
			ws.cell('I'+str(i)).style = _row_style
			ws.cell('J'+str(i)).style = _row_style
			ws.cell('K'+str(i)).style = _row_style
			ws.cell('L'+str(i)).style = _row_style
			ws.cell('M'+str(i)).style = _row_style
			ws.cell('N'+str(i)).style = _row_style
			############### SUM of Qty #######################
			ws.cell('I'+str(i)).value = v['tot_quantity']
			ws.cell('I'+str(i)).style = _row_style
			ws.cell('L'+str(i)).value = v['tot_actual_total']
			ws.cell('L'+str(i)).style = _row_style
			ws.cell('M'+str(i)).value = v['tot_proj']
			ws.cell('M'+str(i)).style = _row_style
			# if v['tot_bench']:
			# 	tot_bench_gradewise = v['tot_bench']
			# else:
			# 	tot_bench_gradewise = ''
			ws.cell('N'+str(i)).value = v['tot_bench']
			ws.cell('N'+str(i)).style = _row_style
			ws.cell('N'+str(i)).number_format = '0.00'
			ws.cell('M'+str(i)).number_format = '0.00'
			ws.cell('L'+str(i)).number_format = '0.00'
			ws.cell('I'+str(i)).number_format = '0.0'
			ws.cell('P'+str(i)).number_format = '0.00'
			ws.cell('O'+str(i)).number_format = '0.00'


			a=a+v['tot_bench'] #sirf bench mark total lega,agar gradewise benchmark zero hai toh (no of day ka * aur bench mark) ko multiply kar k mujhe total_benchmark milenga
			for g in v['grade_data']:
		 		ws.cell('A'+str(i+1)).style = my_style
				ws.cell('B'+str(i+1)).style = my_style
				ws.cell('C'+str(i+1)).style = my_style
				ws.cell('D'+str(i+1)).style = align_style
				ws.cell('E'+str(i+1)).style = align_style
				ws.cell('F'+str(i+1)).style = align_style
				ws.cell('G'+str(i+1)).style = align_style
				ws.cell('H'+str(i+1)).style = align_style
				ws.cell('I'+str(i+1)).style = my_style
				ws.cell('O'+str(i+1)).style = my_style
				ws.cell('P'+str(i+1)).style = my_style
				ws.cell('L'+str(i+1)).style = my_style
				ws.cell('M'+str(i+1)).style = my_style
				ws.cell('N'+str(i+1)).style = my_style
				#ws.cell('R'+str(i+1)).style = my_style
				#ws.cell('Q'+str(i+1)).style = my_style
				#ws.cell('S'+str(i+1)).style = my_style
				#ws.cell('T'+str(i+1)).style = my_style
				ws.cell('J'+str(i+1)).style = my_style
				ws.cell('K'+str(i+1)).style = my_style
				ws.cell('D'+str(i+1)).value = g['cargo_grade_name']
				ws.cell('E'+str(i+1)).value = g['loading_port']
				try:
					load_date_etb   		    = str(g['etd_load_port'])[0:10]
		 			load_etb_format 		    = datetime.strptime(load_date_etb, "%Y-%m-%d").strftime('%d/%b/%Y')
		 			ws.cell('F'+str(i+1)).value = load_etb_format
		 		except:
		 			pass

		 		ws.cell('G'+str(i+1)).value = g['discharging_port']

		 		try:
		 			disch_date_eta 			    = str(g['etd_discharge_port'])[0:10]
		 			disch_date_format 		    = datetime.strptime(disch_date_eta, "%Y-%m-%d").strftime('%d/%b/%Y')
		 			ws.cell('H'+str(i+1)).value = disch_date_format
		 		except:
		 			pass
		 		try:
		 			qty = qty +g['quantity']
		 		except:
		 			pass
				ws.cell('I'+str(i+1)).value = round(g['quantity'],1)

				if g['load_temp']==0:
					g['load_temp'] = ''
				else:
					g['load_temp'] = g['load_temp']
				ws.cell('J'+str(i+1)).value = g['load_temp']

				if g['trans_temp']==0:
					g['trans_temp'] = ''
				else:
					g['trans_temp'] = g['trans_temp']
				#ws.cell('K'+str(i+1)).value = g['trans_temp']

				if  g['discharge_temp']==0:
					g['discharge_temp'] = ''
				else:
					g['discharge_temp'] =  g['discharge_temp']
				ws.cell('K'+str(i+1)).value = g['discharge_temp']
				actual_tot = actual_tot + g['actual_total']
				ws.cell('L'+str(i+1)).value = g['actual_total']
				ws.cell('L'+str(i+1)).number_format = '0.00'
				tot_proj =tot_proj+g['proj_total']
				ws.cell('M'+str(i+1)).value = g['proj_total']
				ws.cell('M'+str(i+1)).number_format = '0.00'
				tot_bench=tot_bench+g['bench_total']
				#ws.cell('N'+str(i+1)).value = g['bench_total']
				#ws.cell('N'+str(i+1)).number_format = '0.00'
				ws.cell('I'+str(i+1)).number_format = '0.0'
				ws.cell('O'+str(i+1)).number_format = '0.00'
				ws.cell('J'+str(i+1)).number_format = '0.0'
				ws.cell('K'+str(i+1)).number_format = '0.0'
				i=i+1
			i=i+1
			j+=1


	_row_count 	= ws.max_row
	#print '______',_row_count
	if _row_count!=15:
		row_count = _row_count
	else:
		row_count = _row_count-3
		#print '______',row_count
	_styles 		= Style(font=Font(name='Arial', size=11, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	_styles2 		= Style(font=Font(name='Arial', size=10, italic=True,bold=True,color=colors.RED),alignment=Alignment(horizontal='right'))
	_row_qty    	= 'I'+str((row_count))
	_row_load_temp  = 'J'+str((row_count))
	_row_disch_temp = 'K'+str((row_count))
	_row_net_saving = 'O'+str((row_count))
	_row_total_pi   = 'P'+str((row_count))

	ws.cell('I'+str(row_count+1)).value = qty
	ws.cell('A'+str(row_count+1)).style = _styles
	ws.cell('B'+str(row_count+1)).style = _styles
	ws.cell('C'+str(row_count+1)).style = _styles
	ws.cell('D'+str(row_count+1)).style = _styles
	ws.cell('E'+str(row_count+1)).style = _styles
	ws.cell('F'+str(row_count+1)).style = _styles
	ws.cell('G'+str(row_count+1)).style = _styles
	ws.cell('H'+str(row_count+1)).style = _styles
	ws.cell('I'+str(row_count+1)).style = _styles
	ws.cell('J'+str(row_count+1)).value = "=Average(J10:"+_row_load_temp+")"
	ws.cell('J'+str(row_count+1)).style = _styles
	# ws.cell('K'+str(_row_count+1)).value = "=Average(K10:"+_row_trans_temp+")"
	# ws.cell('K'+str(_row_count+1)).style = _styles
	ws.cell('K'+str(row_count+1)).value = "=Average(K10:"+_row_disch_temp+")"
	ws.cell('K'+str(row_count+1)).style = _styles
	# ws.cell('M'+str(_row_count+1)).style = _styles
	ws.cell('N'+str(row_count+1)).style = _styles
	ws.cell('L'+str(row_count+1)).value = actual_tot
	ws.cell('L'+str(row_count+1)).style = _styles
	ws.cell('M'+str(row_count+1)).style = _styles
	ws.cell('M'+str(row_count+1)).value = tot_proj
	ws.cell('P'+str(row_count+1)).style = _styles
	ws.cell('N'+str(row_count+1)).value = a #tot_bench
	ws.cell('N'+str(row_count+1)).style = _styles
	ws.cell('O'+str(row_count+1)).value = "=SUM(O10:"+_row_net_saving+")"
	ws.cell('O'+str(row_count+1)).style = _styles

	ws.cell('O'+str(row_count+1)).number_format = '0.00'
	ws.cell('N'+str(row_count+1)).number_format = '0.00'
	ws.cell('M'+str(row_count+1)).number_format = '0.00'
	ws.cell('L'+str(row_count+1)).number_format = '0.00'
	ws.cell('K'+str(row_count+1)).number_format = '0.0'
	ws.cell('J'+str(row_count+1)).number_format = '0.0'
	ws.cell('I'+str(row_count+1)).number_format = '0.0'

	ws.cell('P'+str(row_count+1)).value = "=Average(P10:"+_row_total_pi+")"
	ws.cell('P'+str(row_count+1)).style = _styles
	ws.cell('P'+str(row_count+1)).number_format = '0.00'
	merge = ('M'+str(row_count+2)+':P'+str(row_count+2))
	ws.merge_cells(merge)
	ws.cell('M'+str(row_count+2)).value = "Generated By CHAMP"
	ws.cell('M'+str(row_count+2)).style = _styles2
	_border_styles = Style(font=Font(name='Arial', size=11, bold=True),fill=PatternFill(fgColor=Color(rgb='ffffff')))
	ws.cell('H'+str(row_count+2)).style = _border_styles
	ws.cell('H'+str(row_count+2+1)).style = _border_styles
	wb.create_named_range('_xlnm.Print_Area', ws, 'A1:P'+str(row_count+2)+'',scope=0)

	if user=='vm':
		vm_details  = models.Voyage_Manager.objects.filter(id=selected_user).first()
		file_name 	= vm_details.vm_name+"_master_report.xlsx"

	elif user=='pool':
		vm_details  = models.Pool.objects.filter(id=selected_user).first()
		file_name 	= vm_details.client.client_name+"_master_report.xlsx"


	elif user == 'client':
		client_det	= models.Client.objects.filter(id=selected_user).first()
		file_name 	= client_det.client_name+"_master_report.xlsx"
	wb.save(my_dir+'/master_report/'+file_name)
	return 1

def master_report_download(request):
	import os, tempfile, zipfile
	from django.core.servers.basehttp import FileWrapper
	from django.conf import settings
	import mimetypes
	current   = request.GET['curr']
	file_name = current+'_master_report.xlsx'
	my_dir 	 	   					= os.path.dirname(__file__)
	location 	   					= my_dir+'/master_report/'+file_name#(my_dir+'/master_report.xlsx')
	filename 	   					= my_dir+'/master_report/'+file_name#my_dir+'/master_report.xlsx' # Select your file here.
	download_name  					= file_name#"master_report.xlsx"
	wrapper        					= FileWrapper(open(filename))
	content_type   					= mimetypes.guess_type(filename)[0]
	response       					= HttpResponse(wrapper,content_type=content_type)
	response['Content-Length']      = os.path.getsize(filename)
	response['Content-Disposition'] = "attachment; filename=%s"%download_name
	return response

def dht_entry(request):
	ships = models.Ship.objects.values_list('ship_name', 'id').all()
	return render_to_response('data_entry/dht_entry.html', {'ship': ships})

def update_pv(request):
	voyage 	 			= request.GET['voyage']
	cargo_no 			= request.GET['id']
	pv 					= request.GET['pv']
	ir 					= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=cargo_no)[0]
	ir.actual_benchmark = pv
	ir.save()
	return HttpResponse(json.dumps("done"))

def update_bench(request):
	voyage 					= request.GET['voyage']
	ben 					= request.GET['total_bench']
	date 					= request.GET['pv_date']
	maintain 				= request.GET['maintain']
	remark					= request.GET['remark']
	act 					= models.Voyage.objects.filter(id=voyage)[0]
	act.total_bench			= ben
	act.pv_complete_date 	= date
	act.avg_maintain		= maintain
	act.remark 				= remark
	act.save()
	return HttpResponse(json.dumps("done"))

def update_actual_bench(request):
	voyage 					= request.GET['voyage']
	ben1 					= request.GET['edit_total']
	act1 					= models.Voyage.objects.filter(id=voyage)[0]
	act1.total_bench		= ben1
	act1.save()
	return HttpResponse(json.dumps("done"))

def voyage_selecthandler(request):
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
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
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')


def pool_selecthandler_ir(request):
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		id_client=request.GET['id']
		# print request.POST['id']
		client=models.Client.objects.filter(id=id_client)
		pool=models.Pool.objects.filter(client=client)
		vms = models.Voyage_Manager.objects.filter(client = client)
		#print vms
		vm_list =[]
		pool_list = []
		for p in pool:
			pool_list.append({
				'pool_id':p.id,
				'pool_name':p.pool_name
				})

		for vm in vms:
			vm_list.append({
				'vm_id':vm.id,
				'vm_name':vm.vm_name
				})

		#print vm_list
		context = {
			'pool_list' : pool_list,
			'vm_list' : vm_list
		}
		return HttpResponse(json.dumps(context))
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')


def master_report(request):
    if request.user.is_authenticated():
	    client = models.Client.objects.values_list('client_name', 'id').all()
	    return render_to_response('champ/data_display/master_report.html', {'client' : client })
    elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
    else:
		return HttpResponseRedirect('/champ/user_login')



def curr_voyages(request):
	cursor 		=	connection.cursor()
	Current_Voyage = []
	loop=1
	QryCurrent  = "SELECT cm.client_name,sh.ship_name,ir.etd_load_port,vm.vm_name,hv.voyage_no from hb_ship sh,hb_initialreport ir, hb_voyage_manager vm,hb_voyage hv,hb_client cm where ir.blue_date>='2015-07-06' and (ir.voyage_id=hv.id) and (hv.voyage_manager_id=vm.id) and (vm.client_id=cm.id) and (sh.id=hv.ship_id) group by ir.blue_date"
	cursor.execute(QryCurrent)
	q_data 	=	cursor.fetchall()
	# return HttpResponse("testing")
	for status in q_data:
		Current_Voyage.append({
			'client'			:	status[0],
			'ship_name'			:	status[1],
			'etd_load_port'		:	status[2],
			'voyage_manager'	:	status[3],
			'voyage_no'			:	status[4],
			'loop'				:	loop,
			})
		loop+=1
		context = {
			'current_status'	:	Current_Voyage,
		}

	#return HttpResponse(json.dumps(QryCurrent))
	return render_to_response("champ/data_display/curr_voyages.html",context)

def view_edit_ir(request):
	if 'voy_id' in request.GET:
		ship_list=models.Ship.objects.all()
		voyage = models.Voyage.objects.filter(id =  request.GET['voy_id'])[0]
		voyage_header_data = {
			'ship_name' : voyage.ship.ship_name,
			'pool'  : voyage.ship.pool.pool_name,
			'client'  : voyage.ship.pool.client.client_name,
			'voyage_no' : voyage.voyage_no,
			'heating_system' : voyage.heating_system,
			'total_grades' : voyage.total_grades
		}
		ship_li=[]
		for sh in ship_list:
			ship_li.append({
				'ship_name' : sh.ship_name,
				'id'		: sh.id
			})
		# all_grades = models.
		all_grades = models.Cargo_Grade.objects.values_list('cargo_grade_name', 'id', 'specific_gravity', 'pour_point', 'cloud_point').all()

		grades_IR = []

		IR = models.InitialReport.objects.filter(voyage = voyage).order_by('cargo_grade_no')
		for ir in IR:
			if ir.cargo_grade:
				grades_IR.append({
					'cargo_grade_id' 		: ir.cargo_grade.id,
					'cargo_grade_no' 		: ir.cargo_grade_no,
					'cargo_grade_name'		: ir.cargo_grade.cargo_grade_name,
					'pour_point' 			: find_cargo_props(ir.cargo_grade)['pour_point'],
					'cloud_point' 			: find_cargo_props(ir.cargo_grade)['cloud_point'],
					'specific_gravity' 		: find_cargo_props(ir.cargo_grade)['specific_gravity'],
					'etb_load_port' 		: ir.etb_load_port,
					'etd_load_port' 		: ir.etd_load_port,
					'eta_discharge_port' 	: ir.eta_discharge_port,
					'etd_discharge_port' 	: ir.etd_discharge_port,
					'load_port' 			: find_port(ir.load_port, ''),
					'discharge_port' 		: find_port(ir.discharge_port, ''),
					'quantity' 				: ir.quantity,
					'load_temp' 			: find_load_discharge_temp(ir)['load_temp'],
					'discharge_temp' 		: find_load_discharge_temp(ir)['discharge_temp'],
					'transit_temp_lb' 		: ir.transit_temp_lb,
					'transit_temp_ub' 		: ir.transit_temp_ub,
					'cargo_grade_no' 		: ir.cargo_grade_no,
					'load_temp_txt' 		: ir.load_temp_txt,
					'discharge_temp_txt' 	: ir.discharge_temp_txt,
					'trans_temp' 			: ir.trans_temp,
					'quantity_txt' 			: ir.quantity_txt,
					'blue_date' 			: ir.blue_date,
					'laden_leg_distance' 	: ir.laden_leg_distance,
					'loading_port'			: ir.loading_port,
					'discharging_port' 		: ir.discharging_port,
					'blue_date'				: ir.blue_date,
				})
		context = {
			'voyage_header_data'	: voyage_header_data,
			'grades_IR'				: grades_IR,
			'all_grades'			: all_grades,
			'all_grades_json'		: json.dumps(list(all_grades)),
			'ship_list'				: ship_li,
			'blank'					: 1
		}

		return render_to_response('champ/data_display/view_edit_ir.html', context)
	else:
		ship_list=models.Ship.objects.all()
		ship_li=[]
		for sh in ship_list:
			ship_li.append({
			'ship_name'	: sh.ship_name,
			'id'		: sh.id
			})
		context = {
			'voyage_header_data'	: 0,
			'grades_IR' 			: 0,
			'all_grades' 			: 0,
			'all_grades_json' 		: 0,
			'blank'					: 0,
			'ship_list'				: ship_li
		}
		return render_to_response('champ/data_display/view_edit_ir.html', context)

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

def find_port(port, port_txt):
	if port:
		return port.port_name
	else:
		return port_txt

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

def find_cargo_grade(cargo):
	try:
		return cargo.cargo_grade.cargo_grade_name, cargo.cargo_grade_no
	except:
		return None, None

def view_dr(request):
	ship_list=models.Ship.objects.all()
	ship_li=[]
	for sh in ship_list:
		ship_li.append({
		'ship_name':sh.ship_name,
		'id'		:	sh.id
		})

	if 'voy_id' in request.GET:
		voyage 		= models.Voyage.objects.filter(id=request.GET['voy_id'])[0]
		ship_name 	= voyage.ship.ship_name
		voy_no 		= voyage.voyage_no

		DR_DATA = {
			'dht_head_array'			: [],
			'dht_trans_array' 			: [],
			'dht_grade_wise_full_data' 	: [],
			'daily_data' 				: [],
			'ship_list'					: ship_li,
			'ship_name'				 	: ship_name,
			'voy_no' 					: voy_no,
		}

		dht_heads = models.DHT_head.objects.filter(voyage = voyage).select_related('next_port').order_by('date')
		dht_trans = models.DHT_tank_wise.objects.filter( dht_head = dht_heads).select_related('tank', 'cargo__cargo_grade')

		counter = 0
		for dht_head in dht_heads:
			#print dht_head.date
			dh_data = {
				'url' 							: 	"/champ/view_dht/?dht_id="+str(dht_head.id),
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
					'manual' 			:	dht_id.manual,
				})

				if dht_id.remote==1:
					dht_grade_wise_data = find_remote_temp(DHT_tank_wise, dht_head.voyage.total_grades)
				elif dht_id.remote==0 and dht_id.manual==0:
					dht_grade_wise_data = find_grade_temp(DHT_tank_wise, dht_head.voyage.total_grades)
				elif dht_id.manual==1:
					dht_grade_wise_data = find_manual_temp(DHT_tank_wise, dht_head.voyage.total_grades)

			DR_DATA['daily_data'].append({
				'dht_head' 			: dh_data,
				'dht_trans' 		: dht_trans_data,
				'dht_grade_wise'	: dht_grade_wise_data,
				'ship_list'			: ship_li,
				'ship_name' 		: ship_name,
				'voy_no' 			: voy_no,
				})

			context={
				'DR_DATA'		 : DR_DATA,
				'ship_list'		 : ship_li,
				'dht_trans' 	 : dht_trans_data,
			}

		return render_to_response('champ/data_display/view_dr.html', DR_DATA)
	else:
		context={
		'ship_list': ship_li,
		'DR_DATA'  : 0,
		'blank'	   : 0
		}
		return render_to_response('champ/data_display/view_dr.html', context)


def welcome(request):
	return render_to_response('champ/data_display/welcome.html')

def fo_lsfo_mgo(request):
	voys 		= models.Voyage.objects.filter(id = request.GET['voy_id'])[0]
	dht_head 	= models.DHT_head.objects.filter(voyage = voys).order_by('date')
	fo_lsfo=[]
	for fo in dht_head:
		fo_lsfo.append({
			'date' 	: 	fo.date,
			'fo'	:	fo.ch_FO,
			'lsfo'	:	fo.ch_LSFO,
			'mgo'	:	fo.ch_MGO,
			'lsmgo'	:	fo.ch_LSMGO
			})

		context={
		'fo_lsfo': fo_lsfo,
		}

	return render_to_response('champ/data_display/fo_lsfo_mgo.html',context)

def del_voyage(request):
	date = request.GET['date']
	voyage = request.GET['v_id']
	date=datetime.strptime(date+" 00:00:00", "%Y-%m-%d %H:%M:%S")
	DHT = models.DHT_head.objects.filter(date=date,voyage_id=voyage)
	for dh in DHT:
		dh_tank = models.DHT_tank_wise.objects.filter(dht_head=dh)
		dh_tank.delete()
	DHT.delete()

	return HttpResponse(json.dumps('done'))


def view_base_asr(request):
	if request.user.is_authenticated():
		client_list = models.Client.objects.all()
		user        = models.Users.objects.filter(user=request.user)[0]
		user_type   = user.user_type
		user_ID     = user.user_id
		vm_id       = user.voyage_manager_id
		shp_id      = user.ship_id
		cl_id       = user.client_id
		try:
			vm 		 	= models.Client.objects.filter(id=cl_id)[0]
			name 	 	= vm.client_name
			vm 			= name

		except:
			pass
		return render_to_response("champ/data_display/view_asr.html", { 'client_list' : client_list })
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')

def view_asr(request):
	if request.user.is_authenticated():
		user      = models.Users.objects.filter(user=request.user)[0]
		user_type = user.user_type
		user_ID   = user.user_id
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		pool_id   = user.pool_id
		date 	  = datetime.now().strftime('%Y-%m-%d')
		today 	  = request.GET['today']
		query 	  = None

		if user_type == 'voyage_manager':
			vm = models.Voyage_Manager.objects.filter(id=vm_id)[0]
			client_id = vm.id
			query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,ir.etb_load_port,ir.eta_discharge_port,ir.blue_date,ir.etd_load_port,ir.discharge_temp,ir.current_temp_actual,ir.current_temp_proj,vg.foc_total_actual,vg.foc_total_proj,cg.cargo_grade_name,ir.loading_port as load_port,ir.discharging_port as discharge_port,vg.voyage_no,vg.total_grades,vm.vm_name, ir.etd_discharge_port,cg.cargo_grade_name,vg.id,vg.dht_update_date,ir.load_temp from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id  join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id where vm.id = '"+str(client_id)+"' and (vg.cancel_voyage is null) and vg.pv_complete_date is null "
			#print query

		if 	user_type == 'client':
			vm = models.Client.objects.filter(id=cl_id)[0]
			client_id = vm.id
			query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,ir.etb_load_port,ir.eta_discharge_port,ir.blue_date,ir.etd_load_port,ir.discharge_temp,ir.current_temp_actual,ir.current_temp_proj,vg.foc_total_actual,vg.foc_total_proj,cg.cargo_grade_name,ir.loading_port as load_port,ir.discharging_port as discharge_port,vg.voyage_no,vg.total_grades,vm.vm_name, ir.etd_discharge_port,cg.cargo_grade_name,vg.id,vg.dht_update_date,ir.load_temp from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id  join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id where pl.client_id = '"+str(client_id)+"' and (vg.cancel_voyage is null) and vg.pv_complete_date is null"
			#print query

		if 	user_type == 'pool':
			vm = models.Pool.objects.filter(id=pool_id)[0]
			client_id = vm.id
			query = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,ir.etb_load_port,ir.eta_discharge_port,ir.blue_date,ir.etd_load_port,ir.discharge_temp,ir.current_temp_actual,ir.current_temp_proj,vg.foc_total_actual,vg.foc_total_proj,cg.cargo_grade_name,ir.loading_port as load_port,ir.discharging_port as discharge_port,vg.voyage_no,vg.total_grades,vm.vm_name, ir.etd_discharge_port,cg.cargo_grade_name,vg.id,vg.dht_update_date,ir.load_temp from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id  join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id where sh.pool_id = '"+str(client_id)+"' and (vg.cancel_voyage is null) and vg.pv_complete_date is null"

		cursor      = connection.cursor()
		cursor.execute(query)
		rows        = cursor.fetchall()
		voyages     = []
		voyage_data = []
		x 	 = 0
		s_no = 1
		if rows:
		    for row in rows:
    			#if (client_id==0 or row[1] == client_id):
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
    				foc_total = row[10]
    				if foc_total!=None:
    					voyage_data[x]['foc_total_actual'] = foc_total
    				else:
    					voyage_data[x]['foc_total_actual'] = ''

    				foc_proj = row[11]
    				if foc_proj!=None:
    					voyage_data[x]['foc_total_proj'] = foc_proj
    				else:
    					voyage_data[x]['foc_total_proj'] = ''

    				voyage_data[x]['client_name'] = row[2]
    				voyage_data[x]['id'] = row[20]
    				voyage_data[x]['s_no'] = s_no
    				voyage_data[x]['grade_data'] = []

                    #######################################-=CONS Calculator=-######################################################################################################################################################################################
    				voyage_id = row[20]

    				chp_date     = models.InitialReport.objects.filter(voyage = row[20]).order_by('-chp_end_date').first()
    				chp_end_date = str(chp_date.chp_end_date)[0:20]
    				if chp_date.chp_end_date:
    					latest_date  = models.CargoHeatingPlan.objects.filter(voyage = row[20],date__lte=chp_date.chp_end_date).order_by('-update_date').first()
    					latest_date  = latest_date.update_date
    					#print '_____',latest_date,'____',row[20]
    					cheeck = models.DHT_head.objects.filter(voyage_id=row[20]).exclude(lat=None).order_by('-date')
    					max_date = cheeck[0].date
    					QyE 		 = "SELECT SUM(foc) FROM hb_cargoheatingplan WHERE date<='"+str(max_date)+"' and voyage_id='"+str(row[20])+"' and update_date='"+str(latest_date)+"'"
    					cursor       = connection.cursor()
    					cursor.execute(QyE)
    					proj_foc       = cursor.fetchall()
    					#print '_________',proj_foc[0][0],'____',row[20]
    					#voyage_data[x]['till_date_proj_foc'] = proj_foc[0][0]

    					if proj_foc[0][0]!=None or proj_foc[0][0]!='' or proj_foc[0][0]!=0:
    						voyage_data[x]['till_date_proj_foc'] = round(proj_foc[0][0],1)
    					else:
    						voyage_data[x]['till_date_proj_foc'] = ''
    					if not proj_foc:
    						voyage_data[x]['till_date_proj_foc'] = ''
    				else:
    					voyage_data[x]['till_date_proj_foc'] = 'CHP Pending'
    				# except:
    				# 	pass
    				try:
    					check = models.DHT_head.objects.filter(voyage_id=row[20]).exclude(lat=None).order_by('-date')
    					maxdate = check[0].date

	    				QeY 		 = "SELECT SUM(boiler_cargo_heating_foc) FROM hb_dht_head WHERE date<='"+str(maxdate)+"' and voyage_id='"+str(row[20])+"'"
	    				cursor       = connection.cursor()
	    				cursor.execute(QeY)
	    				tt_foc       = cursor.fetchall()
	    				voyage_data[x]['till_date_actual_foc'] = tt_foc[0][0]
	    				if voyage_data[x]['till_date_actual_foc']!=None:
	    					voyage_data[x]['till_date_actual_foc'] = round(voyage_data[x]['till_date_actual_foc'],1)
	    				else:
	    					voyage_data[x]['till_date_actual_foc'] = 0
	    			except:
	    				voyage_data[x]['till_date_actual_foc'] = 0


    				x += 1
    				s_no += 1

    			vm = voyage_data[0]['client_name'];

    			gl = len(voyage_data[x-1]['grade_data'])

    			voyage_data[x-1]['grade_data'].append({})
    			voyage_data[x-1]['grade_data'][gl]['cargo_grade_name'] 		= row[12]
    			####################
    			port_names	= row[13]
    			if port_names!=None:
    				voyage_data[x-1]['grade_data'][gl]['load_port_name'] 	 = port_names
    			else:
    				voyage_data[x-1]['grade_data'][gl]['load_port_name'] 	 = ""
    			###################
    			load_etb	= str(row[3])
    			if load_etb!=None:
    				voyage_data[x-1]['grade_data'][gl]['load_port_etb'] = load_etb
    			else:
    				voyage_data[x-1]['grade_data'][gl]['load_port_etb'] = ''

    			#################
    			load_etd = str(row[6])
    			if load_etd!=None:
    				voyage_data[x-1]['grade_data'][gl]['load_port_etd'] = load_etd
    			else:
    				voyage_data[x-1]['grade_data'][gl]['load_port_etd'] = ''

    			################
    			disch_port_name = row[14]
    			if disch_port_name!=None:
    				voyage_data[x-1]['grade_data'][gl]['discharge_port_name'] =	 disch_port_name
    			else:
    				voyage_data[x-1]['grade_data'][gl]['discharge_port_name'] = ""

    			################
    			disch_eta	= str(row[4])
    			if disch_eta!=None:
    				voyage_data[x-1]['grade_data'][gl]['discharge_port_eta']  = disch_eta
    			else:
    				voyage_data[x-1]['grade_data'][gl]['discharge_port_eta']  = ''

    			#############
    			disch_etd	= str(row[18])
    			if disch_etd!=None:
    				voyage_data[x-1]['grade_data'][gl]['discharge_port_etd'] = disch_etd
    			else:
    				voyage_data[x-1]['grade_data'][gl]['discharge_port_etd']  = ''

    			#################
    			temp_actual1= row[8]
    			if temp_actual1!=None:
    			    temp_actual1= round(row[8],1)
    			    voyage_data[x-1]['grade_data'][gl]['temp_actual'] = temp_actual1
    			else:
    				voyage_data[x-1]['grade_data'][gl]['temp_actual'] = ''

    			#################
    			temp_proj = row[9]
    			if temp_proj!=None:
    				voyage_data[x-1]['grade_data'][gl]['temp_proj'] = temp_proj
    			else:
    				voyage_data[x-1]['grade_data'][gl]['temp_proj'] = ''
				#print "----------------------------------------------------------------------------->",row[7]
    			if row[7]:
    			    dischg_temp  = round(row[7],1)
    			else:
    			    dischg_temp=''
    			if dischg_temp!=None:
    				voyage_data[x-1]['grade_data'][gl]['discharge_temp'] = dischg_temp
    			else:
    				voyage_data[x-1]['grade_data'][gl]['discharge_temp'] = ''
    			if row[22]:
    			    load_temp  = round(row[22],1)
    			else:
    			    load_temp=''
    			if load_temp!=None:
    				voyage_data[x-1]['grade_data'][gl]['load_temp'] = load_temp
    			else:
    				voyage_data[x-1]['grade_data'][gl]['load_temp'] = ''
    	else:
            voyage_data=None
        #print "--------------------------------------------------------",voyage_data
        if voyage_data is None or len(voyage_data)==0:
            context="No Data Available"
        else:

    		context = {
    		'voyage_data' : voyage_data,
    		'vm' 		  : vm,
    		}

		#print 'ASR[]::',voyage_data
	return HttpResponse(json.dumps(context))


def completed_voyages(request):
	if request.user.is_authenticated():
		user 	  = models.Users.objects.filter(user=request.user)[0]
		user_type = user.user_type
		user_ID   = user.user_id
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		pool_id   = user.pool_id

		if user_type=='client':
			if cl_id==1:
				date   = datetime.now().strftime('%Y-%m-%d')
				date11 = datetime.now() - timedelta(days=365) #120 day
				date1  = date11.strftime('%Y-%m-%d')
				tag    = 'NOTE : For accessing data older than 1 year please contact '
			else:
				date   = datetime.now().strftime('%Y-%m-%d')
				date11 = datetime.now() - timedelta(days=120) #120 day
				date1  = date11.strftime('%Y-%m-%d')
				tag    = 'NOTE : For accessing data older than 4 months please contact '

		if user_type=='voyage_manager':
			client_details = models.Voyage.objects.filter(voyage_manager_id=vm_id).first()
			client_ID 	   = client_details.voyage_manager.client.id
			if client_ID==1:
				date 	= datetime.now().strftime('%Y-%m-%d')
				date11  = datetime.now() - timedelta(days=365) #120 day
				date1   = date11.strftime('%Y-%m-%d')
				tag     = 'NOTE : For accessing data older than 1 year please contact '
			else:
				date 	= datetime.now().strftime('%Y-%m-%d')
				date11  = datetime.now() - timedelta(days=120) #120 day
				date1   = date11.strftime('%Y-%m-%d')
				tag     = 'NOTE : For accessing data older than 4 months please contact '

		if user_type=='pool':
			client_details = models.Ship.objects.filter(pool_id=pool_id).first()
			client_ID      = client_details.pool.client_id

			if client_ID==1:
				date 	= datetime.now().strftime('%Y-%m-%d')
				date11  = datetime.now() - timedelta(days=365) #120 day
				date1   = date11.strftime('%Y-%m-%d')
				tag     = 'NOTE : For accessing data older than 1 year please contact '
			else:
				date 	= datetime.now().strftime('%Y-%m-%d')
				date11  = datetime.now() - timedelta(days=120) #120 day
				date1   = date11.strftime('%Y-%m-%d')
				tag     = 'NOTE : For accessing data older than 4 months please contact '




		if 	user_type == 'client':
			vm 		= models.Client.objects.filter(id=cl_id)[0]
			vm 		= vm.id
			cursor  = connection.cursor()
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_chp_uploader up on ee.voyage_id=up.voyage_id Where cl.id='"+str(vm)+"' and ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"
			#print query
		if 	user_type == 'ship':
			vm = models.Ship.objects.filter(id=shp_id)[0]
			vm = vm.id
			cursor  = connection.cursor()
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_chp_uploader up on ee.voyage_id=up.voyage_id Where sh.id='"+str(vm)+"' and ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"

		if user_type == 'voyage_manager':
			vm = models.Voyage_Manager.objects.filter(id=vm_id)[0]
			vm = vm.id
			cursor  = connection.cursor()
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_chp_uploader up on ee.voyage_id=up.voyage_id Where vm.id='"+str(vm)+"' and ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"

		if 	user_type == 'pool':
			vm_det  = models.Ship.objects.filter(pool_id=pool_id).first()
			vm      = vm_det.pool.id
			cursor  = connection.cursor()
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_chp_uploader up on ee.voyage_id=up.voyage_id Where sh.pool_id='"+str(vm)+"' and ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"
			#print query

		cursor.execute(query)
		completed_voyages	= cursor.fetchall()
# 		print completed_voyages
		eeoi_complete =[]
		s_no = 1


		for v in completed_voyages:
		#  print v[0]
			if v[40]:
				static_folder = str(v[40]).split("/documents/")
				pdf 		  = static_folder[1]
				url 		  = "/static/champ_static/documents/"+str(pdf)
				show = ''
			else:
				url="/champ/current_voyage"
				show = 'none'
			if v[34]>=3 and v[34]<6:
				color = "yellow"
			if v[34]>0 and v[34]<6:
				color = "green"
			if v[34]>=6:
				color = "red"

			if v[34]==None:
				pi = models.eeoi.objects.filter(voyage_id=v[35]).exclude(total_pi=None).first()
				total_pi = pi.total_pi
			else:
				total_pi = v[34]
			eeoi_complete.append({
				'ship_name' : v[0],
				'voyage_no' : v[4],
				'eta_disch' : v[9],
				'total_pi'  : total_pi,#v[34],
				'ce_date'	: v[39],
				's_no'		: s_no,
				'color'	    : color,
				'hla'		: "/champ/view_hla/?voy_id="+ str(v[35]),
				'pv'		: "/champ/PV_View/?voy_id="+ str(v[35]),
				'chp'		: url,
				'show' 		: show,
				})
			s_no+=1
		#print eeoi_complete

		context={
		'eeoi_complete' : eeoi_complete,
		'tag'  : tag
		}
		return render_to_response('champ/data_display/completed_voyages.html',context)
	else:
		return HttpResponseRedirect('/champ/current_voyage')

def apportion(request):
	if request.user.is_authenticated():
		user 	  = models.Users.objects.filter(user=request.user)[0]
		user_type = user.user_type
		user_ID   = user.user_id
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		pool_id   = user.pool_id
		date 	  = datetime.now().strftime('%Y-%m-%d')
		date11 	  = datetime.now() - timedelta(days=120) #120 day
		date1     = date11.strftime('%Y-%m-%d')
		print '_________',pool_id
		if 	user_type == 'client':
			vm 		= models.Client.objects.filter(id=cl_id)[0]
			vm 		= vm.id
			cursor  = connection.cursor()
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_uploader up on ee.voyage_id=up.voyage_id Where cl.id='"+str(vm)+"' and ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"
			#print query
		if 	user_type == 'ship':
			vm = models.Ship.objects.filter(id=shp_id)[0]
			vm = vm.id
			cursor  = connection.cursor()
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_uploader up on ee.voyage_id=up.voyage_id Where sh.id='"+str(vm)+"' and ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"

		if user_type == 'voyage_manager':
			vm = models.Voyage_Manager.objects.filter(id=vm_id)[0]
			vm = vm.id
			cursor  = connection.cursor()
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_uploader up on ee.voyage_id=up.voyage_id Where vm.id='"+str(vm)+"' and ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"

		if user_type == 'pool':
			client_details = models.Ship.objects.filter(pool_id=pool_id).first()
			#vm = client_details.id



			# cursor  = connection.cursor()
			# query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etb_load_port,ir.discharging_port,ir.eta_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,ee.no_of_day,ee.actual_to_maintain,ee.actual_total,ee.proj_projected,ee.proj_total,ee.bench_to_maintain,ee.bench_to_raise,ee.bench_total,ee.mtday_actual,ee.mtday_proj,ee.mtday_bench,ee.amb_temp,ee.wind_temp,ee.deck_wetness,ee.net_fuel,ee.prorated_actual,ee.prorated_proj,ee.gms_day,ee.eeoi,ee.total_pi,vg.id,ir.cargo_grade_no,vg.total_bench,ir.laden_leg_distance,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_uploader up on ee.voyage_id=up.voyage_id Where vm.id='"+str(vm)+"' and ir.etd_discharge_port>='"+str(date1)+"' and ir.etd_discharge_port<='"+str(date)+"' GROUP BY vg.id order by ir.etd_discharge_port DESC"

		cursor.execute(query)
		completed_voyages	= cursor.fetchall()
# 		print completed_voyages
		eeoi_complete =[]
		s_no = 1


		for v in completed_voyages:
		#  print v[0]
			if v[40]:
				url = "/static/documents/"+str(v[40][-45:])
			else:
				url="/champ/current_voyage"
			if v[34]>=3 and v[34]<6:
				color = "yellow"
			if v[34]>0 and v[34]<6:
				color = "green"
			if v[34]>=6:
				color = "red"

			if v[34]==None:
				pi = models.eeoi.objects.filter(voyage_id=v[35]).exclude(total_pi=None).first()
				total_pi = pi.total_pi
			else:
				total_pi = v[34]
			apportion.append({
				'ship_name' : v[0],
				'voyage_no' : v[4],
				'eta_disch' : v[9],
				'total_pi'  : total_pi,#v[34],
				'voyage_id'	: v[35],
				'ce_date'	: v[39],
				's_no'		: s_no,
				'color'	    : color,
				'hla'		: "/champ/view_hla/?voy_id="+ str(v[35]),
				'pv'		: "/champ/PV_View/?voy_id="+ str(v[35]),
				'chp'		: url,
				})
			s_no+=1
		# print eeoi_complete
		context={
		'apportion' : apportion,
		}
		return render_to_response('champ/data_display/apportion.html',context)
	else:
		return HttpResponseRedirect('/champ/current_voyage')

def bct(request):
    if request.user.is_authenticated():
	    return render_to_response('champ/data_display/bct.html')
    elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
    else:
		return HttpResponseRedirect('/champ/user_login')


def calc_bct(request):
    if request.user.is_authenticated():
    	qty 	= json.loads(request.GET['qty'])
    	lt 		= json.loads(request.GET['lt'])
    	tt		= json.loads(request.GET['tt'])
    	dt		= json.loads(request.GET['dt'])
    	at		= json.loads(request.GET['at'])
    	st		= json.loads(request.GET['st'])
    	dw		= json.loads(request.GET['dw'])
    	days	= json.loads(request.GET['days'])

    	av=(float(at)+float(st))/2
    	FOCM=[]
    	FOCR=[]
    	focm_total=0
    	focr_total =0
    	total_all=0
    	for i in xrange(0,len(qty)):
    		tttt   = 	float(tt[i])-av;

    		focm = math.sqrt(float(qty[i]))*(float(tttt))*float(days[i])*0.0005*7/3.53;
    		focr = float(qty[i])*(float(dt[i])-float(lt[i]))*0.00007
    		if focm<0:
    			focm=0
    		if focr<0:
    			focr=0
    		total 		= focm+focr
    		focm_total    = focm_total+focm
    		focr_total    = focr_total+focr
    		total_all=total_all+total

    		# ct = ct+focr
    		# counter1+=1
    		# ct +=1

    		FOCM.append({
    			'focm':focm,
    			'focr':focr,
    			'total':total,
    			'total_focm' : focm_total,
    			'total_fo' : focr_total,
    			'total_all':total_all
    			})
    	#print 'FOCM:',focm_total
    	#print 'FOCR:', total_all

    	return HttpResponse(json.dumps(FOCM))
    elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
    else:
		return HttpResponseRedirect('/champ/user_login')

def filter(request):
	if request.user.is_authenticated():
		user 	  = models.Users.objects.filter(user=request.user)[0]
		user_type = user.user_type
		user_ID   = user.user_id
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		pool_id   = user.pool_id
		date 	  = datetime.now().strftime('%Y-%m-%d')
		date1     = datetime.now() - timedelta(days=365) #120 day
		date2     = datetime.now() - timedelta(days=60) #60 day
		if 	user_type == 'client':
			vm 		= models.Client.objects.filter(id=cl_id)[0]
			vm 		= vm.id
			cl 		= models.Client.objects.filter(id=cl_id).first()
			client  = cl.client_name
			cursor  = connection.cursor()
			query   = "SELECT sh.ship_name,cl.id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,vm.vm_name,vg.total_bench,ir.laden_leg_distance,ir.voyage_id from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id WHERE cl.id='"+str(vm)+"' and vg.pv_complete_date>='"+str(date1)+"' and vg.pv_complete_date<='"+str(date)+"' AND (vg.cancel_voyage is null) order by vg.id,ir.id"

		if 	user_type == 'ship':
			vm 		= models.Ship.objects.filter(id=shp_id)[0]
			vm 		= vm.id
			cursor  = connection.cursor()
			query   = "SELECT sh.ship_name,cl.id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,vm.vm_name,vg.total_bench,ir.laden_leg_distance,ir.voyage_id from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id WHERE sh.id='"+str(vm)+"' and vg.pv_complete_date>='"+str(date1)+"' and vg.pv_complete_date<='"+str(date)+"' AND (vg.cancel_voyage is null) order by vg.id,ir.id"

		if user_type == 'voyage_manager':
			vm 		= models.Voyage_Manager.objects.filter(id=vm_id)[0]
			vm 		= vm.id
			vname	= models.Voyage_Manager.objects.filter(id=vm_id).first()
			client  = vname.vm_name
			cursor  = connection.cursor()
			query   = "SELECT sh.ship_name,cl.id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,vm.vm_name,vg.total_bench,ir.laden_leg_distance,ir.voyage_id from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id WHERE vm.id='"+str(vm)+"' and vg.pv_complete_date>='"+str(date1)+"' and vg.pv_complete_date<='"+str(date)+"' AND (vg.cancel_voyage is null) order by vg.id,ir.id"

		if user_type == 'pool':
			cl_ls   = models.Ship.objects.filter(pool_id=pool_id).first()
			vm 		= cl_ls.pool.id
			client  = cl_ls.pool.pool_name
			cursor  = connection.cursor()
			query   = "SELECT sh.ship_name,cl.id,cl.client_name,vg.total_grades,vg.voyage_no,cg.cargo_grade_name,ir.loading_port,ir.etd_load_port,ir.discharging_port,ir.etd_discharge_port,ir.blue_date,ir.quantity,ir.load_temp,ir.trans_temp,ir.discharge_temp,vg.id,ir.cargo_grade_no,vm.vm_name,vg.total_bench,ir.laden_leg_distance,ir.voyage_id from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id WHERE sh.pool_id='"+str(vm)+"' and vg.pv_complete_date>='"+str(date1)+"' and vg.pv_complete_date<='"+str(date)+"' AND (vg.cancel_voyage is null) order by vg.id,ir.id"

		cursor.execute(query)
		filters	= cursor.fetchall()
		filter_complete =[]
		s_no = 1
		for v in filters:
			if v[12]:
				load_temp = v[12]
			else:
				load_temp = 0
			if v[13]:
				trans_temp = v[13]
			else:
				trans_temp = 0
			if v[14]:
				disch_temp = v[14]
			else:
				disch_temp = 0
			filter_complete.append({
				'ship_name'     : v[0],
				'voy_no'        : v[4],
				'grade_name'    : v[5],
				'load_port'     : v[6],
				'etd_load_date'	: v[7],
				'disch_port'    : v[8],
				'disch_date' 	: v[9],
				'load_temp'     : load_temp,
				'trans_temp'    : trans_temp,
				'disch_temp'    : disch_temp,
				'vm'		    : v[17],
				'url'		    : "/champ/view_hla/?voy_id="+ str(v[20]),
				's_no'		    : s_no,
				'log'  			: client,
				})
			s_no+=1
		context={
			'filter_complete' : filter_complete,
		}

		return render_to_response('champ/data_display/filter.html',context)
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')

# def list(request):
# 	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
# 		client_list = models.Client.objects.all()
# 		if request.method == 'POST':
# 			form = DocumentForm(request.POST, request.FILES)
# 			if form.is_valid():
# 				newdoc 		 = models.uploader()
# 				newdoc.ship  = request.POST['ship_list']
# 				newdoc.types = request.POST['plan_list']
# 				newdoc.save()
# 				newdoc.docQ88 = request.FILES['docfile']
# 				newdoc.upload_date = request.POST['upload_date']
# 				chk_date = request.POST['upload_date']
# 				chk_ship = request.POST['ship_list']
# 				chk_type = request.POST['plan_list']
# 				chk_month=str(chk_date)
# 				chk_year = chk_date[0:4]
# 				chk_month=chk_date[5:7]

# 				if chk_type=="QR":
# 					chk_already = models.uploader.objects.filter(ship=chk_ship,types=chk_type,upload_date__month=chk_month).count()
# 					if chk_already>0:
# 						check_path = models.uploader.objects.filter(ship=chk_ship,types=chk_type,upload_date__month=chk_month).first()
# 						filename = str(check_path.docQ88)
# 					#	os.remove(filename)
# 						#del_e = models.uploader.objects.filter(ship=chk_ship,types=chk_type,upload_date=chk_date)
# 					#	del_e.delete()
# 						#print 'delete'
# 					newdoc.save()
# 				if chk_type=="AR":
# 					#chk_already = models.uploader.objects.filter(ship=chk_ship,types=chk_type,upload_date__year=chk_year).count()
# 					#if chk_already>0:
# 					check_path = models.uploader.objects.filter(ship=chk_ship,types=chk_type).first()
# 					filename = str(check_path.docQ88)
# 					#	os.remove(filename)
# 						#del_e = models.uploader.objects.filter(ship=chk_ship,types=chk_type,upload_date=chk_date)
# 					#	del_e.delete()
# 						#print 'delete'
# 					newdoc.save()
# 				return HttpResponseRedirect(reverse('list'))
# 		else:
# 			form = DocumentForm()
# 			documents = models.uploader.objects.all()
# 			return render_to_response('data_display/list.html',{'documents': documents, 'form': form,'client_list':client_list},context_instance=RequestContext(request))
# 	elif request.user.is_authenticated():
# 		return HttpResponseRedirect('/hb/current_voyage')
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

def list(request):
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		client_list = models.Client.objects.all()
		if request.method == 'POST':
			form = DocumentForm(request.POST, request.FILES)
			if form.is_valid():
				client 				= request.POST['ship_list']
				types  				= request.POST['plan_list']
				doc_file 	   		= request.FILES['docfile']
				check_upload 		= models.annual_uploader.objects.filter(client_id=client,types=types).count()
				if check_upload>0:
					doc = models.annual_uploader.objects.filter(client_id=client,types=types).first()
				else:
					doc	= models.annual_uploader()
				doc.docQ88 			= doc_file
				doc.types  			= types
				doc.client_id  		= client
				doc.upload_date 	= request.POST['upload_date']
				doc.save()
				return HttpResponseRedirect(reverse('list'))
		else:
			form = DocumentForm()
			documents = models.uploader.objects.all()
			return render_to_response('champ/data_display/list.html',{'documents': documents, 'form': form,'client_list':client_list},context_instance=RequestContext(request))
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')


def report(ship):
	import pprint
	report_dict={}
	report_dict['quarterly']=[]
	report_dict['annually']=[]
	qr = 0
	ar = 0
	qr_url = ''
	ar_url = ''
	date = None
	report_details  = models.annual_uploader.objects.filter(client_id=ship).order_by('upload_date')
	for rd in report_details:
		pprint.pprint(rd)
		static_folder = str(rd.docQ88).split("/documents/")
		pdf 		  = static_folder[1]
		url 		  = "/static/documents/"+str(pdf)
		if rd.upload_date:
			if rd.types=="QR":
				date1 = rd.upload_date
				chk = date1.strftime('%m')
				if chk>='01' and chk<='03':
					qr = "Q1"
				if chk>='04' and chk<='06':
					qr = "Q2"
				if chk>='07' and chk<='10':
					qr = "Q3"
				if rd.upload_date:
					date = rd.upload_date

				report_dict['quarterly'].append({
					'types'  : rd.types,
					'QR_URL' : pdf,
					'ship'	 : rd.client_id,
					'qr'	 : qr,
					'date'   : date,
					})

		if rd.upload_date:
			if rd.types=="AR":
				date1 = rd.upload_date
				chk = date1.strftime('%m')
				if chk=='12':
					year = date1.strftime('%Y')
					ar   = year
					if str(rd.docQ88):
						ar_url = str(rd.docQ88)
					else:
						ar_url = ''
					if rd.upload_date:
						date = rd.upload_date
				report_dict['annually'].append({
					'types'  : rd.types,
					'ship'	 : rd.client_id,
					'ar' 	 : ar,
					'AR_URL' : pdf,
					'date'   : date,
					})

	#pprint.pprint(report_dict)
	return report_dict

def View_Report(request):
	if request.user.is_authenticated():
		user 	  = models.Users.objects.filter(user=request.user).first()
		user_type = user.user_type
		user_ID   = user.user_id
		vm_id     = user.voyage_manager_id
		shp_id    = user.ship_id
		cl_id     = user.client_id
		pool_id   = user.pool_id
		qr 	  	  = 0
		ar    	  = 0
		report_dict ={}

		if 	user_type == 'client':
			client_details	= models.Client.objects.filter(id=cl_id).first()
 			vm 				= client_details.id
 			ship    		= cl_id
 			pool 			= cl_id
 			report_dict=report(ship)

 		if user_type == 'voyage_manager':
 			vm_details		= models.Voyage_Manager.objects.filter(id=vm_id).first()
 			vm 				= vm_details.id
 			ship    		= vm_id
 			vm_details  	= models.Voyage_Manager.objects.filter(id=vm_id).first()
 			cl_idd  		= vm_details.client.id
 			pool 			= cl_idd
 			report_dict=report(ship)

 		if 	user_type == 'ship':
 		 	ship_details 	= models.Ship.objects.filter(id=shp_id).frist()
 		 	vm 				= ship_details.id
 		 	ship    		= shp_id
 		 	report_dict=report(ship)

		if 	user_type == 'pool':
			client_details 	= models.Ship.objects.filter(pool_id=pool_id).first()
			poolID  		= client_details.pool.id
 		 	pool 			= poolID
 		 	report_dict=report(pool)

 		context={
 		'report_dict' : report_dict,
 		'pool'        : pool,
 		}
		return render_to_response('champ/data_display/View_Report.html',context)
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')

def login(request):

	return render_to_response("champ/data_display/login/login.html",{})


def login_user(request):
	if request.method == 'POST':
		username 	= json.loads(request.POST['user_name'])
		password 	= json.loads(request.POST['password'])
		user 		= authenticate(username = username, password = password)

		if user:
			print "usr hein"
			if user.is_active:
				login(request, user)
				print "is is_active"
				return HttpResponse(json.dumps('loggedin'))
				# return HttpResponse("here")

			else:
				return HttpResponse(json.dumps("account disabled"))

		else:
			return HttpResponse(json.dumps("invalid"))

	else:
		if request.user.is_authenticated():
			return HttpResponseRedirect('/champ/current_voyage')
		return render_to_response('champ/data_display/auth.html',  RequestContext(request, {}))


def user_logout(request):
	logout(request)
	return HttpResponseRedirect('/champ/user_login')

def usertype_selecthandler(request):

	# if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
	if True:
		data=json.loads(request.GET['client_type'])

		if data=='1':
			list2=list(models.Client.objects.values_list('id','client_name').all())
		elif data=='2':
			list2=list(models.Pool.objects.values_list('id','pool_name').all())
		elif data=='3':
			list2=list(models.Voyage_Manager.objects.values_list('id','name').all())
		elif data=='4':
			list2=list(models.Ship.objects.values_list('id','ship_name').all())
		elif data=='5':
			list2=list(models.Charterer.objects.values_list('id','charterer_name').all())
		elif data=='6':
			list2=list(models.Receiver.objects.values_list('id','receiver_name').all())
		resp_data={}
		resp_data['list']=list2
		resp_data['type']=data
		list2=json.dumps(resp_data)
		return HttpResponse(list2)
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')

def PV_View(request):
	if request.user.is_authenticated():
		ship_list     = models.Ship.objects.all()
		curr_user_all = models.Users.objects.filter(user = request.user)[0]
		curr_user     = curr_user_all.user_type
		x = 1
		voy_id 		  = request.GET['voy_id']

		if x==1:
			if curr_user == 'admin':
				ship_list = models.Ship.objects.all()
				vm = ''

			elif curr_user == 'ship':
				shp_id  = curr_user_all.client_id
				ship 	= models.Ship.objects.filter(id=shp_id)[0]
				vm 		= ship.ship_name


				ship_list = [ models.Users.objects.filter(user = request.user)[0].ship ]
				voyage    = models.Voyage.objects.filter(ship = ship_list,id=voy_id)
				if not voyage:
					return HttpResponseRedirect("/champ/current_voyage")

			elif curr_user == 'client':
				cl_id     = curr_user_all.client_id
				cl_det	  = models.Client.objects.filter(id=cl_id)[0]
				vm 		  = cl_det.client_name
				client    = models.Users.objects.filter(user = request.user)[0].client
				pools     = models.Pool.objects.filter(client = client)
				ship_list = models.Ship.objects.filter(pool = pools)
				voyage    = models.Voyage.objects.filter(ship = ship_list,id=voy_id)
				if not voyage:
					return HttpResponseRedirect("/champ/current_voyage")

			elif curr_user == 'voyage_manager':
				vm_id   = curr_user_all.voyage_manager_id
				vm_det	= models.Voyage_Manager.objects.filter(id=vm_id)[0]
				vm		= vm_det.vm_name

				ship_list=models.Ship.objects.all()
				voyage_manager = models.Users.objects.filter(user = request.user)[0].voyage_manager
				voyages        = models.Voyage.objects.filter(voyage_manager = voyage_manager,ship_id=ship_list,id=voy_id)
				if not voyages:
					return HttpResponseRedirect("/champ/current_voyage")

			elif curr_user == 'pool':
				vm_id   = curr_user_all.pool_id
				vm_det	= models.Pool.objects.filter(id=vm_id)[0]
				vm		= vm_det.pool_name

				ship_list  = models.Ship.objects.all()
				pool 	   = models.Users.objects.filter(user = request.user)[0].pool
				voyages    = models.Voyage.objects.filter(ship__pool_id = pool,ship_id=ship_list,id=voy_id)

				if not voyages:
					return HttpResponseRedirect("/champ/current_voyage")

				ship_list = []
				for voyage in voyages:
					if voyage.ship in ship_list:
						pass
					else:
						ship_list.append(voyage.ship)
			else:
				pass

			chk = models.CargoHeatingPlan.objects.filter(voyage_id=voy_id).count()
			if chk==0:
				return HttpResponseRedirect('/champ/current_voyage')

			voy_id      = request.GET['voy_id']
			voyage 		= models.Voyage.objects.filter(id = request.GET['voy_id'])[0]
			cursor      = connection.cursor()
			Query_CHP		=	"SELECT max(chp_end_date) as end_date from hb_initialreport where voyage_id='"+voy_id+"'"
			cursor.execute(Query_CHP)
			end_date 		=	cursor.fetchone()[0]
			end_date        =	end_date

			Query 			=	"SELECT max(update_date) as update_date from hb_cargoheatingplan where voyage_id='"+voy_id+"' and date<='"+str(end_date)+"'"
			cursor.execute(Query)
			latest_date 	=	cursor.fetchone()[0]
			#pass the latest date of CHP_Plan
			Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voy_id)+"' and date<='"+str(end_date)+"' and update_date='"+str(latest_date)+"' group by cargo_id"
			try:
			    cursor.execute(Qry_Dnt)
			except:
			    pass
			focs = cursor.fetchall()
			foc  		= focs[0][0]
			if foc:
			    foc = foc
			else:
			    foc = 0.0

			Qry_Dt   	= "SELECT sum(boiler_cargo_heating_foc) FROM hb_dht_head where voyage_id='"+str(voy_id)+"'"
			cursor      = connection.cursor()
			cursor.execute(Qry_Dt)
			total_fo	= cursor.fetchall()
			actual_fo	= total_fo[0][0]

			#for displaying from EEOI and PV report
			Qry_PV      = "SELECT ir.etd_load_port,ir.etd_discharge_port,ee.mtday_actual,ee.actual_to_maintain,ee.bench_to_raise,ir.trans_temp,ir.quantity,ir.load_temp,ir.discharge_temp,ir.cargo_grade_id from hb_initialreport ir,hb_eeoi ee where ee.voyage_id='"+str(voy_id)+"' and (ee.voyage_id=ir.voyage_id) and (ir.id=ee.cargo_id) group by ir.cargo_grade_no"
			cursor      = connection.cursor()
			cursor.execute(Qry_PV)
			pv_report	= cursor.fetchall()
			pv_data  = []
			qty_sum = 0
			act_main_sum = 0
			to_raise_sum = 0
			act_total_sum = 0


			for va in pv_report:
				gr = va[9]

				qyt = "SELECT cargo_grade_name FROM hb_cargo_grade WHERE id='"+str(gr)+"'"
				cursor      = connection.cursor()
				cursor.execute(qyt)
				cargo	= cursor.fetchall()
				grade_name = cargo[0][0]
				qty_sum = qty_sum+va[6]
				try:
				    act_main_sum = act_main_sum+va[3]
				    to_raise_sum = to_raise_sum+va[4]
				    act_total_sum = act_total_sum+(va[3]+va[4])
				except:
				    pass


				if va[1] and va[0]:
					days = ((va[1]-va[0]) + timedelta(days = 1)).days
				else:
					days=0

				try:
				    sum_actual_total = (va[3]+va[4])
				except:
				    sum_actual_total = 0





				pv_data.append({
					'load_port'		 : va[0],
					'disch_port'  	 : va[1],
					'mtday'			 : va[2],
					'act_main' 		 : va[3],
					'bench_raise' 	 : va[4],
					'trans_temp'	 : va[5],
					'quantity' 		 : va[6],
					'load_temp' 	 : va[7],
					'discharge_temp' : va[8],
					'grade_name'	 : grade_name,
					'days' 			 : days,
					'actual_total'   : sum_actual_total,
					})


            #Calculation for PV and DHT
			# Query_CHP		=	"SELECT max(chp_end_date) as end_date from hb_initialreport where voyage_id='"+voy_id+"'"
			# cursor.execute(Query_CHP)
			# end_date 		=	cursor.fetchone()[0]
			# end_date        =	end_date
			# Query 			=	"SELECT max(update_date) as update_date from hb_cargoheatingplan where voyage_id='"+voy_id+"'"
			# cursor.execute(Query)
			# latest_date 	=	cursor.fetchone()[0]
			chp_date     = models.InitialReport.objects.filter(voyage = voy_id).order_by('-chp_end_date')[0]
			chp_end_date = str(chp_date.chp_end_date)[0:20]
			latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voy_id,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
			latest_date  = latest_date.update_date
			chpt         = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date,update_date=latest_date).order_by('date', 'cargo_id')
			counter 	= -1
			total_foc 	= 0
			for cht in chpt:
				if cht.foc is None:
					cht.foc=0
				total_foc += cht.foc
				counter += 1



			#pass the latest date of CHP_Plan
			Qry_Dnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voy_id)+"' and date<='"+str(end_date)+"'   group by cargo_id"
			try:
			    cursor.execute(Qry_Dnt)
			except:
			    pass
			focs = cursor.fetchall()
			#sum of quantity
			Qry_Cnt			=	"SELECT sum(quantity) as quantity from hb_initialreport where voyage_id='"+str(voy_id)+"'"
			cursor.execute(Qry_Cnt)
			qty = cursor.fetchone()[0]

			#sum of total grade wise FOC from hb_cargoheatingplan
			Qry_Pnt			=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voy_id)+"'  and date<='"+str(end_date)+"' and update_date='"+str(latest_date)+"'"
			try:
			    cursor.execute(Qry_Pnt)
			except:
			    pass
			total_foc 		=	cursor.fetchone()[0]

			Qry_additional	=	"SELECT sum(foc) as foc from hb_cargoheatingplan where voyage_id='"+str(voy_id)+"'  and date>'"+str(end_date)+"'"
			try:
			    cursor.execute(Qry_additional)
			except:
			    pass
			additiona_foc	=	cursor.fetchone()[0]
			if additiona_foc:
			    additiona_foc = additiona_foc
			else:
			    additiona_foc = 0.0

			pi_details = models.eeoi.objects.filter(voyage_id=voy_id).first()
			pi = pi_details.total_pi
			if pi:
			    pi = pi
			else:
			    pi = 0.0

			sum_of_total_bench = pi_details.total_bench_total
			eeoi_details= models.eeoi.objects.filter(voyage_id=voy_id)
			voyage_details= models.Voyage.objects.filter(id=voy_id).first()
			total_bench=voyage_details.total_bench

			c=0
			v=0
			dc=0
			cal=0
			for x in eeoi_details:
				ir_details = models.InitialReport.objects.filter(voyage_id=x.voyage_id,id=x.cargo_id).first()
				if x.no_of_day:
					v+=1
				if x.no_of_day:
					no_day=x.no_of_day
					cal_bench = x.no_of_day*ir_details.actual_benchmark
					cal+=cal_bench
				else:
					no_day=0
				c +=no_day
				dc +=x.bench_to_raise
			get_bench_to_raise = dc
			get_bench_maintain = cal
			bw_engage = get_bench_maintain+get_bench_to_raise


			bw_engagement = bw_engage#(c/v)*total_bench + get_bench_to_raise
			saving_basis  = (bw_engagement-actual_fo)
			total_projected_fo_consumption = total_foc + additiona_foc
			remark_pv = voyage_details.remark_for_pv
			if remark_pv:
				remark_pv = remark_pv
			else:
				remark_pv = None


			Qry_Lst			=	"SELECT SUM(ch_FO) as sum_ch_FO, SUM(ch_MGO) as sum_ch_MGO, SUM(ch_LSFO) as sum_ch_LSFO, SUM(ch_LSMGO) as sum_ch_LSMGO from hb_dht_head where voyage_id='"+str(voy_id)+"'"

			cursor.execute(Qry_Lst)
			sum_ch_FO 		=	cursor.fetchall()
			fo    			=   sum_ch_FO[0][0]
			mgo   			=   sum_ch_FO[0][1]
			lsfo  			=   sum_ch_FO[0][2]
			lsmgo 			=   sum_ch_FO[0][3]


			if fo:
				fo=fo
			else:
				fo=0
			if mgo:
				mgo=mgo
			else:
				mgo=0
			if lsfo:
				lsfo=lsfo
			else:
				lsfo=0
			if lsmgo:
				lsmgo=lsmgo
			else:
				lsmgo=0


			act_fo=fo+mgo+lsfo+lsmgo
			#print '__________________FOC',foc

			##for getting Act_FO from DHT's consumption (FO,LSFO,LSMGO,MGO)
			##for getting Total_FOC from Current CHP's FO


			if act_fo!=0:
				try:
					chp_fo  = (total_foc+additiona_foc)*(fo/act_fo)
					#print '========CHP FO',chp_fo
				except:
					chp_fo = 0
				try:
					chp_mgo = (total_foc+additiona_foc)*(mgo/act_fo)
					#print '========CHP MGO',chp_mgo
				except:
					chp_mgo = 0
				try:
					chp_lsfo = (total_foc+additiona_foc)*(lsfo/act_fo)
					#print '========CHP LSFO',chp_lsfo
				except:
					chp_lsfo = 0
				try:
					chp_lsmgo = (total_foc+additiona_foc)*(lsmgo/act_fo)
					#print '========CHP LSMGO',chp_lsmgo
				except:
					chp_lsmgo = 0
					chp_fo = proj_fo_with_addtional


			else:
				chp_fo=(additiona_foc+total_foc)
				chp_mgo=0
				chp_lsfo=0
				chp_lsmgo=0
				total_focs = (additiona_foc+total_foc)



			try:
				total_focs = (chp_fo+chp_mgo+chp_lsfo+chp_lsmgo)
				#print '________',total_focs
			except:
				#total_focs = 0
				total_focs = proj_fo_with_addtional

			IR = models.InitialReport.objects.filter(voyage = voyage).order_by('cargo_grade_no')
			grades_IR = []
			print '------------------------------',IR
			for ir in IR:
				if ir.default_etd_load_port:
					default_load_port = ir.default_etd_load_port
				else:
					default_load_port = ir.etd_load_port

				grades_IR.append({
					'cargo_grade_no' 	 : ir.cargo_grade_no,
					'cargo_grade_name' 	 : ir.cargo_grade.cargo_grade_name,
					'etd_load_port' 	 : ir.etd_load_port,
					'etd_discharge_port' : ir.etd_discharge_port,
					'loading_port'		 : ir.loading_port,
					'discharging_port'	 : ir.discharging_port,
					'etd_load_port'      : ir.etd_load_port,
					})
				context={
				'grades_IR'	             : grades_IR,
				'pv_data'                : pv_data,
				'ship_name'              : voyage.ship.ship_name,
				'client'  	             : voyage.ship.pool.client.client_name,
				'voyage_no'              : voyage.voyage_no,
				'foc'                    : total_foc,
				'actual_fo'	             : actual_fo,
				'proj_fo_with_addtional' : (additiona_foc+total_foc),
				'chp_fo'	             : chp_fo,
				'chp_mgo'	             : chp_mgo,
				'chp_lsfo'	             : chp_lsfo,
				'chp_lsmgo'	             : chp_lsmgo,
				'total_focs'             : total_focs,
				'pi'                     : pi,
				'qty_sum'                : qty_sum,
				'act_main_sum'           : act_main_sum,
                'to_raise_sum'           : to_raise_sum,
                'act_total_sum'          : act_total_sum,
                'fo'					 : fo,
				'mgo'					 : mgo,
				'lsfo'					 : lsfo,
				'lsmgo'					 : lsmgo,
				'act_fo'				 : act_fo,
				'vm' 					 : vm,
				'sum_of_total_bench' 	 : sum_of_total_bench,
				'saving_basis'			 : saving_basis,
				'bw_engagement'			 : bw_engagement,
				'total_projected_fo_consumption' : total_projected_fo_consumption,
				'remark_pv'				 : remark_pv,

				}
			return render_to_response('champ/data_display/PV_View.html',context)
		else:
			return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')


def backup(request):
    if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		user=models.Users.objects.filter(user=request.user)[0]
		user_type=user.user_type
		if user_type == 'admin':
		    DB_HOST = 'bossbwtw.mysql.pythonanywhere-services.com'
        	DB_USER = 'bossbwtw'
        	DB_USER_PASSWORD = 'boss@123'
        	DB_NAME = 'bossbwtw$heating_db'
        	BACKUP_PATH = '/home/bossbwtw/'
        	DATETIME = time.strftime('%m%d%Y-%H%M%S')

        	TODAYBACKUPPATH = BACKUP_PATH + DATETIME
        	if not os.path.exists('/home/bossbwtw/chm/hb/static/champ_static/dBase'):
        		print "yaha"
        		os.makedirs('/home/bossbwtw/chm/hb/static/champ_static/dBase')
            # Code for checking if you want to take single database backup or assinged multiple backups in DB_NAME.
        	print "checking for databases names file."
        	if os.path.exists(DB_NAME):
        	    file1 = open(DB_NAME)
        	    multi = 1
        	    print "Databases file found..."
        	    print "Starting backup of all dbs listed in file " + DB_NAME
        	else:
        	    print "Databases file not found..."
        	    print "Starting backup of database " + DB_NAME
        	    multi = 0

        	# Starting actual database backup process.
        	if multi:
        		in_file = open(DB_NAME,"r")
        		flength = len(in_file.readlines())
        		in_file.close()
        		p = 1
        		dbfile = open(DB_NAME,"r")

        		while p <= flength:
        			db = dbfile.readline()   # reading database name from file
        			db = db[:-1]         # deletes extra line
        			dumpcmd = "mysqldump -h bossbwtw.mysql.pythonanywhere-services.com -u " + DB_USER + " -p" + DB_USER_PASSWORD + " '" + db + "' > /home/bossbwtw/chm/hb/static/champ_static/dBase/heating_db.sql"
        			os.system(dumpcmd)
        			p = p + 1
        		dbfile.close()
        	else:
        		db = DB_NAME
        		dumpcmd = "mysqldump -h bossbwtw.mysql.pythonanywhere-services.com -u " + DB_USER + " -p" + DB_USER_PASSWORD + " '" + db + "' > /home/bossbwtw/chm/hb/static/champ_static/dBase/heating_db.sql"
                os.system(dumpcmd)
                #return HttpResponse(json.dumps("done"))
                return render_to_response('champ/data_display/view_admin.html')
    else:
		return HttpResponseRedirect('/champ/user_login')



def dwnld(request):
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		user=models.Users.objects.filter(user=request.user)[0]
		user_type=user.user_type
		if user_type == 'admin':
			import os, tempfile, zipfile
			from django.core.servers.basehttp import FileWrapper
			from django.conf import settings
			import mimetypes
			filename     = "/home/bossbwtw/chm/hb/static/champ_static/dBase/heating_db.sql" # Select your file here.
			download_name ="heating_db.sql"
			wrapper      = FileWrapper(open(filename))
			content_type = mimetypes.guess_type(filename)[0]
			response     = HttpResponse(wrapper,content_type=content_type)
			response['Content-Length']      = os.path.getsize(filename)
			response['Content-Disposition'] = "attachment; filename=%s"%download_name
			return response
		else:
			return HttpResponseRedirect('/champ/user_login')
	else:
		return HttpResponseRedirect('/champ/user_login')

def view_admin(request):
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		user=models.Users.objects.filter(user=request.user)[0]
		user_type=user.user_type
		if user_type == 'admin':
			print 'admin k liye hai'
			return render_to_response('champ/data_display/view_admin.html')
		else:
			return HttpResponseRedirect('/champ/user_login')
	else:
		return HttpResponseRedirect('/champ/user_login')

# def old_chp_delete(request):
# 	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
# 		date11  = datetime.now() - timedelta(days=120)
# 		date1   = date11.strftime('%Y-%m-%d')
# 		cursor  = connection.cursor()
# 		query  	= "SELECT vg.id,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_uploader up on ee.voyage_id=up.voyage_id WHERE vg.pv_complete_date<'"+str(date1)+"' GROUP BY vg.id order by ir.eta_discharge_port DESC"
# 		cursor.execute(query)
# 		completed_voyages	= cursor.fetchall()
# 		for x in completed_voyages:
# 			voyage_id = x[0]
# 			if x[2]:
# 				filename = x[2]
# 				os.remove(filename)
# 			dele_e = models.uploader.objects.filter(voyage_id=voyage_id)
# 			dele_e.delete()
# 		return HttpResponse(json.dumps(query))
# 	elif request.user.is_authenticated():
# 		return HttpResponseRedirect('/hb/current_voyage')
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

# def old_chp_delete(request):
# 	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
# 		date11  = datetime.now() - timedelta(days=120)
# 		date1   = date11.strftime('%Y-%m-%d')
# 		cursor  = connection.cursor()
# 		query  	= "SELECT vg.id,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_uploader up on ee.voyage_id=up.voyage_id WHERE vg.pv_complete_date<'"+str(date1)+"' and up.docQ88<>'' and up.types=0 GROUP BY vg.id order by ir.eta_discharge_port DESC"

# 		cursor.execute(query)
# 		completed_voyages	= cursor.fetchall()
# 		delete_chp  = []
# 		st 			= 1
# 		for x in completed_voyages:
# 			voyage_id = x[0]
# 			chp= models.Voyage.objects.filter(id=voyage_id).first()
# 			try:
# 				url = "/static/documents/"+str(x[2])[-44:]
# 				pdf = str(x[2])[-44:]
# 				doc = x[2]
# 			except:
# 				doc = ''
# 				pdf = ''
# 				url = ''
# 			delete_chp.append({
# 				'ship_name' : chp.ship.ship_name,
# 				'voyage_no' : chp.voyage_no,
# 				'pv_date'   : str(x[1]),
# 				's_no' 		: st,
# 				'doc'  		: doc,
# 				'pdf' 		: pdf,
# 				'url' 		: url
# 				})
# 			st+=1

# 		return HttpResponse(json.dumps(delete_chp))
# 	elif request.user.is_authenticated():
# 		return HttpResponseRedirect('/hb/current_voyage')
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

def view_feedback(request):
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		user=models.Users.objects.filter(user=request.user)[0]
		user_type=user.user_type
		if user_type == 'admin':
			vfd = models.Feedback.objects.all()
			feed = []
			s_no = 1
			for f in vfd:
				feed.append({
					'name'   : f.name,
					'mail'   : f.email,
					'detail' : f.detail,
					'e_date' : f.e_date,
					's_no'   : s_no,
					})
				s_no+=1
				context={
				'feed' : feed
				}

			return render_to_response('champ/data_display/view_feedback.html',context)
		else:
		    return HttpResponseRedirect('/champ/user_login')
	else:
		return HttpResponseRedirect('/champ/user_login')

def insert_route_weather(request):
	if request.user.is_authenticated():
		voyage 		 = request.GET['voy_id']
		chp_date     = models.InitialReport.objects.filter(voyage = voyage).order_by('-chp_end_date')[0]
		chp_end_date = str(chp_date.chp_end_date)[0:20]
		latest_date  = models.CargoHeatingPlan.objects.filter(voyage = voyage,date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
		latest_date  = latest_date.update_date
		max_date 	 = models.route_weather.objects.filter(voyage_id=voyage).order_by('-date').first()
		min_date 	 = models.route_weather.objects.filter(voyage_id=voyage).order_by('date').first()
		date_max 	 = max_date.date.date()
		date_min 	 = min_date.date.date()
		max_chp_date = models.CargoHeatingPlan.objects.filter(voyage = voyage,update_date__gte=latest_date).exclude(total_foc=None).order_by('-date', 'cargo_id').first()
		if max_chp_date.date==date_max:
			print '_____Equal'
		else:
			check_date 	= models.route_weather.objects.filter(voyage_id=voyage,date=max_chp_date.date).count()
			if check_date>0:
				insert_weather = models.route_weather.objects.filter(voyage_id=voyage,date=max_chp_date.date).first()
			else:
				insert_weather = models.route_weather()
			sea_air_temp 	 		  = models.route_weather.objects.filter(voyage_id=voyage).exclude(sea_temp=None).exclude(wind_force=None).exclude(air_temp=None).exclude(air_temp=None).exclude(wind_dir=None).exclude(lat=None).exclude(lon=None).order_by('-date').first()
			insert_weather.date 	  = max_chp_date.date
			insert_weather.voyage_id  = request.GET['voy_id']
			insert_weather.sea_temp   = sea_air_temp.sea_temp
			insert_weather.air_temp   = sea_air_temp.air_temp
			insert_weather.wind_force = sea_air_temp.wind_force
			insert_weather.wind_dir   = sea_air_temp.wind_dir
			insert_weather.lat 		  = sea_air_temp.lat
			insert_weather.lon 		  = sea_air_temp.lon
			insert_weather.save()
		return HttpResponse(json.dumps('done'))
	else:
		return HttpResponseRedirect('/champ/user_login')