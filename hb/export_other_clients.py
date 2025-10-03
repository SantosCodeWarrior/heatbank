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
from hb import check_user_type
from hb import views_data_display as g

#####################################################################################

warnings.filterwarnings("ignore")


#def write_other_export(voyage_data,pv_start,pv_end,client,pool,quantity):
print '--------',g.master_data

# def write_other_export(voyage_data,pv_start,pv_end,client,pool,quantity):
# 	i = 12
# 	j = 1
# 	select_dir  = os.path.dirname(__file__)
# 	srcfile     = select_dir+'/static/_Voyage_Summary.xlsx'
# 	dstroot     = select_dir+'/_Voyage_Summary.xlsx'
# 	copyfile(srcfile, dstroot)
# 	my_dir 	    = os.path.dirname(__file__)
# 	location    = (my_dir+'/_Voyage_Summary.xlsx')
# 	wb 	   	    = load_workbook(my_dir+'/_Voyage_Summary.xlsx')
# 	ws     	    = wb.get_sheet_by_name("EEOI")
# 	thin_border = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
# 	my_style    = Style(font=Font(name='Tahoma', size=9, bold=False),border=thin_border)
#  	img 		= Image(select_dir+'/static/1/img/1.png')
#  	ws.add_image(img, 'A1')
#  	_averge_actual_m_day = 0
# 	###########################################################################################
# 	try:
# 		start_date 			= pv_start
# 		format_startdate  	= str(start_date)[0:10]
# 		format_start_date	= datetime.strptime(format_startdate, "%Y-%m-%d").strftime('%d/%b/%Y')

# 	except:
# 		pass
	
# 	try:
# 		end_date 			= pv_end
# 		format_enddate  	= str(end_date)[0:10]
# 		format_end_date		= datetime.strptime(format_enddate, "%Y-%m-%d").strftime('%d/%b/%Y')

# 	except:
# 		pass

# 	try:
# 		styles22  = Style(font=Font(name='Tahoma', size=11, italic=False,bold=True,color="0057D9"),alignment=Alignment(horizontal='left'))
# 		styles23  = Style(font=Font(name='Tahoma', size=11, italic=False,bold=True),alignment=Alignment(horizontal='left'))
# 		ws.cell('B5').value = str(format_start_date)+' to '+str(format_end_date)
# 		ws.cell('B5').style = styles22
# 	except:
# 		pass
	
# 	try:
# 		client_id 			 = client
# 		cl_nm  				 = models.Client.objects.filter(id=client_id)[0]
# 		client_name 		 = cl_nm.client_name
# 		ws.cell('L5').value  = client_name
# 		ws.cell('AI5').value = client_name
# 		ws.cell('L5').style  = styles23
# 	except:
# 		pass
	
# 	pool_id 				= pool
# 	try:
# 		pool_nm 			= models.Pool.objects.filter(id=pool_id)[0]
# 		pool_name 			= pool_nm.pool_name
# 		ws.cell('F4').value = pool_name
# 	except:
# 		pass

# 	sums = 0

# 	thin_border  = Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
# 	my_style     = Style(font=Font(name='Tahoma', size=9, bold=False),border=thin_border)
# 	_row_style   = Style(font=Font(name='Tahoma', size=9, bold=True),border=thin_border)
# 	_styles_rows = Style(font=Font(name='Tahoma', size=9, italic=False,bold=True),alignment=Alignment(horizontal='center'),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))

# 	qty   		 = 0
# 	actual_tot   = 0
# 	tot_proj     = 0
# 	tot_bench    = 0
# 	tot_proj_tot = 0
# 	bench_total  = 0
# 	raise_tot    = 0
# 	main_totx 	 = 0
# 	mtx 		 = 0	
# 	avg       	 = 0
# 	proj_avg  	 = 0
# 	bench_avg 	 = 0
# 	a   	  	 = 0
# 	rt  	  	 = 0
# 	v1 		  	 = 0
# 	v2 		  	 = 0
# 	v3 		  	 = 0

	
# 	_styles44 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='ffd966')))
# 	_styles55 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF0000')))
# 	_styles66 	 = Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF6600')))


# 	for m in voyage_data:
# 		thin_border 	= Border(left=Side(style='thin'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin'))
# 		my_style    	= Style(font=Font(name='Tahoma', size=9, bold=False),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
# 		_row_style    	= Style(font=Font(name='Tahoma', size=9, bold=False),border=Border(right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
# 		rowstyle    	= Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(left=Side(style='thin',color='ebe6e6'),right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
# 		right_styles 	= Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(right=Side(style='thin',color='0e84b5'),left=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
# 		left_stylesx 	= Style(font=Font(name='Tahoma', size=8, bold=True),border=Border(left=Side(style='thin',color='0e84b5'),right=Side(style='thin',color='ebe6e6'),top=Side(style='thin',color='ebe6e6'),bottom=Side(style='thin',color='ebe6e6')))
# 		vrow_style    	= Style(font=Font(name='Calibri', size=9, bold=True),border=Border(left=Side(style='thin',color='ebe6e6'),right=Side(style='thin',color='0e84b5'),top=Side(style='thin',color='ebe6e6'), bottom=Side(style='thin',color='ebe6e6')),alignment=Alignment(vertical='top',wrap_text= True))


