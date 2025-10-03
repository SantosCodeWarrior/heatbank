
var polyline;


var map = L.map( 'map', {
  center: [20.0, 5.0],
  minZoom: 2,  
  zoom: 2
});


var LeafIcon = L.Icon.extend({
    options: {
       iconSize:     [8, 8],
       
    }
});

var CHPIcon = new LeafIcon({
  iconUrl: '/static/js/images/marker-icon.png',
  //shadowUrl: '/static/js/images/marker-shadow.png'
})

var DHTIcon = new LeafIcon({
  iconUrl: '/static/js/images/marker-xxl.png',  
  //shadowUrl: '/static/js/images/marker-shadow.png'    
})

var osm = L.tileLayer('http://{s}.tile.osm.org/{z}/{x}/{y}.png', {
  maxZoom: 19,
  attribution: '',
  fullscreenControl: true,
}).addTo(map);

var latlngs =[];
var dht_lat_lng = [];
var zoom = 2;
var curr_url = window.location.href
var voy_id   = parseURLParams(curr_url)['voy_id'];

$.ajax({
    url         :'/hb/using_weather_route',
    type        :'GET',
    dataType    :'json',
    data        :
    {
      'voy_id' : JSON.stringify(voy_id),
    },
    success:function(obj)
    {  
      //console.log(obj['dht_conversion']);
      for(var i=0;i<obj['lat_long_arr'].length;i++){
        latlngs.push([obj['lat_long_arr'][i]['lat'], obj['lat_long_arr'][i]['lon']]);
       // var polyline = L.polyline(latlngs, {color: 'blue'}).addTo(map);
        
        //map.setView([obj['lat_long_arr'][i]['lat'], obj['lat_long_arr'][i]['lon']], zoom);
        map.on('zoomend',function(e){
          var map = e.target,
          bounds = map.getBounds();
          // here i get southwest & northeast data how to get lat & lng & zoom level 
         console.log(bounds); 
      })
      L.marker([obj['lat_long_arr'][i]['lat'], obj['lat_long_arr'][i]['lon']],{icon : CHPIcon}).addTo(map);

      }



      for(var t=0;t<obj['dht_conversion'].length;t++){
        dht_lat_lng.push([obj['dht_conversion'][t]['dht_lat'], obj['dht_conversion'][t]['dht_lon']]);
        //var polylines = L.polyline(dht_lat_lng, {color: '#b09800'}).addTo(map);       
        
        //map.setView([obj['lat_long_arr'][t]['lat'], obj['lat_long_arr'][t]['lon']], zoom);
        map.on('zoomend',function(e){
          var map = e.target,
          bounds = map.getBounds();
          // here i get southwest & northeast data how to get lat & lng & zoom level 
         console.log(bounds); 
      })
      L.marker([obj['dht_conversion'][t]['dht_lat'], obj['dht_conversion'][t]['dht_lon']],{icon: DHTIcon}).addTo(map).bindPopup("<a href='/hb/view_dht/?dht_id="+obj['dht_conversion'][t]['dhtid']+"' target='_blank'>"+obj['dht_conversion'][t]['dht_date']+"</a>");
       
      }
    },
    error:function(err)
    {

    }
  });


var myStyle =
{
    fillColor: '#1c9099',
    color: 'white',
    weight: 3
};


function parseURLParams(url) {
    var queryStart = url.indexOf("?") + 1,
        queryEnd   = url.indexOf("#") + 1 || url.length + 1,
        query = url.slice(queryStart, queryEnd - 1),
        pairs = query.replace(/\+/g, " ").split("&"),
        parms = {}, i, n, v, nv;

    if (query === url || query === "") {
      return;
    }

    for (i = 0; i < pairs.length; i++) {
        nv = pairs[i].split("=");
        n = decodeURIComponent(nv[0]);
        v = decodeURIComponent(nv[1]);
        if (!parms.hasOwnProperty(n)) {
            parms[n] = [];
        }
        parms[n].push(nv.length === 2 ? v : null);
    }
    return parms;
}
