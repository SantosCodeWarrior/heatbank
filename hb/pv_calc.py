def GenPV(pvinput):


	pv_calc = {}

	if pvinput['discharge_temp']>pvinput['load_temp']
		try:
			pv_calc['actual_raised'] = ((pvinput['discharge_temp'] - pvinput['load_temp'])*pvinput['quantity']*0.00007)
		except:
			pv_calc['actual_raised'] = 0 
	else
		pv_calc['actual_raised'] = 0

	return pv_calc