# 		sum_cc = len(m['grade_data'])
# 		ee = 0
# 		for c in range(0,int(sum_cc)):
# 			v = int(i+1)+int(c)
# 			ws.cell('Y'+str(i)).value  = "=SUM(Y"+str(i+1)+":Y"+str(v)+")"
# 			ws.cell('Z'+str(i)).value  = "=SUM(Z"+str(i+1)+":Z"+str(v)+")"
# 			ws.cell('AA'+str(i)).value = "=SUM(AA"+str(i+1)+":AA"+str(v)+")"
# 			mergw1 = ('AK'+str(i)+':AK'+str(i+ee+1))
# 			ws.merge_cells(mergw1)
# 			ee+=1
		
		
# 		if m['remark_for_pv']!="None":
# 			ws.cell('AK'+str(i)).value = m['remark_for_pv']
# 		else:
# 			ws.cell('AK'+str(i)).value = ""

# 		ws.cell('AK'+str(i)).style = vrow_style
# 		if m['late_icon']=='L':
# 			ws.cell('B'+str(i)).style = _styles44
# 		elif m['late_icon']=='C':
# 			ws.cell('B'+str(i)).style = _styles55
# 		elif m['late_icon']=='L&C':			
# 			ws['B'+str(i)].fill = GradientFill('linear', stop = ('ccff33','dedb21'))
# 		else:
# 			ws.cell('B'+str(i)).style = rowstyle		


# 		ws.cell('A'+str(i)).value = j		
# 		ws.cell('B'+str(i)).value = str(m['ship_name'])+'_'+str(m['voyage_no'])		
# 		try:
# 			ws.cell('C'+str(i)).value = m['heating_system']
# 		except:
# 			ws.cell('C'+str(i)).value = ""

# 		try:
# 			ws.cell('R'+str(i)).value = m['net_fuel']
# 		except:
# 			pass
# 		try:
# 			ws.cell('AH'+str(i)).value = m['total_pi']
# 		except:
# 			pass

		
# 		ws.cell('A'+str(i)).style  = left_stylesx
# 		ws.cell('B'+str(i)).style  = rowstyle
# 		ws.cell('C'+str(i)).style  = _styles_rows
# 		ws.cell('R'+str(i)).style  = _row_style
# 		ws.cell('AH'+str(i)).style = _row_style
# 		ws.cell('D'+str(i)).style  = _row_style
# 		ws.cell('E'+str(i)).style  = _row_style
# 		ws.cell('F'+str(i)).style  = _row_style
# 		ws.cell('G'+str(i)).style  = _row_style
# 		ws.cell('H'+str(i)).style  = _row_style
# 		ws.cell('I'+str(i)).style  = _row_style
# 		ws.cell('J'+str(i)).style  = _row_style
# 		ws.cell('K'+str(i)).style  = _row_style
# 		ws.cell('L'+str(i)).style  = _row_style
# 		ws.cell('M'+str(i)).style  = _row_style
# 		ws.cell('N'+str(i)).style  = _row_style
# 		ws.cell('AB'+str(i)).style = _row_style
# 		ws.cell('AC'+str(i)).style = _row_style
# 		ws.cell('AD'+str(i)).style = _row_style
# 		ws.cell('AE'+str(i)).style = _row_style
# 		ws.cell('AF'+str(i)).style = _row_style
# 		ws.cell('AG'+str(i)).style = _row_style
		
# 		try:
# 			ws.cell('J'+str(i)).value  = round(m['tot_quantity'],1)
# 		except:
# 			ws.cell('J'+str(i)).value  = 0.0

# 		ws.cell('J'+str(i)).style  = _row_style
# 		ws.cell('P'+str(i)).value  = m['tot_actual_total']
# 		ws.cell('P'+str(i)).style  = _row_style
# 		ws.cell('R'+str(i)).value  = m['tot_proj']
# 		ws.cell('R'+str(i)).style  = _row_style		
# 		get_variance 				= ((m['tot_actual_total']-m['tot_proj'])/m['tot_actual_total'])
# 		ws.cell('AB'+str(i)).value  = get_variance*100


# 		try:
# 			ws.cell('N'+str(i)).value  = round(m['avg_of_day'],1)
# 			ws.cell('N'+str(i)).style  = _row_style
# 		except:
# 			ws.cell('N'+str(i)).value  = 0.0
# 			ws.cell('N'+str(i)).style  = _row_style

# 		try:
# 			ws.cell('O'+str(i)).value  = round(m['maintain_total'],1)
# 			ws.cell('O'+str(i)).style  = _row_style
# 		except:
# 			pass
		

