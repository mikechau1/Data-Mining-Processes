"""Historical NBA player-season archetype and similarity explorer."""
from pathlib import Path
import json
import sys

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent / 'src'))
from explorer import Explorer

st.set_page_config(page_title='NBA Player Archetypes', layout='centered')
st.title('NBA Player Archetypes')
st.write('Explore playing styles and similar player-seasons from 1980–2017.')
st.caption('Historical exploration. Similar statistics do not establish equal ability or tactical interchangeability.')


@st.cache_resource
def load():
    return Explorer()


try:
    explorer = load()
except (FileNotFoundError, ValueError) as error:
    st.error('Analysis artifacts are unavailable: ' + str(error))
    st.stop()

names = sorted(explorer.cohort['Player'].unique())
player = st.selectbox('Player', names, index=names.index('Michael Jordan') if 'Michael Jordan' in names else 0)
years = sorted(explorer.cohort.loc[explorer.cohort['Player'].eq(player), 'Year'].unique(), reverse=True)
year = st.selectbox('Season ending year', years)
result = explorer.query(player, int(year))
st.subheader(result['descriptive_label'])
st.caption('Group ' + str(result['cluster']) + '. Labels summarize measured profiles and remain subject to basketball review.')
st.write('Closest player-seasons')
st.dataframe(pd.DataFrame(result['neighbors']).rename(columns={'Year': 'Season ending year', 'Player': 'Player', 'Pos': 'Recorded position', 'distance': 'Style distance'}), hide_index=True)
st.caption(result['comparison'] + ' Each displayed comparison uses a different display name.')
with st.expander('Season-relative style profile'):
    frame = pd.DataFrame({'Feature': list(result['normalized_features']), 'Within-season z score': list(result['normalized_features'].values())})
    st.bar_chart(frame.set_index('Feature'))
    st.write('Zero is the retained player-season average for that season. Statistics are clipped at the cohort 1st/99th percentiles before normalization.')
if result['relative_distance_margin'] < 0.1:
    st.info('This player-season lies near a boundary between groups. The grouping is a summary of a mixed style.')
st.download_button('Download comparison', json.dumps(result, indent=2), file_name=f'{player}_{year}_comparison.json', mime='application/json')
st.divider()
st.caption('Eligibility: at least 500 minutes and 20 games. Rates are per 36 minutes, without possession or opponent adjustment. No current-season inference is provided.')
