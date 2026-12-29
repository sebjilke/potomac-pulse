import json,sys,urllib.request
site,out=sys.argv[1],sys.argv[2]
url=f"https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&monitoring_location_id=USGS-{site}&parameter_code=00060&time=2026-11-01T00:00:00Z/2026-12-26T00:00:00Z&limit=10000&properties=time,value"
rows=[]
while url:
    d=json.load(urllib.request.urlopen(url,timeout=60))
    rows+=[(f['properties']['time'],f['properties']['value']) for f in d['features']]
    url=next((l['href'] for l in d['links'] if l['rel']=='next'),None)
json.dump(sorted(rows),open(out,'w')); print(site,len(rows),rows and min(rows)[0],rows and max(rows)[0])