# 		try:
# 			ws.cell('Q'+str(i)).value  = round(m['proj_maintain_total'],1)
# 			ws.cell('Q'+str(i)).style  = _row_style
# 		except:
# 			pass



# 		try:
# 			ws.cell('R'+str(i)).value  = round(m['total_proj_tot'],1)
# 			ws.cell('R'+str(i)).style  = _row_style
# 		except:
# 			pass

# 		try:
# 			ws.cell('S'+str(i)).value  = round(m['total_tot_bnch'],1)
# 			ws.cell('S'+str(i)).style  = _row_style
# 		except:
# 			pass

# 		try:
# 			ws.cell('U'+str(i)).value  = round(m['tot_bench'],1)
# 			ws.cell('U'+str(i)).style  = _row_style
# 		except:
# 			pass

# 		try:
# 			ws.cell('T'+str(i)).value  = round(m['total_raises'],1)
# 			ws.cell('T'+str(i)).style  = _row_style
# 		except:
# 			pass

# 		try:
# 			ws.cell('V'+str(i)).value  = round(m['tot_actual_per_day'],1)
# 			ws.cell('V'+str(i)).style  = _row_style
# 		except:
# 			pass

# 		try:
# 			ws.cell('W'+str(i)).value  = round(m['tot_mtday_projx'],1)
# 			ws.cell('W'+str(i)).style  = _row_style
# 		except:
# 			pass

# 		try:
# 			ws.cell('X'+str(i)).value  = round(m['tot_bench_dayx'],1)
# 			ws.cell('X'+str(i)).style  = _row_style
# 		except:
# 			pass

# 		try:
# 			ws.cell('AC'+str(i)).value  = round(m['amb_temp'],1)
# 			ws.cell('AC'+str(i)).style  = _row_style
# 		except:
# 			pass

# 		try:
# 			ws.cell('AD'+str(i)).value  = round(m['wind_temp'],1)
# 			ws.cell('AD'+str(i)).style  = _row_style
# 		except:
# 			pass

# 		try:
# 			ws.cell('AE'+str(i)).value  = round(m['deck_wetness'],1)
# 			ws.cell('AE'+str(i)).style  = _row_style
# 		except:
# 			pass

# 		try:
# 			ws.cell('AF'+str(i)).value  =round( m['net_fuel'],1)
# 			ws.cell('AF'+str(i)).style  = _row_style
# 		except:
# 			pass

# 		try:			
# 			ws.cell('AG'+str(i)).value  = round(m['fuel_factor'],1)
# 			ws.cell('AG'+str(i)).style  = _row_style
# 		except:
# 			ws.cell('AG'+str(i)).value  = ''
# 			ws.cell('AG'+str(i)).style  = _row_style

# 		try:
# 	  		ws.cell('AH'+str(i)).value  = round(m['lsfo_factor'],1)
# 			ws.cell('AH'+str(i)).style  = _row_style
# 		except:
# 			ws.cell('AH'+str(i)).value  = ''
# 			ws.cell('AH'+str(i)).style  = _row_style
			
# 		try:
# 			ws.cell('AI'+str(i)).value  = round(m['gas_factor'],1)
# 			ws.cell('AI'+str(i)).style  = _row_style
# 		except:
# 			ws.cell('AI'+str(i)).value  = ''
# 			ws.cell('AI'+str(i)).style  = _row_style


# 		try:
# 			ws.cell('AJ'+str(i)).value  = round(m['diesel_factor'],1)
# 			ws.cell('AJ'+str(i)).style  = _row_style
# 		except:
# 			ws.cell('AJ'+str(i)).value  = ''
# 			ws.cell('AJ'+str(i)).style  = _row_style

# 		avg+=m['tot_actual_per_day']
# 		proj_avg+=m['tot_mtday_projx']
# 		bench_avg+=m['tot_bench_dayx']
# 		if (m['ship_name']):
# 			rt+=1


# 		ws.cell('J'+str(i)).style 		  = rowstyle
# 		ws.cell('N'+str(i)).style 		  = rowstyle
# 		ws.cell('O'+str(i)).style         = rowstyle
#  		ws.cell('P'+str(i)).style         = rowstyle
#  		ws.cell('Q'+str(i)).style         = rowstyle
#  		ws.cell('R'+str(i)).style         = rowstyle
#  		ws.cell('S'+str(i)).style         = rowstyle
#  		ws.cell('T'+str(i)).style         = rowstyle
#  		ws.cell('U'+str(i)).style         = rowstyle
#  		ws.cell('V'+str(i)).style         = rowstyle
#  		ws.cell('W'+str(i)).style         = rowstyle
#  		ws.cell('X'+str(i)).style         = rowstyle
#  		ws.cell('Y'+str(i)).style         = rowstyle
#  		ws.cell('N'+str(i)).style         = rowstyle
#  		ws.cell('Z'+str(i)).style         = rowstyle
#  		ws.cell('AA'+str(i)).style        = rowstyle
# 		ws.cell('AF'+str(i)).style        = rowstyle
# 		ws.cell('AG'+str(i)).style        = rowstyle
# 		ws.cell('AH'+str(i)).style        = rowstyle
# 		ws.cell('AB'+str(i)).style        = rowstyle
# 		ws.cell('AC'+str(i)).style        = rowstyle
# 		ws.cell('AD'+str(i)).style        = rowstyle
# 		ws.cell('AE'+str(i)).style        = rowstyle
# 		ws.cell('B'+str(i)).style         = rowstyle
# 		ws.cell('AI'+str(i)).style        = rowstyle
# 		ws.cell('AJ'+str(i)).style        = rowstyle		

