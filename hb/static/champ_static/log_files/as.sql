/*!50530 SET @@SESSION.PSEUDO_SLAVE_MODE=1*/;
/*!40019 SET @@session.max_insert_delayed_threads=0*/;
/*!50003 SET @OLD_COMPLETION_TYPE=@@COMPLETION_TYPE,COMPLETION_TYPE=0*/;
DELIMITER /*!*/;
# at 4
#170726 12:49:08 server id 1  end_log_pos 107 	Start: binlog v 4, server v 5.5.44-0ubuntu0.14.04.1-log created 170726 12:49:08 at startup
# Warning: this binlog is either in use or was not closed properly.
ROLLBACK/*!*/;
BINLOG '
xI94WQ8BAAAAZwAAAGsAAAABAAQANS41LjQ0LTB1YnVudHUwLjE0LjA0LjEtbG9nAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAADEj3hZEzgNAAgAEgAEBAQEEgAAVAAEGggAAAAICAgCAA==
'/*!*/;
# at 107
#170726 12:52:02 server id 1  end_log_pos 179 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073522/*!*/;
SET @@session.pseudo_thread_id=5012/*!*/;
SET @@session.foreign_key_checks=1, @@session.sql_auto_is_null=0, @@session.unique_checks=1, @@session.autocommit=1/*!*/;
SET @@session.sql_mode=0/*!*/;
SET @@session.auto_increment_increment=1, @@session.auto_increment_offset=1/*!*/;
/*!\C utf8 *//*!*/;
SET @@session.character_set_client=33,@@session.collation_connection=33,@@session.collation_server=8/*!*/;
SET @@session.lc_time_names=0/*!*/;
SET @@session.collation_database=DEFAULT/*!*/;
BEGIN
/*!*/;
# at 179
#170726 12:52:02 server id 1  end_log_pos 207 	Intvar
SET INSERT_ID=80495/*!*/;
# at 207
#170726 12:52:02 server id 1  end_log_pos 1096 	Query	thread_id=5012	exec_time=0	error_code=0
use `heatbank`/*!*/;
SET TIMESTAMP=1501073522/*!*/;
INSERT INTO `hb_dht_head` (`voyage_id`, `date`, `air_temp`, `sea_temp`, `wind_force`, `deck_wetness`, `wind_direction`, `lat`, `lon`, `vessel_speed`, `boiler_cargo_heating_foc`, `boiler_non_cargo_heating_foc`, `foc_me_aux`, `fo_rob`, `steam_pressure_dm`, `condensate_temp_dm`, `steam_temp_dm`, `next_port_id`, `eta_next_port`, `heating_hours`, `ch_FO`, `ch_MGO`, `ch_LSFO`, `ch_LSMGO`, `ch_total_consumption`, `power_FO`, `power_MGO`, `power_LSFO`, `power_LSMGO`, `power_total_consumption`, `next_port_txt`, `eta_next_port_txt`, `port_next`, `remark`, `idl`, `blank_dht`) VALUES (2294, '2017-07-26 00:00:00', 15, 11, 4, 0, 0, '53 44.3 N', '000 21.3 E', 0, 14.9, 0, 0, 113.3, 0, 54, 0, NULL, '2017-07-24 00:00:00', 24, 0, 0, 0, 14.9, 14.9, 0, 0, 0, 0, 0, NULL, NULL, 'IMMINGHAM', 'Deck main steam temp.72 deg C', '0', NULL)
/*!*/;
# at 1096
#170726 12:52:02 server id 1  end_log_pos 1123 	Xid = 1134559
COMMIT/*!*/;
# at 1123
#170726 12:52:02 server id 1  end_log_pos 1195 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073522/*!*/;
BEGIN
/*!*/;
# at 1195
#170726 12:52:02 server id 1  end_log_pos 1223 	Intvar
SET INSERT_ID=14852/*!*/;
# at 1223
#170726 12:52:02 server id 1  end_log_pos 1925 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073522/*!*/;
INSERT INTO `hb_dht_robs` (`dht_id`, `rob_hsfo`, `rob_lsfo`, `rob_lsmgo`, `rob_mgo`, `rob_mdo`, `me_hsfo`, `me_lsfo`, `me_lsmgo`, `me_mgo`, `me_mdo`, `ae_hsfo`, `ae_lsfo`, `ae_lsmgo`, `ae_mgo`, `ae_mdo`, `tank_hsfo`, `tank_lsfo`, `tank_lsmgo`, `tank_mgo`, `tank_mdo`, `blst_hsfo`, `blst_lsfo`, `blst_lsmgo`, `blst_mgo`, `blst_mdo`, `cargo_hsfo`, `cargo_lsfo`, `cargo_lsmgo`, `cargo_mgo`, `cargo_mdo`, `boiler_other_hsfo`, `boiler_other_lsfo`, `boiler_other_lsmgo`, `boiler_other_mgo`, `boiler_other_mdo`) VALUES (80495, 113.3, 0, 207, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2.2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 14.9, 0, 0, 0, 0, 0, 0, 0)
/*!*/;
# at 1925
#170726 12:52:02 server id 1  end_log_pos 1952 	Xid = 1134563
COMMIT/*!*/;
# at 1952
#170726 12:52:02 server id 1  end_log_pos 2024 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073522/*!*/;
BEGIN
/*!*/;
# at 2024
#170726 12:52:02 server id 1  end_log_pos 2052 	Intvar
SET INSERT_ID=852223/*!*/;
# at 2052
#170726 12:52:02 server id 1  end_log_pos 2440 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073522/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 1, 5002, 3018.9, 0, 52, 52.5, 52, 52.2, 52.6, 0, 52.26, 0, 0, NULL, 1)
/*!*/;
# at 2440
#170726 12:52:02 server id 1  end_log_pos 2467 	Xid = 1134569
COMMIT/*!*/;
# at 2467
#170726 12:52:02 server id 1  end_log_pos 2539 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073522/*!*/;
BEGIN
/*!*/;
# at 2539
#170726 12:52:02 server id 1  end_log_pos 2567 	Intvar
SET INSERT_ID=852224/*!*/;
# at 2567
#170726 12:52:02 server id 1  end_log_pos 2957 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073522/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 2, 5002, 3017.6, 0, 52.1, 52.6, 52, 52.3, 52.8, 0, 52.36, 0, 0, NULL, 1)
/*!*/;
# at 2957
#170726 12:52:02 server id 1  end_log_pos 2984 	Xid = 1134575
COMMIT/*!*/;
# at 2984
#170726 12:52:02 server id 1  end_log_pos 3056 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073522/*!*/;
BEGIN
/*!*/;
# at 3056
#170726 12:52:02 server id 1  end_log_pos 3084 	Intvar
SET INSERT_ID=852225/*!*/;
# at 3084
#170726 12:52:02 server id 1  end_log_pos 3472 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073522/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 3, 5002, 3983.5, 0, 54, 54.4, 53.8, 54, 54.4, 0, 54.12, 0, 0, NULL, 1)
/*!*/;
# at 3472
#170726 12:52:02 server id 1  end_log_pos 3499 	Xid = 1134581
COMMIT/*!*/;
# at 3499
#170726 12:52:02 server id 1  end_log_pos 3571 	Query	thread_id=5012	exec_time=1	error_code=0
SET TIMESTAMP=1501073522/*!*/;
BEGIN
/*!*/;
# at 3571
#170726 12:52:02 server id 1  end_log_pos 3599 	Intvar
SET INSERT_ID=852226/*!*/;
# at 3599
#170726 12:52:02 server id 1  end_log_pos 3987 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073522/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 4, 5002, 3978.7, 0, 54, 54.3, 53.8, 54, 54.3, 0, 54.08, 0, 0, NULL, 1)
/*!*/;
# at 3987
#170726 12:52:02 server id 1  end_log_pos 4014 	Xid = 1134587
COMMIT/*!*/;
# at 4014
#170726 12:52:03 server id 1  end_log_pos 4086 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
BEGIN
/*!*/;
# at 4086
#170726 12:52:03 server id 1  end_log_pos 4114 	Intvar
SET INSERT_ID=852227/*!*/;
# at 4114
#170726 12:52:03 server id 1  end_log_pos 4500 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 5, 5002, 4009, 0, 54, 54.4, 53.8, 54, 54.4, 0, 54.12, 0, 0, NULL, 1)
/*!*/;
# at 4500
#170726 12:52:03 server id 1  end_log_pos 4527 	Xid = 1134593
COMMIT/*!*/;
# at 4527
#170726 12:52:03 server id 1  end_log_pos 4599 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
BEGIN
/*!*/;
# at 4599
#170726 12:52:03 server id 1  end_log_pos 4627 	Intvar
SET INSERT_ID=852228/*!*/;
# at 4627
#170726 12:52:03 server id 1  end_log_pos 5019 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 6, 5002, 4015.6, 0, 54.2, 54.2, 53.9, 54.2, 54.2, 0, 54.14, 0, 0, NULL, 1)
/*!*/;
# at 5019
#170726 12:52:03 server id 1  end_log_pos 5046 	Xid = 1134599
COMMIT/*!*/;
# at 5046
#170726 12:52:03 server id 1  end_log_pos 5118 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
BEGIN
/*!*/;
# at 5118
#170726 12:52:03 server id 1  end_log_pos 5146 	Intvar
SET INSERT_ID=852229/*!*/;
# at 5146
#170726 12:52:03 server id 1  end_log_pos 5538 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 7, 5002, 3832.2, 0, 54.3, 54.4, 53.9, 54.3, 54.4, 0, 54.26, 0, 0, NULL, 1)
/*!*/;
# at 5538
#170726 12:52:03 server id 1  end_log_pos 5565 	Xid = 1134605
COMMIT/*!*/;
# at 5565
#170726 12:52:03 server id 1  end_log_pos 5637 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
BEGIN
/*!*/;
# at 5637
#170726 12:52:03 server id 1  end_log_pos 5665 	Intvar
SET INSERT_ID=852230/*!*/;
# at 5665
#170726 12:52:03 server id 1  end_log_pos 6055 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 8, 5002, 3930.8, 0, 54.2, 54.4, 54, 54.3, 54.5, 0, 54.28, 0, 0, NULL, 1)
/*!*/;
# at 6055
#170726 12:52:03 server id 1  end_log_pos 6082 	Xid = 1134611
COMMIT/*!*/;
# at 6082
#170726 12:52:03 server id 1  end_log_pos 6154 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
BEGIN
/*!*/;
# at 6154
#170726 12:52:03 server id 1  end_log_pos 6182 	Intvar
SET INSERT_ID=852231/*!*/;
# at 6182
#170726 12:52:03 server id 1  end_log_pos 6571 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 9, 5002, 4279.6, 0, 54.3, 54.4, 54, 54.3, 54.5, 0, 54.3, 0, 0, NULL, 1)
/*!*/;
# at 6571
#170726 12:52:03 server id 1  end_log_pos 6598 	Xid = 1134617
COMMIT/*!*/;
# at 6598
#170726 12:52:03 server id 1  end_log_pos 6670 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
BEGIN
/*!*/;
# at 6670
#170726 12:52:03 server id 1  end_log_pos 6698 	Intvar
SET INSERT_ID=852232/*!*/;
# at 6698
#170726 12:52:03 server id 1  end_log_pos 7089 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 10, 5002, 4266.2, 0, 54.2, 54.4, 54, 54.3, 54.4, 0, 54.26, 0, 0, NULL, 1)
/*!*/;
# at 7089
#170726 12:52:03 server id 1  end_log_pos 7116 	Xid = 1134623
COMMIT/*!*/;
# at 7116
#170726 12:52:03 server id 1  end_log_pos 7188 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
BEGIN
/*!*/;
# at 7188
#170726 12:52:03 server id 1  end_log_pos 7216 	Intvar
SET INSERT_ID=852233/*!*/;
# at 7216
#170726 12:52:03 server id 1  end_log_pos 7606 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 11, 5002, 4313.6, 0, 54.1, 54.5, 54, 54.3, 54.6, 0, 54.3, 0, 0, NULL, 1)
/*!*/;
# at 7606
#170726 12:52:03 server id 1  end_log_pos 7633 	Xid = 1134629
COMMIT/*!*/;
# at 7633
#170726 12:52:03 server id 1  end_log_pos 7705 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
BEGIN
/*!*/;
# at 7705
#170726 12:52:03 server id 1  end_log_pos 7733 	Intvar
SET INSERT_ID=852234/*!*/;
# at 7733
#170726 12:52:03 server id 1  end_log_pos 8126 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 12, 5002, 4310.2, 0, 54.1, 54.5, 54.1, 54.4, 54.5, 0, 54.32, 0, 0, NULL, 1)
/*!*/;
# at 8126
#170726 12:52:03 server id 1  end_log_pos 8153 	Xid = 1134635
COMMIT/*!*/;
# at 8153
#170726 12:52:03 server id 1  end_log_pos 8225 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
BEGIN
/*!*/;
# at 8225
#170726 12:52:03 server id 1  end_log_pos 8253 	Intvar
SET INSERT_ID=852235/*!*/;
# at 8253
#170726 12:52:03 server id 1  end_log_pos 8646 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 13, 5002, 3958.5, 0, 54.2, 54.5, 54.1, 54.5, 54.6, 0, 54.38, 0, 0, NULL, 1)
/*!*/;
# at 8646
#170726 12:52:03 server id 1  end_log_pos 8673 	Xid = 1134641
COMMIT/*!*/;
# at 8673
#170726 12:52:03 server id 1  end_log_pos 8745 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
BEGIN
/*!*/;
# at 8745
#170726 12:52:03 server id 1  end_log_pos 8773 	Intvar
SET INSERT_ID=852236/*!*/;
# at 8773
#170726 12:52:03 server id 1  end_log_pos 9166 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073523/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (80495, 14, 5002, 3926.3, 0, 54.3, 54.5, 54.2, 54.5, 54.6, 0, 54.42, 0, 0, NULL, 1)
/*!*/;
# at 9166
#170726 12:52:03 server id 1  end_log_pos 9193 	Xid = 1134647
COMMIT/*!*/;
# at 9193
#170726 12:52:04 server id 1  end_log_pos 9265 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073524/*!*/;
BEGIN
/*!*/;
# at 9265
#170726 12:52:04 server id 1  end_log_pos 10714 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073524/*!*/;
UPDATE `hb_initialreport` SET `voyage_id` = 2294, `cargo_grade_id` = 96, `etb_load_port` = '2017-07-01 12:00:00', `etd_load_port` = '2017-07-03 12:00:00', `eta_discharge_port` = '2017-07-23 12:00:00', `etd_discharge_port` = '2017-07-25 12:00:00', `load_port_id` = 1108, `discharge_port_id` = 1352, `quantity` = 54841, `load_temp` = 65, `discharge_temp` = 57.2, `transit_temp_lb` = 0, `transit_temp_ub` = 0, `cargo_grade_no` = 1, `load_temp_txt` = '65.0', `discharge_temp_txt` = '57.2', `transit_temp_txt` = NULL, `quantity_txt` = '54841', `blue_date` = NULL, `laden_leg_distance` = 5261, `current_temp_actual` = 54.04, `current_temp_proj` = 57.2, `chp_start_date` = '2017-07-03 00:00:00', `chp_end_date` = '2017-07-25 00:00:00', `additional_FO` = NULL, `actual_benchmark` = NULL, `loading_port` = 'Luanda', `discharging_port` = 'Immingham', `trans_temp` = 57.2, `raise_temp` = NULL, `max_raise` = NULL, `maintain_temp` = NULL, `discharge_temp_pv` = 57.2, `percent_factor` = 0, `appo_last_day` = NULL, `load_temp_for_maintain` = 57.2, `trans_temp_for_maintain` = 57.2, `disch_temp_for_maintain` = 57.2, `default_etd_load_port` = '2017-07-03 12:00:00', `ir_transit_temp_lb` = 50, `ir_transit_temp_ub` = 55, `specific_gravity` = 0.99, `specific_heat` = NULL, `pour_point` = 35, `cloud_point` = 0, `api` = 7.6, `flash_point` = 0, `melting_point` = 0 WHERE `hb_initialreport`.`id` = 5002
/*!*/;
# at 10714
#170726 12:52:04 server id 1  end_log_pos 10741 	Xid = 1134688
COMMIT/*!*/;
# at 10741
#170726 12:52:04 server id 1  end_log_pos 10813 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073524/*!*/;
BEGIN
/*!*/;
# at 10813
#170726 12:52:04 server id 1  end_log_pos 11558 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073524/*!*/;
UPDATE `hb_voyage` SET `ship_id` = 858, `voyage_manager_id` = 137, `master_id` = 382, `voyage_no` = '181P_119F', `total_grades` = 1, `heating_system` = '', `foc_total_actual` = 121.4, `foc_total_proj` = 76.5, `chp_end_date` = NULL, `total_bench` = NULL, `avg_maintain` = NULL, `avg_day` = NULL, `pv_complete_date` = NULL, `remark` = 'CHP Updated', `chp_update_date` = '2017-07-25 00:00:00', `dht_update_date` = '2017-07-25 00:00:00', `con_cal` = NULL, `cancel_voyage` = NULL, `rating` = NULL, `remark_for_pv` = NULL, `raise_factor` = 1, `vef_factor` = 1, `remark_for_asr` = NULL, `max_temp` = 70, `no_of_day` = 1, `max_etd_discharge` = '2017-07-25' WHERE `hb_voyage`.`id` = 2294
/*!*/;
# at 11558
#170726 12:52:04 server id 1  end_log_pos 11585 	Xid = 1134698
COMMIT/*!*/;
# at 11585
#170726 12:52:04 server id 1  end_log_pos 11657 	Query	thread_id=5012	exec_time=1	error_code=0
SET TIMESTAMP=1501073524/*!*/;
BEGIN
/*!*/;
# at 11657
#170726 12:52:04 server id 1  end_log_pos 12402 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073524/*!*/;
UPDATE `hb_voyage` SET `ship_id` = 858, `voyage_manager_id` = 137, `master_id` = 382, `voyage_no` = '181P_119F', `total_grades` = 1, `heating_system` = '', `foc_total_actual` = 136.3, `foc_total_proj` = 76.5, `chp_end_date` = NULL, `total_bench` = NULL, `avg_maintain` = NULL, `avg_day` = NULL, `pv_complete_date` = NULL, `remark` = 'CHP Updated', `chp_update_date` = '2017-07-25 00:00:00', `dht_update_date` = '2017-07-25 00:00:00', `con_cal` = NULL, `cancel_voyage` = NULL, `rating` = NULL, `remark_for_pv` = NULL, `raise_factor` = 1, `vef_factor` = 1, `remark_for_asr` = NULL, `max_temp` = 70, `no_of_day` = 1, `max_etd_discharge` = '2017-07-25' WHERE `hb_voyage`.`id` = 2294
/*!*/;
# at 12402
#170726 12:52:04 server id 1  end_log_pos 12429 	Xid = 1134705
COMMIT/*!*/;
# at 12429
#170726 12:52:05 server id 1  end_log_pos 12501 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073525/*!*/;
BEGIN
/*!*/;
# at 12501
#170726 12:52:05 server id 1  end_log_pos 13246 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073525/*!*/;
UPDATE `hb_voyage` SET `ship_id` = 858, `voyage_manager_id` = 137, `master_id` = 382, `voyage_no` = '181P_119F', `total_grades` = 1, `heating_system` = '', `foc_total_actual` = 136.3, `foc_total_proj` = 76.5, `chp_end_date` = NULL, `total_bench` = NULL, `avg_maintain` = NULL, `avg_day` = NULL, `pv_complete_date` = NULL, `remark` = 'CHP Updated', `chp_update_date` = '2017-07-25 00:00:00', `dht_update_date` = '2017-07-25 00:00:00', `con_cal` = NULL, `cancel_voyage` = NULL, `rating` = NULL, `remark_for_pv` = NULL, `raise_factor` = 1, `vef_factor` = 1, `remark_for_asr` = NULL, `max_temp` = 70, `no_of_day` = 1, `max_etd_discharge` = '2017-07-25' WHERE `hb_voyage`.`id` = 2294
/*!*/;
# at 13246
#170726 12:52:05 server id 1  end_log_pos 13273 	Xid = 1134714
COMMIT/*!*/;
# at 13273
#170726 12:52:05 server id 1  end_log_pos 13345 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073525/*!*/;
BEGIN
/*!*/;
# at 13345
#170726 12:52:05 server id 1  end_log_pos 14090 	Query	thread_id=5012	exec_time=0	error_code=0
SET TIMESTAMP=1501073525/*!*/;
UPDATE `hb_voyage` SET `ship_id` = 858, `voyage_manager_id` = 137, `master_id` = 382, `voyage_no` = '181P_119F', `total_grades` = 1, `heating_system` = '', `foc_total_actual` = 136.3, `foc_total_proj` = 76.5, `chp_end_date` = NULL, `total_bench` = NULL, `avg_maintain` = NULL, `avg_day` = NULL, `pv_complete_date` = NULL, `remark` = 'CHP Updated', `chp_update_date` = '2017-07-25 00:00:00', `dht_update_date` = '2017-07-26 00:00:00', `con_cal` = NULL, `cancel_voyage` = NULL, `rating` = NULL, `remark_for_pv` = NULL, `raise_factor` = 1, `vef_factor` = 1, `remark_for_asr` = NULL, `max_temp` = 70, `no_of_day` = 1, `max_etd_discharge` = '2017-07-25' WHERE `hb_voyage`.`id` = 2294
/*!*/;
# at 14090
#170726 12:52:05 server id 1  end_log_pos 14117 	Xid = 1134720
COMMIT/*!*/;
# at 14117
#170726 12:57:32 server id 1  end_log_pos 14189 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073852/*!*/;
BEGIN
/*!*/;
# at 14189
#170726 12:57:32 server id 1  end_log_pos 15097 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073852/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-07-24 00:00:00', `air_temp` = 24, `sea_temp` = 23, `wind_force` = 4, `deck_wetness` = 3, `wind_direction` = 12, `lat` = '07-52 S', `lon` = '010-04 E', `vessel_speed` = 11.5, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 33.8, `fo_rob` = 1932, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = '2017-08-18 00:00:00', `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = 'BALONGAN', `remark` = '', `idl` = '0', `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80421
/*!*/;
# at 15097
#170726 12:57:32 server id 1  end_log_pos 15124 	Xid = 1137476
COMMIT/*!*/;
# at 15124
#170726 12:57:32 server id 1  end_log_pos 15196 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073852/*!*/;
BEGIN
/*!*/;
# at 15196
#170726 12:57:32 server id 1  end_log_pos 16107 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073852/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-07-25 00:00:00', `air_temp` = 20, `sea_temp` = 21, `wind_force` = 4, `deck_wetness` = 3, `wind_direction` = 12, `lat` = '12-42 S', `lon` = '010-13 E', `vessel_speed` = 12.21, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 34.6, `fo_rob` = 1897.4, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = '2017-08-18 00:00:00', `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = 'BALONGAN', `remark` = '', `idl` = '0', `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80422
/*!*/;
# at 16107
#170726 12:57:32 server id 1  end_log_pos 16134 	Xid = 1137481
COMMIT/*!*/;
# at 16134
#170726 12:57:33 server id 1  end_log_pos 16206 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 16206
#170726 12:57:33 server id 1  end_log_pos 17071 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-07-26 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80445
/*!*/;
# at 17071
#170726 12:57:33 server id 1  end_log_pos 17098 	Xid = 1137486
COMMIT/*!*/;
# at 17098
#170726 12:57:33 server id 1  end_log_pos 17170 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 17170
#170726 12:57:33 server id 1  end_log_pos 18035 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-07-27 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80446
/*!*/;
# at 18035
#170726 12:57:33 server id 1  end_log_pos 18062 	Xid = 1137491
COMMIT/*!*/;
# at 18062
#170726 12:57:33 server id 1  end_log_pos 18134 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 18134
#170726 12:57:33 server id 1  end_log_pos 18999 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-07-28 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80447
/*!*/;
# at 18999
#170726 12:57:33 server id 1  end_log_pos 19026 	Xid = 1137496
COMMIT/*!*/;
# at 19026
#170726 12:57:33 server id 1  end_log_pos 19098 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 19098
#170726 12:57:33 server id 1  end_log_pos 19963 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-07-29 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80448
/*!*/;
# at 19963
#170726 12:57:33 server id 1  end_log_pos 19990 	Xid = 1137501
COMMIT/*!*/;
# at 19990
#170726 12:57:33 server id 1  end_log_pos 20062 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 20062
#170726 12:57:33 server id 1  end_log_pos 20927 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-07-30 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80449
/*!*/;
# at 20927
#170726 12:57:33 server id 1  end_log_pos 20954 	Xid = 1137506
COMMIT/*!*/;
# at 20954
#170726 12:57:33 server id 1  end_log_pos 21026 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 21026
#170726 12:57:33 server id 1  end_log_pos 21891 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-07-31 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80450
/*!*/;
# at 21891
#170726 12:57:33 server id 1  end_log_pos 21918 	Xid = 1137511
COMMIT/*!*/;
# at 21918
#170726 12:57:33 server id 1  end_log_pos 21990 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 21990
#170726 12:57:33 server id 1  end_log_pos 22855 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-01 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80451
/*!*/;
# at 22855
#170726 12:57:33 server id 1  end_log_pos 22882 	Xid = 1137516
COMMIT/*!*/;
# at 22882
#170726 12:57:33 server id 1  end_log_pos 22954 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 22954
#170726 12:57:33 server id 1  end_log_pos 23819 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-02 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80452
/*!*/;
# at 23819
#170726 12:57:33 server id 1  end_log_pos 23846 	Xid = 1137521
COMMIT/*!*/;
# at 23846
#170726 12:57:33 server id 1  end_log_pos 23918 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 23918
#170726 12:57:33 server id 1  end_log_pos 24783 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-03 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80453
/*!*/;
# at 24783
#170726 12:57:33 server id 1  end_log_pos 24810 	Xid = 1137526
COMMIT/*!*/;
# at 24810
#170726 12:57:33 server id 1  end_log_pos 24882 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 24882
#170726 12:57:33 server id 1  end_log_pos 25747 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-04 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80454
/*!*/;
# at 25747
#170726 12:57:33 server id 1  end_log_pos 25774 	Xid = 1137531
COMMIT/*!*/;
# at 25774
#170726 12:57:33 server id 1  end_log_pos 25846 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 25846
#170726 12:57:33 server id 1  end_log_pos 26711 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-05 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80455
/*!*/;
# at 26711
#170726 12:57:33 server id 1  end_log_pos 26738 	Xid = 1137536
COMMIT/*!*/;
# at 26738
#170726 12:57:33 server id 1  end_log_pos 26810 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 26810
#170726 12:57:33 server id 1  end_log_pos 27675 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-06 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80456
/*!*/;
# at 27675
#170726 12:57:33 server id 1  end_log_pos 27702 	Xid = 1137541
COMMIT/*!*/;
# at 27702
#170726 12:57:33 server id 1  end_log_pos 27774 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
BEGIN
/*!*/;
# at 27774
#170726 12:57:33 server id 1  end_log_pos 28639 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073853/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-07 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80457
/*!*/;
# at 28639
#170726 12:57:33 server id 1  end_log_pos 28666 	Xid = 1137546
COMMIT/*!*/;
# at 28666
#170726 12:57:34 server id 1  end_log_pos 28738 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 28738
#170726 12:57:34 server id 1  end_log_pos 29603 	Query	thread_id=5024	exec_time=4294967295	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-08 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80458
/*!*/;
# at 29603
#170726 12:57:34 server id 1  end_log_pos 29630 	Xid = 1137551
COMMIT/*!*/;
# at 29630
#170726 12:57:34 server id 1  end_log_pos 29702 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 29702
#170726 12:57:34 server id 1  end_log_pos 30567 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-09 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80459
/*!*/;
# at 30567
#170726 12:57:34 server id 1  end_log_pos 30594 	Xid = 1137556
COMMIT/*!*/;
# at 30594
#170726 12:57:34 server id 1  end_log_pos 30666 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 30666
#170726 12:57:34 server id 1  end_log_pos 31531 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-10 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80460
/*!*/;
# at 31531
#170726 12:57:34 server id 1  end_log_pos 31558 	Xid = 1137561
COMMIT/*!*/;
# at 31558
#170726 12:57:34 server id 1  end_log_pos 31630 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 31630
#170726 12:57:34 server id 1  end_log_pos 32495 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-11 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80461
/*!*/;
# at 32495
#170726 12:57:34 server id 1  end_log_pos 32522 	Xid = 1137566
COMMIT/*!*/;
# at 32522
#170726 12:57:34 server id 1  end_log_pos 32594 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 32594
#170726 12:57:34 server id 1  end_log_pos 33459 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-12 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80462
/*!*/;
# at 33459
#170726 12:57:34 server id 1  end_log_pos 33486 	Xid = 1137571
COMMIT/*!*/;
# at 33486
#170726 12:57:34 server id 1  end_log_pos 33558 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 33558
#170726 12:57:34 server id 1  end_log_pos 34423 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-13 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80463
/*!*/;
# at 34423
#170726 12:57:34 server id 1  end_log_pos 34450 	Xid = 1137576
COMMIT/*!*/;
# at 34450
#170726 12:57:34 server id 1  end_log_pos 34522 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 34522
#170726 12:57:34 server id 1  end_log_pos 35387 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-14 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80464
/*!*/;
# at 35387
#170726 12:57:34 server id 1  end_log_pos 35414 	Xid = 1137581
COMMIT/*!*/;
# at 35414
#170726 12:57:34 server id 1  end_log_pos 35486 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 35486
#170726 12:57:34 server id 1  end_log_pos 36351 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-15 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80465
/*!*/;
# at 36351
#170726 12:57:34 server id 1  end_log_pos 36378 	Xid = 1137586
COMMIT/*!*/;
# at 36378
#170726 12:57:34 server id 1  end_log_pos 36450 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 36450
#170726 12:57:34 server id 1  end_log_pos 37315 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-16 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80466
/*!*/;
# at 37315
#170726 12:57:34 server id 1  end_log_pos 37342 	Xid = 1137591
COMMIT/*!*/;
# at 37342
#170726 12:57:34 server id 1  end_log_pos 37414 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 37414
#170726 12:57:34 server id 1  end_log_pos 38279 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-17 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80467
/*!*/;
# at 38279
#170726 12:57:34 server id 1  end_log_pos 38306 	Xid = 1137596
COMMIT/*!*/;
# at 38306
#170726 12:57:34 server id 1  end_log_pos 38378 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 38378
#170726 12:57:34 server id 1  end_log_pos 39243 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-18 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80468
/*!*/;
# at 39243
#170726 12:57:34 server id 1  end_log_pos 39270 	Xid = 1137601
COMMIT/*!*/;
# at 39270
#170726 12:57:34 server id 1  end_log_pos 39342 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 39342
#170726 12:57:34 server id 1  end_log_pos 40207 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-19 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80469
/*!*/;
# at 40207
#170726 12:57:34 server id 1  end_log_pos 40234 	Xid = 1137606
COMMIT/*!*/;
# at 40234
#170726 12:57:34 server id 1  end_log_pos 40306 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
BEGIN
/*!*/;
# at 40306
#170726 12:57:34 server id 1  end_log_pos 41171 	Query	thread_id=5024	exec_time=0	error_code=0
SET TIMESTAMP=1501073854/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2336, `date` = '2017-08-20 00:00:00', `air_temp` = 0, `sea_temp` = 0, `wind_force` = 0, `deck_wetness` = 0, `wind_direction` = 0, `lat` = NULL, `lon` = NULL, `vessel_speed` = 0, `boiler_cargo_heating_foc` = 0, `boiler_non_cargo_heating_foc` = 0, `foc_me_aux` = 0, `fo_rob` = 0, `steam_pressure_dm` = 0, `condensate_temp_dm` = 0, `steam_temp_dm` = 0, `next_port_id` = NULL, `eta_next_port` = NULL, `heating_hours` = 0, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 0, `ch_total_consumption` = 0, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = NULL, `remark` = NULL, `idl` = NULL, `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 80470
/*!*/;
# at 41171
#170726 12:57:34 server id 1  end_log_pos 41198 	Xid = 1137611
COMMIT/*!*/;
# at 41198
#170726 13:00:35 server id 1  end_log_pos 41270 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
BEGIN
/*!*/;
# at 41270
#170726 13:00:35 server id 1  end_log_pos 42316 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2268, `date` = '2017-07-26 00:00:00', `air_temp` = 30, `sea_temp` = 34, `wind_force` = 4, `deck_wetness` = 1, `wind_direction` = 5, `lat` = '42 12\' N', `lon` = '010 23\' E ', `vessel_speed` = 13.4, `boiler_cargo_heating_foc` = 3.2, `boiler_non_cargo_heating_foc` = 1.2, `foc_me_aux` = 4.3, `fo_rob` = 424.7, `steam_pressure_dm` = 3.5, `condensate_temp_dm` = 50, `steam_temp_dm` = 130, `next_port_id` = NULL, `eta_next_port` = '2017-07-27 00:00:00', `heating_hours` = 24, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 3.2, `ch_total_consumption` = 3.2, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = 'BARCELONA', `remark` = 'RE-CIRULATION OF ALTERNATE TANKS IN PROGRESS. HEATING FOR  graede 3 (3s) ,grade 4 (1W/4W/6W) and 5 (SLP-P) CARRIED OUT.', `idl` = '0', `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 79511
/*!*/;
# at 42316
#170726 13:00:35 server id 1  end_log_pos 42343 	Xid = 1137783
COMMIT/*!*/;
# at 42343
#170726 13:00:35 server id 1  end_log_pos 42415 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
BEGIN
/*!*/;
# at 42415
#170726 13:00:35 server id 1  end_log_pos 42443 	Intvar
SET INSERT_ID=14853/*!*/;
# at 42443
#170726 13:00:35 server id 1  end_log_pos 43134 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
INSERT INTO `hb_dht_robs` (`dht_id`, `rob_hsfo`, `rob_lsfo`, `rob_lsmgo`, `rob_mgo`, `rob_mdo`, `me_hsfo`, `me_lsfo`, `me_lsmgo`, `me_mgo`, `me_mdo`, `ae_hsfo`, `ae_lsfo`, `ae_lsmgo`, `ae_mgo`, `ae_mdo`, `tank_hsfo`, `tank_lsfo`, `tank_lsmgo`, `tank_mgo`, `tank_mdo`, `blst_hsfo`, `blst_lsfo`, `blst_lsmgo`, `blst_mgo`, `blst_mdo`, `cargo_hsfo`, `cargo_lsfo`, `cargo_lsmgo`, `cargo_mgo`, `cargo_mdo`, `boiler_other_hsfo`, `boiler_other_lsfo`, `boiler_other_lsmgo`, `boiler_other_mgo`, `boiler_other_mdo`) VALUES (79511, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
/*!*/;
# at 43134
#170726 13:00:35 server id 1  end_log_pos 43161 	Xid = 1137787
COMMIT/*!*/;
# at 43161
#170726 13:00:35 server id 1  end_log_pos 43233 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
BEGIN
/*!*/;
# at 43233
#170726 13:00:35 server id 1  end_log_pos 43261 	Intvar
SET INSERT_ID=852237/*!*/;
# at 43261
#170726 13:00:35 server id 1  end_log_pos 43648 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 1, 4960, 2481.4, 57, 0, 58, 54.9, 54.7, 51.4, 0, 55.2, 0, 0, NULL, 1)
/*!*/;
# at 43648
#170726 13:00:35 server id 1  end_log_pos 43675 	Xid = 1137793
COMMIT/*!*/;
# at 43675
#170726 13:00:35 server id 1  end_log_pos 43747 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
BEGIN
/*!*/;
# at 43747
#170726 13:00:35 server id 1  end_log_pos 43775 	Intvar
SET INSERT_ID=852238/*!*/;
# at 43775
#170726 13:00:35 server id 1  end_log_pos 44163 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 2, 4960, 2480.4, 57, 0, 58, 54.5, 54.7, 54.6, 0, 55.76, 0, 0, NULL, 1)
/*!*/;
# at 44163
#170726 13:00:35 server id 1  end_log_pos 44190 	Xid = 1137799
COMMIT/*!*/;
# at 44190
#170726 13:00:35 server id 1  end_log_pos 44262 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
BEGIN
/*!*/;
# at 44262
#170726 13:00:35 server id 1  end_log_pos 44290 	Intvar
SET INSERT_ID=852239/*!*/;
# at 44290
#170726 13:00:35 server id 1  end_log_pos 44658 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 3, 4957, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, NULL, 1)
/*!*/;
# at 44658
#170726 13:00:35 server id 1  end_log_pos 44685 	Xid = 1137805
COMMIT/*!*/;
# at 44685
#170726 13:00:35 server id 1  end_log_pos 44757 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
BEGIN
/*!*/;
# at 44757
#170726 13:00:35 server id 1  end_log_pos 44785 	Intvar
SET INSERT_ID=852240/*!*/;
# at 44785
#170726 13:00:35 server id 1  end_log_pos 45153 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 4, 4957, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, NULL, 1)
/*!*/;
# at 45153
#170726 13:00:35 server id 1  end_log_pos 45180 	Xid = 1137811
COMMIT/*!*/;
# at 45180
#170726 13:00:35 server id 1  end_log_pos 45252 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
BEGIN
/*!*/;
# at 45252
#170726 13:00:35 server id 1  end_log_pos 45280 	Intvar
SET INSERT_ID=852241/*!*/;
# at 45280
#170726 13:00:35 server id 1  end_log_pos 45648 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 5, 4958, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, NULL, 1)
/*!*/;
# at 45648
#170726 13:00:35 server id 1  end_log_pos 45675 	Xid = 1137817
COMMIT/*!*/;
# at 45675
#170726 13:00:35 server id 1  end_log_pos 45747 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
BEGIN
/*!*/;
# at 45747
#170726 13:00:35 server id 1  end_log_pos 45775 	Intvar
SET INSERT_ID=852242/*!*/;
# at 45775
#170726 13:00:35 server id 1  end_log_pos 46163 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 6, 4959, 2489.9, 58, 0, 58, 54.9, 54.9, 54.9, 0, 56.14, 0, 0, NULL, 1)
/*!*/;
# at 46163
#170726 13:00:35 server id 1  end_log_pos 46190 	Xid = 1137823
COMMIT/*!*/;
# at 46190
#170726 13:00:35 server id 1  end_log_pos 46262 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
BEGIN
/*!*/;
# at 46262
#170726 13:00:35 server id 1  end_log_pos 46290 	Intvar
SET INSERT_ID=852243/*!*/;
# at 46290
#170726 13:00:35 server id 1  end_log_pos 46676 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 7, 4960, 4019.1, 56, 0, 56, 54.9, 55, 54.9, 0, 55.36, 0, 0, NULL, 1)
/*!*/;
# at 46676
#170726 13:00:35 server id 1  end_log_pos 46703 	Xid = 1137829
COMMIT/*!*/;
# at 46703
#170726 13:00:35 server id 1  end_log_pos 46775 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
BEGIN
/*!*/;
# at 46775
#170726 13:00:35 server id 1  end_log_pos 46803 	Intvar
SET INSERT_ID=852244/*!*/;
# at 46803
#170726 13:00:35 server id 1  end_log_pos 47189 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 8, 4960, 4008.1, 58, 0, 60, 55, 54.9, 54.9, 0, 56.56, 0, 0, NULL, 1)
/*!*/;
# at 47189
#170726 13:00:35 server id 1  end_log_pos 47216 	Xid = 1137835
COMMIT/*!*/;
# at 47216
#170726 13:00:35 server id 1  end_log_pos 47288 	Query	thread_id=5036	exec_time=1	error_code=0
SET TIMESTAMP=1501074035/*!*/;
BEGIN
/*!*/;
# at 47288
#170726 13:00:35 server id 1  end_log_pos 47316 	Intvar
SET INSERT_ID=852245/*!*/;
# at 47316
#170726 13:00:35 server id 1  end_log_pos 47684 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074035/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 9, 4957, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, NULL, 1)
/*!*/;
# at 47684
#170726 13:00:35 server id 1  end_log_pos 47711 	Xid = 1137841
COMMIT/*!*/;
# at 47711
#170726 13:00:36 server id 1  end_log_pos 47783 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074036/*!*/;
BEGIN
/*!*/;
# at 47783
#170726 13:00:36 server id 1  end_log_pos 47811 	Intvar
SET INSERT_ID=852246/*!*/;
# at 47811
#170726 13:00:36 server id 1  end_log_pos 48180 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074036/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 10, 4962, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, NULL, 1)
/*!*/;
# at 48180
#170726 13:00:36 server id 1  end_log_pos 48207 	Xid = 1137847
COMMIT/*!*/;
# at 48207
#170726 13:00:36 server id 1  end_log_pos 48279 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074036/*!*/;
BEGIN
/*!*/;
# at 48279
#170726 13:00:36 server id 1  end_log_pos 48307 	Intvar
SET INSERT_ID=852247/*!*/;
# at 48307
#170726 13:00:36 server id 1  end_log_pos 48695 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074036/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 11, 4960, 3535.8, 59, 0, 59, 54.8, 54.9, 54.8, 0, 56.5, 0, 0, NULL, 1)
/*!*/;
# at 48695
#170726 13:00:36 server id 1  end_log_pos 48722 	Xid = 1137853
COMMIT/*!*/;
# at 48722
#170726 13:00:36 server id 1  end_log_pos 48794 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074036/*!*/;
BEGIN
/*!*/;
# at 48794
#170726 13:00:36 server id 1  end_log_pos 48822 	Intvar
SET INSERT_ID=852248/*!*/;
# at 48822
#170726 13:00:36 server id 1  end_log_pos 49208 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074036/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 12, 4960, 3546.5, 57, 0, 58, 54.9, 55, 51.1, 0, 55.2, 0, 0, NULL, 1)
/*!*/;
# at 49208
#170726 13:00:36 server id 1  end_log_pos 49235 	Xid = 1137859
COMMIT/*!*/;
# at 49235
#170726 13:00:36 server id 1  end_log_pos 49307 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074036/*!*/;
BEGIN
/*!*/;
# at 49307
#170726 13:00:36 server id 1  end_log_pos 49335 	Intvar
SET INSERT_ID=852249/*!*/;
# at 49335
#170726 13:00:36 server id 1  end_log_pos 49723 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074036/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 13, 4961, 500.3, 68, 0, 69, 65.2, 65.4, 57.2, 0, 64.96, 0, 0, NULL, 1)
/*!*/;
# at 49723
#170726 13:00:36 server id 1  end_log_pos 49750 	Xid = 1137865
COMMIT/*!*/;
# at 49750
#170726 13:00:36 server id 1  end_log_pos 49822 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074036/*!*/;
BEGIN
/*!*/;
# at 49822
#170726 13:00:36 server id 1  end_log_pos 49850 	Intvar
SET INSERT_ID=852250/*!*/;
# at 49850
#170726 13:00:36 server id 1  end_log_pos 50219 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074036/*!*/;
INSERT INTO `hb_dht_tank_wise` (`dht_head_id`, `tank_id`, `cargo_id`, `quantity`, `rt_top`, `rt_middle`, `rt_bottom`, `mn_top`, `mn_middle`, `mn_bottom`, `condensate_temp`, `avg_temp`, `remote`, `manual`, `raise_temp`, `apportionment`) VALUES (79511, 14, 4957, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, NULL, 1)
/*!*/;
# at 50219
#170726 13:00:36 server id 1  end_log_pos 50246 	Xid = 1137871
COMMIT/*!*/;
# at 50246
#170726 13:00:37 server id 1  end_log_pos 50318 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074037/*!*/;
BEGIN
/*!*/;
# at 50318
#170726 13:00:37 server id 1  end_log_pos 51747 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074037/*!*/;
UPDATE `hb_initialreport` SET `voyage_id` = 2268, `cargo_grade_id` = 68, `etb_load_port` = '2017-06-20 12:00:00', `etd_load_port` = '2017-06-22 12:00:00', `eta_discharge_port` = '2017-07-23 12:00:00', `etd_discharge_port` = '2017-07-24 12:00:00', `load_port_id` = 1027, `discharge_port_id` = 1383, `quantity` = 2490, `load_temp` = 46.6, `discharge_temp` = 55, `transit_temp_lb` = 0, `transit_temp_ub` = 0, `cargo_grade_no` = 3, `load_temp_txt` = '49', `discharge_temp_txt` = '89', `transit_temp_txt` = NULL, `quantity_txt` = '2500', `blue_date` = NULL, `laden_leg_distance` = 7470, `current_temp_actual` = 56.14, `current_temp_proj` = 0, `chp_start_date` = '2017-06-22 00:00:00', `chp_end_date` = '2017-07-24 00:00:00', `additional_FO` = NULL, `actual_benchmark` = NULL, `loading_port` = 'Dumai', `discharging_port` = 'Barcelona', `trans_temp` = 0, `raise_temp` = NULL, `max_raise` = NULL, `maintain_temp` = NULL, `discharge_temp_pv` = 55, `percent_factor` = 0, `appo_last_day` = NULL, `load_temp_for_maintain` = 46.6, `trans_temp_for_maintain` = 44, `disch_temp_for_maintain` = 55, `default_etd_load_port` = '2017-06-22 12:00:00', `ir_transit_temp_lb` = 41, `ir_transit_temp_ub` = 44, `specific_gravity` = 0.885, `specific_heat` = NULL, `pour_point` = 37, `cloud_point` = 0, `api` = 0, `flash_point` = 0, `melting_point` = 0 WHERE `hb_initialreport`.`id` = 4959
/*!*/;
# at 51747
#170726 13:00:37 server id 1  end_log_pos 51774 	Xid = 1137910
COMMIT/*!*/;
# at 51774
#170726 13:00:37 server id 1  end_log_pos 51846 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074037/*!*/;
BEGIN
/*!*/;
# at 51846
#170726 13:00:37 server id 1  end_log_pos 53290 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074037/*!*/;
UPDATE `hb_initialreport` SET `voyage_id` = 2268, `cargo_grade_id` = 68, `etb_load_port` = '2017-06-22 12:00:00', `etd_load_port` = '2017-06-24 12:00:00', `eta_discharge_port` = '2017-07-25 12:00:00', `etd_discharge_port` = '2017-07-31 12:00:00', `load_port_id` = 1033, `discharge_port_id` = 2728, `quantity` = 18803, `load_temp` = 47.9, `discharge_temp` = 55, `transit_temp_lb` = 0, `transit_temp_ub` = 0, `cargo_grade_no` = 4, `load_temp_txt` = '49', `discharge_temp_txt` = '89', `transit_temp_txt` = NULL, `quantity_txt` = '20000', `blue_date` = NULL, `laden_leg_distance` = 8830, `current_temp_actual` = 55.8, `current_temp_proj` = 55, `chp_start_date` = '2017-06-24 00:00:00', `chp_end_date` = '2017-07-31 00:00:00', `additional_FO` = NULL, `actual_benchmark` = NULL, `loading_port` = 'Lubuk Gaung', `discharging_port` = 'Cartagena/Bilbao', `trans_temp` = 0, `raise_temp` = NULL, `max_raise` = NULL, `maintain_temp` = NULL, `discharge_temp_pv` = 55, `percent_factor` = 0, `appo_last_day` = NULL, `load_temp_for_maintain` = 47.9, `trans_temp_for_maintain` = 44, `disch_temp_for_maintain` = 55, `default_etd_load_port` = '2017-06-24 12:00:00', `ir_transit_temp_lb` = 41, `ir_transit_temp_ub` = 44, `specific_gravity` = 0.885, `specific_heat` = NULL, `pour_point` = 37, `cloud_point` = 0, `api` = 0, `flash_point` = 0, `melting_point` = 0 WHERE `hb_initialreport`.`id` = 4960
/*!*/;
# at 53290
#170726 13:00:37 server id 1  end_log_pos 53317 	Xid = 1137915
COMMIT/*!*/;
# at 53317
#170726 13:00:37 server id 1  end_log_pos 53389 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074037/*!*/;
BEGIN
/*!*/;
# at 53389
#170726 13:00:37 server id 1  end_log_pos 54823 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074037/*!*/;
UPDATE `hb_initialreport` SET `voyage_id` = 2268, `cargo_grade_id` = 208, `etb_load_port` = '2017-06-22 12:00:00', `etd_load_port` = '2017-06-24 12:00:00', `eta_discharge_port` = '2017-07-23 12:00:00', `etd_discharge_port` = '2017-07-24 12:00:00', `load_port_id` = 1033, `discharge_port_id` = 1383, `quantity` = 500, `load_temp` = 53.5, `discharge_temp` = 70, `transit_temp_lb` = 0, `transit_temp_ub` = 0, `cargo_grade_no` = 5, `load_temp_txt` = '49', `discharge_temp_txt` = '89', `transit_temp_txt` = NULL, `quantity_txt` = '0', `blue_date` = NULL, `laden_leg_distance` = 7470, `current_temp_actual` = 64.96, `current_temp_proj` = 0, `chp_start_date` = '2017-06-24 00:00:00', `chp_end_date` = '2017-07-24 00:00:00', `additional_FO` = NULL, `actual_benchmark` = NULL, `loading_port` = 'Lubuk Gaung', `discharging_port` = 'Barcelona', `trans_temp` = 0, `raise_temp` = NULL, `max_raise` = NULL, `maintain_temp` = NULL, `discharge_temp_pv` = 70, `percent_factor` = 0, `appo_last_day` = NULL, `load_temp_for_maintain` = 53.5, `trans_temp_for_maintain` = 57, `disch_temp_for_maintain` = 70, `default_etd_load_port` = '2017-06-24 12:00:00', `ir_transit_temp_lb` = 57, `ir_transit_temp_ub` = 57, `specific_gravity` = 0.87, `specific_heat` = NULL, `pour_point` = 53, `cloud_point` = 0, `api` = 37.8, `flash_point` = 0, `melting_point` = 0 WHERE `hb_initialreport`.`id` = 4961
/*!*/;
# at 54823
#170726 13:00:37 server id 1  end_log_pos 54850 	Xid = 1137920
COMMIT/*!*/;
# at 54850
#170726 13:00:37 server id 1  end_log_pos 54922 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074037/*!*/;
BEGIN
/*!*/;
# at 54922
#170726 13:00:37 server id 1  end_log_pos 55662 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074037/*!*/;
UPDATE `hb_voyage` SET `ship_id` = 891, `voyage_manager_id` = 39, `master_id` = 444, `voyage_no` = '1701', `total_grades` = 6, `heating_system` = '', `foc_total_actual` = 129.2, `foc_total_proj` = 140.6, `chp_end_date` = NULL, `total_bench` = NULL, `avg_maintain` = NULL, `avg_day` = NULL, `pv_complete_date` = NULL, `remark` = 'CHP Updated', `chp_update_date` = '2017-07-31 00:00:00', `dht_update_date` = '2017-07-25 00:00:00', `con_cal` = NULL, `cancel_voyage` = NULL, `rating` = NULL, `remark_for_pv` = NULL, `raise_factor` = 1, `vef_factor` = 1, `remark_for_asr` = NULL, `max_temp` = 66, `no_of_day` = 1, `max_etd_discharge` = '2017-07-31' WHERE `hb_voyage`.`id` = 2268
/*!*/;
# at 55662
#170726 13:00:37 server id 1  end_log_pos 55689 	Xid = 1137930
COMMIT/*!*/;
# at 55689
#170726 13:00:37 server id 1  end_log_pos 55761 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074037/*!*/;
BEGIN
/*!*/;
# at 55761
#170726 13:00:37 server id 1  end_log_pos 57186 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074037/*!*/;
UPDATE `hb_initialreport` SET `voyage_id` = 2268, `cargo_grade_id` = 68, `etb_load_port` = '2017-06-20 12:00:00', `etd_load_port` = '2017-06-22 12:00:00', `eta_discharge_port` = '2017-07-19 12:00:00', `etd_discharge_port` = '2017-07-20 12:00:00', `load_port_id` = 1027, `discharge_port_id` = 2047, `quantity` = 12239, `load_temp` = 46.9, `discharge_temp` = 55, `transit_temp_lb` = 0, `transit_temp_ub` = 0, `cargo_grade_no` = 1, `load_temp_txt` = '49', `discharge_temp_txt` = '89', `transit_temp_txt` = NULL, `quantity_txt` = '12300', `blue_date` = NULL, `laden_leg_distance` = 6050, `current_temp_actual` = 56.14, `current_temp_proj` = 0, `chp_start_date` = '2017-06-22 00:00:00', `chp_end_date` = '2017-07-20 00:00:00', `additional_FO` = 0, `actual_benchmark` = NULL, `loading_port` = 'Dumai', `discharging_port` = 'Naples', `trans_temp` = 0, `raise_temp` = NULL, `max_raise` = NULL, `maintain_temp` = NULL, `discharge_temp_pv` = 55, `percent_factor` = 0, `appo_last_day` = NULL, `load_temp_for_maintain` = 46.9, `trans_temp_for_maintain` = 44, `disch_temp_for_maintain` = 55, `default_etd_load_port` = '2017-06-22 12:00:00', `ir_transit_temp_lb` = 41, `ir_transit_temp_ub` = 44, `specific_gravity` = 0.885, `specific_heat` = NULL, `pour_point` = 37, `cloud_point` = 0, `api` = 0, `flash_point` = 0, `melting_point` = 0 WHERE `hb_initialreport`.`id` = 4957
/*!*/;
# at 57186
#170726 13:00:37 server id 1  end_log_pos 57213 	Xid = 1137938
COMMIT/*!*/;
# at 57213
#170726 13:00:37 server id 1  end_log_pos 57285 	Query	thread_id=5036	exec_time=1	error_code=0
SET TIMESTAMP=1501074037/*!*/;
BEGIN
/*!*/;
# at 57285
#170726 13:00:37 server id 1  end_log_pos 58713 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074037/*!*/;
UPDATE `hb_initialreport` SET `voyage_id` = 2268, `cargo_grade_id` = 68, `etb_load_port` = '2017-06-20 12:00:00', `etd_load_port` = '2017-06-22 12:00:00', `eta_discharge_port` = '2017-07-16 12:00:00', `etd_discharge_port` = '2017-07-17 12:00:00', `load_port_id` = 1027, `discharge_port_id` = 2130, `quantity` = 2695, `load_temp` = 46.1, `discharge_temp` = 55, `transit_temp_lb` = 0, `transit_temp_ub` = 0, `cargo_grade_no` = 2, `load_temp_txt` = '49', `discharge_temp_txt` = '89', `transit_temp_txt` = NULL, `quantity_txt` = '2700', `blue_date` = NULL, `laden_leg_distance` = 6810, `current_temp_actual` = 54.52, `current_temp_proj` = 0, `chp_start_date` = '2017-06-22 00:00:00', `chp_end_date` = '2017-07-17 00:00:00', `additional_FO` = NULL, `actual_benchmark` = NULL, `loading_port` = 'Dumai', `discharging_port` = 'Brindisi', `trans_temp` = 0, `raise_temp` = NULL, `max_raise` = NULL, `maintain_temp` = NULL, `discharge_temp_pv` = 55, `percent_factor` = 0, `appo_last_day` = NULL, `load_temp_for_maintain` = 46.1, `trans_temp_for_maintain` = 44, `disch_temp_for_maintain` = 55, `default_etd_load_port` = '2017-06-22 12:00:00', `ir_transit_temp_lb` = 41, `ir_transit_temp_ub` = 44, `specific_gravity` = 0.885, `specific_heat` = NULL, `pour_point` = 37, `cloud_point` = 0, `api` = 0, `flash_point` = 0, `melting_point` = 0 WHERE `hb_initialreport`.`id` = 4958
/*!*/;
# at 58713
#170726 13:00:37 server id 1  end_log_pos 58740 	Xid = 1137943
COMMIT/*!*/;
# at 58740
#170726 13:00:38 server id 1  end_log_pos 58812 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
BEGIN
/*!*/;
# at 58812
#170726 13:00:38 server id 1  end_log_pos 60241 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
UPDATE `hb_initialreport` SET `voyage_id` = 2268, `cargo_grade_id` = 68, `etb_load_port` = '2017-06-20 12:00:00', `etd_load_port` = '2017-06-22 12:00:00', `eta_discharge_port` = '2017-07-23 12:00:00', `etd_discharge_port` = '2017-07-24 12:00:00', `load_port_id` = 1027, `discharge_port_id` = 1383, `quantity` = 2490, `load_temp` = 46.6, `discharge_temp` = 55, `transit_temp_lb` = 0, `transit_temp_ub` = 0, `cargo_grade_no` = 3, `load_temp_txt` = '49', `discharge_temp_txt` = '89', `transit_temp_txt` = NULL, `quantity_txt` = '2500', `blue_date` = NULL, `laden_leg_distance` = 7470, `current_temp_actual` = 56.14, `current_temp_proj` = 0, `chp_start_date` = '2017-06-22 00:00:00', `chp_end_date` = '2017-07-24 00:00:00', `additional_FO` = NULL, `actual_benchmark` = NULL, `loading_port` = 'Dumai', `discharging_port` = 'Barcelona', `trans_temp` = 0, `raise_temp` = NULL, `max_raise` = NULL, `maintain_temp` = NULL, `discharge_temp_pv` = 55, `percent_factor` = 0, `appo_last_day` = NULL, `load_temp_for_maintain` = 46.6, `trans_temp_for_maintain` = 44, `disch_temp_for_maintain` = 55, `default_etd_load_port` = '2017-06-22 12:00:00', `ir_transit_temp_lb` = 41, `ir_transit_temp_ub` = 44, `specific_gravity` = 0.885, `specific_heat` = NULL, `pour_point` = 37, `cloud_point` = 0, `api` = 0, `flash_point` = 0, `melting_point` = 0 WHERE `hb_initialreport`.`id` = 4959
/*!*/;
# at 60241
#170726 13:00:38 server id 1  end_log_pos 60268 	Xid = 1137948
COMMIT/*!*/;
# at 60268
#170726 13:00:38 server id 1  end_log_pos 60340 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
BEGIN
/*!*/;
# at 60340
#170726 13:00:38 server id 1  end_log_pos 61784 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
UPDATE `hb_initialreport` SET `voyage_id` = 2268, `cargo_grade_id` = 68, `etb_load_port` = '2017-06-22 12:00:00', `etd_load_port` = '2017-06-24 12:00:00', `eta_discharge_port` = '2017-07-25 12:00:00', `etd_discharge_port` = '2017-07-31 12:00:00', `load_port_id` = 1033, `discharge_port_id` = 2728, `quantity` = 18803, `load_temp` = 47.9, `discharge_temp` = 55, `transit_temp_lb` = 0, `transit_temp_ub` = 0, `cargo_grade_no` = 4, `load_temp_txt` = '49', `discharge_temp_txt` = '89', `transit_temp_txt` = NULL, `quantity_txt` = '20000', `blue_date` = NULL, `laden_leg_distance` = 8830, `current_temp_actual` = 55.8, `current_temp_proj` = 55, `chp_start_date` = '2017-06-24 00:00:00', `chp_end_date` = '2017-07-31 00:00:00', `additional_FO` = NULL, `actual_benchmark` = NULL, `loading_port` = 'Lubuk Gaung', `discharging_port` = 'Cartagena/Bilbao', `trans_temp` = 0, `raise_temp` = NULL, `max_raise` = NULL, `maintain_temp` = NULL, `discharge_temp_pv` = 55, `percent_factor` = 0, `appo_last_day` = NULL, `load_temp_for_maintain` = 47.9, `trans_temp_for_maintain` = 44, `disch_temp_for_maintain` = 55, `default_etd_load_port` = '2017-06-24 12:00:00', `ir_transit_temp_lb` = 41, `ir_transit_temp_ub` = 44, `specific_gravity` = 0.885, `specific_heat` = NULL, `pour_point` = 37, `cloud_point` = 0, `api` = 0, `flash_point` = 0, `melting_point` = 0 WHERE `hb_initialreport`.`id` = 4960
/*!*/;
# at 61784
#170726 13:00:38 server id 1  end_log_pos 61811 	Xid = 1137953
COMMIT/*!*/;
# at 61811
#170726 13:00:38 server id 1  end_log_pos 61883 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
BEGIN
/*!*/;
# at 61883
#170726 13:00:38 server id 1  end_log_pos 63317 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
UPDATE `hb_initialreport` SET `voyage_id` = 2268, `cargo_grade_id` = 208, `etb_load_port` = '2017-06-22 12:00:00', `etd_load_port` = '2017-06-24 12:00:00', `eta_discharge_port` = '2017-07-23 12:00:00', `etd_discharge_port` = '2017-07-24 12:00:00', `load_port_id` = 1033, `discharge_port_id` = 1383, `quantity` = 500, `load_temp` = 53.5, `discharge_temp` = 70, `transit_temp_lb` = 0, `transit_temp_ub` = 0, `cargo_grade_no` = 5, `load_temp_txt` = '49', `discharge_temp_txt` = '89', `transit_temp_txt` = NULL, `quantity_txt` = '0', `blue_date` = NULL, `laden_leg_distance` = 7470, `current_temp_actual` = 64.96, `current_temp_proj` = 0, `chp_start_date` = '2017-06-24 00:00:00', `chp_end_date` = '2017-07-24 00:00:00', `additional_FO` = NULL, `actual_benchmark` = NULL, `loading_port` = 'Lubuk Gaung', `discharging_port` = 'Barcelona', `trans_temp` = 0, `raise_temp` = NULL, `max_raise` = NULL, `maintain_temp` = NULL, `discharge_temp_pv` = 70, `percent_factor` = 0, `appo_last_day` = NULL, `load_temp_for_maintain` = 53.5, `trans_temp_for_maintain` = 57, `disch_temp_for_maintain` = 70, `default_etd_load_port` = '2017-06-24 12:00:00', `ir_transit_temp_lb` = 57, `ir_transit_temp_ub` = 57, `specific_gravity` = 0.87, `specific_heat` = NULL, `pour_point` = 53, `cloud_point` = 0, `api` = 37.8, `flash_point` = 0, `melting_point` = 0 WHERE `hb_initialreport`.`id` = 4961
/*!*/;
# at 63317
#170726 13:00:38 server id 1  end_log_pos 63344 	Xid = 1137958
COMMIT/*!*/;
# at 63344
#170726 13:00:38 server id 1  end_log_pos 63416 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
BEGIN
/*!*/;
# at 63416
#170726 13:00:38 server id 1  end_log_pos 64841 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
UPDATE `hb_initialreport` SET `voyage_id` = 2268, `cargo_grade_id` = 329, `etb_load_port` = '2017-06-22 12:00:00', `etd_load_port` = '2017-06-24 12:00:00', `eta_discharge_port` = '2017-07-09 12:00:00', `etd_discharge_port` = '2017-07-10 12:00:00', `load_port_id` = 1033, `discharge_port_id` = 1216, `quantity` = 4000, `load_temp` = 48, `discharge_temp` = 55, `transit_temp_lb` = 0, `transit_temp_ub` = 0, `cargo_grade_no` = 6, `load_temp_txt` = '49', `discharge_temp_txt` = '89', `transit_temp_txt` = NULL, `quantity_txt` = '0', `blue_date` = NULL, `laden_leg_distance` = 4520, `current_temp_actual` = 54.22, `current_temp_proj` = 0, `chp_start_date` = '2017-06-24 00:00:00', `chp_end_date` = '2017-07-10 00:00:00', `additional_FO` = NULL, `actual_benchmark` = NULL, `loading_port` = 'Lubuk Gaung', `discharging_port` = 'Yanbu', `trans_temp` = 0, `raise_temp` = NULL, `max_raise` = NULL, `maintain_temp` = NULL, `discharge_temp_pv` = 55, `percent_factor` = 0, `appo_last_day` = NULL, `load_temp_for_maintain` = 48, `trans_temp_for_maintain` = 44, `disch_temp_for_maintain` = 55, `default_etd_load_port` = '2017-06-24 12:00:00', `ir_transit_temp_lb` = 41, `ir_transit_temp_ub` = 44, `specific_gravity` = 0.885, `specific_heat` = NULL, `pour_point` = 37, `cloud_point` = 0, `api` = 0, `flash_point` = 0, `melting_point` = 0 WHERE `hb_initialreport`.`id` = 4962
/*!*/;
# at 64841
#170726 13:00:38 server id 1  end_log_pos 64868 	Xid = 1137963
COMMIT/*!*/;
# at 64868
#170726 13:00:38 server id 1  end_log_pos 64940 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
BEGIN
/*!*/;
# at 64940
#170726 13:00:38 server id 1  end_log_pos 65680 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
UPDATE `hb_voyage` SET `ship_id` = 891, `voyage_manager_id` = 39, `master_id` = 444, `voyage_no` = '1701', `total_grades` = 6, `heating_system` = '', `foc_total_actual` = 132.4, `foc_total_proj` = 140.6, `chp_end_date` = NULL, `total_bench` = NULL, `avg_maintain` = NULL, `avg_day` = NULL, `pv_complete_date` = NULL, `remark` = 'CHP Updated', `chp_update_date` = '2017-07-31 00:00:00', `dht_update_date` = '2017-07-25 00:00:00', `con_cal` = NULL, `cancel_voyage` = NULL, `rating` = NULL, `remark_for_pv` = NULL, `raise_factor` = 1, `vef_factor` = 1, `remark_for_asr` = NULL, `max_temp` = 66, `no_of_day` = 1, `max_etd_discharge` = '2017-07-31' WHERE `hb_voyage`.`id` = 2268
/*!*/;
# at 65680
#170726 13:00:38 server id 1  end_log_pos 65707 	Xid = 1137969
COMMIT/*!*/;
# at 65707
#170726 13:00:38 server id 1  end_log_pos 65779 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
BEGIN
/*!*/;
# at 65779
#170726 13:00:38 server id 1  end_log_pos 66519 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
UPDATE `hb_voyage` SET `ship_id` = 891, `voyage_manager_id` = 39, `master_id` = 444, `voyage_no` = '1701', `total_grades` = 6, `heating_system` = '', `foc_total_actual` = 132.4, `foc_total_proj` = 140.6, `chp_end_date` = NULL, `total_bench` = NULL, `avg_maintain` = NULL, `avg_day` = NULL, `pv_complete_date` = NULL, `remark` = 'CHP Updated', `chp_update_date` = '2017-07-31 00:00:00', `dht_update_date` = '2017-07-25 00:00:00', `con_cal` = NULL, `cancel_voyage` = NULL, `rating` = NULL, `remark_for_pv` = NULL, `raise_factor` = 1, `vef_factor` = 1, `remark_for_asr` = NULL, `max_temp` = 66, `no_of_day` = 1, `max_etd_discharge` = '2017-07-31' WHERE `hb_voyage`.`id` = 2268
/*!*/;
# at 66519
#170726 13:00:38 server id 1  end_log_pos 66546 	Xid = 1137978
COMMIT/*!*/;
# at 66546
#170726 13:00:38 server id 1  end_log_pos 66618 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
BEGIN
/*!*/;
# at 66618
#170726 13:00:38 server id 1  end_log_pos 67358 	Query	thread_id=5036	exec_time=0	error_code=0
SET TIMESTAMP=1501074038/*!*/;
UPDATE `hb_voyage` SET `ship_id` = 891, `voyage_manager_id` = 39, `master_id` = 444, `voyage_no` = '1701', `total_grades` = 6, `heating_system` = '', `foc_total_actual` = 132.4, `foc_total_proj` = 140.6, `chp_end_date` = NULL, `total_bench` = NULL, `avg_maintain` = NULL, `avg_day` = NULL, `pv_complete_date` = NULL, `remark` = 'CHP Updated', `chp_update_date` = '2017-07-31 00:00:00', `dht_update_date` = '2017-07-26 00:00:00', `con_cal` = NULL, `cancel_voyage` = NULL, `rating` = NULL, `remark_for_pv` = NULL, `raise_factor` = 1, `vef_factor` = 1, `remark_for_asr` = NULL, `max_temp` = 66, `no_of_day` = 1, `max_etd_discharge` = '2017-07-31' WHERE `hb_voyage`.`id` = 2268
/*!*/;
# at 67358
#170726 13:00:38 server id 1  end_log_pos 67385 	Xid = 1137984
COMMIT/*!*/;
# at 67385
#170726 13:02:34 server id 1  end_log_pos 67457 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
BEGIN
/*!*/;
# at 67457
#170726 13:02:34 server id 1  end_log_pos 68216 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 78992, `rob_hsfo` = 1076.7, `rob_lsfo` = 0, `rob_lsmgo` = 245.06, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 0, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 0, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 0, `cargo_lsfo` = 0, `cargo_lsmgo` = 0, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13402
/*!*/;
# at 68216
#170726 13:02:34 server id 1  end_log_pos 68243 	Xid = 1143217
COMMIT/*!*/;
# at 68243
#170726 13:02:34 server id 1  end_log_pos 68315 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
BEGIN
/*!*/;
# at 68315
#170726 13:02:34 server id 1  end_log_pos 69074 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79082, `rob_hsfo` = 1076.7, `rob_lsfo` = 0, `rob_lsmgo` = 245.06, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 0, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 0, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 0, `cargo_lsfo` = 0, `cargo_lsmgo` = 0, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13444
/*!*/;
# at 69074
#170726 13:02:34 server id 1  end_log_pos 69101 	Xid = 1143222
COMMIT/*!*/;
# at 69101
#170726 13:02:34 server id 1  end_log_pos 69173 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
BEGIN
/*!*/;
# at 69173
#170726 13:02:34 server id 1  end_log_pos 69932 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79083, `rob_hsfo` = 1076.7, `rob_lsfo` = 0, `rob_lsmgo` = 245.06, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 0, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 0, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 0, `cargo_lsfo` = 0, `cargo_lsmgo` = 0, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13445
/*!*/;
# at 69932
#170726 13:02:34 server id 1  end_log_pos 69959 	Xid = 1143227
COMMIT/*!*/;
# at 69959
#170726 13:02:34 server id 1  end_log_pos 70031 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
BEGIN
/*!*/;
# at 70031
#170726 13:02:34 server id 1  end_log_pos 70796 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79163, `rob_hsfo` = 1071.8, `rob_lsfo` = 0, `rob_lsmgo` = 245.06, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 4.2, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 0.6, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 0, `cargo_lsfo` = 0, `cargo_lsmgo` = 0, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0.1, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13514
/*!*/;
# at 70796
#170726 13:02:34 server id 1  end_log_pos 70823 	Xid = 1143232
COMMIT/*!*/;
# at 70823
#170726 13:02:34 server id 1  end_log_pos 70895 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
BEGIN
/*!*/;
# at 70895
#170726 13:02:34 server id 1  end_log_pos 71663 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79168, `rob_hsfo` = 1049.7, `rob_lsfo` = 0, `rob_lsmgo` = 244.86, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 18.3, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 0.7, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13521
/*!*/;
# at 71663
#170726 13:02:34 server id 1  end_log_pos 71690 	Xid = 1143237
COMMIT/*!*/;
# at 71690
#170726 13:02:34 server id 1  end_log_pos 71762 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
BEGIN
/*!*/;
# at 71762
#170726 13:02:34 server id 1  end_log_pos 72528 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79250, `rob_hsfo` = 1026.3, `rob_lsfo` = 0, `rob_lsmgo` = 244.66, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 20.3, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0.2, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 0, `cargo_lsfo` = 0, `cargo_lsmgo` = 0, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13562
/*!*/;
# at 72528
#170726 13:02:34 server id 1  end_log_pos 72555 	Xid = 1143242
COMMIT/*!*/;
# at 72555
#170726 13:02:34 server id 1  end_log_pos 72627 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
BEGIN
/*!*/;
# at 72627
#170726 13:02:34 server id 1  end_log_pos 73392 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79286, `rob_hsfo` = 994, `rob_lsfo` = 0, `rob_lsmgo` = 244.46, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.7, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 9.5, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13611
/*!*/;
# at 73392
#170726 13:02:34 server id 1  end_log_pos 73419 	Xid = 1143247
COMMIT/*!*/;
# at 73419
#170726 13:02:34 server id 1  end_log_pos 73491 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
BEGIN
/*!*/;
# at 73491
#170726 13:02:34 server id 1  end_log_pos 74258 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79342, `rob_hsfo` = 967, `rob_lsfo` = 0, `rob_lsmgo` = 244.26, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.9, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 2.4, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 1.6, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13654
/*!*/;
# at 74258
#170726 13:02:34 server id 1  end_log_pos 74285 	Xid = 1143252
COMMIT/*!*/;
# at 74285
#170726 13:02:34 server id 1  end_log_pos 74357 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
BEGIN
/*!*/;
# at 74357
#170726 13:02:34 server id 1  end_log_pos 75124 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79367, `rob_hsfo` = 944.1, `rob_lsfo` = 0, `rob_lsmgo` = 244.06, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 17.6, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 1.2, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13689
/*!*/;
# at 75124
#170726 13:02:34 server id 1  end_log_pos 75151 	Xid = 1143257
COMMIT/*!*/;
# at 75151
#170726 13:02:34 server id 1  end_log_pos 75223 	Query	thread_id=5044	exec_time=1	error_code=0
SET TIMESTAMP=1501074154/*!*/;
BEGIN
/*!*/;
# at 75223
#170726 13:02:34 server id 1  end_log_pos 75992 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074154/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79426, `rob_hsfo` = 918.7, `rob_lsfo` = 0, `rob_lsmgo` = 243.86, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.8, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.1, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 1.4, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13740
/*!*/;
# at 75992
#170726 13:02:34 server id 1  end_log_pos 76019 	Xid = 1143262
COMMIT/*!*/;
# at 76019
#170726 13:02:35 server id 1  end_log_pos 76091 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 76091
#170726 13:02:35 server id 1  end_log_pos 76856 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79488, `rob_hsfo` = 893.1, `rob_lsfo` = 0, `rob_lsmgo` = 243.66, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 20, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.2, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 1.4, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13795
/*!*/;
# at 76856
#170726 13:02:35 server id 1  end_log_pos 76883 	Xid = 1143267
COMMIT/*!*/;
# at 76883
#170726 13:02:35 server id 1  end_log_pos 76955 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 76955
#170726 13:02:35 server id 1  end_log_pos 77722 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79487, `rob_hsfo` = 867.8, `rob_lsfo` = 0, `rob_lsmgo` = 243.46, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.9, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 1.3, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13794
/*!*/;
# at 77722
#170726 13:02:35 server id 1  end_log_pos 77749 	Xid = 1143272
COMMIT/*!*/;
# at 77749
#170726 13:02:35 server id 1  end_log_pos 77821 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 77821
#170726 13:02:35 server id 1  end_log_pos 78588 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79489, `rob_hsfo` = 842.1, `rob_lsfo` = 0, `rob_lsmgo` = 243.26, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 20, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.2, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 1.4, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13868
/*!*/;
# at 78588
#170726 13:02:35 server id 1  end_log_pos 78615 	Xid = 1143277
COMMIT/*!*/;
# at 78615
#170726 13:02:35 server id 1  end_log_pos 78687 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 78687
#170726 13:02:35 server id 1  end_log_pos 79454 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79490, `rob_hsfo` = 815.8, `rob_lsfo` = 0, `rob_lsmgo` = 243.06, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.9, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.3, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 2.1, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13906
/*!*/;
# at 79454
#170726 13:02:35 server id 1  end_log_pos 79481 	Xid = 1143282
COMMIT/*!*/;
# at 79481
#170726 13:02:35 server id 1  end_log_pos 79553 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 79553
#170726 13:02:35 server id 1  end_log_pos 80322 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79491, `rob_hsfo` = 788.5, `rob_lsfo` = 0, `rob_lsmgo` = 242.86, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 20.7, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.3, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 2.2, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13956
/*!*/;
# at 80322
#170726 13:02:35 server id 1  end_log_pos 80349 	Xid = 1143287
COMMIT/*!*/;
# at 80349
#170726 13:02:35 server id 1  end_log_pos 80421 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 80421
#170726 13:02:35 server id 1  end_log_pos 81190 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79492, `rob_hsfo` = 762.1, `rob_lsfo` = 0, `rob_lsmgo` = 242.66, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.8, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.3, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 2.2, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 13994
/*!*/;
# at 81190
#170726 13:02:35 server id 1  end_log_pos 81217 	Xid = 1143292
COMMIT/*!*/;
# at 81217
#170726 13:02:35 server id 1  end_log_pos 81289 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 81289
#170726 13:02:35 server id 1  end_log_pos 82058 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79493, `rob_hsfo` = 734.2, `rob_lsfo` = 0, `rob_lsmgo` = 242.46, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.9, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.1, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 3.8, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14035
/*!*/;
# at 82058
#170726 13:02:35 server id 1  end_log_pos 82085 	Xid = 1143297
COMMIT/*!*/;
# at 82085
#170726 13:02:35 server id 1  end_log_pos 82157 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 82157
#170726 13:02:35 server id 1  end_log_pos 82926 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79494, `rob_hsfo` = 708.6, `rob_lsfo` = 0, `rob_lsmgo` = 242.26, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.5, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.1, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 1.9, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14074
/*!*/;
# at 82926
#170726 13:02:35 server id 1  end_log_pos 82953 	Xid = 1143302
COMMIT/*!*/;
# at 82953
#170726 13:02:35 server id 1  end_log_pos 83025 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 83025
#170726 13:02:35 server id 1  end_log_pos 83792 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79495, `rob_hsfo` = 682.7, `rob_lsfo` = 0, `rob_lsmgo` = 242.06, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.6, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.2, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 2.1, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14116
/*!*/;
# at 83792
#170726 13:02:35 server id 1  end_log_pos 83819 	Xid = 1143325
COMMIT/*!*/;
# at 83819
#170726 13:02:35 server id 1  end_log_pos 83891 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 83891
#170726 13:02:35 server id 1  end_log_pos 84660 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79496, `rob_hsfo` = 658.5, `rob_lsfo` = 0, `rob_lsmgo` = 241.86, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 17.8, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.1, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.1, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 2.2, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14163
/*!*/;
# at 84660
#170726 13:02:35 server id 1  end_log_pos 84687 	Xid = 1143360
COMMIT/*!*/;
# at 84687
#170726 13:02:35 server id 1  end_log_pos 84759 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 84759
#170726 13:02:35 server id 1  end_log_pos 85526 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79497, `rob_hsfo` = 632.3, `rob_lsfo` = 0, `rob_lsmgo` = 241.66, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.7, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.3, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 2.2, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14242
/*!*/;
# at 85526
#170726 13:02:35 server id 1  end_log_pos 85553 	Xid = 1143401
COMMIT/*!*/;
# at 85553
#170726 13:02:35 server id 1  end_log_pos 85625 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
BEGIN
/*!*/;
# at 85625
#170726 13:02:35 server id 1  end_log_pos 86393 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074155/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79498, `rob_hsfo` = 621.2, `rob_lsfo` = 0, `rob_lsmgo` = 241.66, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 2.9, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.5, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.2, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 2.8, `cargo_lsfo` = 0, `cargo_lsmgo` = 0, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0.7, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14267
/*!*/;
# at 86393
#170726 13:02:35 server id 1  end_log_pos 86420 	Xid = 1143442
COMMIT/*!*/;
# at 86420
#170726 13:02:36 server id 1  end_log_pos 86492 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 86492
#170726 13:02:36 server id 1  end_log_pos 87256 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79499, `rob_hsfo` = 602, `rob_lsfo` = 0, `rob_lsmgo` = 241.6, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 7.7, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 4.7, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 6, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.06, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0.8, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14411
/*!*/;
# at 87256
#170726 13:02:36 server id 1  end_log_pos 87283 	Xid = 1143500
COMMIT/*!*/;
# at 87283
#170726 13:02:36 server id 1  end_log_pos 87355 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 87355
#170726 13:02:36 server id 1  end_log_pos 88121 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79500, `rob_hsfo` = 574.9, `rob_lsfo` = 0, `rob_lsmgo` = 241.4, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.8, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.4, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 2.9, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14410
/*!*/;
# at 88121
#170726 13:02:36 server id 1  end_log_pos 88148 	Xid = 1143587
COMMIT/*!*/;
# at 88148
#170726 13:02:36 server id 1  end_log_pos 88220 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 88220
#170726 13:02:36 server id 1  end_log_pos 88987 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79501, `rob_hsfo` = 562.5, `rob_lsfo` = 0, `rob_lsmgo` = 241.4, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 4.5, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.4, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.1, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 2.2, `cargo_lsfo` = 0, `cargo_lsmgo` = 0, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 1.2, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14409
/*!*/;
# at 88987
#170726 13:02:36 server id 1  end_log_pos 89014 	Xid = 1143674
COMMIT/*!*/;
# at 89014
#170726 13:02:36 server id 1  end_log_pos 89086 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 89086
#170726 13:02:36 server id 1  end_log_pos 89856 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79502, `rob_hsfo` = 537.3, `rob_lsfo` = 0, `rob_lsmgo` = 241.3, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 16.1, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3.55, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.2, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 4, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.1, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0.35, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14450
/*!*/;
# at 89856
#170726 13:02:36 server id 1  end_log_pos 89883 	Xid = 1143762
COMMIT/*!*/;
# at 89883
#170726 13:02:36 server id 1  end_log_pos 89955 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 89955
#170726 13:02:36 server id 1  end_log_pos 90721 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79503, `rob_hsfo` = 504.8, `rob_lsfo` = 0, `rob_lsmgo` = 240.7, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 19.4, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.8, `blst_lsfo` = 0, `blst_lsmgo` = 0.6, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 8.3, `cargo_lsfo` = 0, `cargo_lsmgo` = 0, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14501
/*!*/;
# at 90721
#170726 13:02:36 server id 1  end_log_pos 90748 	Xid = 1143852
COMMIT/*!*/;
# at 90748
#170726 13:02:36 server id 1  end_log_pos 90820 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 90820
#170726 13:02:36 server id 1  end_log_pos 91586 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79504, `rob_hsfo` = 476.1, `rob_lsfo` = 0, `rob_lsmgo` = 240.1, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 18.8, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.6, `blst_lsfo` = 0, `blst_lsmgo` = 0.6, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 5.3, `cargo_lsfo` = 0, `cargo_lsmgo` = 0, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14565
/*!*/;
# at 91586
#170726 13:02:36 server id 1  end_log_pos 91613 	Xid = 1143942
COMMIT/*!*/;
# at 91613
#170726 13:02:36 server id 1  end_log_pos 91685 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 91685
#170726 13:02:36 server id 1  end_log_pos 92460 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79505, `rob_hsfo` = 460.1, `rob_lsfo` = 0, `rob_lsmgo` = 239.3, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 9.1, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 2.9, `ae_lsfo` = 0, `ae_lsmgo` = 0.1, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0.8, `blst_lsfo` = 0, `blst_lsmgo` = 0.4, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 2.6, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0.6, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0.1, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14614
/*!*/;
# at 92460
#170726 13:02:36 server id 1  end_log_pos 92487 	Xid = 1144032
COMMIT/*!*/;
# at 92487
#170726 13:02:36 server id 1  end_log_pos 92559 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 92559
#170726 13:02:36 server id 1  end_log_pos 93330 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79506, `rob_hsfo` = 452, `rob_lsfo` = 0, `rob_lsmgo` = 230.1, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 5.3, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 0.6, `ae_lsfo` = 0, `ae_lsmgo` = 3.3, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0.7, `blst_lsfo` = 0, `blst_lsmgo` = 0.6, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 1.5, `cargo_lsfo` = 0, `cargo_lsmgo` = 4.4, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0.9, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14682
/*!*/;
# at 93330
#170726 13:02:36 server id 1  end_log_pos 93357 	Xid = 1144119
COMMIT/*!*/;
# at 93357
#170726 13:02:36 server id 1  end_log_pos 93429 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 93429
#170726 13:02:36 server id 1  end_log_pos 94195 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79507, `rob_hsfo` = 424.7, `rob_lsfo` = 0, `rob_lsmgo` = 229.6, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 16.4, `me_lsfo` = 0, `me_lsmgo` = 0.5, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 3, `ae_lsfo` = 0, `ae_lsmgo` = 0, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.4, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 6.5, `cargo_lsfo` = 0, `cargo_lsmgo` = 0, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14681
/*!*/;
# at 94195
#170726 13:02:36 server id 1  end_log_pos 94222 	Xid = 1144211
COMMIT/*!*/;
# at 94222
#170726 13:02:36 server id 1  end_log_pos 94294 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 94294
#170726 13:02:36 server id 1  end_log_pos 95059 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79508, `rob_hsfo` = 424.7, `rob_lsfo` = 0, `rob_lsmgo` = 214.2, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 0, `me_lsfo` = 0, `me_lsmgo` = 4.7, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 0, `ae_lsfo` = 0, `ae_lsmgo` = 3.6, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0, `blst_lsfo` = 0, `blst_lsmgo` = 1.4, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 0, `cargo_lsfo` = 0, `cargo_lsmgo` = 5, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0.7, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14724
/*!*/;
# at 95059
#170726 13:02:36 server id 1  end_log_pos 95086 	Xid = 1144302
COMMIT/*!*/;
# at 95086
#170726 13:02:36 server id 1  end_log_pos 95158 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 95158
#170726 13:02:36 server id 1  end_log_pos 95921 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79509, `rob_hsfo` = 424.7, `rob_lsfo` = 0, `rob_lsmgo` = 206.9, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 0, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 0, `ae_lsfo` = 0, `ae_lsmgo` = 3.7, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0, `blst_lsfo` = 0, `blst_lsmgo` = 0, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 0, `cargo_lsfo` = 0, `cargo_lsmgo` = 3.2, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 0.4, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14762
/*!*/;
# at 95921
#170726 13:02:36 server id 1  end_log_pos 95948 	Xid = 1144390
COMMIT/*!*/;
# at 95948
#170726 13:02:36 server id 1  end_log_pos 96020 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
BEGIN
/*!*/;
# at 96020
#170726 13:02:36 server id 1  end_log_pos 96785 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074156/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79510, `rob_hsfo` = 424.7, `rob_lsfo` = 0, `rob_lsmgo` = 198.2, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 0, `me_lsfo` = 0, `me_lsmgo` = 0, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 0, `ae_lsfo` = 0, `ae_lsmgo` = 4.3, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 0, `blst_lsfo` = 0, `blst_lsmgo` = 0.5, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 0, `cargo_lsfo` = 0, `cargo_lsmgo` = 2.7, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 1.2, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14803
/*!*/;
# at 96785
#170726 13:02:36 server id 1  end_log_pos 96812 	Xid = 1144471
COMMIT/*!*/;
# at 96812
#170726 13:02:37 server id 1  end_log_pos 96884 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074157/*!*/;
BEGIN
/*!*/;
# at 96884
#170726 13:02:37 server id 1  end_log_pos 97658 	Query	thread_id=5044	exec_time=0	error_code=0
SET TIMESTAMP=1501074157/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79511, `rob_hsfo` = 403.5, `rob_lsfo` = 0, `rob_lsmgo` = 194, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 13.1, `me_lsfo` = 0, `me_lsmgo` = 0.7, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 2.1, `ae_lsfo` = 0, `ae_lsmgo` = 1.4, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.5, `blst_lsfo` = 0, `blst_lsmgo` = 0.2, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 4.5, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.3, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 1.6, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14853
/*!*/;
# at 97658
#170726 13:02:37 server id 1  end_log_pos 97685 	Xid = 1144576
COMMIT/*!*/;
# at 97685
#170726 13:10:21 server id 1  end_log_pos 97757 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
BEGIN
/*!*/;
# at 97757
#170726 13:10:21 server id 1  end_log_pos 98801 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
UPDATE `hb_dht_head` SET `voyage_id` = 2268, `date` = '2017-07-26 00:00:00', `air_temp` = 30, `sea_temp` = 34, `wind_force` = 4, `deck_wetness` = 1, `wind_direction` = 5, `lat` = '42 12\' N', `lon` = '010 23\' E ', `vessel_speed` = 13.4, `boiler_cargo_heating_foc` = 3.2, `boiler_non_cargo_heating_foc` = 1.2, `foc_me_aux` = 4.3, `fo_rob` = 424.7, `steam_pressure_dm` = 3.5, `condensate_temp_dm` = 50, `steam_temp_dm` = 130, `next_port_id` = NULL, `eta_next_port` = '2017-07-27 00:00:00', `heating_hours` = 24, `ch_FO` = 0, `ch_MGO` = 0, `ch_LSFO` = 0, `ch_LSMGO` = 3.2, `ch_total_consumption` = 3.2, `power_FO` = 0, `power_MGO` = 0, `power_LSFO` = 0, `power_LSMGO` = 0, `power_total_consumption` = 0, `next_port_txt` = NULL, `eta_next_port_txt` = NULL, `port_next` = 'BARCELONA', `remark` = 'RE-CIRULATION OF ALTERNATE TANKS IN PROGRESS. HEATING FOR Grade 3 (3s) ,Grade 4 (1W/4W/6W) and 5 (SLP-P) CARRIED OUT.', `idl` = '0', `blank_dht` = NULL WHERE `hb_dht_head`.`id` = 79511
/*!*/;
# at 98801
#170726 13:10:21 server id 1  end_log_pos 98828 	Xid = 1153899
COMMIT/*!*/;
# at 98828
#170726 13:10:21 server id 1  end_log_pos 98900 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
BEGIN
/*!*/;
# at 98900
#170726 13:10:21 server id 1  end_log_pos 99309 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 3, `cargo_id` = 4957, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852239
/*!*/;
# at 99309
#170726 13:10:21 server id 1  end_log_pos 99336 	Xid = 1153904
COMMIT/*!*/;
# at 99336
#170726 13:10:21 server id 1  end_log_pos 99408 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
BEGIN
/*!*/;
# at 99408
#170726 13:10:21 server id 1  end_log_pos 99817 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 4, `cargo_id` = 4957, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852240
/*!*/;
# at 99817
#170726 13:10:21 server id 1  end_log_pos 99844 	Xid = 1153908
COMMIT/*!*/;
# at 99844
#170726 13:10:21 server id 1  end_log_pos 99916 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
BEGIN
/*!*/;
# at 99916
#170726 13:10:21 server id 1  end_log_pos 100325 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 9, `cargo_id` = 4957, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852245
/*!*/;
# at 100325
#170726 13:10:21 server id 1  end_log_pos 100352 	Xid = 1153912
COMMIT/*!*/;
# at 100352
#170726 13:10:21 server id 1  end_log_pos 100424 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
BEGIN
/*!*/;
# at 100424
#170726 13:10:21 server id 1  end_log_pos 100834 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 14, `cargo_id` = 4957, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852250
/*!*/;
# at 100834
#170726 13:10:21 server id 1  end_log_pos 100861 	Xid = 1153916
COMMIT/*!*/;
# at 100861
#170726 13:10:21 server id 1  end_log_pos 100933 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
BEGIN
/*!*/;
# at 100933
#170726 13:10:21 server id 1  end_log_pos 101342 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 5, `cargo_id` = 4958, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852241
/*!*/;
# at 101342
#170726 13:10:21 server id 1  end_log_pos 101369 	Xid = 1153921
COMMIT/*!*/;
# at 101369
#170726 13:10:21 server id 1  end_log_pos 101441 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
BEGIN
/*!*/;
# at 101441
#170726 13:10:21 server id 1  end_log_pos 101870 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 6, `cargo_id` = 4959, `quantity` = 2489.9, `rt_top` = 58, `rt_middle` = 0, `rt_bottom` = 58, `mn_top` = 54.9, `mn_middle` = 54.9, `mn_bottom` = 54.9, `condensate_temp` = 0, `avg_temp` = 56.14, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852242
/*!*/;
# at 101870
#170726 13:10:21 server id 1  end_log_pos 101897 	Xid = 1153926
COMMIT/*!*/;
# at 101897
#170726 13:10:21 server id 1  end_log_pos 101969 	Query	thread_id=5062	exec_time=1	error_code=0
SET TIMESTAMP=1501074621/*!*/;
BEGIN
/*!*/;
# at 101969
#170726 13:10:21 server id 1  end_log_pos 102397 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074621/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 1, `cargo_id` = 4960, `quantity` = 2481.4, `rt_top` = 57, `rt_middle` = 0, `rt_bottom` = 58, `mn_top` = 54.9, `mn_middle` = 54.7, `mn_bottom` = 51.4, `condensate_temp` = 0, `avg_temp` = 55.2, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852237
/*!*/;
# at 102397
#170726 13:10:21 server id 1  end_log_pos 102424 	Xid = 1153931
COMMIT/*!*/;
# at 102424
#170726 13:10:22 server id 1  end_log_pos 102496 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 102496
#170726 13:10:22 server id 1  end_log_pos 102925 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 2, `cargo_id` = 4960, `quantity` = 2480.4, `rt_top` = 57, `rt_middle` = 0, `rt_bottom` = 58, `mn_top` = 54.5, `mn_middle` = 54.7, `mn_bottom` = 54.6, `condensate_temp` = 0, `avg_temp` = 55.76, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852238
/*!*/;
# at 102925
#170726 13:10:22 server id 1  end_log_pos 102952 	Xid = 1153935
COMMIT/*!*/;
# at 102952
#170726 13:10:22 server id 1  end_log_pos 103024 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 103024
#170726 13:10:22 server id 1  end_log_pos 103451 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 7, `cargo_id` = 4960, `quantity` = 4019.1, `rt_top` = 56, `rt_middle` = 0, `rt_bottom` = 56, `mn_top` = 54.9, `mn_middle` = 55, `mn_bottom` = 54.9, `condensate_temp` = 0, `avg_temp` = 55.36, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852243
/*!*/;
# at 103451
#170726 13:10:22 server id 1  end_log_pos 103478 	Xid = 1153939
COMMIT/*!*/;
# at 103478
#170726 13:10:22 server id 1  end_log_pos 103550 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 103550
#170726 13:10:22 server id 1  end_log_pos 103977 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 8, `cargo_id` = 4960, `quantity` = 4008.1, `rt_top` = 58, `rt_middle` = 0, `rt_bottom` = 60, `mn_top` = 55, `mn_middle` = 54.9, `mn_bottom` = 54.9, `condensate_temp` = 0, `avg_temp` = 56.56, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852244
/*!*/;
# at 103977
#170726 13:10:22 server id 1  end_log_pos 104004 	Xid = 1153943
COMMIT/*!*/;
# at 104004
#170726 13:10:22 server id 1  end_log_pos 104076 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 104076
#170726 13:10:22 server id 1  end_log_pos 104505 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 11, `cargo_id` = 4960, `quantity` = 3535.8, `rt_top` = 59, `rt_middle` = 0, `rt_bottom` = 59, `mn_top` = 54.8, `mn_middle` = 54.9, `mn_bottom` = 54.8, `condensate_temp` = 0, `avg_temp` = 56.5, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852247
/*!*/;
# at 104505
#170726 13:10:22 server id 1  end_log_pos 104532 	Xid = 1153947
COMMIT/*!*/;
# at 104532
#170726 13:10:22 server id 1  end_log_pos 104604 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 104604
#170726 13:10:22 server id 1  end_log_pos 105031 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 12, `cargo_id` = 4960, `quantity` = 3546.5, `rt_top` = 57, `rt_middle` = 0, `rt_bottom` = 58, `mn_top` = 54.9, `mn_middle` = 55, `mn_bottom` = 51.1, `condensate_temp` = 0, `avg_temp` = 55.2, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852248
/*!*/;
# at 105031
#170726 13:10:22 server id 1  end_log_pos 105058 	Xid = 1153951
COMMIT/*!*/;
# at 105058
#170726 13:10:22 server id 1  end_log_pos 105130 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 105130
#170726 13:10:22 server id 1  end_log_pos 105559 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 13, `cargo_id` = 4961, `quantity` = 500.3, `rt_top` = 68, `rt_middle` = 0, `rt_bottom` = 69, `mn_top` = 65.2, `mn_middle` = 65.4, `mn_bottom` = 57.2, `condensate_temp` = 0, `avg_temp` = 64.96, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852249
/*!*/;
# at 105559
#170726 13:10:22 server id 1  end_log_pos 105586 	Xid = 1153956
COMMIT/*!*/;
# at 105586
#170726 13:10:22 server id 1  end_log_pos 105658 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 105658
#170726 13:10:22 server id 1  end_log_pos 106068 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 10, `cargo_id` = 4962, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852246
/*!*/;
# at 106068
#170726 13:10:22 server id 1  end_log_pos 106095 	Xid = 1153961
COMMIT/*!*/;
# at 106095
#170726 13:10:22 server id 1  end_log_pos 106167 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 106167
#170726 13:10:22 server id 1  end_log_pos 106941 	Query	thread_id=5062	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_robs` SET `dht_id` = 79511, `rob_hsfo` = 403.5, `rob_lsfo` = 0, `rob_lsmgo` = 194, `rob_mgo` = 0, `rob_mdo` = 0, `me_hsfo` = 13.1, `me_lsfo` = 0, `me_lsmgo` = 0.7, `me_mgo` = 0, `me_mdo` = 0, `ae_hsfo` = 2.1, `ae_lsfo` = 0, `ae_lsmgo` = 1.4, `ae_mgo` = 0, `ae_mdo` = 0, `tank_hsfo` = 0, `tank_lsfo` = 0, `tank_lsmgo` = 0, `tank_mgo` = 0, `tank_mdo` = 0, `blst_hsfo` = 1.5, `blst_lsfo` = 0, `blst_lsmgo` = 0.2, `blst_mgo` = 0, `blst_mdo` = 0, `cargo_hsfo` = 4.5, `cargo_lsfo` = 0, `cargo_lsmgo` = 0.3, `cargo_mgo` = 0, `cargo_mdo` = 0, `boiler_other_hsfo` = 0, `boiler_other_lsfo` = 0, `boiler_other_lsmgo` = 1.6, `boiler_other_mgo` = 0, `boiler_other_mdo` = 0 WHERE `hb_dht_robs`.`id` = 14853
/*!*/;
# at 106941
#170726 13:10:22 server id 1  end_log_pos 106968 	Xid = 1153970
COMMIT/*!*/;
# at 106968
#170726 13:10:22 server id 1  end_log_pos 107040 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 107040
#170726 13:10:22 server id 1  end_log_pos 107468 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 1, `cargo_id` = 4960, `quantity` = 2481.4, `rt_top` = 57, `rt_middle` = 0, `rt_bottom` = 58, `mn_top` = 54.9, `mn_middle` = 54.7, `mn_bottom` = 51.4, `condensate_temp` = 0, `avg_temp` = 55.2, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852237
/*!*/;
# at 107468
#170726 13:10:22 server id 1  end_log_pos 107495 	Xid = 1153993
COMMIT/*!*/;
# at 107495
#170726 13:10:22 server id 1  end_log_pos 107567 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 107567
#170726 13:10:22 server id 1  end_log_pos 107996 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 2, `cargo_id` = 4960, `quantity` = 2480.4, `rt_top` = 57, `rt_middle` = 0, `rt_bottom` = 58, `mn_top` = 54.5, `mn_middle` = 54.7, `mn_bottom` = 54.6, `condensate_temp` = 0, `avg_temp` = 55.76, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852238
/*!*/;
# at 107996
#170726 13:10:22 server id 1  end_log_pos 108023 	Xid = 1154000
COMMIT/*!*/;
# at 108023
#170726 13:10:22 server id 1  end_log_pos 108095 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 108095
#170726 13:10:22 server id 1  end_log_pos 108504 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 3, `cargo_id` = 4957, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852239
/*!*/;
# at 108504
#170726 13:10:22 server id 1  end_log_pos 108531 	Xid = 1154007
COMMIT/*!*/;
# at 108531
#170726 13:10:22 server id 1  end_log_pos 108603 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
BEGIN
/*!*/;
# at 108603
#170726 13:10:22 server id 1  end_log_pos 109012 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074622/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 4, `cargo_id` = 4957, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852240
/*!*/;
# at 109012
#170726 13:10:22 server id 1  end_log_pos 109039 	Xid = 1154014
COMMIT/*!*/;
# at 109039
#170726 13:10:23 server id 1  end_log_pos 109111 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
BEGIN
/*!*/;
# at 109111
#170726 13:10:23 server id 1  end_log_pos 109520 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 5, `cargo_id` = 4958, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852241
/*!*/;
# at 109520
#170726 13:10:23 server id 1  end_log_pos 109547 	Xid = 1154021
COMMIT/*!*/;
# at 109547
#170726 13:10:23 server id 1  end_log_pos 109619 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
BEGIN
/*!*/;
# at 109619
#170726 13:10:23 server id 1  end_log_pos 110048 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 6, `cargo_id` = 4959, `quantity` = 2489.9, `rt_top` = 58, `rt_middle` = 0, `rt_bottom` = 58, `mn_top` = 54.9, `mn_middle` = 54.9, `mn_bottom` = 54.9, `condensate_temp` = 0, `avg_temp` = 56.14, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852242
/*!*/;
# at 110048
#170726 13:10:23 server id 1  end_log_pos 110075 	Xid = 1154028
COMMIT/*!*/;
# at 110075
#170726 13:10:23 server id 1  end_log_pos 110147 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
BEGIN
/*!*/;
# at 110147
#170726 13:10:23 server id 1  end_log_pos 110574 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 7, `cargo_id` = 4960, `quantity` = 4019.1, `rt_top` = 56, `rt_middle` = 0, `rt_bottom` = 56, `mn_top` = 54.9, `mn_middle` = 55, `mn_bottom` = 54.9, `condensate_temp` = 0, `avg_temp` = 55.36, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852243
/*!*/;
# at 110574
#170726 13:10:23 server id 1  end_log_pos 110601 	Xid = 1154035
COMMIT/*!*/;
# at 110601
#170726 13:10:23 server id 1  end_log_pos 110673 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
BEGIN
/*!*/;
# at 110673
#170726 13:10:23 server id 1  end_log_pos 111100 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 8, `cargo_id` = 4960, `quantity` = 4008.1, `rt_top` = 58, `rt_middle` = 0, `rt_bottom` = 60, `mn_top` = 55, `mn_middle` = 54.9, `mn_bottom` = 54.9, `condensate_temp` = 0, `avg_temp` = 56.56, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852244
/*!*/;
# at 111100
#170726 13:10:23 server id 1  end_log_pos 111127 	Xid = 1154042
COMMIT/*!*/;
# at 111127
#170726 13:10:23 server id 1  end_log_pos 111199 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
BEGIN
/*!*/;
# at 111199
#170726 13:10:23 server id 1  end_log_pos 111608 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 9, `cargo_id` = 4957, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852245
/*!*/;
# at 111608
#170726 13:10:23 server id 1  end_log_pos 111635 	Xid = 1154049
COMMIT/*!*/;
# at 111635
#170726 13:10:23 server id 1  end_log_pos 111707 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
BEGIN
/*!*/;
# at 111707
#170726 13:10:23 server id 1  end_log_pos 112117 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 10, `cargo_id` = 4962, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852246
/*!*/;
# at 112117
#170726 13:10:23 server id 1  end_log_pos 112144 	Xid = 1154056
COMMIT/*!*/;
# at 112144
#170726 13:10:23 server id 1  end_log_pos 112216 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
BEGIN
/*!*/;
# at 112216
#170726 13:10:23 server id 1  end_log_pos 112645 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 11, `cargo_id` = 4960, `quantity` = 3535.8, `rt_top` = 59, `rt_middle` = 0, `rt_bottom` = 59, `mn_top` = 54.8, `mn_middle` = 54.9, `mn_bottom` = 54.8, `condensate_temp` = 0, `avg_temp` = 56.5, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852247
/*!*/;
# at 112645
#170726 13:10:23 server id 1  end_log_pos 112672 	Xid = 1154098
COMMIT/*!*/;
# at 112672
#170726 13:10:23 server id 1  end_log_pos 112744 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
BEGIN
/*!*/;
# at 112744
#170726 13:10:23 server id 1  end_log_pos 113171 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 12, `cargo_id` = 4960, `quantity` = 3546.5, `rt_top` = 57, `rt_middle` = 0, `rt_bottom` = 58, `mn_top` = 54.9, `mn_middle` = 55, `mn_bottom` = 51.1, `condensate_temp` = 0, `avg_temp` = 55.2, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852248
/*!*/;
# at 113171
#170726 13:10:23 server id 1  end_log_pos 113198 	Xid = 1154130
COMMIT/*!*/;
# at 113198
#170726 13:10:23 server id 1  end_log_pos 113270 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
BEGIN
/*!*/;
# at 113270
#170726 13:10:23 server id 1  end_log_pos 113699 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 13, `cargo_id` = 4961, `quantity` = 500.3, `rt_top` = 68, `rt_middle` = 0, `rt_bottom` = 69, `mn_top` = 65.2, `mn_middle` = 65.4, `mn_bottom` = 57.2, `condensate_temp` = 0, `avg_temp` = 64.96, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852249
/*!*/;
# at 113699
#170726 13:10:23 server id 1  end_log_pos 113726 	Xid = 1154137
COMMIT/*!*/;
# at 113726
#170726 13:10:23 server id 1  end_log_pos 113798 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
BEGIN
/*!*/;
# at 113798
#170726 13:10:23 server id 1  end_log_pos 114208 	Query	thread_id=5064	exec_time=0	error_code=0
SET TIMESTAMP=1501074623/*!*/;
UPDATE `hb_dht_tank_wise` SET `dht_head_id` = 79511, `tank_id` = 14, `cargo_id` = 4957, `quantity` = 0, `rt_top` = 0, `rt_middle` = 0, `rt_bottom` = 0, `mn_top` = 0, `mn_middle` = 0, `mn_bottom` = 0, `condensate_temp` = 0, `avg_temp` = 0, `remote` = 0, `manual` = 0, `raise_temp` = 0, `apportionment` = 1 WHERE `hb_dht_tank_wise`.`id` = 852250
/*!*/;
# at 114208
#170726 13:10:23 server id 1  end_log_pos 114235 	Xid = 1154144
COMMIT/*!*/;
DELIMITER ;
# End of log file
ROLLBACK /* added by mysqlbinlog */;
/*!50003 SET COMPLETION_TYPE=@OLD_COMPLETION_TYPE*/;
/*!50530 SET @@SESSION.PSEUDO_SLAVE_MODE=0*/;
