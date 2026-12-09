"""Walmart Group Gifting — local single-session UI/UX prototype."""
import json, html, csv, io
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from backend import MODE,get_recommendations
from bubble_cloud import cloud_html
from product_images import resolve_image
from group_logic import (INTERESTS,OCCASIONS,RELATIONSHIPS,member,display_name,total_budget,interest_counts,build_request,signature,split_cost,vote_counts,winners,submitted_count,approval_limit,valid_ballot)

st.set_page_config(page_title='Walmart Together | Group Gifting',page_icon='🎁',layout='wide',initial_sidebar_state='expanded')
st.markdown('<style>'+Path(__file__).with_name('styles.css').read_text()+'</style>',unsafe_allow_html=True)
S=st.session_state
def initialize_group(demo=False):
    S.group = dict(
        recipient='Emily' if demo else '',
        relationship='Friend',
        occasions=['birthday'] if demo else [],
        description=''
    )

    S.members = [
        member(
            'Andy',
            40,
            ['outdoors', 'camping'],
            'Emily loves spending time outdoors, especially hiking and camping on weekends.'
        ),
        member(
            'Betty',
            40,
            ['coffee', 'cooking'],
            'Emily is always drinking coffee at work and enjoys cooking at home. I would like to get her something useful for her daily routine.'
        ),
        member(
            'Cindy',
            40,
            ['travel', 'photography', 'outdoors'],
            'Emily enjoys traveling and taking photos wherever she goes. She is planning a road trip next month.'
        )
    ] if demo else []

    S.member_drafts = list(S.members)
    S.page = 'Group'
    S.result = None
    S.result_sig = None
    S.votes = {}
    S.revision = 0
    S.decision_revision = 0
    S.final = None
    S.error = None
    S.tie_choice = None
    S.giver_count = len(S.members) or None
if 'group' not in S: initialize_group()

PAGES=[('Group','01  Plan together'),('Discover','02  Discover & vote'),('Finalize','03  Finalize & split')]
ART='''<svg viewBox="0 0 150 130" xmlns="http://www.w3.org/2000/svg" fill="none"><circle cx="75" cy="63" r="53" fill="#EDE4D5"/><rect x="36" y="55" width="78" height="58" rx="7" fill="#9CAFB7"/><rect x="30" y="47" width="90" height="18" rx="5" fill="#B3C6CD"/><path d="M75 48 C36 23 59 4 75 48 C91 4 114 23 75 48" stroke="#C49B6A" stroke-width="5"/><path d="M75 48v65" stroke="#F3E7D5" stroke-width="11"/><path d="M18 21v12m-6-6h12M132 35v12m-6-6h12" stroke="#A99062" stroke-width="2"/></svg>'''
def money(n): return f'${n:,.2f}'
def go(page):
    if S.page != page:
        S.scroll_to_top = True

    S.page = page
    st.rerun()

def scroll_to_top():
    components.html(
        """
        <script>
            const doc = window.parent.document;

            function scrollTop() {
                const containers = doc.querySelectorAll(
                    '[data-testid="stMain"], ' +
                    '[data-testid="stAppViewContainer"], ' +
                    '[data-testid="stMainBlockContainer"], ' +
                    'section.main'
                );

                containers.forEach(el => {
                    el.scrollTop = 0;
                });

                window.parent.scrollTo(0, 0);
            }

            scrollTop();
            setTimeout(scrollTop, 100);
            setTimeout(scrollTop, 300);
        </script>
        """,
        height=0,
        width=0
    )
def who(): return S.group['recipient'].strip() or 'your recipient'
def current(): return S.result is not None and S.result_sig==signature(S.group,S.members)
def products(): return S.result.get('products',[]) if current() else []
def invalidate():
    S.final=None
    S.result=None; S.result_sig=None; S.votes={}; S.error=None; S.tie_choice=None

def sync_group(field,key): S.group[field]=S[key]; invalidate()
def sync_member(mid,field,key):
    next(m for m in S.members if m['id']==mid)[field]=S[key]; invalidate()
