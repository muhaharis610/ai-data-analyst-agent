import os,re
from dotenv import load_dotenv
from google import genai
from src.tools import get_schema,query_database
load_dotenv()
client=genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))
model=os.getenv('GEMINI_CHAT_MODEL','gemini-3.5-flash-lite')
def generate(prompt):
    return client.models.generate_content(model=model,contents=prompt).text.strip()
def clean_sql(sql):
    return re.sub(r'^```(?:sql)?|```$','',sql,flags=re.M).strip()
def ask(question,db_path=None):
    schema=get_schema(db_path)
    prompt=f"""You are a data analyst. Write one SQLite SELECT query that answers the question.
Use only these tables and columns:
{schema}
Include the measured value in the result, not only the winning label. Use clear column aliases.
Return only SQL, no explanation and no markdown.
Question: {question}"""
    sql=clean_sql(generate(prompt))
    try:
        result=query_database(sql,db_path)
    except Exception as error:
        repair=f"""Fix this SQLite SELECT query. Schema:
{schema}
Question: {question}
Broken SQL: {sql}
Error: {error}
Return only corrected SQL."""
        sql=clean_sql(generate(repair))
        result=query_database(sql,db_path)
    answer=generate(f"""Answer in simple English using only this query result. Include the key number. Do not invent values.
Question: {question}
Result:
{result.to_string(index=False)}""")
    return sql,result,answer
if __name__=='__main__':
    q=input('Ask a question: '); sql,result,answer=ask(q)
    print('\nSQL:\n',sql); print('\nResult:\n',result.to_string(index=False)); print('\nAnswer:\n',answer)
