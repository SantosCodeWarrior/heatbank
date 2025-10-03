var selected_weather_field = "wind";
var selected_date;
var windMap;
var map;
var complete_reload_required = true;

function initialise_map(lat,lon){
    const id = 'leaflet_map_canvas';
    const element = document.getElementById(id);
    map = L.map(id).setView([lat, lon], 4);
    map.options.minZoom = 2;
    map.options.maxZoom = 6;
    L.tileLayer('https://api.mapbox.com/styles/v1/paarthneekhara/{id}/tiles/256/{z}/{x}/{y}?access_token={accessToken}', {
      attribution: 'Map data © <a href="http://openstreetmap.org">OpenStreetMap</a> contributors, <a href="http://creativecommons.org/licenses/by-sa/2.0/">CC-BY-SA</a>, Imagery © <a href="http://mapbox.com">Mapbox</a>',
      maxZoom: 18,
      id: 'cipsnhjbs002mb9m983tlmq77',
      accessToken: 'pk.eyJ1IjoicGFhcnRobmVla2hhcmEiLCJhIjoiY2lwc25ncXE4MDQyMGhjbnJzMWp6NWFyeCJ9.zdWGAbl2V53onQmmdElkqQ'
    }).addTo(map);

    // const MyLayer = L.CanvasLayer.extend({render: () => {}});
    // const layer = new MyLayer();
    // layer.addTo(map);
    // windMap = new WindMap({
    //   canvas: layer.getCanvas(),
    //   extent: () => {
    //     const bounds = map.getBounds();
    //     return {
    //       width: element.clientWidth,
    //       height: element.clientHeight,
    //       latlng:[
    //         [bounds._southWest.lng, bounds._southWest.lat],
    //         [bounds._northEast.lng, bounds._northEast.lat]
    //       ]
    //     };
    //   }
    // });
    //['bounds_changed', 'movestart', 'move'].forEach(listener => {
      //map.on(listener, windMap.update.bind(windMap));
    //});
  draw_route();
  CaptureDailyWeather();

}

//THIS FUNCTION DRAWS ROUTE ON MAP - CURRENTLY DISABLED

function draw_route(){
    var leaflet_route = [];
    StartingLat  = document.getElementById('Lat0');
    StartingLon  = document.getElementById('Lon0');
    NumberOfCols = document.getElementById('TableCHPDetailsAmbient').rows[0].cells.length;
    if(StartingLat=='' || StartingLon=='')
    {
      window.alert('Route data not entered');
      return;
    }
    lat_1=parseFloat(StartingLat.innerHTML);
    lon_1=parseFloat(StartingLon.innerHTML);
    if(isNaN(lat_1)||isNaN(lon_1)){
      window.alert('Starting Long,Lat not valid');
      return;
    }
    map.panTo(new L.LatLng(lat_1, lon_1));
    for(var i = 0; i < NumberOfCols-2; i++){
         if(isNaN(lat)||isNaN(lon))
        {
          //window.alert('Starting Long,Lat not valid');
          return;
        }
        var lat = parseFloat(document.getElementById('Lat'+i).innerHTML);
        var lon = parseFloat(document.getElementById('Lon'+i).innerHTML);

        if(lon<0 || lon > 180.0)
        {
          //lon = CheckLongitude(lon);
          leaflet_route.push(new L.LatLng(lat, lon,true));
        }
        else
        {
          leaflet_route.push(new L.LatLng(lat, lon, true));
        }

    }
    j = NumberOfCols-2;
    var lat = parseFloat(document.getElementById('Lat'+j).innerHTML);
    var lon = parseFloat(document.getElementById('Lon'+j).innerHTML);

    if(lon<-0 || lon > 180.0)
    {
      //lon = CheckLongitude(lon);
      leaflet_route.push(new L.LatLng(lat, lon,true));
    }
    else
    {
      leaflet_route.push(new L.LatLng(lat, lon, true));
    }

    leaflet_polyLine = new L.Polyline(leaflet_route, {
      color: 'black',
      weight: 3,
      opacity: 1,
      smoothFactor: 1
  });
}