def group_widget(field,factory,label,**kw):
    key='group_'+field
    if key not in S: S[key]=S.group[field]
    return factory(label,key=key,on_change=sync_group,args=(field,key),**kw)
def member_widget(m,field,factory,label,**kw):
    key=m['id']+'_'+field
    if key not in S: S[key]=m[field]
    return factory(label,key=key,on_change=sync_member,args=(m['id'],field,key),**kw)
def resize_members():
    count=S.giver_count or 0
    # Preserve removed trailing drafts during this session; only active members count.
    while len(S.member_drafts)<count: S.member_drafts.append(member(cap=25))
    S.members=S.member_drafts[:count]
    invalidate()
def reset_group(demo=False):
    for key in list(S.keys()): del S[key]
    initialize_group(demo)
def valid_group(): return bool(S.group['recipient'].strip()) and len(S.members)>=1 and total_budget(S.members)>0 and all(m['name'].strip() for m in S.members) and len({m['name'].strip().casefold() for m in S.members})==len(S.members)
def generate():
    if not valid_group():
        st.error('Enter a recipient, at least one gifter, unique gifter names, and a positive budget.')
        return
    try:
        with st.spinner('Finding one gift within your shared budget…'):
            result=get_recommendations(build_request(S.group,S.members))
        # Defensive guard: one gift must fit the current pledged budget.
        result['products']=[p for p in result.get('products',[]) if 0<=float(p['price'])<=total_budget(S.members)]
        S.result=result; S.result_sig=signature(S.group,S.members); S.votes={}; S.revision+=1; S.final=None; S.error=None; S.tie_choice=None; go('Discover')
    except Exception as exc: S.error=str(exc); st.error('Could not generate suggestions. Check the backend and try again.'); st.caption(S.error)
def record_vote(mid,key):
    v=list(S[key])
    if valid_ballot(products(),v): S.votes[mid]=v
    else: S.votes.pop(mid,None)
    S.final=None; S.tie_choice=None; S.decision_revision+=1

def hero(eyebrow,title,description):
    st.markdown(f'<div class="hero"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p><div class="hero-art">{ART}</div></div>',unsafe_allow_html=True)

def product_art(p):
    category=str(p.get('category','')).lower(); name=str(p.get('product_name','')).lower(); text=category+' '+name
    if 'headphone' in text or 'earbud' in text:
        art='<path d="M39 74V56a36 36 0 0 1 72 0v18" fill="none" stroke="#617e89" stroke-width="11"/><rect x="31" y="63" width="24" height="36" rx="11" fill="#8faab2"/><rect x="95" y="63" width="24" height="36" rx="11" fill="#8faab2"/>'
    elif 'speaker' in text:
        art='<rect x="38" y="32" width="74" height="76" rx="18" fill="#789599"/><circle cx="75" cy="74" r="23" fill="#526c75"/><circle cx="75" cy="74" r="16" fill="#a6b9bb"/><circle cx="75" cy="45" r="3" fill="#e9d7b5"/>'
    elif 'coffee' in text or 'mug' in text or 'kitchen' in text:
        art='<path d="M42 51H98V78Q98 99 70 99Q42 99 42 78Z" fill="#b7a497"/><path d="M98 58Q126 55 116 78Q111 87 98 82" fill="none" stroke="#b7a497" stroke-width="8"/><path d="M59 42q-8-10 0-19M78 42q-8-10 0-19" fill="none" stroke="#859b92" stroke-width="4" stroke-linecap="round"/>'
    elif 'bottle' in text or 'outdoor' in text or 'fitness' in text:
        art='<rect x="56" y="30" width="38" height="76" rx="14" fill="#91a89b"/><rect x="62" y="20" width="26" height="15" rx="5" fill="#637e75"/><path d="M58 73H92" stroke="#e8e5da" stroke-width="13"/>'
    else: return '<div class="product-art">'+ART+'</div>'
    return '<div class="product-art"><svg viewBox="0 0 150 130" xmlns="http://www.w3.org/2000/svg"><circle cx="75" cy="65" r="57" fill="#ffffff55"/>'+art+'</svg></div>'

