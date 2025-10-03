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


def prepare_detail_plan(voy_id=2013,plan_type='mlt',cargo_temp_restriction=None):
	voyage=models.Voyage.objects.filter(id=voy_id).first()
	cargo_grade=models.InitialReport.objects.filter(voyage=voyage).order_by('cargo_grade_no')
	if plan_type=='no_heat':
		detail_plan=plan_voyage_no_heat(cargo_grade,voyage)
	elif plan_type=='mlt':
		detail_plan=plan_voyage_mlt(cargo_grade,voyage)
	elif plan_type=='optimum':
		detail_plan=plan_voyage_optimum(cargo_grade,voyage)
	elif plan_type=="user":
		detail_plan=plan_voyage_user_defined(cargo_grade,voyage,cargo_temp_restriction)
	plan={
	'detail_plan'		:		detail_plan.content
	}
	return plan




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
	detail=plan['detailed']
	grades_list=[]
	grade_check=[]
	for d in detail:
		for key,val in d['grade_wise_details'].items():
			if key not in grade_check:
				grade_check.append(key)
				grades_list.append({
					'cargo_id':key,
					'grade_no':val['cargo_grade']
					})
		# summary['grade_wise_summary'][g]={}
	# print sorted_summary
	# print detail
	return render_to_response('detail_plan/detail_plan.html',{'detail':detail,'grades_list':grades_list})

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
	hs.plan_voyage_weather_optimum(options)
	plan=hs.make_plan_dictionary(options)
	detail=plan['detailed']
	grades_list=[]
	grade_check=[]
	for d in detail:
		for key,val in d['grade_wise_details'].items():
			if key not in grade_check:
				grade_check.append(key)
				grades_list.append({
					'cargo_id':key,
					'grade_no':val['cargo_grade']
					})
	# return summary
	return render_to_response('detail_plan/detail_plan.html',{'detail':detail,'grades_list':grades_list})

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
	detail=plan['detailed']
	grades_list=[]
	grade_check=[]
	for d in detail:
		for key,val in d['grade_wise_details'].items():
			if key not in grade_check:
				grade_check.append(key)
				grades_list.append({
					'cargo_id':key,
					'grade_no':val['cargo_grade']
					})


		# break
	# print detail
	return render_to_response('detail_plan/detail_plan.html',{'detail':detail,'grades_list':grades_list})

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
	hs.plan_voyage_optimum(options)
	plan=hs.make_plan_dictionary(options)
	detail=plan['detailed']
	grades_list=[]
	grade_check=[]
	for d in detail:
		for key,val in d['grade_wise_details'].items():
			if key not in grade_check:
				grade_check.append(key)
				grades_list.append({
					'cargo_id':key,
					'grade_no':val['cargo_grade']
					})
	# return summary
	return render_to_response('detail_plan/detail_plan.html',{'detail':detail,'grades_list':grades_list})


def do_it():
	prepare_detail_plan()



