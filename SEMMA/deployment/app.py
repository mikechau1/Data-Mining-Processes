"""Local Streamlit interface for the synthetic F1 next-lap pit model."""
import streamlit as st
import pandas as pd
from score import score_rows

st.set_page_config(page_title='F1 Pit Likelihood Demo',page_icon='🏎️',layout='centered')
st.title('Next-lap pit likelihood')
st.warning('This model was trained on synthetic competition data. It is an educational demo, not real-time race strategy advice.')
st.caption('Assumed boundary: after the supplied current lap; estimate the probability of a pit stop on the next lap.')
with st.form('lap'):
    compound=st.selectbox('Current tyre compound',['SOFT','MEDIUM','HARD','INTERMEDIATE','WET'])
    a,b=st.columns(2)
    lap=a.number_input('Lap number',min_value=1,value=20,step=1)
    stint=b.number_input('Stint',min_value=1,value=1,step=1)
    tyre=a.number_input('Tyre life (laps)',min_value=0,value=10,step=1)
    position=b.number_input('Position',min_value=1,max_value=22,value=10,step=1)
    progress=st.slider('Race progress',0.0,1.0,0.5,0.01)
    lap_time=st.number_input('Completed current-lap time (seconds)',min_value=1.0,value=90.0,step=0.1)
    submitted=st.form_submit_button('Estimate next-lap pit probability')
if submitted:
    row=pd.DataFrame([{'Compound':compound,'LapNumber':lap,'Stint':stint,'TyreLife':tyre,'Position':position,'RaceProgress':progress,'LapTime (s)':lap_time}])
    scored=score_rows(row).iloc[0]
    st.metric('Estimated probability',f"{scored['p_pit_next_lap']:.1%}")
    st.caption('The 50% flag is a display convention only; no operational threshold was optimized.')