$(document).on('click','.date_get',function(e){
    e.preventDefault();
    var colIndex   = parseInt($(this).parent().children().index($(this)));
    selected_date  = this.innerHTML;
    airtemp        = document.getElementById("TableCHPDetailsAmbient").rows[2].cells[colIndex].innerHTML;
    swtemp         = document.getElementById("TableCHPDetailsAmbient").rows[3].cells[colIndex].innerHTML;
    wind_force     = document.getElementById("TableCHPDetailsAmbient").rows[4].cells[colIndex].innerHTML;
    wind_direction = document.getElementById("TableCHPDetailsAmbient").rows[5].cells[colIndex].innerHTML;
    position       = this.id.split(',');
    position[1]    = parseFloat(position[1])
    var myIcon = L.Icon.extend({
        iconUrl: '/static/champ_static/img/marker-icon-red.png',
        iconSize: new L.Point(32,37),
        shadowSize: new L.Point(51,37),
        iconAnchor: new L.Point(16,35),
        popupAnchor: new L.Point(0,0),
    });
    if(position[1]< 0 || position[1] > 180.0)
    {
     // position[1]=CheckLongitude(position[1]);
    }

    if(typeof(marker)==='undefined')
    {
      marker = L.marker(position).addTo(map).bindPopup("<h4>"+selected_date+"</h4><p>Air Temp: <b>"+airtemp+"&#8451</b></p><p>Sea Water Temp: <b>"+swtemp+"&#8451</b></p><p>Wind Force: <b>"+wind_force+" Bft.</b></p><p>Wind Dir(Rel): <b>"+wind_direction+"</b></p>");
      //marker.openPopup();
      //$(".selected").attr( "src","/static/champ_static/img/marker-icon-red.png" );
      //$(marker._icon).addClass('selected')
     // $(".selected").trigger( "click" );
      //$(marker._icon).css('margin-left','-16');
      //$(marker._icon).css('margin-top','-35');
      marker.openPopup();
      $(marker._icon).addClass('selected')
      $(".selected").attr( "src","/static/champ_static/img/marker-icon-red.png" );
      $(marker._icon).css('margin-left','-16');
      $(marker._icon).css('margin-top','-35');
    }
    else
    {
      if(position[1]<0 || position[1] > 180.0)
      {
       // position[1]=CheckLongitude(position[1]);
      }
      latlng = new L.LatLng(position[0],position[1])
      marker.setLatLng(latlng);
      $(".selected").attr( "src","/static/champ_static/img/marker-icon-red.png" );
      $(marker._icon).addClass('selected');
      marker.bindPopup("<h4>"+selected_date+"</h4><p>Air Temp: <b>"+airtemp+"&#8451</b></p><p>Sea Water Temp: <b>"+swtemp+"&#8451</b></p><p>Wind Force: <b>"+wind_force+" Bft.</b></p><p>Wind Dir(Rel): <b>"+wind_direction+"</b></p>");
      marker.openPopup();
      $(marker._icon).css('margin-left','-16');
      $(marker._icon).css('margin-top','-35');
   }
});

function CaptureDailyWeather()
{
  var AllLatitudes   = [];
  var AllLongitudes  = [];
  var jAllLatitudes  = [];
  var jAllLongitudes = [];
  var StartingLat    = document.getElementById('Lat0').innerHTML;
  var StartingLon    = document.getElementById('Lon0').innerHTML;
  jAllLatitudes[0]   = StartingLat;
  jAllLongitudes[0]  = StartingLon;
  if(isNaN(StartingLat)||isNaN(StartingLon))
  {
    window.alert('Starting Long,Lat not valid');
    return;
  }
  if(StartingLon<0 || StartingLon > 180.0)
  {
    //StartingLon=CheckLongitude(StartingLon);
  }
  AllLatitudes[0]  = StartingLat;
  AllLongitudes[0] = StartingLon;
  SLon2 = 0;
  NumberOfCols = document.getElementById('TableCHPDetailsAmbient').rows[0].cells.length;
  for(var i=1;i<=NumberOfCols-2;i++)
  {
   if(i<NumberOfCols-2)
   {
    var SLat = document.getElementById('Lat'+i).innerHTML;
    var SLon = document.getElementById('Lon'+i).innerHTML;
    jAllLatitudes[i]  = SLat;
    jAllLongitudes[i] = SLon;
    if(isNaN(SLat)||isNaN(SLon))
    {
      window.alert('Starting Long,Lat not valid');
      return;
    }
    else
    {
      SLat = parseFloat(document.getElementById('Lat'+i).innerHTML).toFixed(2);
      SLon = parseFloat(document.getElementById('Lon'+i).innerHTML).toFixed(2);
    }
    if(SLon<0 || SLon > 180.0)
    {
      //SLon = CheckLongitude(SLon);
    }
    AllLatitudes[i]  = SLat;
    AllLongitudes[i] = SLon;
 }
else
{
  if(i==NumberOfCols-2)
  {
    SLat = document.getElementById('Lat'+i).innerHTML;
    SLon = document.getElementById('Lon'+i).innerHTML;
    jAllLatitudes[i]=SLat;
    jAllLongitudes[i]=SLon;
    if(isNaN(SLat)||isNaN(SLon))
    {
      window.alert('Starting Long,Lat not valid');
      return;
    }
    else {
      SLat = parseFloat(document.getElementById('Lat'+i).innerHTML).toFixed(2);
      SLon = parseFloat(document.getElementById('Lon'+i).innerHTML).toFixed(2);
    }
    if(SLon<0 || SLon > 180.0)
    {
      //SLon=CheckLongitude(SLon);
    }
      AllLatitudes[i]=SLat;
      AllLongitudes[i]=SLon;
    }54
  }
}
      var c = 0
      var marker2={};
      for(var j=0;j<NumberOfCols-2;j++)
      {
        var d1 = parseFloat(AllLatitudes[j]);
        var d2 = parseFloat(AllLongitudes[j]);
        var j1 = jAllLatitudes[j];
        var j2 = jAllLongitudes[j];
        var myIcon = L.icon({
        iconUrl: '/static/champ_static/img/marker-icon-green.png',
        iconSize: new L.Point(25,41),
        shadowSize: new L.Point(51,37),
        iconAnchor: new L.Point(16,35),
        popupAnchor: new L.Point(0,0)
       });
       marker2 = L.marker([d1, d2], {icon: myIcon}).addTo(map);
       ll = j1+','+j2;
       $(marker2._icon).addClass(ll)
      c++;
    }
  }

