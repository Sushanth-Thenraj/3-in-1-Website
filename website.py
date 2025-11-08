import streamlit as st
from google import generativeai as genai
from google.generativeai import types
from PIL import Image
import io   
from io import BytesIO
import re
import config

client = genai.Client(api_key=config.API_KEY)

def run_teaching_ai():
    st.title("AI Teaching Assistant")
    st.write("Ask me anything about any subject, and I'll do my best to help you!")
    if "history_ata" not in st.session_state:
        st.session_state.history_ata = []

    col_clear, col_export= st.columns([1,2])  
    with col_clear:
        if st.button("Clear History"):
            st.session_state.history_ata = []
    with col_export:
        if st.session_state.history_ata:
            export_chat= ""
            for idx, qa in enumerate(st.session_state.history_ata):
                export_chat += f"Q{idx+1}: {qa['question']}\nA{idx+1}: {qa['answer']}\n\n"

        bio= io.BytesIO()
        bio.write(export_chat.encode())
        bio.seek(0)

        st.download_button(
            label="Export Chat History",
            data=bio,
            file_name="teaching_ai_chat_history.txt",
            mime="text/plain"
        )
    user_input = st.text_input("Your Question:", key="input_ata")

    if st.button("Ask", key="ask_button_ata"):
        if user_input.strip():
            with st.spinner("Thinking..."):
                response= generate_response(user_input, temperature= 0.3)
            st.session_state.history_ata.append({"question": user_input, "answer": response})
            st.experimental_rerun()
        else:
            print("No question has been asked yet. Please enter a question.")

    st.markdown("### Chat History")
    for qa in st.session_state.history_ata:
        st.markdown(f"**Q:** {qa['question']}")
        st.markdown(f"**A:** {qa['answer']}")
        st.markdown("---")

def generate_response(question, temperature=0.3):
    try:
        contents= [
            types.Content(
                role= "user",
                parts= [
                    types.Part.from_text(
                        text= "prompt"
                    )
                ]
            )
        ] 
        config_params= types.GenerateContentConfig(
            temperature= temperature,
        )
        response= client.generate_content(
            model= "gemini-2.0-flash",
            contents= contents,
            config= config_params
        )
        return response.text
    except Exception as e:
        st.error(f"An error occurred while generating the response: {e}")
        return "I'm sorry, I couldn't process your request at this time."
    
def generate_math_response(question, temperature=0.3):
    system_prompt= ("You are a maths mastermind, an exper in:"
    "-Algebra"
    "-Calculus"
    "-Geometry"
    "-Trigonometry"
    "-Statistics"
    "-Number Theory"
    "-Word Problems"
    "You provide clear, step-by-step solutions to complex math problems. Verify your answers and explain each step logically."
    )
    try:
        full_prompt= f"{system_prompt}\n\nMath Problem: {question}"
        contents= [
            types.Content(
                role= "user",
                parts= [
                    types.Part.from_text(
                        text= full_prompt
                    )
                ]
            )
        ]
        config_params= types.GenerateContentConfig(
            temperature= temperature,
        )   
        response= client.generate_content(
            model= "gemini-2.0-flash",
            contents= contents,
            config= config_params
        )
        return response.text
    except Exception as e:
        st.error(f"An error occurred while generating the math response: {e}")
        return "I'm sorry, I couldn't process your math request at this time."