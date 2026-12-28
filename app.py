import sqlite3,tempfile
from pathlib import Path
import gradio as gr
import pandas as pd
import plotly.express as px
from src.agent import ask

CSS="""
body{background:#f7f1e5}.gradio-container{max-width:1180px!important;margin:auto;font-family:Georgia,serif}
.hero{background:#173f35;color:#fff8ea;padding:34px;border-radius:24px;margin-bottom:18px}
.hero h1{font-size:42px;margin:0;color:#fff8ea!important}.hero p{font-family:Arial,sans-serif;color:#d8e6dc}
.card{background:#fffdf7;border:1px solid #e3d5bd;border-radius:18px;padding:18px}
.analyse-btn{background:#c65d3a!important;color:white!important;border-radius:12px!important}
"""

def make_chart(df):
    if df.empty or len(df.columns)<2: return None
    x,y=df.columns[0],df.columns[1]
    if not pd.api.types.is_numeric_dtype(df[y]): return None
    fig=px.line(df,x=x,y=y,markers=True,color_discrete_sequence=['#c65d3a']) if any(k in x.lower() for k in ['month','date','year']) else px.bar(df.sort_values(y),x=y,y=x,orientation='h',color_discrete_sequence=['#c65d3a'],text=y)
    fig.update_layout(template='plotly_white',paper_bgcolor='#fffdf7',plot_bgcolor='#fffdf7',height=380,margin=dict(l=30,r=30,t=40,b=40))
    return fig

def run(question,file):
    if not question.strip(): return 'Please enter a question.',None,None,''
    db_path=None
    if file:
        df=pd.read_csv(file)
        tmp=tempfile.NamedTemporaryFile(suffix='.db',delete=False); tmp.close(); db_path=tmp.name
        with sqlite3.connect(db_path) as conn: df.to_sql('uploaded_data',conn,index=False,if_exists='replace')
    try:
        sql,result,answer=ask(question,db_path)
        return answer,result,make_chart(result),sql
    except Exception as e:
        return f'I could not answer that safely. {e}',None,None,''

with gr.Blocks(css=CSS,title='AI Data Analyst Agent') as demo:
    gr.HTML('<div class="hero"><h1>AI Data Analyst Agent</h1><p>Ask in plain English. Get a verified answer, the data behind it, and a chart.</p></div>')
    with gr.Row():
        with gr.Column(scale=2):
            question=gr.Textbox(label='Your question',placeholder='Which city generated the highest revenue?',lines=2)
            file=gr.File(label='Optional CSV upload',file_types=['.csv'],type='filepath')
            button=gr.Button('Analyse data',elem_classes=['analyse-btn'])
            gr.Examples([['Which city generated the highest revenue?',None],['Show the top 5 products by revenue',None],['Which sales channel performed best?',None],['Show monthly revenue for 2026',None]],inputs=[question,file])
        with gr.Column(scale=3):
            answer=gr.Markdown(label='Answer')
            chart=gr.Plot(label='Chart')
            table=gr.Dataframe(label='Query result')
            sql=gr.Code(label='SQL used',language='sql')
    button.click(run,inputs=[question,file],outputs=[answer,table,chart,sql])

if __name__=='__main__': demo.launch()