function CheckLongitude(SLon)
{
var Result=0;
  if(SLon<0 || SLon > 180.0)
  {

      SLon2=360 + parseFloat(SLon);
      SLon2 = SLon2 % 360;

      if(SLon2  >= 270)
      {
          SLon2 = -(360 - SLon2);
          Result = SLon2 +360;
      }
      else {
        Result = SLon2;
      }
}
  return Result;
}





$(document).on('click','.leaflet-clickable',function(e){
  e.preventDefault();
  var innerddate;
  var ddate;
  var dateId;
  var at;
  var st;
  var wf;
  var wd;
  var myClass  = $(this).attr("class");

  position     = myClass.split(',');
  var d1       = position[0];
  var d2       = position[1];
  var s        = (d1+","+d2).trim();
  var a        = s.replace('leaflet-marker-icon leaflet-zoom-animated leaflet-clickable','');
  var b        = a.trim();
  var MyTable  = document.getElementById('TableCHPDetailsAmbient');
  NumberOfCols = MyTable.rows[0].cells.length;
  var table    = $('#TableCHPDetailsAmbient').DataTable();
  var y;
  i=0;
  j=1;
    for(j = 1; j < NumberOfCols; j++)
    {
      var refTab = document.getElementById("TableCHPDetailsAmbient")
      row        = refTab.rows[i];
      col        = row.cells[j];
      var mID    = col.getAttribute('id').trim();
      var cID    = mID.trim();
      if(String(b)==String(cID))
      {
        var rowddate      = refTab.rows[0];
        var colddate      = rowddate.cells[j];
        innerddate        = colddate.innerHTML;
        var strInputCode  = innerddate;
        strInputCode = strInputCode.replace(/&(lt|gt);/g, function (strMatch, p1)
        {
          return (p1 == "lt")? "<" : ">";
        });
        var strTagStrippedText = strInputCode.replace(/<\/?[^>]+(>|$)/g, "");
        var rowat = refTab.rows[2];
        var colat = rowat.cells[j];
        var rowst = refTab.rows[3];
        var colst = rowst.cells[j];
        var rowwf = refTab.rows[4];
        var colwf = rowwf.cells[j];
        var rowwd = refTab.rows[5];
        var colwd = rowwd.cells[j];
        ddate     = strTagStrippedText;
        at        = colat.innerHTML;
        st        = colst.innerHTML;
        wf        = colwf.innerHTML;
        wd        = colwd.innerHTML;
    }
    else{

    }
  }



  var position = b.split(',');
  position[1]  = parseFloat(position[1])
  if(position[1]<0 || position[1] > 180.0)
  {
   // position[1]=CheckLongitude(position[1]);
  }


  if(typeof(marker)==='undefined')
  {
    marker = L.marker([position[0], position[1]]).addTo(map).bindPopup("<h4>"+ddate+"</h4><p>Air Temp: <b>"+at+"&#8451</b></p><p>Sea Water Temp: <b>"+st+"&#8451</b></p><p>Wind Force: <b>"+wf+" Bft.</b></p><p>Wind Dir(Rel): <b>"+wd+"</b></p>");
    marker.openPopup();
    $(marker._icon).addClass('selected1')
    $(".selected1").attr( "src","/static/champ_static/img/marker-icon-red.png" );
  }
  else
  {
    marker.closePopup();
    position    = b.split(',');
    position[1] = parseFloat(position[1])
    if(position[1]<0 || position[1] > 180.0)
    {
      //position[1] = CheckLongitude(position[1]);
    }
    latlng = new L.LatLng(position[0],position[1])
    marker.setLatLng(latlng);
    $(".selected1").attr( "src","/static/champ_static/img/marker-icon-red.png" );
    $(marker._icon).addClass('selected1');
    $(marker._icon).css('margin-left','-16');
    $(marker._icon).css('margin-top','-35');
    marker.bindPopup("<h4>"+ddate+"</h4><p>Air Temp: <b>"+at+"&#8451</b></p><p>Sea Water Temp: <b>"+st+"&#8451</b></p><p>Wind Force: <b>"+wf+" Bft.</b></p><p>Wind Dir(Rel): <b>"+wd+"</b></p>");
    marker.openPopup();
   }
});

