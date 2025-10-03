from django.shortcuts import render,render_to_response,HttpResponse
from django.template import RequestContext
import json
from hb import models
from etherm.ethermAI_v2.Heat_Scheduling  import Heat_schedule as HS
from django.views.decorators.csrf import csrf_exempt
import pprint
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.compat import range
from openpyxl.cell import get_column_letter
# from etherm.ethermAI_v2.Heat_Scheduling  import Heat_schedule_me2 as HSME
from openpyxl.styles import Color, Fill
import os
import decimal

def make_heat_schedules(request):
	voyage_id  				= request.GET['voyage_id']
	plan_specs 				= request.GET['plan_specs']
	voyage 					= models.Voyage.objects.filter(id = voyage_id).first()
	no_heat_hs 				= HS.Heating_Schedule(voyage, plan_specs)
	mlt_hs 					= HS.Heating_Schedule(voyage, plan_specs)	
	min_temp_hs 			= HS.Heating_Schedule(voyage, plan_specs)	
	max_heat_voyage_hs 		= HS.Heating_Schedule(voyage, plan_specs)
	no_heat_hs.plan_voyage_no_heat()
	mlt_hs.plan_voyage_MLT()
	min_temp_hs.plan_voyage_min_temp()
	initial_day 			= max_heat_voyage_hs.initial_day
	cooling_process 		= max_heat_voyage_hs.cooling_process
	heating_process 		= max_heat_voyage_hs.heating_process
	max_heat_voyage_hs.plan_heating_voyage()
	#########################################################################
	hs_optimum				= HSME.heating_schedule(voyage, plan_specs)
	hs_optimum.temp_drop_rate_ratio()
	
	#########################################################################


	#no heat###
	plan_dictionary_no_heat = no_heat_hs.make_plan_dictionary()
	plan_dictionary_no_heat['summary']['plan_type']='No heat'
	plan_dictionary_no_heat['summary']['href']="/etherm/get_detailed_plan/?voyage_id="+str(voyage_id)+"&plan_specs=&plan_type=noheat"
	#----------#
	#MLT###
	plan_dictionary_mlt = mlt_hs.make_plan_dictionary()
	plan_dictionary_mlt['summary']['plan_type']='MLT'
	plan_dictionary_mlt['summary']['href']="/etherm/get_detailed_plan/?voyage_id="+str(voyage_id)+"&plan_specs=&plan_type=mlt"
	#----------#
	#Min temp###
	plan_dictionary_min_temp = min_temp_hs.make_plan_dictionary()
	plan_dictionary_min_temp['summary']['plan_type']='Min. Temp'
	plan_dictionary_min_temp['summary']['href']="/etherm/get_detailed_plan/?voyage_id="+str(voyage_id)+"&plan_specs=&plan_type=min_temp"
	#----------#
	#Max heat###
	plan_dictionary_max_heat = max_heat_voyage_hs.make_plan_dictionary()
	plan_dictionary_max_heat['summary']['plan_type']='Max. heat'
	plan_dictionary_max_heat['summary']['href']="/etherm/get_detailed_plan/?voyage_id="+str(voyage_id)+"&plan_specs=&plan_type=max_heat"
	#----------#
	# Optimum //Shardul###
	plan_dictionary_me = hs_optimum.make_plan_dictionary()
	plan_dictionary_me['summary']['plan_type']='Optimum'
	plan_dictionary_me['summary']['href']="/etherm/get_detailed_plan/?voyage_id="+str(voyage_id)+"&plan_specs=&plan_type=optimum"
	#----------#
	# pprint.pprint(plan_dictionary_max_heat)
	
	context = {
		'plan1' : plan_dictionary_no_heat,
		'plan2'	: plan_dictionary_mlt,
		'plan3'	: plan_dictionary_min_temp,
		'plan4'	: plan_dictionary_max_heat,
		'plan5' : plan_dictionary_me
	}	
	rendered 		= render_to_response('Comparator/comp_temp.html',context)
	return HttpResponse(rendered.content)

