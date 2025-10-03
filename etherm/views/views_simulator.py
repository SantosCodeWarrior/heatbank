from django.shortcuts import render,render_to_response,HttpResponse
from etherm import models
from django.template import RequestContext
import json
from hb import models
from etherm import getWeather as gw

def make_plans(request):
	plan_specs = json.loads( request.GET['plan_specs'] )
	
	voyage_id = request.GET['voyage_id']
	ir_details = plan_specs['ir_details']

	voyage = models.Voyage.objects.filter(id = voyage_id).first()
	ir_grades  = models.Initial_Report.objects.filter(voyage = voyage)


	for ir_grade in ir_grades:
		ir_grade.transit_temp_lb = ir_grades[ir_grade.id]['transit_temp_lb']
		ir_grade.transit_temp_ub = ir_grades[ir_grade.id]['transit_temp_ub']
		ir_grade.save()

	stowage_plan = request.GET['stowage_plan']
	
	# MAKE ACTUAL PLANSSSSSSSSSSSSSSSSSSSS

	#DUMMY PLANS
	plan_types = ['plan1', 'plan2', 'plan3', 'plan4']

	plan_summary = {}
	for plan in plan_types:
		plan_summary[plan] = {
			'total_foc' : 500,
			'total_heating_hours' : 30,
		}
		plan_summary[plan]['grade_wise_data'] = {}
		for ir in ir_grades:
			plan_summary[plan]['grade_wise_data'][ir.id] = {}
			plan_summary[plan]['grade_wise_data'][ir.id]['foc'] = 20
			plan_summary[plan]['grade_wise_data'][ir.id]['heating_hours'] = 20

	return HttpResponse(json.dumps(plan_summary))





	

