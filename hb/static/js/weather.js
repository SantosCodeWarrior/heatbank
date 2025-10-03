
const id          = 'leaflet_map_canvas';
const element     = document.getElementById(id);
const MyLayer     = L.CanvasLayer.extend({render: () => {}});
const layer       = new MyLayer();
var map;
var vessel_name   = [];
var markers_array = [];
var highlight     = null;
var markers       = null;
var ds            = {};




function initialise_map(markers){


var myIcon = L.icon({
    iconUrl:'/static/js/images/cargo_ship_24.png',
    iconRetinaUrl:'/static/js/images/cargo_ship_48.png',
    className:'leaflet-clickable',
    iconSize: [10, 23],
    iconAnchor: [9, 21],
    popupAnchor: [0, -14],    
});


var map = L.map( 'map', {
  center: [20.0, 5.0],
  minZoom: 2,
  zoom: 2
});





L.tileLayer('https://api.mapbox.com/styles/v1/paarthneekhara/{id}/tiles/256/{z}/{x}/{y}?access_token={accessToken}',{
  id: 'cipsnhjbs002mb9m983tlmq77',
  accessToken: 'pk.eyJ1IjoicGFhcnRobmVla2hhcmEiLCJhIjoiY2lwc25ncXE4MDQyMGhjbnJzMWp6NWFyeCJ9.zdWGAbl2V53onQmmdElkqQ'
}).addTo(map);

var vessel_search = 0;

for (var i=0;i<markers.length;i++) 
  {    
    var d1          = new Date(markers[i]['current_data']['timestamp']* 1000);
    var date_format = d1.toUTCString();
    //console.log(markers[i]['ship_name']);
    ve_marker       = L.marker([markers[i]['current_data']['lat'],markers[i]['current_data']['lng']],{icon: myIcon, rotationAngle: markers[i]['current_data']['course'], highlight: "permanent"}).bindLabel(markers[i]['ship_name'],{ noHide: true ,  className: "my-label"}).addTo(map).on('click',click_event);
    get_vessel_name(markers[i]['ship_name'],markers[i]['current_data']['lat'],markers[i]['current_data']['lng'],markers[i]['imo_no'],markers[i]['mmsi'],markers[i]['ship_date'],markers[i]['call_sign'],markers[i]['actual_foc'],markers[i]['projected_foc'],markers[i]['voy_no'],markers[i]['current_data']['course'],markers[i]['current_data']['speed'],markers[i]['url'],markers[i]['load_port'],markers[i]['disch_port']);
    markers_array.push(ve_marker)
  }
  
  function click_event(e){
    vessel_index =markers_array.indexOf(e.target)
    append_data_to_div(vessel_index,markers);
  }


  // function get_vessel_name(vess,lat,lng,imo,mmsi,date_format,call_sign,act,proj,voyage_no,course,speed,url,load,disch){
  // $("#search_vessel").keyup(function(event) {
  // if (event.keyCode === 13) {
  //     var vessel_name = $('#search_vessel').val();
  //     if(vessel_name==vess){
  //       map.panTo([lat,lng])        
  //       map.setZoom(12);
  //       L.circle([lat,lng],1449, {
  //         color : 'green',
  //         fillColor: '#ADFF2F',
  //         fillOpacity: 0.3,
  //         className: 'blinking',
  //         weight: 1
  //       }).addTo(map);
  //       get_lat_lon(vessel_name,imo,mmsi,date_format,call_sign,act,proj,lat,lng,voyage_no,course,speed,url,load,disch);
  //     }
  //   }
  // });

          
  // $('#search_vessel').each(function(i,el) {
  //         var that = $(el);
  //         that.autocomplete({
  //         select: function(event,ui){
  //         var vessel_search = ui.item.label;
  //         $.ajax({
  //           url      : "/hb/using_weather_route/",
  //           type     : 'GET',
  //           dataType : 'JSON',
  //           data :
  //           {
              
  //           },
  //           success:function(obj){

  //             //get_lat_lon(obj[0]['ship_name'],obj[0]['imo_no'],obj[0]['mmsi'],obj[0]['ship_date'],obj[0]['call_sign'],obj[0]['actual_foc'],obj[0]['projected_foc'],obj[0]['current_data']['lat'],obj[0]['current_data']['lng'],obj[0]['voy_no'],obj[0]['course'],obj[0]['speed'],obj[0]['url'],obj[0]['load_port'],obj[0]['disch_port']);
  //             map.setZoom(12);              
  //             map.panTo([obj[0]['current_data']['lat'],obj[0]['current_data']['lng']])                                 
  //             L.circle([obj[0]['current_data']['lat'],obj[0]['current_data']['lng']],1440, {
  //               color : 'green',
  //               fillColor: '#ADFF2F',
  //               fillOpacity: 0.3,
  //               className: 'blinking',
  //               weight: 1
  //             }).addTo(map);              
  //           },
  //           error:function(err){

  //           }
  //         });
  //       }
  //     });       
  //   }); 
 // }
//}



//     var baseLayers = {
//        "Satellite": Esri_WorldImagery,
//        "Grey Canvas": Esri_DarkGreyCanvas
//     };

//     var map = L.map('map', {
//         layers: [ Esri_WorldImagery ]
//     });

//     var layerControl = L.control.layers(baseLayers);
//     layerControl.addTo(map);
//     map.setView([50.00, 14.44], 3);

//     return {
//         map: map,
//         layerControl: layerControl
//     };
// }

// // demo map
// var mapStuff = initialise_map();
// var map = mapStuff.map;
// var layerControl = mapStuff.layerControl;
// var handleError = function(err){
//     console.log('handleError...');
//     console.log(err);
// };

// // wind-js-leaflet
// var windJSLeaflet = new WindJSLeaflet.init({
//   localMode: true,
//   map: map,
//   layerControl: layerControl,
//   useNearest: false,
//     timeISO: null,
//     nearestDaysLimit: 7,
//     displayValues: true,
//     displayOptions: {
//         displayPosition: 'bottomleft',
//         displayEmptyString: 'No wind data'
//     },
//     overlayName: 'wind',
//     pingUrl: 'http://144.6.233.100:7000/alive/',
//     latestUrl: 'http://144.6.233.100:7000/latest/',
//     nearestUrl: 'http://144.6.233.100:7000/nearest/',
//     errorCallback: handleError
// });




// function append_data_to_div(vessel_index,markers){
//   data  = markers[vessel_index];
//   $('#draggable').css('display','');
//   $('#vessel_name').html(data['ship_name']);
//   $('#imo_number').html(data['imo_no']);
//   $('#mmsi').html(data['mmsi']);
//   $('#call_sign').html(data['call_sign']);
//   $('#date_time').html(data['ship_date']);
//   $('#voyage_no').html(data['voy_no']);
//   $('#position').html(data['position']);
//   $('#speed').html(data['speed']);
//   $('#course').html(data['course']);
//   $('#act_foc').html(data['actual_foc']);
//   $('#proj_foc').html(data['projected_foc']);
//   $('#loading_port').html(data['load_port']);
//   $('#discharging_port').html(data['disch_port']);
//   $('#view_hla_details').attr('href',data['url']);
//   $('#view_hla_details').attr('target','_blank');
//   $('#remarks').html('No Route available');
// }


// function get_lat_lon(vessel_name,imo,mmsi,date_format,call_sign,act,proj,lat,lng,voyage_no,course,speed,url,load,disch,lat_dt,lng_dt){

//   var pos = [];
//   $('#draggable').css('display','');
//   if(lng<0){
//     tag = 'W';
//   }else{
//     tag = 'E';
//   }
//   if(lat<0){
//     tagx = 'S';
//   }else{
//     tagx = 'N';
//   }

// }

      
//   pos = [Math.abs(lat).toFixed(2)+' '+(tagx)+','+(Math.abs(lng)).toFixed(2)+ ' '+(tag)];
//   $('#vessel_name').html(vessel_name);
//   $('#imo_number').html(imo);
//   $('#mmsi').html(mmsi);
//   $('#date_time').html(date_format);
//   $('#call_sign').html(call_sign);  
//   $('#act_foc').html(act);
//   $('#proj_foc').html(proj);
//   $('#position').html(pos);
//   $('#speed').html(speed);
//   $('#course').html(course);
//   $('#voyage_no').html(voyage_no);
//   $('#loading_port').html(load);
//   $('#discharging_port').html(disch);
//   $('#view_hla_details').attr('href',url);
//   $('#view_hla_details').attr('target','_blank');
// }