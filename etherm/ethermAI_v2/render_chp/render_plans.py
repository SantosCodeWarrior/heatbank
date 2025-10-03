from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
from hb import models
import json
from datetime import datetime, timedelta
from django.contrib import messages
from django.template import RequestContext
from django.core import serializers
import numpy as np
from django.contrib.auth.models import User
import os
from collections import OrderedDict
from django.views.decorators.csrf import csrf_exempt
from etherm.ethermAI_v2.Heat_Scheduling import Heat_schedule as heat_sch
import pprint
import operator


def prepare_plans_summary(voy_id=2013):
	voyage=models.Voyage.objects.filter(id=voy_id).first()
	cargo_grade=models.InitialReport.objects.filter(voyage=voyage).order_by('cargo_grade_no')
	
	plan_voyage_no=plan_voyage_no_heat(cargo_grade,voyage)
	plan_voyage_opt=plan_voyage_optimum(cargo_grade,voyage)
	plan_voyage_load_maintain=plan_voyage_mlt(cargo_grade,voyage)
	plan_voyage_user=plan_voyage_user_defined(cargo_grade,voyage)
	plans={
	'plan_voyage_no_heat'		:		plan_voyage_no.content,
	'plan_voyage_optimum'		:		plan_voyage_opt.content,
	'plan_voyage_load'			:		plan_voyage_load_maintain.content,
	'plan_voyage_user_defined'	: 		plan_voyage_user.content
	}
	# print plans
	return plans




def plan_voyage_no_heat(cargo_grade,voyage):
	hs=heat_sch.Heating_Schedule(voyage,{})
	options={}
	for c in cargo_grade:
		options[c.id]={}
		options[c.id]['max_temp']=0.0
		options[c.id]['min_temp']=0.0
		options[c.id]['max_raise_per_day']=4.0
	hs.plan_voyage_optimum(options)
	plan=hs.make_plan_dictionary(options)
	summary=plan['summary']
	summary['heading']='No Heat in Transit'
	summary['bgcolor']='#F79646'
	summary['link']="/etherm/detail_plan/"+str(voyage.id)+"/no_heat"
	summary['grade_wise_summary'] = sorted(summary['grade_wise_summary'].items(), key=operator.itemgetter(0))
		# summary['grade_wise_summary'][g]={}
	# print sorted_summary
	print summary['grade_wise_summary']
	return render_to_response('render/plan_summary.html',{'summary':summary})

def plan_voyage_optimum(cargo_grade,voyage):
	hs=heat_sch.Heating_Schedule(voyage,{})
	options={}
	for c in cargo_grade:
		options[c.id]={}
		if c.discharge_temp==0:
			options[c.id]['min_temp']=0.0
			options[c.id]['max_temp']=0.0
			options[c.id]['max_raise_per_day']=0.0
			continue
		if c.ir_transit_temp_lb or c.ir_transit_temp_lb==0:
			options[c.id]['min_temp']=c.ir_transit_temp_lb
		else:
			options[c.id]['min_temp']=c.load_temp
		if c.ir_transit_temp_ub or c.ir_transit_temp_ub==0:
			options[c.id]['max_temp']=c.ir_transit_temp_ub
		else:
			options[c.id]['max_temp']=c.load_temp
		options[c.id]['max_raise_per_day']=4.0
	hs.plan_voyage_optimum(options)
	plan=hs.make_plan_dictionary(options)
	summary=plan['summary']
	summary['heading']='Most Optimum Heating Plan'
	summary['bgcolor']='#9bbb59'
	summary['link']="/etherm/detail_plan/"+str(voyage.id)+"/optimum"
	summary['grade_wise_summary'] = sorted(summary['grade_wise_summary'].items(), key=operator.itemgetter(0))
	# return summary
	return render_to_response('render/plan_summary.html',{'summary':summary})


def plan_voyage_user_defined(cargo_grade,voyage,cargo_temp_restriction=None):
	hs=heat_sch.Heating_Schedule(voyage,{})
	options={}
	for c in cargo_grade:
		options[c.id]={}
		if c.discharge_temp==0:
			options[c.id]['min_temp']=0.0
			options[c.id]['max_temp']=0.0
			options[c.id]['max_raise_per_day']=0.0
			continue
		if not cargo_temp_restriction:
			if c.ir_transit_temp_lb or c.ir_transit_temp_lb==0:
				options[c.id]['min_temp']=c.ir_transit_temp_lb
			else:
				options[c.id]['min_temp']=c.load_temp
			if c.ir_transit_temp_ub or c.ir_transit_temp_ub==0:
				options[c.id]['max_temp']=c.ir_transit_temp_ub
			else:
				options[c.id]['max_temp']=c.load_temp
		else:
			options[c.id]['min_temp']=float(cargo_temp_restriction[c.id]['min_temp'])
			options[c.id]['max_temp']=float(cargo_temp_restriction[c.id]['max_temp'])

		options[c.id]['max_raise_per_day']=4.0
		options[c.id]['grade_name']=c.cargo_grade.cargo_grade_name
		options[c.id]['grade_no']=c.cargo_grade_no
	param_option={}
	for key,value in options.items():
		if key not in param_option:
			param_option[key]={}
		param_option[key]['max_temp']=value['max_temp']
		param_option[key]['min_temp']=value['min_temp']
	hs.plan_voyage_optimum(options)
	plan=hs.make_plan_dictionary(options)
	options.pop('end_day_pointer',None)
	options.pop('start_day_pointer',None)
	summary=plan['summary']
	summary['heading']='User Defined Heating Plan'
	summary['bgcolor']='#e5b318'
	summary['link']="/etherm/detail_plan/"+str(voyage.id)+"/user?options="+json.dumps(param_option)
	summary['grade_wise_summary'] = sorted(summary['grade_wise_summary'].items(), key=operator.itemgetter(0))
	# return summary
	return render_to_response('render/plan_summary.html',{'summary':summary,'options':options})

def plan_voyage_mlt(cargo_grade,voyage):
	hs=heat_sch.Heating_Schedule(voyage,{})
	options={}
	for c in cargo_grade:
		options[c.id]={}
		if c.discharge_temp==0:
			options[c.id]['min_temp']=0.0
			options[c.id]['max_temp']=0.0
			options[c.id]['max_raise_per_day']=0.0
			continue
		options[c.id]['min_temp']=c.load_temp
		options[c.id]['max_temp']=c.load_temp
		options[c.id]['max_raise_per_day']=4.0
	hs.plan_voyage_optimum(options)
	plan=hs.make_plan_dictionary(options)
	summary=plan['summary']
	summary['heading']='Maintaining Loaded temp. throughout the Voyage'
	summary['bgcolor']='#4bacc6'
	# return summary
	summary['link']="/etherm/detail_plan/"+str(voyage.id)+"/mlt"
	summary['grade_wise_summary'] = sorted(summary['grade_wise_summary'].items(), key=operator.itemgetter(0))
	return render_to_response('render/plan_summary.html',{'summary':summary})

def do_it():
	prepare_plans_summary()



