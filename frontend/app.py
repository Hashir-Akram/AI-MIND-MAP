# frontend/app.py

import streamlit as st
import requests
from graphviz import Digraph

BACKEND_URL = "http://localhost:8000/generate"

st.set_page_config(page_title="AI Mind Map Generator", layout="wide")

st.title("🧠 AI Mind Map Generator for Business")
st.markdown("Generate professional mind maps from any topic using AI (Gemma via Ollama).")

topic = st.text_input("Enter a topic", placeholder="e.g., Cybersecurity, Digital Marketing")

if st.button("Generate Mind Map") and topic:
    with st.spinner("Thinking..."):
        try:
            response = requests.post(BACKEND_URL, json={"topic": topic})
            data = response.json()
        except Exception as e:
            st.error(f"Failed to connect to backend: {e}")
            st.stop()

    if "error" in data:
        st.error("AI failed to generate a valid mind map.")
        st.code(data.get("raw_output", ""), language="json")
    else:
        dot = Digraph(format='png')
        dot.attr(rankdir='LR', bgcolor="#f9f9f9", fontname="Helvetica")
        dot.attr('node', shape='note', style='filled', fontsize='10')

        root = data["topic"]
        dot.node(root, shape="ellipse", style="filled", fillcolor="#76b5c5", fontcolor="white")

        for sub in data.get("subtopics", []):
            sub_name = sub["name"]
            dot.node(sub_name, shape="box", style="filled", fillcolor="#a6dcef")
            dot.edge(root, sub_name)

            for child in sub.get("children", []):
                child_name = child["name"]
                explanation = child.get("explanation", "")
                label = f"{child_name}\n{explanation}" if explanation else child_name
                dot.node(child_name, label=label, shape="note", style="filled", fillcolor="#d3f8e2")
                dot.edge(sub_name, child_name)

        st.graphviz_chart(dot)

        with st.expander("📄 View Mind Map JSON"):
            st.json(data)
