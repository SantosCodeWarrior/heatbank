var map_simple = L.map( 'map_simple', {
    center: [20.0, 5.0],
    minZoom: 2,
    zoom: 2
});

var map_with_markers = L.map( 'map_with_markers', {
    center: [20.0, 5.0],
    minZoom: 2,
    zoom: 2
});

var map_with_icons = L.map( 'map_with_icons', {
    center: [20.0, 5.0],
    minZoom: 2,
    zoom: 2
});

function add_tileLayer( map )
{
   L.tileLayer('https://api.mapbox.com/styles/v1/paarthneekhara/{id}/tiles/256/{z}/{x}/{y}?access_token={accessToken}', {
    attribution: 'Powered by <a href="http://bwesglobal.com" target="_blank">BlueWater</a>',
    subdomains: ['a','b','c'],
    id: 'cipsnhjbs002mb9m983tlmq77',
    accessToken: 'pk.eyJ1IjoicGFhcnRobmVla2hhcmEiLCJhIjoiY2lwc25ncXE4MDQyMGhjbnJzMWp6NWFyeCJ9.zdWGAbl2V53onQmmdElkqQ'
}).addTo( map );
}

add_tileLayer( map_simple );
add_tileLayer( map_with_markers );
add_tileLayer( map_with_icons );

var myURL = jQuery( 'script[src$="leaf-demo.js"]' ).attr( 'src' ).replace( 'leaf-demo.js', '' );

var myIcon = L.icon({
    iconUrl: myURL + 'images/pin24.png',
    iconRetinaUrl: myURL + 'images/pin48.png',
    iconSize: [29, 24],
    iconAnchor: [9, 21],
    popupAnchor: [0, -14]
});

for ( var i=0; i < markers.length; ++i ) 
{
   var popup_text = '<a href="' + markers[i].url + '" target="_blank">' + markers[i].name + '</a>';
   
   L.marker( [markers[i].lat, markers[i].lng] )
      .bindPopup( popup_text )
      .addTo( map_with_markers );
   
   L.marker( [markers[i].lat, markers[i].lng], {icon: myIcon} )
      .bindPopup( popup_text )
      .addTo( map_with_icons );
}
