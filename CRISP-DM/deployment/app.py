"""Streamlit front end for the frozen historical scoring service."""
from pathlib import Path
import json
import sys
import streamlit as st

sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import ReplayService

st.set_page_config(page_title='NBA Matchup Replay',page_icon=None,layout='centered')
st.title('NBA Matchup Replay')
st.write('Explore pregame probabilities for the 2021-22 NBA regular season.')
st.caption('Historical demonstration. This model does not use current rosters, injuries or live schedules.')


@st.cache_resource
def service():
    return ReplayService(log_requests=True)


try:
    replay=service()
except (ValueError,FileNotFoundError) as error:
    st.error('The historical replay is unavailable: '+str(error))
    st.stop()

catalog=replay.catalog()
dates=sorted({r['date'] for r in catalog})
selected_date=st.selectbox('Game date',dates,key='game_date')
daily=[r for r in catalog if r['date']==selected_date]
lookup={r['game_id']:r for r in daily}


def matchup_label(game_id):
    r=lookup[game_id]
    return f"{r['away_team']} at {r['home_team']}"


game_id=st.selectbox('Matchup',list(lookup),format_func=matchup_label,key='matchup')
prediction=replay.score_game(game_id)
st.subheader(matchup_label(game_id))
home,away=st.columns(2)
home.metric(prediction['home_team']+' win chance',f"{prediction['home_win_probability']:.1%}")
away.metric(prediction['away_team']+' win chance',f"{prediction['away_win_probability']:.1%}")
st.write('Information available through **'+prediction['information_available_through']+'**; current-game results are excluded.')
if prediction['home_prior_games']<5 or prediction['away_prior_games']<5:
    st.info('Early-season matchup: at least one team has fewer than five prior retained games this season.')
st.caption('Probabilities describe uncertainty. The held-out evaluation found overconfidence in some probability ranges.')
with st.expander('Prediction context'):
    st.write('Model training ended: '+prediction['model_training_end'])
    st.write('Home latest retained result: '+str(prediction['home_latest_result_date'] or 'No earlier result this season'))
    st.write('Away latest retained result: '+str(prediction['away_latest_result_date'] or 'No earlier result this season'))
    st.write('Model version: '+prediction['model_version'][:12])
    st.write('Historical team labels are for display. The model uses historical performance features, not team names.')
if st.checkbox('Reveal the historical result',key='reveal_'+game_id):
    st.write(replay.observed_result(game_id))
st.download_button('Download prediction',data=json.dumps(prediction,indent=2),file_name=game_id+'_prediction.json',mime='application/json')
st.divider()
st.caption('Frozen final test: 1,230 games; log loss 0.6507; 6.19% lower loss than the pre-test frequency baseline. This is historical evidence, not current-season validation.')