#  		ws.cell('J'+str(i)).number_format = '#0.0'
#  		ws.cell('O'+str(i)).number_format = '#0.0'
#  		ws.cell('P'+str(i)).number_format = '#0.0'
#  		ws.cell('Q'+str(i)).number_format = '#0.0'
#  		ws.cell('R'+str(i)).number_format = '#0.0'
#  		ws.cell('S'+str(i)).number_format = '#0.0'
#  		ws.cell('T'+str(i)).number_format = '#0.0'
#  		ws.cell('U'+str(i)).number_format = '#0.0'
#  		ws.cell('V'+str(i)).number_format = '#0.0'
#  		ws.cell('AB'+str(i)).number_format = '#0.0'

#  		ws.cell('W'+str(i)).number_format  = '#0.0'
#  		ws.cell('X'+str(i)).number_format  = '#0.0'
#  		ws.cell('Y'+str(i)).number_format  = '#0.0'
#  		ws.cell('Z'+str(i)).number_format  = '#0.0'
#  		ws.cell('AA'+str(i)).number_format = '#0.0' 		
# 		ws.cell('AC'+str(i)).number_format = '#0'
# 		ws.cell('AD'+str(i)).number_format = '#0'
#  		ws.cell('N'+str(i)).number_format  = '#0.0'
 		
# 		a=a+m['tot_bench']

# 	 	for g in m['grade_data']:
# 			ws.cell('D'+str(i+1)).value  = g['cargo_grade_name']
# 			ws.cell('E'+str(i+1)).value  = g['loading_port']

# 			ws.cell('N'+str(i+1)).value  = g['no_of_day']
# 			ws.cell('O'+str(i+1)).value  = g['actual_to_maintain']

# 			try:
# 				load_date_etb   		    = str(g['etd_load_port'])[0:10]
# 				load_etb_format 		    = datetime.strptime(load_date_etb, "%Y-%m-%d").strftime('%d/%b/%Y')
# 				ws.cell('F'+str(i+1)).value = load_etb_format
# 			except:
# 				pass

# 	 		ws.cell('G'+str(i+1)).value = g['discharging_port']
# 	 		ws.cell('B'+str(i+1)).style = _row_style
# 	 		ws.cell('G'+str(i+1)).style = _row_style
# 	 		ws.cell('C'+str(i+1)).style = _row_style
# 	 		ws.cell('D'+str(i+1)).style = _row_style
# 	 		ws.cell('E'+str(i+1)).style = _row_style
# 	 		ws.cell('F'+str(i+1)).style = _row_style
# 	 		ws.cell('H'+str(i+1)).style = _row_style
# 	 		ws.cell('I'+str(i+1)).style = _row_style
# 	 		ws.cell('J'+str(i+1)).style = _row_style
# 	 		ws.cell('G'+str(i+1)).style = _row_style

# 	 		ws.cell('AB'+str(i+1)).style = _row_style
# 	 		ws.cell('AC'+str(i+1)).style = _row_style
# 	 		ws.cell('AD'+str(i+1)).style = _row_style
# 	 		ws.cell('AE'+str(i+1)).style = _row_style
# 	 		ws.cell('AF'+str(i+1)).style = _row_style
# 	 		ws.cell('AG'+str(i+1)).style = _row_style

# 	 		ws.cell('AH'+str(i+1)).style = _row_style
# 	 		ws.cell('AI'+str(i+1)).style = _row_style
# 	 		ws.cell('AJ'+str(i+1)).style = _row_style
	 		

# 	 		ws.cell('K'+str(i+1)).style = _row_style
# 	 		ws.cell('L'+str(i+1)).style = _row_style
# 	 		ws.cell('M'+str(i+1)).style = _row_style
# 	 		ws.cell('N'+str(i+1)).style = _row_style

