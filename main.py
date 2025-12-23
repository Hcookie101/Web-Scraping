import streamlit as st
import json
import sqlite3
from scrape import scrape_website, clean_body_content, split_dom_content, extract_body_content
from parse import parse_with_ai  # Changed from ollama to a generic AI call

# --- DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect("recipes_vault.db", check_same_thread=False)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS recipes 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  name TEXT, 
                  data TEXT)''')
    conn.commit()
    conn.close()

def save_recipe_to_db(recipe_dict):
    conn = sqlite3.connect("recipes_vault.db", check_same_thread=False)
    c = conn.cursor()
    c.execute("INSERT INTO recipes (name, data) VALUES (?, ?)", 
              (recipe_dict.get("recipe_name", "Unknown"), json.dumps(recipe_dict)))
    conn.commit()
    conn.close()

def get_all_recipes():
    conn = sqlite3.connect("recipes_vault.db", check_same_thread=False)
    c = conn.cursor()
    c.execute("SELECT data FROM recipes ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return [json.loads(row[0]) for row in rows]

init_db()

# Page config - "centered" is often better for mobile reading
st.set_page_config(page_title="AI Recipe Vault", page_icon="💾", layout="centered")

# CSS to fix mobile button alignment
st.markdown("""
<style>
    div.stButton > button { width: 100%; }
    @media (max-width: 640px) {
        .main { padding: 10px; }
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.header("Saved in Vault 🗄️")
    saved_recipes = get_all_recipes()
    
    if not saved_recipes:
        st.info("No recipes yet.")
    else:
        for idx, saved in enumerate(saved_recipes):
            if st.button(f"📖 {saved['recipe_name']}", key=f"vault_{idx}"):
                st.session_state.current_recipe = saved

# --- MAIN UI ---
st.title("AI Recipe Vault 🥘")
url = st.text_input("Paste Recipe URL:", placeholder="https://example.com/pasta")

# Stack buttons on mobile, columns on desktop
col1, col2 = st.columns([1, 1])

with col1:
    if st.button("1. Scrape Site", type="primary"):
        if url:
            with st.spinner("Scraping..."):
                result = scrape_website(url)
                if result:
                    body_content = extract_body_content(result)
                    st.session_state.dom_content = clean_body_content(body_content)
                    st.success("Loaded!")
        else:
            st.error("Enter a URL")

with col2:
    if "dom_content" in st.session_state:
        if st.button("2. Extract & Save to Vault"):
            with st.spinner("AI is reading..."):
                dom_chunks = split_dom_content(st.session_state.dom_content)
                result_string = parse_with_ai(dom_chunks)
        
                data = json.loads(result_string) # Turn string back into Python dictionary
        
            if "error" in data:
                st.error(f"AI Error: {data['error']}")
            elif data.get("recipe_name"):
                save_recipe_to_db(data)
                st.session_state.current_recipe = data
                st.success("Saved!")
                st.rerun()
            else:
                st.warning("AI couldn't find a recipe in that text.")

st.divider()

# --- DISPLAY AREA ---
if "current_recipe" in st.session_state:
    recipe = st.session_state.current_recipe
    st.header(recipe.get("recipe_name", "Unknown"))
    
    # Use metrics that stack nicely
    m1, m2 = st.columns(2)
    m1.metric("Prep", recipe.get("prep_time", "N/A"))
    m2.metric("Cook", recipe.get("cook_time", "N/A"))
        
    st.subheader("Ingredients")
    for item in recipe.get("ingredients", []):
        st.markdown(f"- {item}")
        
    st.subheader("Instructions")
    for i, step in enumerate(recipe.get("instructions", []), 1):
        st.markdown(f"**{i}.** {step}")