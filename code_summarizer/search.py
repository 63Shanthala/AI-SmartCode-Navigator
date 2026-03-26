# code_summarizer/search.py

import streamlit as st

# Import config FIRST
from . import gemini_config
from .gemini_config import get_model

def semantic_code_search(code, query, model_name="models/gemini-2.5-flash"):
    """
    Performs a semantic search on the code based on a natural language query.
    """
    st.info("Performing semantic search...")

    prompt = f"""
    You are an expert code assistant. Your task is to answer a question about the
    following code snippet. Base your answer STRICTLY on the provided code.

    Do not answer if the code does not contain the information.
    First, provide a direct, natural language answer to the question.
    Then, if relevant, show the specific line(s) of code that support your answer.

    ---
    CODE CONTEXT:
```python
    {code}
```
    ---
    USER'S QUESTION:
    "{query}"
    ---
    
    ANSWER:
    """

    try:
        model_client = get_model(model_name)
        response = model_client.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        st.error(f"Error in search: {str(e)}")
        raise