from hb import models
import copy
from datetime import timedelta
from etherm.ethermAI import heat_loss_from_walls as hlfw
import pprint
from etherm.views import views_manual_etherm as temp_drop
from etherm.ethermAI import helper
from etherm.ethermAI import cargo_heating_test as cht
from etherm.ethermAI import Heat_Scheduling

def plan_optimum_voyage(self):
	day_pointer=0
	heating_continued=False
	while day_pointer<len(self.dht_head_list)-1:
		gwd=helper.get_grade_wise_details(self.dht_tanks_array[day_pointer])
		is_heating_required=False
		self.dht_head_list[day_pointer].heating_hours=0.0
		
		print "heating"

		#to calculate the cargo required min. days from max to min
		for i, dt in enumerate(self.dht_tanks_array[day_pointer]):
			temperature_drop=temp_drop.simulate_temp_drop(dt, self.dht_tanks_array[day_pointer])
			if not temperature_drop:
				temperature_drop=0.0
				self.dht_tanks_array[day_pointer+1][i].avg_temp = dt.avg_temp
			else:
				self.dht_tanks_array[day_pointer+1][i].avg_temp = dt.avg_temp - temperature_drop

		next_gwd=helper.get_grade_wise_details(self.dht_tanks_array[day_pointer+1])
		for gid in next_gwd:
			if next_gwd[gid]['avg_temp']<=next_gwd[gid]['min_temp']:
				is_heating_required=True
		
		if is_heating_required or heating_continued:
			min_max_to_min_days=999
			fastest_gid=None
			for gid in next_gwd:
				#temp drop gradewise
				gwd[gid]['temp_drop']=gwd[gid]['avg_temp']-next_gwd[gid]['avg_temp']
				gwd[gid]['max_to_min_days']=(gwd[gid]['max_temp']-gwd[gid]['min_temp'])/gwd[gid]['temp_drop']
				#min no. of days
				if gwd[gid]['max_to_min_days']<min_max_to_min_days:
					min_max_to_min_days=gwd[gid]['max_to_min_days']
					fastest_gid=gid
			for gid in next_gwd:
				required_temp=gwd[gid]['min_temp']+min_max_to_min_days*gwd[gid]['temp_drop']
				print "MAX_Raise",gwd[gid]['max_raise']
				max_raise_db=gwd[gid]['max_raise']
				if next_gwd[gid]['avg_temp']>=required_temp:
					continue
				if (required_temp-gwd[gid]['avg_temp'])>max_raise_db:# 4 to be replaced by max_raise_day
					next_gwd[gid]['avg_temp']=gwd[gid]['avg_temp']+max_raise_db
					heating_continued=True
					self.dht_head_list[day_pointer].heating_hours=24.0
				else:
					next_gwd[gid]['avg_temp']=required_temp
					heating_continued=False
					self.dht_head_list[day_pointer].heating_hours=0.0
				print gid, next_gwd[gid]['avg_temp']
		#update tanks to cargo avg temp
		for dt in self.dht_tanks_array[day_pointer + 1]:
			if dt and dt.quantity>0:
				dt.avg_temp=next_gwd[dt.cargo.id]['avg_temp']

		day_pointer += 1

