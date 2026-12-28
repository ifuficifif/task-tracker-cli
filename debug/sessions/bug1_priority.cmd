b 31
c
p min_priority
p [(t['title'], t['priority']) for t in tasks]
p [(t['priority'], t['priority'] <= min_priority) for t in tasks]
n
q