def render_product_image(p):
    """Optional image from backend or images.csv; retain the original category art."""
    source=resolve_image(p,Path(__file__).resolve().parent)
    if source:
        try:
            st.image(source,use_container_width=True)
            return True
        except Exception:
            pass
    st.markdown(product_art(p),unsafe_allow_html=True)
    return False

def sidebar():
    with st.sidebar:
        st.markdown('### Together for '+html.escape(who()))
        st.caption('YOUR GROUP AT A GLANCE')
        st.caption('One recipient · one shared gift')
        st.progress((int(valid_group())+int(current() and bool(products()))+int(bool(S.final) and current()))/3)
        st.caption('Plan → Vote → Confirm')
        st.metric('Pooled budget',money(total_budget(S.members)))
        a,b=st.columns(2); a.metric('Members',len(S.members)); b.metric('Voted',f'{submitted_count(products(),S.members,S.votes)}/{len(S.members)}')
        st.caption('Maximum pledged amounts, not money collected.')
        st.divider(); st.markdown('**Contribution limits**')
        for i,m in enumerate(S.members):
            a,b=st.columns([2,1]); a.text(display_name(m,i)); b.text(money(m['cap']))
        st.divider(); st.markdown('**Shared preferences**')
        counts=interest_counts(S.members)
        if not counts: st.caption('No interests yet')
        for tag,n in counts.most_common(6):
            st.caption(f'{tag.title()} · {n}/{len(S.members)} members'); st.progress(n/len(S.members))
        st.caption('Occasion: '+(', '.join(S.group['occasions']).title() or 'Any'))
        if current() and products():
            done=submitted_count(products(),S.members,S.votes)
            st.markdown('**Voting progress**'); st.progress(done/len(S.members)); st.caption(f'{done} of {len(S.members)} gifters voted')
        if S.final and current(): st.success('Gift decision confirmed')
        st.divider(); st.caption('Shared-screen prototype: one organizer enters preferences and votes for the group. No payments or multi-device syncing.')
        with st.expander('Demo Tools', expanded=False):
            st.caption('For presentations and testing. Either action replaces the current group and clears recommendations and votes.')
            st.button('Load example group',key='demo_group',on_click=reset_group,args=(True,),use_container_width=True)
            st.button('Reset group',key='blank_group',on_click=reset_group,use_container_width=True)

st.markdown('<div class="brand"><span class="brand-name">Walmart</span><span class="spark">✳</span><span class="brand-sub">Together &nbsp; / &nbsp; Group gifting</span></div>',unsafe_allow_html=True)
st.markdown('<div class="notice">'+('DEMO MODE · Fictional catalog and prices. No real payments.' if MODE=='demo' else 'CONNECTED MODE · Dataset-based results, not verified live inventory. No real payments.')+'</div>',unsafe_allow_html=True)
for col,(page,title) in zip(st.columns(3),PAGES):
    locked=(page=='Discover' and not current()) or (page=='Finalize' and (not products() or submitted_count(products(),S.members,S.votes)!=len(S.members)))
    if col.button(title,key='nav_'+page,type='primary' if S.page==page else 'secondary',disabled=locked,use_container_width=True): go(page)
sidebar()

if S.pop('scroll_to_top', False):
    scroll_to_top()

