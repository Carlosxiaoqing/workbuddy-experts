DEMO={'tasks':[{'id':'TASK01','title':'周五前核实送货清单','date':'2027-01-08','confirmed':True},{'id':'TASK02','title':'复核供应商报价','date':'','confirmed':False}]}

def ical(s):
    chunks=[];line=''
    for char in s:
        if len((line+char).encode())>75:chunks.append(line);line=' '
        line+=char
    chunks.append(line)
    return '\r\n'.join(chunks)

def run(o):
    events=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Personal tasks//Calendar export//ZH','CALSCALE:GREGORIAN']
    holds=[['编号','任务','日期','暂缓原因']];seen=set();created=0
    now=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    for row in items(o,'tasks',300):
        k=txt(row['id']);title=txt(row['title']);day=row['date']
        check(k not in seen and type(row['confirmed']) is bool and isinstance(day,str),'任务编号重复或字段格式有误。')
        seen.add(k)
        if not row['confirmed'] or not day:
            holds.append([k,title,txt(day) if day else '', '尚未确认' if not row['confirmed'] else '截止日期待核实']);continue
        check(re.fullmatch('[0-9]{4}-[0-9]{2}-[0-9]{2}',day),'日期应写作 YYYY-MM-DD。')
        start=date.fromisoformat(day);end=start+timedelta(days=1)
        clean=title.replace('\\','\\\\').replace(',','\\,').replace(';','\\;')
        uid=sha256(json.dumps([k,day,title]).encode()).hexdigest()
        events.extend(['BEGIN:VEVENT','UID:'+uid+'@meeting-task.invalid','DTSTAMP:'+now,'DTSTART;VALUE=DATE:'+start.strftime('%Y%m%d'),'DTEND;VALUE=DATE:'+end.strftime('%Y%m%d'),'SUMMARY:'+clean,'TRANSP:TRANSPARENT','BEGIN:VALARM','TRIGGER:-PT15H','ACTION:DISPLAY','DESCRIPTION:'+clean,'END:VALARM','END:VEVENT'])
        created+=1
    events.append('END:VCALENDAR')
    files={'待确认事项.csv':csvfile(holds)}
    if created:files['本人提醒.ics']=('\r\n'.join(ical(l) for l in events)+'\r\n').encode()
    return files