def get_detailed_plan(request):
	voyage_id 		= request.GET['voyage_id']
	plan_specs 		= request.GET['plan_specs']
	plan_type 		= request.GET['plan_type']
	voyage 			= models.Voyage.objects.filter(id = voyage_id).first()
	detail_heat_hs 		= HS.Heating_Schedule(voyage, plan_specs)	
	hs_me 				= HSME.heating_schedule(voyage,plan_specs)
	if plan_type=="noheat":
	    detail_heat_hs.plan_voyage_no_heat()
	    plan_dictionary = detail_heat_hs.make_plan_dictionary()
		
	elif plan_type=="mlt":
		detail_heat_hs.plan_voyage_MLT()
		plan_dictionary = detail_heat_hs.make_plan_dictionary()
	elif plan_type=="min_temp":
		detail_heat_hs.plan_voyage_min_temp()
		plan_dictionary = detail_heat_hs.make_plan_dictionary()
	elif plan_type=="max_heat":
		initial_day 			= detail_heat_hs.initial_day
		cooling_process 		= detail_heat_hs.cooling_process
		heating_process 		= detail_heat_hs.heating_process
		detail_heat_hs.plan_heating_voyage()
		plan_dictionary = detail_heat_hs.make_plan_dictionary()
	elif plan_type=="optimum":
		hs_me.temp_drop_rate_ratio()
		plan_dictionary=hs_me.make_plan_dictionary()
	
	plan_final_dictionary={
		'summary':{},
		'detailed':[]
	}
	i=0
	plan_final_dictionary['summary']=plan_dictionary['summary']
	for p in plan_dictionary['detailed']:
		if i!=0:
			plan_final_dictionary['detailed'].append(p)
		i+=1
	print "plan dictionary",plan_final_dictionary
	context = {
		'plan1' 	 : plan_final_dictionary,
		'grades'	 : voyage.total_grades,
		'grade_list' : range(1, voyage.total_grades + 1)
	}
	return render_to_response('Comparator/detail.html',context,RequestContext(request))

@csrf_exempt
def save_detailed_chp(request):
	voyage_id=request.POST['voyage_id']
	voyage 			= 	models.Voyage.objects.filter(id = voyage_id).first()
	plan_specs		=	None
	plan_type		= request.POST['plan_type']
	detail_heat_hs 	= HS.Heating_Schedule(voyage, plan_specs)
	hs_me           = HSME.heating_schedule(voyage,plan_specs)
	if plan_type=="noheat":
		detail_heat_hs.plan_voyage_no_heat()
		plan_dictionary 		= 	detail_heat_hs.make_plan_dictionary()
	elif plan_type=="mlt":
		detail_heat_hs.plan_voyage_MLT()
		plan_dictionary 		= 	detail_heat_hs.make_plan_dictionary()
	elif plan_type=="min_temp":
		detail_heat_hs.plan_voyage_min_temp()
		plan_dictionary 		= 	detail_heat_hs.make_plan_dictionary()
	elif plan_type=="max_heat":
		initial_day 			= 	detail_heat_hs.initial_day
		cooling_process 		= 	detail_heat_hs.cooling_process
		heating_process 		= 	detail_heat_hs.heating_process
		detail_heat_hs.plan_heating_voyage()
		plan_dictionary 		= 	detail_heat_hs.make_plan_dictionary()
	elif plan_type=="optimum":
		hs_me.temp_drop_rate_ratio()
		plan_dictionary 		=	hs_me.make_plan_dictionary()

		
	
	
	# print plan_dictionary
	plan_detailed		=	plan_dictionary['detailed']
	# print plan_detailed
	chp_exist=models.etherm_initial_CHP_Head.objects.filter(voyage=voyage)
	print chp_exist
	if chp_exist:
		models.etherm_initial_CHP_Head.objects.filter(voyage=voyage).delete()	
	for p in plan_detailed:
		
		chp_head 				=	models.etherm_initial_CHP_Head()
		chp_head.voyage 		=	voyage
		chp_head.date 			=	p['date']
		chp_head.cargo_qty		=	p['total_cargo_mt']
		chp_head.heating_hours	=	p['total_heating_hours']
		chp_head.plan_type		=	plan_type
		chp_head.total_foc		=	p['foc']
		chp_head.air_temp		=	p['air_temp']
		chp_head.sea_temp		=	p['sea_temp']
		chp_head.save()

		grade_wise= p['grade_wise_details']
		# print grade_wise
		for g in grade_wise:
			print "----------------------",grade_wise[g]
			grade=grade_wise[g]
			# for g2 in grade_wise[g]:
			chp_gradewise=models.etherm_initial_CHP_Gradewise()
			chp_gradewise.chp_head=chp_head
			chp_gradewise.cargo_id=g

			chp_gradewise.temperature=grade['avg_temp']
			chp_gradewise.foc=grade['foc_per_cargo']
			chp_gradewise.save()
	# for p in plan_detailed['grade_wise_details']:
	# 	det_plan=plan_detailed
	# 	print det_plan
	# 	# print "----",det_plan
	return HttpResponse(json.dumps("Done"))

