import streamlit as st
from langchain.chat_models import init_chat_model
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage,AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import os

## Page config
st.set_page_config(page_title="Simple Langchain Chatbot with groq",page_icon="")

## Title
st.title("Simple Langchain ChatBot with groq")
st.markdown("Learn Langchain basics wih Groq's ultra preference")

with st.sidebar:
    st.header("settings")

    ## API Key
    api_key = st.secrets.get("GROQ_API_KEY", "")

    ##Model selection
    model_name=st.selectbox(
        "Model",
        ["qwen/qwen3.8-27b"],
        index=0
    )

    # Clear button
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

#Initialize Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

#Initialize LLM
@st.cache_resource
def get_chain(api_key, model_name):
    if not api_key:
        return None

    ## Initialize the GROQ model
    llm=ChatGroq(
             groq_api_key=api_key,
             model_name=model_name,
             temperature=0.7,
             streaming=True,
             max_tokens=700
            )   

    #Create prompt Template 
    prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant powered by Groq. Answer questions clearly and consistently."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{question}")
    ])

    ##create chain
    chain=prompt | llm | StrOutputParser()

    return chain

## get chain
chain=get_chain(api_key,model_name)

if not chain:
    st.warning("please enter your groq APi key in the sidebar to start chatting")
    st.markdown("[get your free API key here](https://console.groq.com)")

else:
    ## display the chat messages

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    ## chat input
    if question:= st.chat_input("ask me anything"):
        ## Add user message to session state
        st.session_state.messages.append({"role":"user","content":question})
        with st.chat_message("user"):
            st.write(question)

        # Generate response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""

            try:

                history = []

                for message in st.session_state.messages[:-1]:
                 if message["role"] == "user":
                    history.append(HumanMessage(content=message["content"]))
                 else:
                    history.append(AIMessage(content=message["content"]))

                #stream reponse from groq
                for chunk in chain.stream({"question": question,"history": history}):
                    full_response += chunk
                    message_placeholder.markdown(full_response + " ")

                message_placeholder.markdown(full_response)

                #Add to history
                st.session_state.messages.append({"role":"assistant","content": full_response})

            except Exception as e:
                st.error(f"Error: {str(e)}")                    