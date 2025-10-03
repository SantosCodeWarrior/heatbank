def Benchmark(TempMaint,AmbientTemp,Qty):
	TempToMaint=0
	mAvgHeatLossPercentage =0
	mCargoQty =0
	mStandardFOConsBM =0
	Bunker =0
	StandardQty =0
	HeatLoss =0
	BM =0
	StandardQty = 80000
	TempToMaint = TempMaint
	#FOR AMBIENT -5~0
	if(AmbientTemp <= 0):
		mAvgHeatLossPercentage = 54
		if(TempToMaint > 6.5 and TempToMaint <= 29.2):
			mCargoQty = Qty
			mStandardFOConsBM = 7.4

		if(TempToMaint > 29.2 and TempToMaint <= 32):
			mCargoQty = Qty
			mStandardFOConsBM = 7.7

		if(TempToMaint > 32 and TempToMaint <= 34.8):
			mCargoQty = Qty
			mStandardFOConsBM = 8

		if(TempToMaint > 34.8 and TempToMaint <= 37.6):
			mCargoQty = Qty
			mStandardFOConsBM = 8.3

		if(TempToMaint > 37.6 and TempToMaint <= 40.4):
			mCargoQty = Qty
			mStandardFOConsBM = 8.7

		if(TempToMaint > 40.4 and TempToMaint <= 43.2):
			mCargoQty = Qty
			mStandardFOConsBM = 9.1

		if(TempToMaint > 43.2 and TempToMaint <= 46):
			mCargoQty = Qty
			mStandardFOConsBM = 9.6

		if(TempToMaint > 46.0 and TempToMaint <= 48.8):
			mCargoQty = Qty
			mStandardFOConsBM = 10.1

		if(TempToMaint > 48.8 and TempToMaint <= 51.6):
			mCargoQty = Qty
			mStandardFOConsBM = 10.7

		if(TempToMaint > 51.6 and TempToMaint <= 54.4):
			mCargoQty = Qty
			mStandardFOConsBM = 11.3

		if(TempToMaint > 54.4 and TempToMaint <= 57.2):
			mCargoQty = Qty
			mStandardFOConsBM = 11.9

		if(TempToMaint > 57.2 and TempToMaint <= 60):
			mCargoQty = Qty
			mStandardFOConsBM = 12.6

		if(TempToMaint > 60.0 and TempToMaint <= 62.8):
			mCargoQty = Qty
			mStandardFOConsBM = 13.3

		if(TempToMaint > 62.8 and TempToMaint <= 65.6):
			mCargoQty = Qty
			mStandardFOConsBM = 14.1

		if(TempToMaint > 65.6 and TempToMaint <= 68.4):
			mCargoQty = Qty
			mStandardFOConsBM = 14.9

		if(TempToMaint > 68.4 and TempToMaint <= 71.2):
			mCargoQty = Qty
			mStandardFOConsBM = 15.8

		if(TempToMaint > 71.2 and TempToMaint <= 74):
			mCargoQty = Qty
			mStandardFOConsBM = 17
		print "first"
		HeatLoss = mStandardFOConsBM * mAvgHeatLossPercentage / 100
		Bunker = mCargoQty / StandardQty * (mStandardFOConsBM - HeatLoss) + HeatLoss


	#'FOR AMBIENT 0~5
	if(AmbientTemp > 0 and AmbientTemp <= 5):
		mAvgHeatLossPercentage = 45
		if(TempToMaint > 6.5 and TempToMaint <= 29.2):
			mCargoQty = Qty
			mStandardFOConsBM = 6.2

		if(TempToMaint > 29.2 and TempToMaint <= 32):
			mCargoQty = Qty
			mStandardFOConsBM = 6.5

		if(TempToMaint > 32.0 and TempToMaint <= 34.8):
			mCargoQty = Qty
			mStandardFOConsBM = 6.8

		if(TempToMaint > 34.8 and TempToMaint <= 37.6):
			mCargoQty = Qty
			mStandardFOConsBM = 7.1

		if(TempToMaint > 37.6 and TempToMaint <= 40.4):
			mCargoQty = Qty
			mStandardFOConsBM = 7.5

		if(TempToMaint > 40.4 and TempToMaint <= 43.2):
			mCargoQty = Qty
			mStandardFOConsBM = 7.9

		if(TempToMaint > 43.2 and TempToMaint <= 46):
			mCargoQty = Qty
			mStandardFOConsBM = 8.4

		if(TempToMaint > 46.0 and TempToMaint <= 48.8):
			mCargoQty = Qty
			mStandardFOConsBM = 8.9

		if(TempToMaint > 48.8 and TempToMaint <= 51.6):
			mCargoQty = Qty
			mStandardFOConsBM = 9.5

		if(TempToMaint > 51.6 and TempToMaint <= 54.4):
			mCargoQty = Qty
			mStandardFOConsBM = 10.1

		if(TempToMaint > 54.4 and TempToMaint <= 57.2):
			mCargoQty = Qty
			mStandardFOConsBM = 10.7

		if(TempToMaint > 57.2 and TempToMaint <= 60):
			mCargoQty = Qty
			mStandardFOConsBM = 11.4

		if(TempToMaint > 60.0 and TempToMaint <= 62.8):
			mCargoQty = Qty
			mStandardFOConsBM = 12.1

		if(TempToMaint > 62.8 and TempToMaint <= 65.6):
			mCargoQty = Qty
			mStandardFOConsBM = 12.9

		if(TempToMaint > 65.6 and TempToMaint <= 68.4):
			mCargoQty = Qty
			mStandardFOConsBM = 13.7

		if(TempToMaint > 68.4 and TempToMaint <= 71.2):
			mCargoQty = Qty
			mStandardFOConsBM = 14.6

		if(TempToMaint > 71.2 and TempToMaint <= 74):
			mCargoQty = Qty
			mStandardFOConsBM = 15.8
		print "secodn"
		HeatLoss = mStandardFOConsBM * mAvgHeatLossPercentage / 100
		Bunker = mCargoQty / StandardQty * (mStandardFOConsBM - HeatLoss) + HeatLoss


	#'FOR AMBIENT 5~10
	if(AmbientTemp > 5 and AmbientTemp <= 10):
		mAvgHeatLossPercentage = 37
		if(TempToMaint > 6.5 and TempToMaint <= 29.2):
			mCargoQty = Qty
			mStandardFOConsBM = 5.3

		if(TempToMaint > 29.2 and TempToMaint <= 32):
			mCargoQty = Qty
			mStandardFOConsBM = 5.6

		if(TempToMaint > 32.0 and TempToMaint <= 34.8):
			mCargoQty = Qty
			mStandardFOConsBM = 5.9

		if(TempToMaint > 34.8 and TempToMaint <= 37.6):
			mCargoQty = Qty
			mStandardFOConsBM = 6.2
		if(TempToMaint > 37.6 and TempToMaint <= 40.4):
			mCargoQty = Qty
			mStandardFOConsBM = 6.6
		if(TempToMaint > 40.4 and TempToMaint <= 43.2):
			mCargoQty = Qty
			mStandardFOConsBM = 7
		if(TempToMaint > 43.2 and TempToMaint <= 46):
			mCargoQty = Qty
			mStandardFOConsBM = 7.5
		if(TempToMaint > 46.0 and TempToMaint <= 48.8):
			mCargoQty = Qty
			mStandardFOConsBM = 8
		if(TempToMaint > 48.8 and TempToMaint <= 51.6):
			mCargoQty = Qty
			mStandardFOConsBM = 8.6
		if(TempToMaint > 51.6 and TempToMaint <= 54.4):
			mCargoQty = Qty
			mStandardFOConsBM = 9.2
		if(TempToMaint > 54.4 and TempToMaint <= 57.2):
			mCargoQty = Qty
			mStandardFOConsBM = 9.8
		if(TempToMaint > 57.2 and TempToMaint <= 60):
			mCargoQty = Qty
			mStandardFOConsBM = 10.5
		if(TempToMaint > 60.0 and TempToMaint <= 62.8):
			mCargoQty = Qty
			mStandardFOConsBM = 11.2
		if(TempToMaint > 62.8 and TempToMaint <= 65.6):
			mCargoQty = Qty
			mStandardFOConsBM = 12
		if(TempToMaint > 65.6 and TempToMaint <= 68.4):
			mCargoQty = Qty
			mStandardFOConsBM = 12.8
		if(TempToMaint > 68.4 and TempToMaint <= 71.2):
			mCargoQty = Qty
			mStandardFOConsBM = 13.7
		if(TempToMaint > 71.2 and TempToMaint <= 74):
			mCargoQty = Qty
			mStandardFOConsBM = 14.9
		print "thi"
		HeatLoss = mStandardFOConsBM * mAvgHeatLossPercentage / 100
		Bunker = mCargoQty / StandardQty * (mStandardFOConsBM - HeatLoss) + HeatLoss


	#'FOR AMBIENT 10~15
	if(AmbientTemp > 10 and AmbientTemp <= 15):
		mAvgHeatLossPercentage = 30
		if(TempToMaint > 6.5 and TempToMaint <= 29.2):
			mCargoQty = Qty
			mStandardFOConsBM = 4.6
		if(TempToMaint > 29.2 and TempToMaint <= 32):
			mCargoQty = Qty
			mStandardFOConsBM = 4.9
		if(TempToMaint > 32.0 and TempToMaint <= 34.8):
			mCargoQty = Qty
			mStandardFOConsBM = 5.2
		if(TempToMaint > 34.9 and TempToMaint <= 37.6):
			mCargoQty = Qty
			mStandardFOConsBM = 5.5
		if(TempToMaint > 37.6 and TempToMaint <= 40.4):
			mCargoQty = Qty
			mStandardFOConsBM = 5.9
		if(TempToMaint > 40.4 and TempToMaint <= 43.2):
			mCargoQty = Qty
			mStandardFOConsBM = 6.3
		if(TempToMaint > 43.2 and TempToMaint <= 46):
			mCargoQty = Qty
			mStandardFOConsBM = 6.8
		if(TempToMaint > 46.0 and TempToMaint <= 48.8):
			mCargoQty = Qty
			mStandardFOConsBM = 7.3
		if(TempToMaint > 48.8 and TempToMaint <= 51.6):
			mCargoQty = Qty
			mStandardFOConsBM = 7.9
		if(TempToMaint > 51.6 and TempToMaint <= 54.4):
			mCargoQty = Qty
			mStandardFOConsBM = 8.5
		if(TempToMaint > 54.4 and TempToMaint <= 57.2):
			mCargoQty = Qty
			mStandardFOConsBM = 9.1
		if(TempToMaint > 57.2 and TempToMaint <= 60):
			mCargoQty = Qty
			mStandardFOConsBM = 9.8
		if(TempToMaint > 60.0 and TempToMaint <= 62.8):
			mCargoQty = Qty
			mStandardFOConsBM = 10.5

		if(TempToMaint > 62.8 and TempToMaint <= 65.6):
			mCargoQty = Qty
			mStandardFOConsBM = 11.3
		if(TempToMaint > 65.6 and TempToMaint <= 68.4):
			mCargoQty = Qty
			mStandardFOConsBM = 12.1
		if(TempToMaint > 68.4 and TempToMaint <= 71.2):
			mCargoQty = Qty
			mStandardFOConsBM = 13
		if(TempToMaint > 71.2 and TempToMaint <= 74):
			mCargoQty = Qty
			mStandardFOConsBM = 14.2
		HeatLoss = mStandardFOConsBM * mAvgHeatLossPercentage / 100
		Bunker = mCargoQty / StandardQty * (mStandardFOConsBM - HeatLoss) + HeatLoss


	#'FOR AMBIENT 15~20
	if AmbientTemp > 15 and AmbientTemp <= 20:
		mAvgHeatLossPercentage= 23
		if(TempToMaint > 6.5 and TempToMaint <= 29.2):
			mCargoQty = Qty
			mStandardFOConsBM = 4.1
		if(TempToMaint > 29.2 and TempToMaint <= 32):
			mCargoQty = Qty
			mStandardFOConsBM = 4.4
		if(TempToMaint > 32.0 and TempToMaint <= 34.8):
			mCargoQty = Qty
			mStandardFOConsBM = 4.7
		if(TempToMaint > 34.8 and TempToMaint <= 37.6):
			mCargoQty = Qty
			mStandardFOConsBM = 5
		if(TempToMaint > 37.6 and TempToMaint <= 40.4):
			mCargoQty = Qty
			mStandardFOConsBM = 5.4
		if(TempToMaint > 40.4 and TempToMaint <= 43.2):
			mCargoQty = Qty
			mStandardFOConsBM = 5.8
		if(TempToMaint > 43.2 and TempToMaint <= 46):
			mCargoQty = Qty
			mStandardFOConsBM = 6.3
		if(TempToMaint > 46.0 and TempToMaint <= 48.8):
			mCargoQty = Qty
			mStandardFOConsBM = 6.8
		if(TempToMaint > 48.8 and TempToMaint <= 51.6):
			mCargoQty = Qty
			mStandardFOConsBM = 7.4

		if(TempToMaint > 51.6 and TempToMaint <= 54.4):
			mCargoQty = Qty
			mStandardFOConsBM = 8
		if(TempToMaint > 54.4 and TempToMaint <= 57.2):
			mCargoQty = Qty
			mStandardFOConsBM = 8.6
		if(TempToMaint > 57.2 and TempToMaint <= 60):
			mCargoQty = Qty
			mStandardFOConsBM = 9.3
		if(TempToMaint > 60.0 and TempToMaint <= 62.8):
			mCargoQty = Qty
			mStandardFOConsBM = 10
		if(TempToMaint > 62.8 and TempToMaint <= 65.6):
			mCargoQty = Qty
			mStandardFOConsBM = 10.8
		if(TempToMaint > 65.6 and TempToMaint <= 68.4):
			mCargoQty = Qty
			mStandardFOConsBM = 11.6
		if(TempToMaint > 68.4 and TempToMaint <= 71.2):
			mCargoQty = Qty
			mStandardFOConsBM = 12.5
		if(TempToMaint > 71.2 and TempToMaint <= 74):
			mCargoQty = Qty
			mStandardFOConsBM = 13.7
		HeatLoss = mStandardFOConsBM * mAvgHeatLossPercentage / 100
		Bunker = mCargoQty / StandardQty * (mStandardFOConsBM - HeatLoss) + HeatLoss

	#'FOR AMBIENT 20~25
	if AmbientTemp > 20:
		mAvgHeatLossPercentage = 18
		if(TempToMaint >= 6.5 and TempToMaint <= 29.2):
			mCargoQty = Qty
			mStandardFOConsBM = 3.6

		if(TempToMaint > 29.2 and TempToMaint <= 32):
			mCargoQty = Qty
			mStandardFOConsBM = 3.9

		if(TempToMaint > 32.0 and TempToMaint <= 34.8):
			mCargoQty = Qty
			mStandardFOConsBM = 4.2

		if(TempToMaint > 34.8 and TempToMaint <= 37.6):
			mCargoQty = Qty
			mStandardFOConsBM = 4.5
		if(TempToMaint > 37.6 and TempToMaint <= 40.4):
			mCargoQty = Qty
			mStandardFOConsBM = 4.9

		if(TempToMaint > 40.4 and TempToMaint <= 43.2):
			mCargoQty = Qty
			mStandardFOConsBM = 5.3

		if(TempToMaint > 43.2 and TempToMaint <= 46):
			mCargoQty = Qty
			mStandardFOConsBM = 5.8

		if(TempToMaint > 46.0 and TempToMaint <= 48.8):
			mCargoQty = Qty
			mStandardFOConsBM = 6.3

		if(TempToMaint > 48.8 and TempToMaint <= 51.6):
			mCargoQty = Qty
			mStandardFOConsBM = 6.9

		if(TempToMaint > 51.6 and TempToMaint <= 54.4):
			mCargoQty = Qty
			mStandardFOConsBM = 7.5

		if(TempToMaint > 54.4 and TempToMaint <= 57.2):
			mCargoQty = Qty
			mStandardFOConsBM = 8.1

		if(TempToMaint > 57.2 and TempToMaint <= 60):
			mCargoQty = Qty
			mStandardFOConsBM = 8.8

		if(TempToMaint > 60.0 and TempToMaint <= 62.8):
			mCargoQty = Qty
			mStandardFOConsBM = 9.5

		if(TempToMaint > 62.8 and TempToMaint <= 65.6):
			mCargoQty = Qty
			mStandardFOConsBM = 10.3

		if(TempToMaint > 65.6 and TempToMaint <= 68.4):
			mCargoQty = Qty
			mStandardFOConsBM = 11.1

		if(TempToMaint > 68.4 and TempToMaint <= 71.2):
			mCargoQty = Qty
			mStandardFOConsBM = 12
		if(TempToMaint > 71.2 and TempToMaint <= 74):
			mCargoQty = Qty
			mStandardFOConsBM = 13.2
		HeatLoss = mStandardFOConsBM * mAvgHeatLossPercentage / 100
		Bunker = mCargoQty / StandardQty * (mStandardFOConsBM - HeatLoss) + HeatLoss
	return Bunker