# 	 		ws.cell('O'+str(i+1)).style = _row_style
# 	 		ws.cell('P'+str(i+1)).style = _row_style
# 	 		ws.cell('Q'+str(i+1)).style = _row_style
# 	 		ws.cell('R'+str(i+1)).style = _row_style
# 	 		ws.cell('S'+str(i+1)).style = _row_style
# 	 		ws.cell('T'+str(i+1)).style = _row_style
# 	 		ws.cell('U'+str(i+1)).style = _row_style
# 	 		ws.cell('V'+str(i+1)).style = _row_style
# 	 		ws.cell('W'+str(i+1)).style = _row_style
# 	 		ws.cell('X'+str(i+1)).style = _row_style
# 	 		ws.cell('Y'+str(i+1)).style = _row_style
# 	 		ws.cell('N'+str(i+1)).style = _row_style
# 	 		ws.cell('AK'+str(i+1)).style = right_styles
# 	 		ws.cell('J'+str(i+1)).number_format = '#0.0'
# 	 		ws.cell('O'+str(i+1)).number_format = '#,#0.0'
# 	 		ws.cell('P'+str(i+1)).number_format = '#,#0.0'
# 	 		ws.cell('Q'+str(i+1)).number_format = '#,#0.0'
# 	 		ws.cell('R'+str(i+1)).number_format = '#,#0.0'
# 	 		ws.cell('S'+str(i+1)).number_format = '#,#0.0'
# 	 		ws.cell('S'+str(i+1)).number_format = '#,#0.0'
# 	 		ws.cell('T'+str(i+1)).number_format = '#,#0.0'
# 	 		ws.cell('U'+str(i+1)).number_format = '#,#0.0'
# 	 		ws.cell('V'+str(i+1)).number_format = '#,#0.0'

# 	 		ws.cell('W'+str(i+1)).number_format  = '#,#0.0'
# 	 		ws.cell('X'+str(i+1)).number_format  = '#,#0.0'
# 	 		ws.cell('Y'+str(i+1)).number_format  = '#,#0.0'
# 	 		ws.cell('Z'+str(i+1)).number_format  = '#,#0.0'
# 	 		ws.cell('AA'+str(i+1)).number_format = '#,#0.0'
#  			ws.cell('AB'+str(i+1)).number_format = '#,#0.0'
#  			ws.cell('N'+str(i+1)).number_format  = '#0.0'
			
# 			ws.cell('A'+str(i+1)).style  = left_stylesx

# 	 		try:
# 	 			disch_date_eta 			    = str(g['etd_discharge_port'])[0:10]
# 	 			disch_date_format 		    = datetime.strptime(disch_date_eta, "%Y-%m-%d").strftime('%d/%b/%Y')
# 	 			ws.cell('I'+str(i+1)).value = disch_date_format
# 	 		except:
# 	 			pass

# 	 		try:
# 	 			eta_disch_date 			    = str(g['eta_discharge_port'])[0:10]
# 	 			eta_disch_date_format 		= datetime.strptime(eta_disch_date, "%Y-%m-%d").strftime('%d/%b/%Y')
# 	 			ws.cell('H'+str(i+1)).value = eta_disch_date_format
# 	 		except:
# 	 			pass

# 	 		qty = qty +g['quantity']
# 			ws.cell('J'+str(i+1)).value = g['quantity']

# 			if g['load_temp']==0:
# 				g['load_temp'] = ''
# 			else:
# 				g['load_temp'] = round(g['load_temp'],1)

# 			try:
# 				ws.cell('K'+str(i+1)).value = g['load_temp']
# 			except:
# 				ws.cell('K'+str(i+1)).value = 0.0



# 			if g['trans_temp']==0:
# 				g['trans_temp'] = ''
# 			else:
# 				g['trans_temp'] = round(g['trans_temp'],1)

# 			try:
# 				ws.cell('L'+str(i+1)).value = round(g['trans_temp'],1)
# 			except:
# 				ws.cell('L'+str(i+1)).value = 0.0

# 			if  g['discharge_temp']==0:
# 				g['discharge_temp'] = ''
# 			else:
# 				g['discharge_temp'] =  round(g['discharge_temp'],1)

# 			try:
# 				ws.cell('M'+str(i+1)).value = round(g['discharge_temp'],1)
# 			except:
# 				ws.cell('M'+str(i+1)).value = 0.0

# 			actual_tot = actual_tot+ g['actual_total']
# 			ws.cell('P'+str(i+1)).value = g['actual_total']
# 			ws.cell('Q'+str(i+1)).value = g['proj_projected']
# 			ws.cell('Q'+str(i+1)).style = _row_style
# 			v1+=g['actual_raise']
# 			v2+=g['projected_raise']
# 			v3+=g['bench_raisec']

# 			ws.cell('Y'+str(i+1)).value  = g['actual_raise']
# 			ws.cell('Z'+str(i+1)).value  = g['projected_raise']
# 			ws.cell('AA'+str(i+1)).value = g['bench_raisec']

# 			ws.cell('Y'+str(i+1)).style  = my_style
# 			ws.cell('Z'+str(i+1)).style  = my_style
# 			ws.cell('AA'+str(i+1)).style = my_style


# 			ws.cell('AJ'+str(i+1)).style = _row_style

