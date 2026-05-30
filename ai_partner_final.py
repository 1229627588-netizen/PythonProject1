import streamlit as st
import os
from openai import OpenAI
import datetime
import json

client = OpenAI(
    api_key=os.environ.get("DEEPSEEK_API_KEY"),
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
    page_title="Perfect AI Partner",
    layout="wide",
    page_icon="🤖",
    # sidebar status
    initial_sidebar_state="expanded",
    menu_items={
        'About': "#This is a kind robot that helps you to solve daily problem."
    }
)


# generate conversation prompt
def generate_session_name():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# save session info
def save_session_info():
    if st.session_state.current_session:
        session_data = {
            'nick_name': st.session_state.nick_name,
            'character': st.session_state.character,
            'current_session': st.session_state.current_session
            , 'messages': st.session_state.messages
        }

    if not os.path.exists('sessions'):
        os.mkdir('sessions')

    with open(f'sessions/{st.session_state.current_session}.json', 'w', encoding='utf-8') as f:
        json.dump(session_data, f, ensure_ascii=False, indent=4)


def load_session_info():
    session_list = []
    if os.path.exists('sessions'):
        file_list = os.listdir('sessions')
        for file in file_list:
            if file.endswith('.json'):
                session_list.append(file[:-5])
    session_list.sort(reverse= True)
    return  session_list


# load designated session
def load_design_session(session_name):
    try:
        if os.path.exists(f'sessions/{session_name}.json'):
            # load conversational memory
            with open(f'sessions/{session_name}.json', 'r', encoding='utf-8') as f:
                session_data = json.load(f)
                st.session_state.nick_name = session_data['nick_name']
                st.session_state.character = session_data['character']
                st.session_state.current_session = session_name
                st.session_state.messages = session_data['messages']
    except Exception as e:
        st.error(f"Error loading session: {e}")


# delete session
def delete_session(session_name):
    try:
        if os.path.exists(f'sessions/{session_name}.json'):
            os.remove(f'sessions/{session_name}.json')
        if session_name == st.session_state.current_session:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
    except Exception as e:
        st.error(f"Error deleting session: {e}")


st.title('Perfect AI partner')

st.logo('resource/logo2.png')

system_prompt = """
            You are %s,Please fully assume the role of a partner.
            rules:
                1.You can only reply to one message at a time.
                2.Prohibit any descriptive text regarding scenes or states.
                3.Match the user's language
            partner nature:
                - %s
            You must strictly follow the above rules when replying to users.
            """

# initialize the session
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'nick_name' not in st.session_state:
    st.session_state.nick_name = "Crush"

if 'character' not in st.session_state:
    st.session_state.character = "Teenage female student"

# Session Identifier
if 'current_session' not in st.session_state:
    datetime_now = generate_session_name()
    st.session_state.current_session = datetime_now

# show the previous messages
st.text(f"Conversation Name:{st.session_state.current_session}")
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])

# left sidebar
with st.sidebar:
    st.subheader("AI control panel")

    if st.button("New Conversation", width="stretch", icon='✏️'):
        # Save the current session
        save_session_info()

        if st.session_state.messages:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()
            save_session_info()
            st.rerun()  # rerun the page

    # Conversation history
    st.subheader("Conversation history")
    session_list = load_session_info()
    for session in session_list:
        col1, col2 = st.columns([4, 1])
        with col1:
            # load conversation
            button_type = "primary" if session == st.session_state.current_session else "secondary"  # ternary operator
            if st.button(session, width="stretch", icon='📄', key=f"load_{session}", type=button_type):
                load_design_session(session)
                st.rerun()

        with col2:
            # delete conversation
            if st.button("", width="stretch", icon='🗑️', key=f'delete_{session}'):
                delete_session(session)
                st.rerun()


    st.divider()

    # partner status
    st.subheader("Perfect AI partner")

    # nickname
    nick_name = st.text_input('Nickname', placeholder='please enter a nickname', value=st.session_state.nick_name)
    if nick_name:
        st.session_state.nick_name = nick_name

    # character
    character = st.text_area('Personality', placeholder='please enter a personality', value=st.session_state.character)
    if character:
        st.session_state.character = character

prompt = st.chat_input("Please enter the question you want to consult：")
if prompt:
    st.chat_message("user").write(prompt)
    print("--------> Invoke the AI large model，call-word:", prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt % (st.session_state.nick_name, st.session_state.character)},
            *st.session_state.messages,
        ],
        stream=True
    )

    # create an empty message to show the response
    response_message = st.empty()

    full_responce = ""
    for chunk in response:
        if chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            full_responce += content
            response_message.chat_message("assistant").write(full_responce)

    # save the previous response
    st.session_state.messages.append({"role": "assistant", "content": full_responce})

    # save the current session
    save_session_info()