def writeintoxl(voyage_id):
	# voyage_id=request.GET['voyage_id']
	i=4;
	chp_head=models.etherm_initial_CHP_Head.objects.filter(voyage_id=voyage_id)
	my_dir=os.path.dirname(__file__)
	wb = load_workbook(my_dir+'/as.xlsx')
	ws=wb.get_sheet_by_name("CHP")
	if ws is not None:
		wb.remove_sheet(ws)
	ws=wb.create_sheet()
	ws.title="CHP"
	ws=wb.get_sheet_by_name("CHP")
	if chp_head:
		for c in chp_head:
			j=0
			ws.cell('A'+str(i)).value=c.date
			ws.merge_cells('A2:A3')
			ws.cell('A2').value="Date"
			

			ws.cell('B'+str(i)).value=c.cargo_qty
			ws.merge_cells('B2:B3')
			ws.cell('B2').value="Cargo Quantity"
			chp_gradewise=models.etherm_initial_CHP_Gradewise.objects.filter(chp_head_id=c)
			for cg in chp_gradewise:
				print cg.chp_head.date
				cell_index=chr(ord('C')+j)
				ws.cell(cell_index+str(i)).value=round(cg.temperature,1)
				j+=1
			cell_index=chr(ord('C')+j)
			cell_head_index=chr(ord('C')+(j-1))
			print "celllllllllllllllllllllll",cell_head_index
			ws.merge_cells('C2:'+cell_head_index+'2')
			ws.cell('C2').value="Grade"
			ws.merge_cells(cell_index+'2:'+cell_index+'3')
			ws.cell(cell_index+'2').value="Heating Hours"
			ws.cell(cell_index+str(i)).value=c.heating_hours
			j=1
			cell_head_index_2=chr(ord(cell_index)+1)
			for cg in chp_gradewise:
				print cg.chp_head.date
				cell_index=chr(ord(cell_index)+j)
				ws.cell(cell_index+str(i)).value=round(cg.foc,1)
				j+=1
			cell_index=chr(ord(cell_index)+1)
			cell_head_index=chr(ord(cell_head_index_2)+(j-2))
			ws.cell(cell_head_index_2+'2').value="FOC"
			ws.merge_cells(cell_head_index_2+'2:'+cell_head_index+'2')
			ws.cell(cell_index+'2').value="Total FOC"
			ws.merge_cells(cell_index+'2:'+cell_index+'3')
			ws.cell(cell_index+str(i)).value=round(c.total_foc,1)
			cell_index=chr(ord(cell_index)+1)
			ws.merge_cells(cell_index+'2:'+cell_index+'3')
			ws.cell(cell_index+str(i)).value=c.air_temp
			ws.cell(cell_index+'2').value="Air temp"
			cell_index=chr(ord(cell_index)+1)
			ws.merge_cells(cell_index+'2:'+cell_index+'3')
			ws.cell(cell_index+str(i)).value=c.sea_temp
			ws.cell(cell_index+'2').value="Sea temp"
			wb.save(my_dir+'/as.xlsx')
			i=i+1

