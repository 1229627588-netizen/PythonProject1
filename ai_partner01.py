import streamlit as st
import os
from openai import OpenAI

client = OpenAI(
    api_key = os.environ.get("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com")

response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "You are a helpful assistant"},
        {"role": "user", "content": "Hello"},
    ],
    stream=False
)

print(response.choices[0].message.content)


st.set_page_config(
    page_title="Perfect AI partner",
    layout="wide",
    page_icon="🔞",
    #侧边栏状态
    initial_sidebar_state="expanded",
    menu_items={
        'About': "#This is a kind robot that helps you to solve daily problem."
    }
)

st.title('Perfect AI partner')

st.logo('resource/logo2.png')

system_prompt = "You are a helpful assistant"

#initialize the session
if 'messages' not in st.session_state:
    st.session_state.messages = []

#show the previous messages
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

prompt = st.chat_input("Please enter the question you want to consult：")
if prompt:
    st.chat_message("user").write(prompt)
    print("--------> Invoke the AI large model，call-word:",prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})


    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        stream=False
    )

    print("<----------- The results returned by the large model：",response.choices[0].message.content)
    st.chat_message("assistant").write(response.choices[0].message.content)
    st.session_state.messages.append({"role": "assistant", "content": response.choices[0].message.content})

