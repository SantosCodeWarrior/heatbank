def findHeatLossByWalls( tank , L, B, H, air_temp, sea_temp, curr_dht_tank):
	W = B
	# print "check1"
	
	# print L, B, H, air_temp, sea_temp, tank.avg_temp
	if L == None or B == None or H == None:
		# print "check2"
		return 0
	else:
		try:
			sg = tank.cargo.cargo_grade.specific_gravity
		except:
			return 0
		if not sg > 0:
			# print "check3"
			return 0
		sh = 2
		if sg > 1.25:
			sg = 141.5/(131.5 + sg)
		sh = ((tank.avg_temp + 32) * 1.8 + 671) * (2.1- sg)/2030 * 1/0.2388
		
		if tank.quantity > ( L * B * H * sg):
			# print "check4"
			return 0
		sounding = tank.quantity/L/B/sg
		ullage = H - sounding

		tank_temp = tank.avg_temp
		if tank_temp > 85:
			tank_temp = (tank_temp - 32) * 5.0/9.0
		tair_temp = (sounding * tank_temp + ullage * air_temp )/H
		bottom_temp = (tank_temp + sea_temp)/2
		front = 0; back = 0; top = 0; bottom = 0; side1 = 0; side2 = 0;
		
		top = B * H * (tair_temp - air_temp)
		bottom = B * H * (tank_temp - sea_temp)
		
		# print "check5"
		# SIDE LOSSES >>>>>>>
		side_tank = {
			'sounding' : 0,
			'temp' : (air_temp + tank_temp)/2,
			'ullage' : H,
			'air_temp' : (air_temp + tank_temp)/2
		}
		
		for tk in curr_dht_tank:
			if tk.tank.row == 0 and tk.tank.column!=tank.tank.column:
				sg_t = tank.cargo.cargo_grade.specific_gravity
				if sg_t > 1.25:
							sg_t = 141.5/(131.5 + sg_t)
				dim = fdm(dimensions, tk)
				if dim == 0:
					return 0
				side_tank['sounding'] = tk.quantity/dim['L']/dim['B']/sg_t
				if side_tank['sounding'] > H:
					return 0
				side_tank['ullage'] = H - side_tank['sounding']
				side_tank['temp'] = tk.avg_temp
				side_tank['air_temp'] = (side_tank['sounding'] * tk.avg_temp + side_tank['ullage'] * air_temp )/H

		side1 = L * (sounding * (tank_temp - (0.85 * sea_temp + 0.15 * tank_temp)) + ullage * ( tair_temp - air_temp))
		side2 = 0
		if sounding > side_tank['sounding']:
			side2 += side_tank['sounding'] * L * (tank_temp - side_tank['temp'])
			side2 += (sounding - side_tank['sounding']) * ( tank_temp - side_tank['air_temp']) * L
			side2 += ullage * L * (tair_temp - side_tank['air_temp'])
		else:
			side2 += sounding * L * (tank_temp - side_tank['temp'])
			side2 += (side_tank['sounding'] - sounding) * ( tair_temp - side_tank['temp']) * L
			side2 += ullage * L * (tair_temp - side_tank['air_temp'])


				
		# FRONT ROW >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
		if tank.tank.row == 0:
			back_tank = {
				'sounding' : 0,
				'temp' : (air_temp + tank_temp)/2,
				'ullage' : H,
				'air_temp' : (air_temp + tank_temp)/2
			}
			for tk in curr_dht_tank:
				if tk.tank.row == 1 and tk.tank.column == tank.tank.column:
					sg_t = tank.cargo.cargo_grade.specific_gravity
					if sg_t > 1.25:
								sg_t = 141.5/(131.5 + sg_t)
					dim = fdm(dimensions, tk)
					if dim == 0:
						return 0
					back_tank['sounding'] = tk.quantity/dim['L']/dim['B']/sg_t
					if back_tank['sounding'] > H:
						return 0
					back_tank['ullage'] = H - back_tank['sounding']
					back_tank['temp'] = tk.avg_temp
					back_tank['air_temp'] = (back_tank['sounding'] * tk.avg_temp + back_tank['ullage'] * air_temp )/H

			front = (sounding * (tank_temp - sea_temp) + ullage * ( tair_temp - air_temp)) * B
			back = 0

			if sounding > back_tank['sounding']:
				back += back_tank['sounding'] * W * (tank_temp - back_tank['temp'])
				back += (sounding - back_tank['sounding']) * ( tank_temp - back_tank['air_temp']) * W
				back += ullage * W * (tair_temp - back_tank['air_temp'])
			else:
				back += sounding * W * (tank_temp - back_tank['temp'])
				back += (back_tank['sounding'] - sounding) * ( tair_temp - back_tank['temp']) * W
				back += ullage * W * (tair_temp - back_tank['air_temp']) 


		# LAST ROW >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
		elif tank.tank.row == tank.dht_head.voyage.ship.num_of_tanks - 1:
			front_tank = {
				'sounding' : 0,
				'temp' : (air_temp + tank_temp)/2,
				'ullage' : H,
				'air_temp' : (air_temp + tank_temp)/2
			}
			for tk in curr_dht_tank:
				if tk.tank.row == tank.tank.row - 1 and tk.tank.column == tank.tank.column:
					sg_t = tank.cargo.cargo_grade.specific_gravity
					if sg_t > 1.25:
								sg_t = 141.5/(131.5 + sg_t)
					dim = fdm(dimensions, tk)
					if dim == 0:
						return 0
					front_tank['sounding'] = tk.quantity/dim['L']/dim['B']/sg_t
					if back_tank['sounding'] > H:
						return 0
					front_tank['ullage'] = H - front_tank['sounding']
					front_tank['temp'] = tk.avg_temp
					front_tank['air_temp'] = (front_tank['sounding'] * tk.avg_temp + front_tank['ullage'] * air_temp )/H

			back = (sounding * (tank_temp - sea_temp) + ullage * ( tair_temp - air_temp)) * B
			front = 0

			if sounding > front_tank['sounding']:
				front += front_tank['sounding'] * W * (tank_temp - front_tank['temp'])
				front += (sounding - front_tank['sounding']) * ( tank_temp - front_tank['air_temp']) * W
				front += ullage * W * (tair_temp - front_tank['air_temp'])
			else:
				front += sounding * W * (tank_temp - front_tank['temp'])
				front += (front_tank['sounding'] - sounding) * ( tair_temp - front_tank['temp']) * W
				front += ullage * W * (tair_temp - front_tank['air_temp'])

		else:
			front_tank = {
				'sounding' : 0,
				'temp' : (air_temp + tank_temp)/2,
				'ullage' : H,
				'air_temp' : (air_temp + tank_temp)/2
			}
			back_tank = {
				'sounding' : 0,
				'temp' : (air_temp + tank_temp)/2,
				'ullage' : H,
				'air_temp' : (air_temp + tank_temp)/2
			}
			for tk in curr_dht_tank:
				if tk.tank.row == tank.tank.row - 1 and tk.tank.column == tank.tank.column:
					sg_t = tank.cargo.cargo_grade.specific_gravity
					if sg_t > 1.25:
								sg_t = 141.5/(131.5 + sg_t)
					dim = fdm(dimensions, tk)
					if dim == 0:
						return 0
					front_tank['sounding'] = tk.quantity/dim['L']/dim['B']/sg_t
					if back_tank['sounding'] > H:
						return 0
					front_tank['ullage'] = H - front_tank['sounding']
					front_tank['temp'] = tk.avg_temp
					front_tank['air_temp'] = (front_tank['sounding'] * tk.avg_temp + front_tank['ullage'] * air_temp )/H

				if tk.tank.row == tank.tank.row + 1 and tk.tank.column == tank.tank.column:
					sg_t = tank.cargo.cargo_grade.specific_gravity
					if sg_t > 1.25:
								sg_t = 141.5/(131.5 + sg_t)
					dim = fdm(dimensions, tk)
					if dim == 0:
						return 0
					back_tank['sounding'] = tk.quantity/dim['L']/dim['B']/sg_t
					if back_tank['sounding'] > H:
						return 0
					back_tank['ullage'] = H - back_tank['sounding']
					back_tank['temp'] = tk.avg_temp
					back_tank['air_temp'] = (back_tank['sounding'] * tk.avg_temp + back_tank['ullage'] * air_temp )/H

			front = 0

			if sounding > front_tank['sounding']:
				front += front_tank['sounding'] * W * (tank_temp - front_tank['temp'])
				front += (sounding - front_tank['sounding']) * ( tank_temp - front_tank['air_temp']) * W
				front += ullage * W * (tair_temp - front_tank['air_temp'])
			else:
				front += sounding * W * (tank_temp - front_tank['temp'])
				front += (front_tank['sounding'] - sounding) * ( tair_temp - front_tank['temp']) * W
				front += ullage * W * (tair_temp - front_tank['air_temp'])

			back = 0

			if sounding > back_tank['sounding']:
				back += back_tank['sounding'] * W * (tank_temp - back_tank['temp'])
				back += (sounding - back_tank['sounding']) * ( tank_temp - back_tank['air_temp']) * W
				back += ullage * W * (tair_temp - back_tank['air_temp'])
			else:
				back += sounding * W * (tank_temp - back_tank['temp'])
				back += (back_tank['sounding'] - sounding) * ( tair_temp - back_tank['temp']) * W
				back += ullage * W * (tair_temp - back_tank['air_temp'])