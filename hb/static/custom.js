// JavaScript Document

$(function(){	  
	$("#export_excel_button_asr").click(function () {
		$("#view_asr_table").btechco_excelexport({
			containerid: "view_asr_table",
			datatype: $datatype.Table
		});
	});

	$("#export_excel_button").click(function () {
		$("#view_asr_table").btechco_excelexport({
			containerid: "view_asr_table",
			datatype: $datatype.Table
		});
	});
});