if S.page=='Group':
    hero('THE JOY OF GIVING TOGETHER','Better gifts,<br>together.','One thoughtful gift, made possible by everyone. Bring your ideas and contributions together.')
    with st.container(key='recipient_panel',border=True):
        st.markdown('<div class="section-kicker recipient-kicker">01 / THE RECIPIENT</div><div class="section-heading">Who are we celebrating?</div>',unsafe_allow_html=True)
        a,b=st.columns(2)
        with a: group_widget('recipient',st.text_input,'Recipient name',placeholder='e.g. Alex')
        with b: group_widget('relationship',st.selectbox,'Relationship (display only)',options=RELATIONSHIPS)
        group_widget('occasions',st.multiselect,'Occasion',options=OCCASIONS,format_func=str.title)
        group_widget('description',st.text_area,'A little about the recipient (optional)',height=80,placeholder='Their style, interests or something they need')
    with st.container(key='gifters_panel'):
        st.markdown('<div class="section-kicker">02 / THE GIFTERS</div><div class="section-heading">Gifters</div>',unsafe_allow_html=True)
        if 'giver_count' not in S: S.giver_count=len(S.members) or None
        st.selectbox('How many people are giving this gift?',options=list(range(1,13)),key='giver_count',index=None,placeholder='Choose number of gifters',on_change=resize_members)
        if not S.members:
            st.caption('Select a group size to reveal individual profiles.')
        else:
            st.caption('Hover for a quick summary; click an avatar to edit. On touch screens, tap an avatar. Changes save automatically.')
            for offset in range(0,len(S.members),4):
                batch=S.members[offset:offset+4]
                for j,(col,m) in enumerate(zip(st.columns(4),batch)):
                    i=offset+j; name=display_name(m,i); initial=name[0].upper() if m['name'].strip() else str(i+1)
                    complete=bool(m['name'].strip())
                    tooltip=f'Gifter {i+1}: {name} · {money(m["cap"])} maximum · {len(m["interests"])} interests. Click to edit.'
                    with col, st.container(key=f'giver_{i%4}_{m["id"]}'):
                        with st.popover(initial,help=tooltip,use_container_width=False):
                            st.markdown('**Gifter '+str(i+1)+'**')
                            member_widget(m,'name',st.text_input,'Name or nickname',placeholder='e.g. Emma')
                            member_widget(m,'cap',st.number_input,'Maximum contribution ($)',min_value=0.,max_value=10000.,step=5.,format='%.2f')
                            member_widget(m,'interests',st.multiselect,'What does the recipient like?',options=INTERESTS,format_func=str.title,placeholder='Search or select interests')
                            member_widget(m,'idea',st.text_area,'Gift suggestion (optional)',height=74,placeholder='e.g. A portable speaker for their trips')
                            st.caption('Saved automatically · click outside to close')
                        st.markdown(f'<div class="giver-caption"><strong>{html.escape(name)}</strong><span>{money(m["cap"])} max</span><small>{"Profile ready" if complete else "Add details"}</small><div class="giver-hover">{html.escape(tooltip)}<br>{html.escape(" · ".join(t.title() for t in m["interests"]) or "No interests yet")}</div></div>',unsafe_allow_html=True)
            st.caption('Changing the number of gifters keeps existing profiles in order. Removed profiles are excluded from the budget and can be restored by increasing the count.')
    counts=interest_counts(S.members)
    with st.container(key='cloud_panel',border=True):
        st.markdown('<div class="section-kicker">THE GROUP SIGNAL</div><div class="section-heading">Shared interest signals</div>',unsafe_allow_html=True)
        st.caption('Bigger bubbles mean more gifters mentioned that interest.')
        st.markdown(cloud_html(counts,len(S.members)),unsafe_allow_html=True)
        if len(counts)>12:
            with st.expander(f'See all {len(counts)} interests'):
                st.write(' · '.join(f'{t.title()} ({n}/{len(S.members)})' for t,n in counts.most_common()))
        if counts: st.caption('Counts are based on selected interest tags, once per gifter. Free-text ideas still go to the recommendation engine.')
    if S.members:
        with st.container(key='budget_panel',border=True):
            a,b=st.columns([2,1]); a.metric('Combined gift budget',money(total_budget(S.members))); b.metric('Gifters',len(S.members))
    if not valid_group():
        st.info('Add a recipient name, at least one gifter, unique gifter names, and a positive budget to continue.')
    if current():
        st.caption('Your existing recommendations and votes are saved for this brief.')
        if st.button('Continue to existing recommendations →',type='primary',use_container_width=True): go('Discover')
        if st.button('Generate again (clears votes)',use_container_width=True): generate()
    elif st.button('Find our gift →',type='primary',disabled=not valid_group(),use_container_width=True): generate()

