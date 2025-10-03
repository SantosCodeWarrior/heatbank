import json
import numpy as np
import networkx as nx
import math
import os

def get_nearest_nodes(lp, dp, lat, lon):
	#print "LP ", lp
	#print "DP ", dp
	lp_node = None
	dp_node = None
	min_lp = 10000000
	min_dp = 10000000
	for i in range(0, 4471):
		if(lat[i] != -1000 and lon[i] != -1000):
			if(lat[i]<3 and lat[i]>-3):
				if(lon[i] > 98 and lon[i] < 103):
					print "LAT LON", lat[i], lon[i]
			rms_dist_lp = calc_rms(lp, [lat[i], lon[i]])
			if(rms_dist_lp < min_lp):
				# print lat[i]
				min_lp = rms_dist_lp
				lp_node = i

			rms_dist_dp = calc_rms(dp, [lat[i], lon[i]])
			if(rms_dist_dp < min_dp):
				min_dp = rms_dist_dp
				dp_node = i
	return lp_node, dp_node

def calc_rms(p1, p2):
	p1[1] = (p1[1] + 360)%360
	p2[1] = (p2[1] + 360)%360
	lat2 = (p1[0] - p2[0]) * (p1[0] - p2[0])
	lon2 = (p1[1] - p2[1]) * (p1[1] - p2[1])
	return lat2 + lon2

def find_index(s, d, adj_list):
	c = 0
	for i in adj_list[s]:
		if i == d:
			return c
		c += 1
	return -1


# ------------------------- MAIN PROGRAM ---------------------------------------
def make_route(lp, dp):
	json_data = None
	my_dir = os.path.dirname(__file__)
	json_file = os.path.join(my_dir, 'formattedJSON.json')
	with open(json_file) as json_file:
	    json_data = json.load(json_file,  strict=False)

	lat = (json.loads(json_data['lat']))
	lon = (json.loads(json_data['lon']))

	new_indexes = (json.loads(json_data['new_indexes']))
	old_indexes = (json.loads(json_data['old_indexes']))

	adj_list = []
	for i in xrange(0, 4471):
		adj_list.append([])

	adj_path_list = []
	for i in xrange(0, 4471):
		adj_path_list.append([])

	float_dist_array = np.zeros((4471, 4471))

	edge_data = json.loads(json_data['complete_route_data'])

	for edge in edge_data:
		f = int(edge['from_node'])
		t = int(edge['to_node'])
		distance =  float(edge['distance'])

		float_dist_array[f][t] = distance
		float_dist_array[t][f] = distance

		c_s = edge['coordinate_string']

		if find_index(f, t, adj_list) < 0:
			adj_list[f].append(t)
			adj_path_list[f].append(c_s)

		if find_index(t, f, adj_list) < 0:
			adj_list[t].append(f)
			adj_path_list[t].append(c_s[::-1])



	# print "total length: ", len(complete_route_data)

	G = nx.from_numpy_matrix(float_dist_array, create_using=nx.DiGraph())
	lp_node, dp_node = get_nearest_nodes(lp, dp, lat, lon)
	#print lp_node
	#print dp_node
	#print lat[lp_node], lon[lp_node]
	#print lat[dp_node], lon[dp_node]

	final_route = (nx.dijkstra_path(G, lp_node, dp_node))
	way_pts = []
	f = open('out.txt', 'w')
	for i in range(0, len(final_route) - 1):
		index_np = find_index(final_route[i], final_route[i+1], adj_list)
		if index_np > 0:
			print index_np
			for j in range(0, len(adj_path_list[final_route[i]][index_np]) -1):
				ll = adj_path_list[final_route[i]][index_np][j].split(",")
				way_pts.append({'lat' : float(ll[1]), 'lon' : float(ll[0])})
				f.write(str(ll[1]) +" "+ str(ll[0])+"\n")
				print old_indexes[final_route[i]],old_indexes[final_route[i+1]]
				print str(ll[1]),str(ll[0])
		else:
			print "error"
			way_pts.append({'lat' : lat[final_route[i]], 'lon' : lon[final_route[i]] })
			f.write(str(lat[final_route[i]]) + " " + str(lon[final_route[i]]) + "\n")
	i = len(final_route) - 1
	way_pts.append({'lat' : lat[final_route[i]], 'lon' : lon[final_route[i]] })
	f.write(str(lat[final_route[i]]) + " " + str(lon[final_route[i]]) + "\n")
	f.close()
	return way_pts

# print make_route([1.3, 103.8], [51.2, 4.5])
