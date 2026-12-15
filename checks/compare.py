import json,sys,datetime as dt
from zoneinfo import ZoneInfo
rows=json.load(sys.stdin)
bad=[]
for z,s,h,times in rows:
    zone=ZoneInfo(["America/New_York","Europe/London","Asia/Kolkata","Asia/Tokyo"][z])
    for offset,got in zip([-1,0,1,2],times):
        local=dt.datetime(2026,[3,10,11][s],[7,24,1][s],h,tzinfo=zone)+dt.timedelta(days=offset)
        utc=local.astimezone(dt.timezone.utc)
        want=[utc.strftime('%H:%M'),{0:'',-1:' · previous day',1:' · next day'}[(utc.date()-local.date()).days]]
        if got!=want: bad.append((str(local),got,want))
print('cases',len(rows)*4,'errors',len(bad),bad[:3])
assert len(rows)==204
if bad: sys.exit(1)