elif S.page=='Discover':
    hero('FIND THE ONE','Ideas worth sharing.','Explore up to five gift ideas within your budget. Support the gifts you would be happy to give.')
    if not current():
        st.info('Generate recommendations first, or refresh after editing the group or preferences.')
        if st.button('Go to group plan',type='primary'): go('Group')
    elif not products():
        st.info('No eligible gifts. Try changing the shared budget or preferences.')
        if st.button('Edit group plan',type='primary'): go('Group')
    else:
        if S.result.get('mode')=='trend_fallback': st.info('No usable personalized signal. Showing trend-based ideas.')
        counts=vote_counts(products(),S.members,S.votes); lead=winners(products(),S.members,S.votes)
        a,b,c=st.columns(3); a.metric('Available budget',money(total_budget(S.members))); b.metric('Gift options',len(products())); c.metric('Gifters voted',f'{submitted_count(products(),S.members,S.votes)}/{len(S.members)}')
        st.subheader('Recommended gifts for '+html.escape(who()))
        st.caption('Personalized picks, ordered by recommendation relevance. Your group decides the winner.')
        for offset in range(0,len(products()),3):
            for j,(col,p) in enumerate(zip(st.columns(3),products()[offset:offset+3])):
                pid=str(p['product_id'])
                with col,st.container(border=True):
                    st.markdown(f'<div class="rank-label">RECOMMENDATION {offset+j+1:02d}</div>',unsafe_allow_html=True)
                    has_photo=render_product_image(p)
                    st.caption(str(p.get('category') or 'Gift idea')+('' if has_photo else ' · illustration'))
                    st.markdown('**'+html.escape(str(p['product_name']))+'**')
                    st.markdown('### '+money(p['price']))
                    if p.get('product_url'):
                        st.link_button(
                            'View on Walmart',
                            p['product_url'],
                            use_container_width=True
                        )
                    st.markdown(f'**{counts[pid]} / {len(S.members)} votes**'+(' · Leading' if pid in lead and len(lead)==1 else ' · Tied lead' if pid in lead else ''))
                    st.progress(counts[pid]/len(S.members))
                    st.caption(f'Unused pledge: {money(total_budget(S.members)-float(p["price"]))}')
        st.divider(); st.subheader('Every member gets a voice')
        limit=approval_limit(products())
        st.caption(f'Choose 1–{limit} different gifts per person.' if limit>1 else 'Choose the available gift to record your approval.')
        st.caption('Each gifter can support a product only once. All gifters have equal voting rights, regardless of contribution. The organizer records choices on this shared screen.')
        lookup={str(p['product_id']):p for p in products()}; choices=list(lookup)
        for i,m in enumerate(S.members):
            key=f'approval_{S.revision}_{m["id"]}'
            if key not in S: S[key]=list(S.votes.get(m['id'],[]))
            st.multiselect(f'{display_name(m,i)}’s choices',choices,format_func=lambda pid:f'{lookup[pid]["product_name"]} · {money(lookup[pid]["price"])}',key=key,on_change=record_vote,args=(m['id'],key),max_selections=limit,placeholder='Select gifts you support')
        done=submitted_count(products(),S.members,S.votes); st.progress(done/len(S.members)); st.caption(f'{done} of {len(S.members)} gifters voted · {sum(counts.values())} total approvals')
        if done==len(S.members):
            if len(lead)==1: st.success(f'Group leader: {lookup[lead[0]]["product_name"]} — {counts[lead[0]]} votes.')
            else: st.warning('A tie remains. Discuss the tied options before confirming a gift.')
        else: st.info(f'{len(S.members)-done} member(s) still need to vote before the gift can be finalized.')
        a,b=st.columns(2)
        if a.button('← Edit group plan',use_container_width=True): go('Group')
        if b.button('Review winning gift →',type='primary',disabled=done!=len(S.members),use_container_width=True): go('Finalize')