# 			tot_proj=tot_proj+g['proj_projected']
# 			tot_proj_tot=tot_proj_tot+g['proj_total']
# 			bench_total+=bench_total+g['bench_total']
# 			ws.cell('R'+str(i+1)).value = g['proj_total']
# 			tot_bench=tot_bench+g['bench_to_maintain']
# 			ws.cell('S'+str(i+1)).value = g['bench_to_maintain']
# 			ws.cell('U'+str(i+1)).value = g['bench_total']
# 			ws.cell('T'+str(i+1)).value = g['bench_to_raise']
# 			ws.cell('V'+str(i+1)).value = g['mtday_actual']
# 			ws.cell('W'+str(i+1)).value = g['mtday_proj']
# 			ws.cell('x'+str(i+1)).value = g['mtday_bench']

# 			raise_tot+=g['bench_to_raise']
# 			main_totx+=m['maintain_total']

# 			ws.cell('K'+str(i+1)).number_format = '#0.0'
# 			ws.cell('L'+str(i+1)).number_format = '#0.0'
# 			ws.cell('M'+str(i+1)).number_format = '#0.0'
		
# 			ws.cell('I'+str(i+1)).number_format = '#0.0'
# 			ws.cell('T'+str(i+1)).number_format = '#0.0'
# 			ws.cell('O'+str(i+1)).number_format = '#0.0'
# 			ws.cell('P'+str(i+1)).number_format = '#0.0'
# 			ws.cell('J'+str(i+1)).number_format = '#0.0'
# 			ws.cell('Q'+str(i+1)).number_format = '#0.0'
# 			ws.cell('S'+str(i+1)).number_format = '#0.0'
# 			ws.cell('U'+str(i+1)).number_format = '#0.0'
# 			ws.cell('V'+str(i+1)).number_format = '#0.0'
# 			ws.cell('W'+str(i+1)).number_format = '#0.0'

# 			ws.cell('Y'+str(i+1)).number_format  = '#,#0.0'
# 			ws.cell('Z'+str(i+1)).number_format  = '#,#0.0'
# 			ws.cell('AA'+str(i+1)).number_format = '#,#0.0'
			

# 			i=i+1

# 		i=i+1
# 		j+=1

# 		mtx+=m['maintain_total']

# 	for v in range(12,int(ws.max_row)+2):
# 		ws.row_dimensions[(v)].height = 20


# 	_row_count 		= ws.max_row
# 	_styles_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin',color='FFFFFF'),top=Side(style='thin',color='4B77BE'),bottom=Side(style='thin',color='4B77BE')))
# 	_styles2 		= Style(font=Font(name='Tahoma', size=9, italic=True,bold=True,color=colors.WHITE),alignment=Alignment(horizontal='right'))
# 	_styles 		= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(top=Side(style='thin'),bottom=Side(style='thin')))
# 	_right_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
# 	_leftt_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin'),top=Side(style='thin'),bottom=Side(style='thin')))
	
# 	_lastx_border	= Style(font=Font(name='Tahoma', size=9, bold=True),fill=PatternFill(patternType='solid', fgColor=Color(rgb='DBE5F1')),border=Border(left=Side(style='thin',color='FFFFFF'),right=Side(style='thin',color='4B77BE'),top=Side(style='thin',color='4B77BE'),bottom=Side(style='thin',color='4B77BE')))

# 	ws.cell('AE'+str(_row_count+1)).style = _styles_border
# 	_row_qty    	= 'J'+str((_row_count))
# 	_row_load_temp  = 'K'+str((_row_count))
# 	_row_trans_temp = 'L'+str((_row_count))
# 	_row_disch_temp = 'M'+str((_row_count))
# 	_row_amb_temp   = 'AB'+str((_row_count))
# 	_row_wind_temp  = 'AC'+str((_row_count))
# 	_row_deck_temp  = 'AD'+str((_row_count))
# 	_row_net_saving = 'AE'+str((_row_count))
# 	_row_total_pi   = 'AH'+str((_row_count))	
# 	_row_eeoi_ 		= 'AG'+str((_row_count))
# 	_row_fuel_oil   = 'AF'+str((_row_count))
# 	_row_lsfo   	= 'AG'+str((_row_count))
# 	_row_gas_oil    = 'AH'+str((_row_count))
# 	_row_diesel     = 'AI'+str((_row_count))
# 	_row_calc       = 'AJ'+str((_row_count))


# 	ws.cell('AF'+str(_row_count+1)).value  = "=SUM(AF12:"+_row_fuel_oil+")"
# 	ws.cell('AF'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('AF'+str(_row_count+1)).number_format = '#,#0.0'
# 	ws.cell('AG'+str(_row_count+1)).value  = "=SUM(AG12:"+_row_lsfo+")"
# 	ws.cell('AG'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('AG'+str(_row_count+1)).number_format = '#,#0.0'
# 	ws.cell('AH'+str(_row_count+1)).value  = "=SUM(AH12:"+_row_gas_oil+")"
# 	ws.cell('AH'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('AH'+str(_row_count+1)).number_format = '#,#0.0'
# 	ws.cell('AI'+str(_row_count+1)).value  = "=SUM(AI12:"+_row_diesel+")"
# 	ws.cell('AI'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('AI'+str(_row_count+1)).number_format = '#,#0.0'
# 	ws.cell('AJ'+str(_row_count+1)).value  = "=SUM(AJ12:"+_row_calc+")"
# 	ws.cell('AJ'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('AJ'+str(_row_count+1)).number_format = '#,#0.0'

