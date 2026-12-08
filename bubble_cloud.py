"""Deterministic animated interest bubbles; no JS or additional dependencies."""
from html import escape
from math import sqrt
from textwrap import wrap

COLORS = [('#FFE18A','#755714'),('#D5E4E8','#355664'),('#D6E3D4','#385A46'),('#EAD6D4','#76504C'),('#E9E0D0','#705E45')]

def bubble_layout(counts, limit=12, width=800):
    items = sorted(((str(t), int(n)) for t,n in counts.items() if n>0),key=lambda x:(-x[1],x[0]))[:limit]
    if not items: return [], 0
    max_count=items[0][1]
    # Area is proportional to number of distinct members mentioning each interest.
    scale=66/sqrt(max_count)
    rows=[]; row=[]; used=0; gap=16
    for tag,n in items:
        r=scale*sqrt(n)
        need=2*r+gap
        if row and used+need>width-32:
            rows.append(row); row=[]; used=0
        row.append((tag,n,r)); used+=need
    if row: rows.append(row)
    result=[]; y=12
    for row in rows:
        h=max(r for _,_,r in row)*2
        row_width=sum(2*r for _,_,r in row)+gap*(len(row)-1)
        x=(width-row_width)/2
        for tag,n,r in row:
            result.append((tag,n,r,x+r,y+h/2)); x+=2*r+gap
        y+=h+gap
    return result, y+2

def cloud_html(counts, members):
    points,height=bubble_layout(counts)
    if not points:
        return '<div class="cloud-empty"><span class="empty-orb">✳</span><span>Waiting for your group’s ideas</span><small>Choose interests in the gifter profiles below to grow your shared cloud.</small></div>'
    out=[f'<svg class="interest-cloud" role="img" aria-label="Shared interests by number of gifters" viewBox="0 0 800 {height}" xmlns="http://www.w3.org/2000/svg">']
    for i,(tag,n,r,x,y) in enumerate(points):
        fill,ink=COLORS[i%len(COLORS)]
        font=min(15,max(7,r*.29)); lines=wrap(tag.title(),width=max(4,int(r*1.65/(font*.55))),break_long_words=True)
        if len(lines)>3: lines=lines[:2]+[lines[2][:max(2,len(lines[2])-1)]+'…']
        title=escape(f'{tag.title()}: {n} of {members} gifters')
        out.append(f'<g transform="translate({x:.2f} {y:.2f})"><g class="cloud-float" style="animation-delay:-{i*.41:.2f}s"><title>{title}</title><circle r="{r:.2f}" fill="{fill}" fill-opacity=".86" stroke="#FFFFFF" stroke-width="1.7"/>')
        start=-(len(lines)-1)*font*.55-font*.15
        for j,line in enumerate(lines):
            out.append(f'<text x="0" y="{start+j*font*1.1:.2f}" text-anchor="middle" dominant-baseline="middle" font-size="{font:.2f}" font-weight="650" fill="{ink}">{escape(line)}</text>')
        out.append(f'<text x="0" y="{start+len(lines)*font*1.1+2:.2f}" text-anchor="middle" font-size="{min(11,font*.8):.2f}" fill="{ink}">{n}/{members}</text></g></g>')
    out.append('</svg>')
    return ''.join(out)
