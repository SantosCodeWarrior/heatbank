<?php
	$quantity=array();
	$lt=array();
	$dt=array();
	$tt=array();
	$focons=array();
	$pi=array();
	$sample=array();
	$at;
	$st;
	$dw;
	$factor1;
	$factor2;
	$FOCM=array();
	$FOCR=array();
	$total=array();

	$quantity = json_decode(stripslashes($_POST['quantity']));
	$lt = json_decode(stripslashes($_POST['lt']));
	$dt = json_decode(stripslashes($_POST['dt']));
	$tt = json_decode(stripslashes($_POST['tt']));
	$at = json_decode(stripslashes($_POST['at']));
	$st = json_decode(stripslashes($_POST['st']));
	$dw = json_decode(stripslashes($_POST['dw']));
	$sh = json_decode(stripslashes($_POST['sh']));
	$days = json_decode(stripslashes($_POST['days']));
	$focons = json_decode(stripslashes($_POST['focons']));	

	$sample[0]=$quantity[0]*$lt[0];
	$const = 7.0 ;
	for($i=0; $i< count($quantity); $i++){
		$FOCM[$i]=sqrt($quantity[$i])*($tt[$i]-($at+$st)/2)*$days[$i]*0.0005*6/3.53;
		$FOCR[$i]=$quantity[$i]*($dt[$i]-$lt[$i])*0.00006191*6/3.53;
		$total[$i]=$FOCM[$i]+$FOCR[$i];
		if($FOCR[$i]<=0){
			$FOCR[$i]=0;
			$FOCM[$i]=$total[$i];
		}
		if($FOCM[$i]<=0){
			$FOCM[$i]=0;
			$total[$i]=$FOCM[$i]+$FOCR[$i];
		}
		if($total[$i] > 0){
			$pi[$i] = ($const*$focons[$i])/$total[$i] ;
			$FOCM[$i] = $FOCM[$i]/($FOCM[$i] + $FOCR[$i]) * $focons[$i] ;
			$FOCR[$i] = $FOCR[$i]/($FOCM[$i] + $FOCR[$i]) * $focons[$i] ;
		}
	}

	$data = array();
	$data['qty']=$quantity;
	$data['lt']=$lt;
	$data['tt']=$tt;
	$data['dt']=$dt;
	$data['at']=($at+$st)/2;
	$data['st']=$st;
	$data['dw']=$dw;
	$data['sh']=$sh;
	$data['days']=$days;
	$data['FOCM']=$FOCM;
	$data['FOCR']=$FOCR;
	$data['total']=$total;
	$data['pi'] = $pi;
	echo (json_encode($data));
?>