from django.shortcuts import render
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
import decimal
# from datetime import datetime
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
from hb import validate_foc as vf
from hb import daily_benchmark

from openpyxl.drawing.image import Image
from openpyxl.styles import colors
from openpyxl.styles import Font, Color
from openpyxl.styles import colors
import numpy as np
import pdfkit
import webbrowser
#####################################################################################
from hb import check_user_type

warnings.filterwarnings("ignore")

def client_mail_for_asr(request):
	if check_user_type.check_valid(request.user):
		client_list = models.Client.objects.all()
		return render_to_response("data_display/client_mail_for_asr.html",{ 'client_list' : client_list })
	else:
		return HttpResponseRedirect('/hb/user_login')

def create_mail_for_asr(request):
	if check_user_type.check_valid(request.user):
		client_id   = json.loads(request.GET['id'])
		today       = datetime.now().date()
		query 	    = "SELECT sh.ship_name,cl.id as client_id,cl.client_name,ir.etb_load_port,ir.eta_discharge_port,ir.blue_date,ir.etd_load_port,ir.discharge_temp,ir.current_temp_actual,ir.current_temp_proj,vg.foc_total_actual,vg.foc_total_proj,cg.cargo_grade_name,ir.loading_port as load_port,ir.discharging_port as discharge_port,vg.voyage_no,vg.total_grades,vm.vm_name, ir.etd_discharge_port,cg.cargo_grade_name,ir.voyage_id,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.id,vg.con_cal,vg.remark_for_asr,ir.load_temp,ir.trans_temp,ir.pour_point,ir.cloud_point,ir.melting_point from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id  join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id where (vg.cancel_voyage is null) and vg.pv_complete_date is null and pl.client_id = '%s'" %  client_id
		if 'ship_id' in request.GET:
			ship_id=request.GET['ship_id']
			query 	= "SELECT sh.ship_name,cl.id as client_id,cl.client_name,ir.etb_load_port,ir.eta_discharge_port,ir.blue_date,ir.etd_load_port,ir.discharge_temp,ir.current_temp_actual,ir.current_temp_proj,vg.foc_total_actual,vg.foc_total_proj,cg.cargo_grade_name,ir.loading_port as load_port,ir.discharging_port as discharge_port,vg.voyage_no,vg.total_grades,vm.vm_name, ir.etd_discharge_port,cg.cargo_grade_name,ir.voyage_id,vg.dht_update_date,vg.chp_update_date,vg.remark,vg.id,vg.con_cal,vg.remark_for_asr,ir.load_temp,ir.trans_temp,ir.pour_point,ir.cloud_point,ir.melting_point from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id  join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id where (vg.cancel_voyage is null) and vg.pv_complete_date is null and sh.id = '%s'" %  ship_id
		cursor      = connection.cursor()
		cursor.execute(query)
		rows    	= cursor.fetchall()
		voyages 	= []
		voyage_data = []

		x    = 0
		s_no = 1
		for row in rows:
			if row[0] not in voyages:
				voyages.append(str(row[0]))
				voyage_data.append({})
				voyage_data[x]['ship_name'] = row[0]
				try:
					voyage_data[x]['manager_name'] = row[17]
				except:
					voyage_data[x]['manager_name'] = ''
				voyage_data[x]['voyage_no']    = row[15]
				voyage_data[x]['total_grades'] = row[16]
				voyage_data[x]['voyage_id']    = row[20]
				if row[26]:
					voyage_data[x]['remark_for_asr'] = row[26]
				else:
					voyage_data[x]['remark_for_asr'] = ''

				voyage_data[x]['client_name']     = row[2]
				voyage_data[x]['dht_update_date'] = str(row[21])
				voyage_data[x]['chp_update_date'] = str(row[22])

				try:
					chp_date     = models.InitialReport.objects.filter(voyage = row[20]).order_by('-chp_end_date')[0]
					chp_end_date = str(chp_date.chp_end_date)[0:20]
					latest_date  = models.CargoHeatingPlan.objects.filter(voyage = row[20],date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
					latest_date  = latest_date.update_date
					query_hrs   	= "SELECT heating_hours,update_date,voyage_id from hb_cargoheatingplan where voyage_id='"+str(row[20])+"' and update_date='"+str(latest_date)+"' group by date;"
					cursor 	  		= connection.cursor()
					cursor.execute(query_hrs)
					heating_details	= cursor.fetchall()
					hr=0
					for h in heating_details:
						hr+=h[0]

					try:
						voyage_data[x]['heating_hours'] = round(hr,1)
					except:
						voyage_data[x]['heating_hours'] = 0
				except:
					voyage_data[x]['heating_hours'] = 0



				act1  = row[8]
				proj1 = row[9]
				if proj1!=None or proj1>0:
					ir_details = models.InitialReport.objects.filter(voyage_id=row[20])
					for ir in ir_details:
						try:
							curr_date = datetime.now().date()
							etb_load  = ir.etb_load_port.date()
							if etb_load>curr_date:
								voyage_data[x]['color'] = 'red'
							else:
								#print '____',etb_load,'______',curr_date,'_____',ir.voyage_id
								voyage_data[x]['color'] = 'green'
						except:
							pass
				else:
					# voyage_data[x]['color'] = 'black'
					pass


				act_foc_details  = models.DHT_head.objects.filter(voyage_id=row[20]).exclude(idl=None)
				f = 0
				for fc in act_foc_details:
					f+=fc.boiler_cargo_heating_foc
				act_foc = f
				#print '____',act_foc,'____',row[20]
				try:
					voyage_data[x]['foc_total_actual'] = round(act_foc,1)
				except:
					voyage_data[x]['foc_total_actual'] = ''

				chp_date     	 = models.InitialReport.objects.filter(voyage = row[20]).order_by('-chp_end_date')[0]
				chp_end_date 	 = str(chp_date.chp_end_date)[0:20]
				try:
					dhtdet = models.DHT_head.objects.filter(voyage_id=row[20]).exclude(idl=None)
					for xx in dhtdet:
						large_date = xx.date
					dht_date 	 = large_date
					upto_date  	 = models.CargoHeatingPlan.objects.filter(voyage = row[20],date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
					highest_date = upto_date.update_date
					foc_details  = models.CargoHeatingPlan.objects.filter(date__lte=dht_date,update_date=highest_date,voyage_id=row[20])
					chp_foc_details  = models.CargoHeatingPlan.objects.filter(update_date=highest_date,voyage_id=row[20])
					sum_foc=0
					ssum_foc=0
					for f in foc_details:
						sum_foc+=f.foc

					for ff in chp_foc_details:
						ssum_foc+=ff.foc

					sum_of_foc = sum_foc
					sum_for_chp_foc = ssum_foc
				except:
					sum_of_foc = 0
					sum_for_chp_foc = 0


				try:
					voyage_data[x]['foc_total_proj'] = round(sum_of_foc,1)
				except:
					voyage_data[x]['foc_total_proj'] = ''

				try:
					voyage_data[x]['chp_foc_total'] = round(sum_for_chp_foc,1)
				except:
					voyage_data[x]['chp_foc_total'] = ''



				try:
					chp_date     = models.InitialReport.objects.filter(voyage = row[20]).order_by('-chp_end_date')[0]
					chp_end_date = str(chp_date.chp_end_date)[0:20]
					latest_date  = models.CargoHeatingPlan.objects.filter(voyage = row[20],date__lte=chp_date.chp_end_date).order_by('-update_date')[0]
					latest_date  = latest_date.update_date
					chpa 	     = models.CargoHeatingPlan.objects.filter(voyage = row[20],date__lte=chp_date.chp_end_date,update_date=latest_date).order_by('date', 'cargo_id')
					add_foc 	 = 0
					sum_of_foc_proj = 0
					for ch in chpa:

						if ch.foc is None:
							ch.foc=0
						add_foc +=ch.foc
					sum_of_foc_proj  = add_foc
				except:
					pass


				remk = (row[23])
				if remk!=None:
					voyage_data[x]['remark'] = str(remk)
				else:
					voyage_data[x]['remark'] = ''

				voyage_data[x]['id'] = str(row[24])
				# voyage_data[x]['con_cal'] = str(row[25])
				voyage_data[x]['s_no'] = s_no
				voyage_data[x]['grade_data'] = []

				#######################################-=CONS Calculator=-######################################################################################################################################################################################
				voyage_id = row[20]
				#Qry_MAX   		= "SELECT MAX(date) FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"' and lat is not null"
				Qry_MAX			= "SELECT MAX(dh.date) FROM hb_dht_head dh,hb_dht_tank_wise dt WHERE dh.voyage_id='"+str(voyage_id)+"' and (dh.id=dt.dht_head_id) and dh.idl is not null"
				cursor 	  		= connection.cursor()
				cursor.execute(Qry_MAX)
				MAX 	  		= cursor.fetchall()
				max_date  		= MAX[0][0]
				try:
					diff_prev_date  = max_date - timedelta(days = 1)
				except:
					diff_prev_date=None
					pass
				#print '================',max_date
				#print '================',diff_prev_date
				if diff_prev_date:
					total     = 0
					Qry       = "SELECT count(voyage_id) FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and date>'"+str(max_date)+"' order by cargo_id"
					cursor 	  = connection.cursor()
					cursor.execute(Qry)
					totchp    = cursor.fetchall()
					loop      = totchp[0][0]
				else:
					loop=0
				#print '=========',loop,'______',row[20]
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
								main_temp +=maint_temp
								#print '=====',maint_temp
					except:
						raise_temp = 0

				# try:
				# 	Qry_max_date 	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date')[0]
				# except:
				# 	pass
				# try:
				# 	max_update_date = Qry_max_date.update_date

				# except:
				# 	pass
				count_for_chp  	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date').count()

				# try:
				# 	Qry_max_date 	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date')[0]
				# except:
				# 	pass
				# try:
				# 	max_update_date = Qry_max_date.update_date
				# except:
				# 	pass
				# count_for_chp  	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date').count()
				# try:
				# 	QryMAX 		= "SELECT total_foc FROM hb_cargoheatingplan where voyage_id='"+str(voyage_id)+"' and update_date='"+str(max_update_date)+"' and date>='"+str(max_date)+"'"
				# except:
				# 	pass
				# cursor 	  		= connection.cursor()
				# try:
				# 	cursor.execute(QryMAX)
				# except:
				# 	pass
				# try:
				# 	heating_foc		= cursor.fetchall()
				# except:
				# 	pass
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
							sum_overall +=overall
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
							sum_raise_tmp +=raise_tmp
							chp_foc   = curTemp[c][1]
							sum_chp_foc += chp_foc
							overall   = (chp_foc/raise_tmp)
							#print '=====',overall
							sum_overall +=overall
						else:
							other_neg_raise = curTemp[c][1]
							#print '=========',other_neg_raise
							sum_other_tmp +=other_neg_raise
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
					tank_wise_temp  = find_grade_temp(tank_wise, dht_head.voyage.total_grades)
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
						DHT_Curr_ID=None
						pass
					if DHT_Curr_ID:
						tank_curr_wise	= models.DHT_tank_wise.objects.filter(dht_head_id=DHT_Curr_ID)
						curr_wise_temp  = find_grade_temp(tank_curr_wise, voyage.total_grades)
						current_temp  	= curr_wise_temp[g]['avg_temp']
					else:
						current_temp=0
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
					except:
						pass
					tank_curr_wise	= models.DHT_tank_wise.objects.filter(dht_head_id=DHT_Curr_ID)
					curr_wise_temp  = find_grade_temp(tank_curr_wise, voyage.total_grades)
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




				count_for_chp  	= models.CargoHeatingPlan.objects.filter(voyage_id=voyage_id).order_by('update_date').count()
				sum_overall     = 0
				sum_chp_foc     = 0
				sum_raise_tmp   = 0
				sum_net_res     = 0
				for c in range(0,count_for_chp):
					try:
						raise_temp = (curTemp[c][0]-preTemp[c][0])
						if raise_temp>0:
							raise_tmp = raise_temp
							sum_raise_tmp+=raise_tmp
							chp_foc   = curTemp[c][1]
							sum_chp_foc+= chp_foc
							overall   = (chp_foc/raise_tmp)
							net_res   = (overall*raise_tmp*factor_between_DHT_CHP)
							#print '=====',net_res
							sum_net_res +=net_res
							#print sum_net_res
							sum_overall +=overall
					except:
						raise_temp = 0

				sum_of_over_net_result 	= sum_net_res
				first_factor 			= (first*diff_next_temp*factor_between_DHT_CHP)
				st 						= (sum_overall+raise_factor+total_other_tmp)

				###################################################################################################################################################
				QryHg 			= "SELECT sum(boiler_cargo_heating_foc) FROM hb_dht_head where voyage_id='"+str(voyage_id)+"' and date<='"+str(max_date)+"'"
				cursor 	  		= connection.cursor()
				cursor.execute(QryHg)
				sum_foc		    = cursor.fetchall()
				sum_heating_foc = sum_foc[0][0]
				####################################################################################################################################################
				voyage_data[x]['con_cal'] = 0
				act_temp = models.InitialReport.objects.filter(voyage_id=row[20]).first()
				try:
					check_equality   = (act_temp.current_temp_actual-act_temp.current_temp_proj)
					if check_equality>=-0.5 and check_equality<=0.5:
						try:
							check = (act_foc-sum_of_foc)
							if check>=-2 and check<=2:
								ratio 			= (act_foc)/(sum_of_foc)
								diff_cons_cal 	= sum_of_foc_proj*ratio
								con_cal 		= (st+sum_of_over_net_result+first_factor+sum_heating_foc)
								voyage_data[x]['con_cal'] = diff_cons_cal
							else:
								try:
									if act_foc!=0:
										con_cal = (st+sum_of_over_net_result+first_factor+sum_heating_foc)
										voyage_data[x]['con_cal'] = con_cal
									else:
										voyage_data[x]['con_cal'] = 0
								except:
									voyage_data[x]['con_cal'] = ''
						except:
							con_cal = 0
							voyage_data[x]['con_cal'] = 0
					else:
						try:
							con_cal = (st+sum_of_over_net_result+first_factor+sum_heating_foc)
							voyage_data[x]['con_cal'] = con_cal
						except:
							voyage_data[x]['con_cal'] = 0
				except:
					pass


				# try:
				# 	con_cal = (st+sum_of_over_net_result+first_factor+sum_heating_foc)
				# 	voyage_data[x]['con_cal'] = con_cal
				# except:
				# 	con_cal = 0
				# 	voyage_data[x]['con_cal'] = 0

				x += 1
				s_no+=1

			gl = len(voyage_data[x-1]['grade_data'])
			voyage_data[x-1]['grade_data'].append({})
			voyage_data[x-1]['grade_data'][gl]['cargo_grade_name'] = row[12]
			port_name = row[13]
			if port_name==None:
				voyage_data[x-1]['grade_data'][gl]['load_port_name'] = ''
			else:
				voyage_data[x-1]['grade_data'][gl]['load_port_name'] = row[13]
			#
			try:
				etb_load     = row[3].date()
				current_date = datetime.now().date()
				if etb_load>current_date:
					remark_detail = models.Voyage.objects.filter(id=row[20]).first()
					remark_detail.remark_for_asr = 'Loading '
					#remark_detail.save()
				else:
					print('')
			except:
				pass

			voyage_data[x-1]['grade_data'][gl]['load_port_etb'] 	  = str(row[3])
			voyage_data[x-1]['grade_data'][gl]['load_port_etd'] 	  = str(row[6])
			if row[14]:
				voyage_data[x-1]['grade_data'][gl]['discharge_port_name'] = row[14]
			else:
				voyage_data[x-1]['grade_data'][gl]['discharge_port_name'] = ''
			voyage_data[x-1]['grade_data'][gl]['discharge_port_eta']  = str(row[4])
			voyage_data[x-1]['grade_data'][gl]['discharge_port_etd']  = str(row[18])
			temp_actual = row[8]
			#try:
			act  = row[8]
			proj = row[9]
			try:
				if proj!=0:
					variance = act-proj
					if variance>=15:
						voyage_data[x-1]['grade_data'][gl]['color'] = 'red'
					elif variance<15:
						voyage_data[x-1]['grade_data'][gl]['color'] = 'green'
					voyage_data[x-1]['grade_data'][gl]['variance'] = round(variance,1)
				else:
					variance = 0
					voyage_data[x-1]['grade_data'][gl]['variance'] = 0
			except:
				voyage_data[x-1]['grade_data'][gl]['variance'] = 0

			if temp_actual==None:
				voyage_data[x-1]['grade_data'][gl]['temp_actual'] = 0
			else:
				voyage_data[x-1]['grade_data'][gl]['temp_actual'] = row[8]
			voyage_data[x-1]['grade_data'][gl]['blue_date'] = str(row[5])

			temp_projs= row[9]
			if temp_projs==None:
				voyage_data[x-1]['grade_data'][gl]['temp_proj'] = 0
			else:
				voyage_data[x-1]['grade_data'][gl]['temp_proj'] = temp_projs

			disch_temp  = row[7]
			if disch_temp!=None:
				voyage_data[x-1]['grade_data'][gl]['discharge_temp'] = disch_temp
			else:
				voyage_data[x-1]['grade_data'][gl]['discharge_temp'] = ''

			load_tempx = row[27]
			if load_tempx!=None:
				voyage_data[x-1]['grade_data'][gl]['load_temp'] = load_tempx
			else:
				voyage_data[x-1]['grade_data'][gl]['load_temp'] = ''

			trans_tempx = row[28]
			if load_tempx!=None:
				voyage_data[x-1]['grade_data'][gl]['trans_temp'] = trans_tempx
			else:
				voyage_data[x-1]['grade_data'][gl]['trans_temp'] = ''

			pour_point = row[29]
			if load_tempx!=None:
				voyage_data[x-1]['grade_data'][gl]['pour_point'] = pour_point
			else:
				voyage_data[x-1]['grade_data'][gl]['pour_point'] = ''

			cloud_point = row[30]
			if load_tempx!=None:
				voyage_data[x-1]['grade_data'][gl]['cloud_point'] = cloud_point
			else:
				voyage_data[x-1]['grade_data'][gl]['cloud_point'] = ''

			melting_point = row[31]
			if load_tempx!=None:
				voyage_data[x-1]['grade_data'][gl]['melting_point'] = melting_point
			else:
				voyage_data[x-1]['grade_data'][gl]['melting_point'] = ''

			voyage_data[x-1]['grade_data'][gl]['voyage_id'] = row[20]

			try:
				voyage_data[x-1]['grade_data'][gl]['eta_disch_date']  = str(row[4].strftime('%d/%b/%Y'))
			except:
				voyage_data[x-1]['grade_data'][gl]['eta_disch_date']  = ''
			voyage_data[x-1]['grade_data'][gl]['loading_port'] 	  = str(row[13])
			voyage_data[x-1]['grade_data'][gl]['disch_port'] 	  = str(row[14])




			context = {
				'voyage_data' : voyage_data
			}
		return HttpResponse(json.dumps(context))
	else:
		return HttpResponseRedirect('/hb/user_login')

def find_grade_temp(dht_tw, total_grades ):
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

@csrf_exempt
def asr_sent(request):
	if check_user_type.check_valid(request.user):
		import smtplib
		import pprint
		from email.mime.multipart import MIMEMultipart
		from email.mime.text import MIMEText
		from django.core.mail import EmailMultiAlternatives
		client 		 = json.loads(request.POST['client'])
		details      = json.loads(request.POST['details'])
		mail_to      = request.POST['mail_to']
		mail_c       = request.POST['mail_cc']
		cond_type    = request.POST['typex']
		client       = models.Client.objects.filter(id=client).first()
		ship_id      = request.POST['ship_id']
		voyage 		 = models.Voyage.objects.filter(ship_id=ship_id,cancel_voyage=None).order_by('-id').first()
		text_content = 'This is an important message.'
		html_content = """<style type="text/css">

		table.gradienttable {
			font-family: verdana,arial,sans-serif;
			font-size:10px;
			color:black;
			border-width: 1px;
			border-color: grey;
			border-collapse: collapse;
			text-align:center;
		}

		table.gradienttable th {
			font-size:10px;
			padding: 2px;
			background: #006699;
			border: 1px solid grey;
			color:#424142;
			text-align:center;
		}

		table.gradienttable .foc th {
			font-size:12px;
			padding: 2px;
			background: grey;
			border: 1px solid grey;
			color:white;
			text-align:center;
		}

		table.gradienttable .head th {
			font-size:10px;
			padding: 2px;
			border: 1px solid grey;
			color:white;
			text-align:center;
			background:grey;
		}

		table.gradienttable td {
			padding: 2px;
			background: #ffffff;
			border: 1px solid grey;
			text-align:center;
		}

		table.gradienttable th p{
			margin:0px;
			padding:2px;
			border-top: 1px solid grey;
			border-bottom:0px;
			border-left: 1px solid grey;
			border-right:0px;
			text-align:center;
		}

		table.gradienttable td p{
			margin:0px;
			padding:2px;
			border-top: 1px solid grey;
			border-bottom:0px;
			border-left: 1px solid grey;
			border-right:0px;
			text-align:center;
		}

		</style>
		"""

		html_content+='<body><br>Good Day Sir/Madam,<br><br>Please note that Cargo Heating Plan for the subject vessel/voyage has been sent to the vessel. Kindly note below summarized information for your quick reference:-<br><br><font size="3em">'+(details)+'</font><br><br>Please do let us know, if you have any queries with regards to Cargo Heating Plan. <br><br><br><br><b>Thanks & Best Regards</b><br>CHAMP Team</body>'
		mailto 		   = mail_to
		cc_email 	   = mail_c
		if cond_type=='CHP':
			mailsubject  = 'Cargo Heating Plan/'+str(voyage.ship.ship_name)+'/'+str(voyage.voyage_no)
		if cond_type=='ASR':
			mailsubject  = 'ASR'

		msg = EmailMultiAlternatives(mailsubject, text_content, 'info@bwesglobal.com',[mailto],cc=[cc_email])
		msg.attach_alternative(html_content, "text/html")
		msg.send()
		return HttpResponse(json.dumps('sent'))
	else:
		return HttpResponseRedirect('/hb/user_login')

def update_remark_details(request):
	if check_user_type.check_valid(request.user):
		voyage_id 			  = json.loads(request.GET['voy_id'])
		remark 	  			  = json.loads(request.GET['rem'])
		update    			  = models.Voyage.objects.filter(id=voyage_id).first()
		update.remark_for_asr = remark
		update.save()

		return HttpResponse(json.dumps(remark))
	else:
		return HttpResponseRedirect('/hb/user_login')