#for VEG OIL (Stena Weco,Navig8 Chemical)
def Benchmark_VEG(TempMaint1,AmbientTemp1,Qty1):
	TempToMaint1=0
	mAvgHeatLossPercentage1 =0
	mCargoQty1 =0
	mStandardFOConsBM1 =0
	Bunker1 =0
	StandardQty1 =0
	HeatLoss1 =0
	BM1 =0
	StandardQty1 = 10000
	TempToMaint1 = TempMaint1

	#'FOR AMBIENT -5~0
	if(AmbientTemp1 <= 0):
		mAvgHeatLossPercentage1 = 54
		if(TempToMaint1 >= 6.5 and TempToMaint1 <= 29.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.2

		if(TempToMaint1 >= 29.3 and TempToMaint1 <= 32):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.2

		if(TempToMaint1 >= 32.1 and TempToMaint1 <= 34.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.3

		if(TempToMaint1 >= 34.9 and TempToMaint1 <= 37.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.3

		if(TempToMaint1 >= 37.7 and TempToMaint1 <= 40.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.4

		if(TempToMaint1 >= 40.5 and TempToMaint1 <= 43.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.4

		if(TempToMaint1 >= 43.3 and TempToMaint1 <= 46):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.5

		if(TempToMaint1 >= 46.1 and TempToMaint1 <= 48.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.6

		if(TempToMaint1 >= 48.9 and TempToMaint1 <= 51.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.7

		if(TempToMaint1 >= 51.7 and TempToMaint1 <= 54.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.8

		if(TempToMaint1 >= 54.5 and TempToMaint1 <= 57.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.9

		if(TempToMaint1 >= 57.3 and TempToMaint1 <= 60):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.0

		if(TempToMaint1 >= 60.1 and TempToMaint1 <= 62.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.1

		if(TempToMaint1 >= 62.9 and TempToMaint1 <= 65.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.2

		if(TempToMaint1 >= 65.7 and TempToMaint1 <= 68.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.3

		if(TempToMaint1 >= 68.5 and TempToMaint1 <= 71.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.5

		if(TempToMaint1 >= 71.3 and TempToMaint1 <= 74):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.7

		HeatLoss1 = mStandardFOConsBM1 * mAvgHeatLossPercentage1 / 100
		Bunker1 = mCargoQty1 / StandardQty1 * (mStandardFOConsBM1 - HeatLoss1) + HeatLoss1
		print 'First VEG'

	#'FOR AMBIENT 0~5
	if(AmbientTemp1 > 0 and AmbientTemp1 <= 5):
		mAvgHeatLossPercentage1 = 45
		if(TempToMaint1 >= 6.5 and TempToMaint1 <= 29.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.0

		if(TempToMaint1 >= 29.3 and TempToMaint1 <= 32):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.0

		if(TempToMaint1 >= 32.1 and TempToMaint1 <= 34.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.1

		if(TempToMaint1 >= 34.9 and TempToMaint1 <= 37.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.1

		if(TempToMaint1 >= 37.7 and TempToMaint1 <= 40.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.2

		if(TempToMaint1 >= 40.5 and TempToMaint1 <= 43.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.2

		if(TempToMaint1 >= 43.3 and TempToMaint1 <= 46):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.3

		if(TempToMaint1 >= 46.1 and TempToMaint1 <= 48.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.4

		if(TempToMaint1 >= 48.9 and TempToMaint1 <= 51.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.5

		if(TempToMaint1 >= 51.7 and TempToMaint1 <= 54.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.6

		if(TempToMaint1 >= 54.5 and TempToMaint1 <= 57.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.7

		if(TempToMaint1 >= 57.3 and TempToMaint1 <= 60):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.8

		if(TempToMaint1 >= 60.1 and TempToMaint1 <= 62.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.9

		if(TempToMaint1 >= 62.9 and TempToMaint1 <= 65.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.0

		if(TempToMaint1 >= 65.7 and TempToMaint1 <= 68.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.1

		if(TempToMaint1 >= 68.5 and TempToMaint1 <= 71.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.3

		if(TempToMaint1 >= 71.3 and TempToMaint1 <= 74):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.5

		HeatLoss1 = mStandardFOConsBM1 * mAvgHeatLossPercentage1 / 100
		Bunker1 = mCargoQty1 / StandardQty1 * (mStandardFOConsBM1 - HeatLoss1) + HeatLoss1
		print 'Second VEG'

	#'FOR AMBIENT 5~10
	if(AmbientTemp1 > 5 and AmbientTemp1 <= 10):
		mAvgHeatLossPercentage1 = 37
		if(TempToMaint1 >= 6.5 and TempToMaint1 <= 29.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.8

		if(TempToMaint1 >= 29.3 and TempToMaint1 <= 32):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.9

		if(TempToMaint1 >= 32.1 and TempToMaint1 <= 34.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.9

		if(TempToMaint1 >= 34.9 and TempToMaint1 <= 37.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.0

		if(TempToMaint1 >= 37.7 and TempToMaint1 <= 40.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.0

		if(TempToMaint1 >= 40.5 and TempToMaint1 <= 43.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.1

		if(TempToMaint1 >= 43.3 and TempToMaint1 <= 46):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.2

		if(TempToMaint1 >= 46.1 and TempToMaint1 <= 48.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.3

		if(TempToMaint1 >= 48.9 and TempToMaint1 <= 51.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.3

		if(TempToMaint1 >= 51.7 and TempToMaint1 <= 54.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.4

		if(TempToMaint1 >= 54.5 and TempToMaint1 <= 57.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.5

		if(TempToMaint1 >= 57.3 and TempToMaint1 <= 60):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.6

		if(TempToMaint1 >= 60.1 and TempToMaint1 <= 62.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.8

		if(TempToMaint1 >= 62.9 and TempToMaint1 <= 65.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.9

		if(TempToMaint1 >= 65.7 and TempToMaint1 <= 68.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.0

		if(TempToMaint1 >= 68.5 and TempToMaint1 <= 71.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.1

		if(TempToMaint1 >= 71.3 and TempToMaint1 <= 74):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.3

		HeatLoss1 = mStandardFOConsBM1 * mAvgHeatLossPercentage1 / 100
		Bunker1 = mCargoQty1 / StandardQty1 * (mStandardFOConsBM1 - HeatLoss1) + HeatLoss1
		print 'Third VEG'

	#'FOR AMBIENT 10~15
	if(AmbientTemp1 > 10 and AmbientTemp1 <= 15):
		mAvgHeatLossPercentage1 = 30
		if(TempToMaint1 >= 6.5 and TempToMaint1 <= 29.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.7

		if(TempToMaint1 >= 29.3 and TempToMaint1 <= 32):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.8

		if(TempToMaint1 >= 32.1 and TempToMaint1 <= 34.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.8

		if(TempToMaint1 >= 34.9 and TempToMaint1 <= 37.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.9

		if(TempToMaint1 >= 37.7 and TempToMaint1 <= 40.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.9

		if(TempToMaint1 >= 40.5 and TempToMaint1 <= 43.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.0

		if(TempToMaint1 >= 43.3 and TempToMaint1 <= 46):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.1

		if(TempToMaint1 >= 46.1 and TempToMaint1 <= 48.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.1

		if(TempToMaint1 >= 48.9 and TempToMaint1 <= 51.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.2

		if(TempToMaint1 >= 51.7 and TempToMaint1 <= 54.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.3

		if(TempToMaint1 >= 54.5 and TempToMaint1 <= 57.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.4

		if(TempToMaint1 >= 57.3 and TempToMaint1 <= 60):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.5

		if(TempToMaint1 >= 60.1 and TempToMaint1 <= 62.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.6

		if(TempToMaint1 >= 62.9 and TempToMaint1 <= 65.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.8

		if(TempToMaint1 >= 65.7 and TempToMaint1 <= 68.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.9

		if(TempToMaint1 >= 68.5 and TempToMaint1 <= 71.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.0

		if(TempToMaint1 >= 71.3 and TempToMaint1 <= 74):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.2

		HeatLoss1 = mStandardFOConsBM1 * mAvgHeatLossPercentage1 / 100
		Bunker1 = mCargoQty1 / StandardQty1 * (mStandardFOConsBM1 - HeatLoss1) + HeatLoss1
		print 'Fourth VEG'

	#'FOR AMBIENT 15~20
	if(AmbientTemp1 > 15 and AmbientTemp1 <= 20):
		mAvgHeatLossPercentage1 = 23
		if(TempToMaint1 >= 6.5 and TempToMaint1 <= 29.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.6

		if(TempToMaint1 >= 29.3 and TempToMaint1 <= 32):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.7

		if(TempToMaint1 >= 32.1 and TempToMaint1 <= 34.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.7

		if(TempToMaint1 >= 34.9 and TempToMaint1 <= 37.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.8

		if(TempToMaint1 >= 37.7 and TempToMaint1 <= 40.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.8

		if(TempToMaint1 >= 40.5 and TempToMaint1 <= 43.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.9

		if(TempToMaint1 >= 43.3 and TempToMaint1 <= 46):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.0

		if(TempToMaint1 >= 46.1 and TempToMaint1 <= 48.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.1

		if(TempToMaint1 >= 48.9 and TempToMaint1 <= 51.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.2

		if(TempToMaint1 >= 51.7 and TempToMaint1 <= 54.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.3

		if(TempToMaint1 >= 54.5 and TempToMaint1 <= 57.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.3

		if(TempToMaint1 >= 57.3 and TempToMaint1 <= 60):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.5

		if(TempToMaint1 >= 60.1 and TempToMaint1 <= 62.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.6

		if(TempToMaint1 >= 62.9 and TempToMaint1 <= 65.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.7

		if(TempToMaint1 >= 65.7 and TempToMaint1 <= 68.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.8

		if(TempToMaint1 >= 68.5 and TempToMaint1 <= 71.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.0

		if(TempToMaint1 >= 71.3 and TempToMaint1 <= 74):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.1

		HeatLoss1 = mStandardFOConsBM1 * mAvgHeatLossPercentage1 / 100
		Bunker1 = mCargoQty1 / StandardQty1 * (mStandardFOConsBM1 - HeatLoss1) + HeatLoss1
		print 'Five VEG'

	#'FOR AMBIENT 20~25
	if(AmbientTemp1 > 20):
		mAvgHeatLossPercentage1 = 18
		if(TempToMaint1 >= 6.5 and TempToMaint1 <= 29.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.5625

		if(TempToMaint1 >= 29.3 and TempToMaint1 <= 32):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.609375

		if(TempToMaint1 >= 32.1 and TempToMaint1 <= 34.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.65625

		if(TempToMaint1 >= 34.9 and TempToMaint1 <= 37.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.703125

		if(TempToMaint1 >= 37.7 and TempToMaint1 <= 40.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.765625

		if(TempToMaint1 >= 40.5 and TempToMaint1 <= 43.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 =0.828125

		if(TempToMaint1 >= 43.3 and TempToMaint1 <= 46):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.90625

		if(TempToMaint1 >= 46.1 and TempToMaint1 <= 48.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 0.984375

		if(TempToMaint1 >= 48.9 and TempToMaint1 <= 51.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.078125;

		if(TempToMaint1 >= 51.7 and TempToMaint1 <= 54.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.171875

		if(TempToMaint1 >= 54.5 and TempToMaint1 <= 57.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.265625

		if(TempToMaint1 >= 57.3 and TempToMaint1 <= 60):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.375

		if(TempToMaint1 >= 60.1 and TempToMaint1 <= 62.8):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.484375

		if(TempToMaint1 >= 62.9 and TempToMaint1 <= 65.6):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.609375

		if(TempToMaint1 >= 65.7 and TempToMaint1 <= 68.4):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.734375

		if(TempToMaint1 >= 68.5 and TempToMaint1 <= 71.2):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 1.875

		if(TempToMaint1 >= 71.3 and TempToMaint1 <= 74):
			mCargoQty1 = Qty1
			mStandardFOConsBM1 = 2.0625

		HeatLoss1 = mStandardFOConsBM1 * mAvgHeatLossPercentage1 / 100
		Bunker1 = mCargoQty1 / StandardQty1 * (mStandardFOConsBM1 - HeatLoss1) + HeatLoss1
		print 'Sixth VEG'
	return Bunker1


#for calculating PV


def GenPV1(pvinput):
	pv_calc = {}
	ctm_act_days_total = 0
	print "===---------.............,,,",pvinput['cost_list']
	if pvinput['chart_prop']>0:
		if pvinput['bp_formula']!=1 or pvinput['bp_formula']==None:
		    pv_calc['actual_raised'] = pvinput['chart_prop']
			#print "--------****",pv_calc['actual_raised']
		    pv_calc['maintain_cons'] = pvinput['own_prop']
		else:
			if pvinput['cost_list']=='charter':
				pv_calc['actual_raised'] = pvinput['chart_prop']
				pv_calc['maintain_cons'] = 0.0 #pvinput['own_prop']
			elif pvinput['cost_list']=='owner':
				pv_calc['actual_raised'] = 0.0 #pvinput['chart_prop']
				pv_calc['maintain_cons'] = pvinput['own_prop']
			else:
				pv_calc['actual_raised'] = pvinput['chart_prop']
				#print "--------****",pv_calc['actual_raised']
				pv_calc['maintain_cons'] = pvinput['own_prop']
	else:
		if pvinput['discharge_temp_pv']>pvinput['load_temp']:
			print "ngfdgfdgfgfdgnfdgf"
			pv_calc['actual_raised'] = ((pvinput['discharge_temp_pv'] - pvinput['load_temp'])*pvinput['quantity']*0.00007)
		else:
			pv_calc['actual_raised'] = 0
		if pvinput['foc']:
			pvinput['foc'] = pvinput['foc']
			#pv_calc['ch']  = pvinput['prop_charter']
			#pv_calc['own'] = pvinput['prop_owner']
		else:
			pvinput['foc'] = 0
			#pv_calc['ch']  = 0
			#pv_calc['own'] = 0
		pv_calc['maintain_cons']=pvinput['own_prop']

	if (pvinput['foc'] - pv_calc['actual_raised'])>0:
		pv_calc['CHP_Maintain'] = (pvinput['foc'] - pv_calc['actual_raised'])
	else:
		pv_calc['CHP_Maintain'] = 0

	if pvinput['chp_date_wise'] is None:
		pvinput['chp_date_wise']=0


	#####################################################################################
	if pv_calc['actual_raised']>pvinput['foc']:
		pv_calc['CHP_Maintain'] = (pvinput['foc'] - pv_calc['actual_raised'])
	else:
		pv_calc['CHP_Maintain'] = (pvinput['foc'] - pv_calc['actual_raised'])

	#####################################################################################

	if pvinput['chp_date_wise']!= 0 :
		pv_calc['CTM'] = pv_calc['CHP_Maintain']/pvinput['chp_date_wise']
	else:
		pv_calc['CTM'] = 0
	try:
		pv_calc['ctm_act_days'] = (pvinput['foc'] - pv_calc['actual_raised'])#pv_calc['CTM']*pvinput['date_wise']
	except:
		pv_calc['ctm_act_days'] =0
	#ctm_act_days_total += pv_calc['ctm_act_days']
	return pv_calc