# 	try:
# 		averge_actual_m_day = avg/rt
# 	except:
# 		_averge_actual_m_day = 0

# 	try:
# 		_avgerge_proj_m_day  = proj_avg/rt
# 	except:
# 		_avgerge_proj_m_day  = 0

# 	try:
# 		_avgerge_bench_m_day = bench_avg/rt
# 	except:
# 		_avgerge_bench_m_day = 0

# 	ws.cell('J'+str(_row_count+1)).value  = qty
	
# 	ws.cell('O'+str(_row_count+1)).value  = mtx
# 	ws.cell('O'+str(_row_count+1)).style  = _styles
# 	ws.cell('O'+str(_row_count+1)).number_format = '#,#0.0'

# 	ws.cell('K'+str(_row_count+1)).value  = "=Average(K12:"+_row_load_temp+")"
# 	ws.cell('K'+str(_row_count+1)).style  = _styles
# 	ws.cell('K'+str(_row_count+1)).number_format = '#,#0.0'

# 	ws.cell('L'+str(_row_count+1)).value  = "=Average(L12:"+_row_trans_temp+")"
# 	ws.cell('L'+str(_row_count+1)).style  = _styles
# 	ws.cell('L'+str(_row_count+1)).number_format = '#,#0.0'

# 	ws.cell('M'+str(_row_count+1)).value  = "=Average(M12:"+_row_disch_temp+")"
# 	ws.cell('M'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('M'+str(_row_count+1)).number_format = '#,#0.0'

# 	ws.cell('J'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('K'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('L'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('O'+str(_row_count+1)).style  = _styles_border

# 	ws.cell('N'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('P'+str(_row_count+1)).value  = actual_tot

# 	ws.cell('A'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('B'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('C'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('D'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('E'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('F'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('G'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('H'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('I'+str(_row_count+1)).style  = _styles_border

# 	ws.cell('P'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('Q'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('Q'+str(_row_count+1)).value  = tot_proj
# 	ws.cell('R'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('R'+str(_row_count+1)).value  = tot_proj_tot
# 	ws.cell('S'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('S'+str(_row_count+1)).value  = tot_bench
# 	ws.cell('U'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('U'+str(_row_count+1)).value  = a
# 	ws.cell('T'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('T'+str(_row_count+1)).value  = raise_tot
# 	ws.cell('R'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('AE'+str(_row_count+1)).value = "=SUM(AE12:"+_row_net_saving+")"
# 	ws.cell('AI'+str(_row_count+1)).style = right_styles
# 	ws.cell('AE'+str(_row_count+1)).number_format = '#,#0.0'	

# 	ws.cell('V'+str(_row_count+1)).value  = _averge_actual_m_day
# 	ws.cell('V'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('V'+str(_row_count+1)).number_format = '#,#0.0'

# 	ws.cell('W'+str(_row_count+1)).value  = _avgerge_proj_m_day
# 	ws.cell('W'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('W'+str(_row_count+1)).number_format = '#,#0.0'

# 	ws.cell('X'+str(_row_count+1)).value  = _avgerge_bench_m_day
# 	ws.cell('X'+str(_row_count+1)).style  = _styles_border
# 	ws.cell('X'+str(_row_count+1)).number_format = '#,#0.0'

# 	ws.cell('AB'+str(_row_count+1)).value = "=Average(AB12:"+_row_amb_temp+")"
# 	ws.cell('AB'+str(_row_count+1)).style = _styles_border
# 	ws.cell('AB'+str(_row_count+1)).number_format = '#,#0.0'

# 	ws.cell('AC'+str(_row_count+1)).value = "=Average(AC12:"+_row_wind_temp+")"
# 	ws.cell('AC'+str(_row_count+1)).style = _styles_border
# 	ws.cell('AC'+str(_row_count+1)).number_format = '#,#0.0'

# 	ws.cell('AD'+str(_row_count+1)).value = "=Average(AD12:"+_row_deck_temp+")"
# 	ws.cell('AD'+str(_row_count+1)).style = _styles_border
# 	ws.cell('AD'+str(_row_count+1)).number_format = '#,#0.0'

	
# 	ws.cell('J'+str(_row_count+1)).style 	= _styles_border
# 	ws.cell('Y'+str(_row_count+1)).style  	= _right_border
# 	ws.cell('Y'+str(_row_count+1)).style  	= _styles_border
# 	ws.cell('Z'+str(_row_count+1)).style  	= _right_border
# 	ws.cell('Z'+str(_row_count+1)).style  	= _styles_border
# 	ws.cell('AA'+str(_row_count+1)).style  	= _right_border
# 	ws.cell('AA'+str(_row_count+1)).style  	= _styles_border
# 	ws.cell('AB'+str(_row_count+1)).style 	= _right_border
# 	ws.cell('AB'+str(_row_count+1)).style 	= _styles_border
# 	ws.cell('AI'+str(_row_count+1)).style 	= _styles_border 
# 	ws.cell('AJ'+str(_row_count+1)).style 	= _styles_border 
# 	ws.cell('AK'+str(_row_count+1)).style 	= _lastx_border 

	
# 	ws.cell('J'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('K'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('L'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('M'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('N'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('O'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('P'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('J'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('Q'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('R'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('S'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('T'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('U'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('V'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('W'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('X'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('Y'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('Z'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('AA'+str(_row_count+1)).number_format = '#0.0'
# 	ws.cell('AB'+str(_row_count+1)).number_format = '#0.0'
	