elif S.page=='Finalize':
    hero('ONE THOUGHTFUL GIFT','Make it official.','Review the group’s decision and see a fair contribution plan — without exceeding anyone’s limit.')
    counts=vote_counts(products(),S.members,S.votes); lead=winners(products(),S.members,S.votes)
    if not products() or submitted_count(products(),S.members,S.votes)!=len(S.members) or not lead:
        st.info('Complete the group vote before confirming a gift.')
        if st.button('Back to discover & vote',type='primary'): go('Discover')
    else:
        lookup={str(p['product_id']):p for p in products()}
        if len(lead)>1:
            st.warning('The vote is tied. The organizer must choose among the tied gifts after group discussion.')
            key=f'tie_{S.revision}_{S.decision_revision}_{"_".join(lead)}'
            if key not in S: S[key]=S.tie_choice if S.tie_choice in lead else None
            selected=st.radio('Choose the agreed tie-break gift',lead,index=None,format_func=lambda x:lookup[x]['product_name'],key=key)
            S.tie_choice=selected
            if S.final and S.final['product_id']!=selected: S.final=None
        else: selected=lead[0]
        if selected is not None:
            p=lookup[selected]; shares=split_cost(p['price'],S.members)
            if S.final and S.final['product_id']!=selected: S.final=None
            with st.container(border=True):
                a,b=st.columns([1,3])
                with a: render_product_image(p)
                b.caption('GROUP CHOICE'); b.subheader(str(p['product_name'])); b.write(f'{counts[selected]} of {len(S.members)} votes · {money(p["price"])}')
                if p.get('product_url'):
                    b.link_button(
                        'Shop on Walmart',
                        p['product_url'],
                        use_container_width=True
                    )
                a,b,c=st.columns(3); a.metric('Gift price',money(p['price'])); b.metric('Pooled budget',money(total_budget(S.members))); c.metric('Unused pledge',money(total_budget(S.members)-p['price']))
            st.progress(min(1.,float(p['price'])/total_budget(S.members))); st.caption('Share of the pooled pledge used')
            st.subheader('Suggested contribution split')
            st.caption('Equal where possible; if someone’s limit is lower, the remainder is distributed among other members within their limits. Excludes tax and shipping.')
            for i,m in enumerate(S.members):
                with st.container(border=True):
                    a,b,c=st.columns([2,1,1]); a.text(display_name(m,i)); b.caption('Maximum'); b.write(money(m['cap'])); c.caption('Suggested share'); c.write(money(shares[m['id']]))
                    st.progress(shares[m['id']]/m['cap'] if m['cap'] else 0.); st.caption(f'{money(m["cap"]-shares[m["id"]])} of pledge unused')
            a,b=st.columns(2); a.metric('Total to contribute',money(sum(shares.values()))); b.metric('Remaining pledge',money(total_budget(S.members)-float(p['price'])))
            confirmed=st.checkbox('I confirm the group has agreed to this gift and the suggested split.',key=f'agree_{S.revision}_{S.decision_revision}_{selected}',value=bool(S.final))
            if not confirmed: S.final=None
            if st.button('Confirm group decision',type='primary',disabled=not confirmed,use_container_width=True):
                S.final={'recipient':who(),'product_id':selected,'product_name':str(p['product_name']),'price':float(p['price']),'pooled_budget':total_budget(S.members),'contributions':[{'member':display_name(m,i),'maximum':m['cap'],'suggested_share':shares[m['id']]} for i,m in enumerate(S.members)]}; st.rerun()
            if S.final:
                st.success('Group gift plan confirmed. No money has been collected and no order has been placed.')
                a,b=st.columns(2)
                a.download_button('Download gift plan (JSON)',json.dumps(S.final,indent=2),file_name='group_gift_plan.json',mime='application/json',use_container_width=True)
                output=io.StringIO(); writer=csv.DictWriter(output,fieldnames=['member','maximum','suggested_share']); writer.writeheader(); writer.writerows(S.final['contributions'])
                b.download_button('Download cost split (CSV)',output.getvalue(),file_name='group_contributions.csv',mime='text/csv',use_container_width=True)
        if st.button('← Back to voting',use_container_width=True): go('Discover')