# 	avg_of_actual_raise = v1/rt
# 	avg_of_proj_raise   = v2/rt
# 	avg_of_bench_raise  = v3/rt
# 	ws.cell('Y'+str(_row_count+1)).value 	= avg_of_actual_raise
# 	ws.cell('Z'+str(_row_count+1)).value 	= avg_of_proj_raise
# 	ws.cell('AA'+str(_row_count+1)).value 	= avg_of_bench_raise


# 	merge = ('AH'+str(_row_count+2)+':AJ'+str(_row_count+2))
# 	ws.merge_cells(merge)
# 	ws.cell('AH'+str(_row_count+2)).value = "Generated By CHAMP"
# 	ws.cell('AH'+str(_row_count+2)).style = _styles2

# 	merge1 = ('A'+str(_row_count+1)+':I'+str(_row_count+1))
# 	ws.merge_cells(merge1)

# 	arr         = ['ATD','ATA','Actual','Projected','Benchmark','Deck Wetness','Low Sulphur Oil','Gas Oil','Fuel Oil','Diesel Oil','Late Nomination','Crude Oil Wash']
# 	define      = ['Actual Time of Depature','Actual Time of Arrival','Actual Consumption Reported by the Vessel','Estimated Consumption as per Plan','Estimated consumption derived from Benchmarking tables after having analyzed several cargo heating logs of various clients before inception of Blue Water Cargo Heating Management System','Rating to indicate wetness on Deck','Includes L.S.F.O, U.L.S.F.O and V.L.S.F.O','Includes MGO, L.S.M.G.O','Includes HSFO','Includes Diesel Oil','','']
# 	_border	    	= Style(font=Font(name='Arial', size=9, italic=False,bold=True,color=colors.BLACK),alignment=Alignment(horizontal='left'))
# 	_font_style		= Style(font=Font(name='Arial', size=9, italic=False,bold=False,color=colors.BLACK),alignment=Alignment(horizontal='left'))

# 	left_stylesborderw	  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(left=Side(style='thin',color='323296')))
# 	right_stylesborderw	  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(right=Side(style='thin',color='323296')))
# 	bottom_stylesborderw  = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(bottom=Side(style='thin',color='323296')))
# 	top_stylesborderw     = Style(font=Font(name='Tahoma', size=9, bold=True),border=Border(top=Side(style='thin',color='323296')))

# 	_for_late	= Style(font=Font(name='Tahoma', size=9, bold=False),fill=PatternFill(patternType='solid', fgColor=Color(rgb='ffd966')))
# 	_for_cow 	= Style(font=Font(name='Tahoma', size=9, bold=False),fill=PatternFill(patternType='solid', fgColor=Color(rgb='FF0000')))

# 	for t in range(0,12):
# 		#ws.cell('C'+str(_row_count+t+5)).style = (t+1)
# 		ws.cell('C'+str(_row_count+t+5)).value = str(t+1)+' '+str(arr[t])
# 		#ws.cell('D'+str(_row_count+t+5)).value = arr[t]
# 		ws.cell('D'+str(_row_count+t+5)).value = define[t]
# 		ws.cell('T'+str(_row_count+5+t)).style = right_stylesborderw
# 		ws.cell('D'+str(_row_count+5+t)).style = _font_style
# 		ws.cell('C'+str(_row_count+5+t)).style = left_stylesborderw

# 	ws.cell('C'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('D'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('E'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('F'+str(_row_count+4)).style = bottom_stylesborderw
	
# 	ws.cell('G'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('H'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('I'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('J'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('K'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('L'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('M'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('N'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('O'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('P'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('T'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('S'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('Q'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('R'+str(_row_count+4)).style = bottom_stylesborderw
# 	ws.cell('C'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('D'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('E'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('F'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('G'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('H'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('I'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('J'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('K'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('L'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('M'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('N'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('O'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('P'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('T'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('S'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('Q'+str(_row_count+17)).style = top_stylesborderw
# 	ws.cell('R'+str(_row_count+17)).style = top_stylesborderw



# 	ws.cell('D'+str(_row_count+15)).style = _for_late
# 	ws.cell('D'+str(_row_count+16)).style = _for_cow
	

# 	wb.save(my_dir+'/'+str(client_name)+'_Voyage_Summary.xlsx')
# 	return 1