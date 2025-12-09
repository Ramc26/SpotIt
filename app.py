import streamlit as st
import difflib
import html
import json
import string
import re
from PIL import Image
import os

# --- CONFIGURATION & ASSETS ---
LOGO_PATH = "Logos/SpotIt_1.png"

# Load image for Favicon (Browser Tab)
try:
    icon_img = Image.open(LOGO_PATH)
except:
    icon_img = "🛡️" # Fallback if image not found

st.set_page_config(
    layout="wide", 
    page_title="SpotIt", 
    page_icon=icon_img
)

# --- 1. SESSION STATE ---
if 'num_columns' not in st.session_state:
    st.session_state.num_columns = 2  # Start with Ref + 1 Actual

if 'inputs' not in st.session_state:
    st.session_state.inputs = [""] * 5  # Buffer for up to 5 inputs

# --- 2. HELPER FUNCTIONS ---

def clean_text(text, ignore_case, ignore_punct):
    """Pre-processes text based on user settings."""
    if not text: return ""
    processed = text
    if ignore_case:
        processed = processed.lower()
    if ignore_punct:
        # Remove punctuation
        processed = processed.translate(str.maketrans('', '', string.punctuation))
    return processed

def format_json(text):
    """Attempts to prettify JSON text."""
    try:
        parsed = json.loads(text)
        return json.dumps(parsed, indent=4, sort_keys=True)
    except:
        return text

def add_column():
    if st.session_state.num_columns < 5:
        st.session_state.num_columns += 1

def remove_column():
    if st.session_state.num_columns > 2:
        st.session_state.num_columns -= 1
        st.session_state.inputs[st.session_state.num_columns] = ""

# --- 3. CORE LOGIC (With Stats) ---

def generate_multi_diff_html(inputs, count, ignore_case, ignore_punct):
    """
    Compares Reference (Input[0]) against all other active inputs.
    Returns: 
    1. HTML list for columns
    2. Stats list (Similarity %, Change Count) per column
    """
    
    # Pre-process the REFERENCE text
    raw_ref = inputs[0]
    clean_ref = clean_text(raw_ref, ignore_case, ignore_punct)
    ref_words = clean_ref.split()
    
    html_columns = []
    stats = [] # Store dicts: {'score': float, 'changes': int}
    
    # --- 1. Process Reference Column ---
    html_columns.append(f'<div class="content">{html.escape(raw_ref)}</div>')
    stats.append({'score': 1.0, 'changes': 0}) 
    
    # --- 2. Process Comparison Columns ---
    for i in range(1, count):
        raw_comp = inputs[i]
        clean_comp = clean_text(raw_comp, ignore_case, ignore_punct)
        comp_words = clean_comp.split()
        
        # Calculate Logic using CLEAN text
        matcher = difflib.SequenceMatcher(None, ref_words, comp_words)
        similarity = matcher.ratio()
        
        col_html = []
        changes_count = 0
        
        for opcode, a0, a1, b0, b1 in matcher.get_opcodes():
            seq_b = comp_words[b0:b1]
            content_b = html.escape(" ".join(seq_b))
            
            if opcode == 'equal':
                col_html.append(f'<span>{content_b} </span>')
            
            elif opcode == 'delete':
                deleted = html.escape(" ".join(ref_words[a0:a1]))
                col_html.append(f'<span class="del" title="Missing">[{deleted}]</span> ')
                changes_count += 1
                
            elif opcode == 'insert':
                col_html.append(f'<span class="add">{content_b} </span>')
                changes_count += 1
                
            elif opcode == 'replace':
                col_html.append(f'<span class="add">{content_b} </span>')
                changes_count += 1
        
        html_columns.append("".join(col_html))
        stats.append({'score': similarity, 'changes': changes_count})

    return html_columns, stats

# --- 4. UI COMPONENT ---

def render_multi_view(columns_html, stats_data):
    col_count = len(columns_html)
    grid_template = "1fr " * col_count
    
    cols_divs = ""
    
    for i, content in enumerate(columns_html):
        # Determine Header Title and Badge
        if i == 0:
            title = "REFERENCE"
            badge = '<span class="badge ref">MASTER</span>'
        else:
            score = stats_data[i]['score'] * 100
            changes = stats_data[i]['changes']
            title = f"ACTUAL #{i}"
            
            # Color code the score
            score_color = "#28a745" if score > 95 else "#ffc107" if score > 80 else "#dc3545"
            badge = f'<span class="badge" style="background:{score_color}">{score:.1f}% Match</span> <span class="meta">({changes} diffs)</span>'

        cols_divs += f"""
        <div class="column" id="col-{i}">
            <div class="col-header">
                <div class="title">{title}</div>
                <div>{badge}</div>
            </div>
            {content}
        </div>
        """

    html_template = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body {{ margin: 0; font-family: 'Segoe UI', monospace; font-size: 13px; }}
        .container {{
            display: grid; grid-template-columns: {grid_template};
            height: 600px; border: 1px solid #ccc; border-radius: 6px; overflow: hidden;
        }}
        .column {{
            padding: 10px; overflow-y: auto; border-right: 1px solid #eee;
            background: #fff; white-space: pre-wrap; word-wrap: break-word;
        }}
        .col-header {{
            position: sticky; top: 0; background: #f8f9fa; 
            padding: 10px; border-bottom: 2px solid #ddd;
            margin: -10px -10px 10px -10px; 
            display: flex; justify-content: space-between; align-items: center;
        }}
        .title {{ font-weight: bold; color: #555; }}
        .badge {{ padding: 2px 6px; border-radius: 4px; color: white; font-size: 11px; font-weight: bold; }}
        .badge.ref {{ background: #6c757d; }}
        .meta {{ font-size: 10px; color: #666; margin-left: 5px; }}
        
        .add {{ background-color: #e6ffec; color: #1e7e34; font-weight: bold; }}
        .del {{ background-color: #ffebe9; color: #d73a49; text-decoration: line-through; opacity: 0.8; }}
    </style>
    </head>
    <body>
        <div class="container">
            {cols_divs}
        </div>
        <script>
            const columns = document.querySelectorAll('.column');
            let isSyncing = false;
            columns.forEach(col => {{
                col.addEventListener('scroll', (e) => {{
                    if (!isSyncing) {{
                        isSyncing = true;
                        const percent = e.target.scrollTop / (e.target.scrollHeight - e.target.offsetHeight);
                        columns.forEach(other => {{
                            if (other !== e.target) {{
                                other.scrollTop = percent * (other.scrollHeight - other.offsetHeight);
                            }}
                        }});
                        setTimeout(() => isSyncing = false, 10);
                    }}
                }});
            }});
        </script>
    </body>
    </html>
    """
    st.components.v1.html(html_template, height=620)

# --- 5. MAIN APP LAYOUT ---

# Replaced st.title with st.image. Setting a fixed width to prevent vertical scrolling.
try:
    st.image(LOGO_PATH, width=500) # CHANGE: Changed from use_container_width=True to width=250
except:
    st.title("🛡️ SpotIt: Multi-Response Analyzer") # Fallback if image fails loading

# SIDEBAR SETTINGS
with st.sidebar:
    st.header("⚙️ Analysis Filters")
    st.info("These settings apply to ALL comparisons.")
    ignore_case = st.toggle("Ignore Case", help="Example: 'Success' == 'success'")
    ignore_punct = st.toggle("Ignore Punctuation", help="Example: 'Hello.' == 'Hello'")
    
    st.divider()
    st.caption("Utilities")
    if st.button("✨ Prettify JSON Inputs", type="secondary"):
         for i in range(st.session_state.num_columns):
            st.session_state.inputs[i] = format_json(st.session_state.inputs[i])
         st.rerun()
         
    if st.button("🗑️ Clear All", type="primary"):
        st.session_state.inputs = [""] * 5
        st.rerun()

# TOP CONTROLS (Add/Remove Columns)
c1, c2, c3 = st.columns([1, 1, 5])
with c1:
    if st.button("➕ Add Input"): add_column()
with c2:
    if st.button("➖ Remove"): remove_column()

st.write("") # Spacer

# DYNAMIC INPUT BOXES
cols = st.columns(st.session_state.num_columns)
for i, col in enumerate(cols):
    # Dynamic Labeling
    if i == 0:
        label = "📌 Reference (Expected)"
        ph = "Paste the Golden Master response here..."
    else:
        label = f"📝 Actual Output #{i}"
        ph = "Paste Postman/API response here..."
        
    with col:
        st.session_state.inputs[i] = st.text_area(
            label, 
            value=st.session_state.inputs[i],
            height=200, 
            key=f"in_{i}",
            placeholder=ph
        )

# RUN COMPARISON
if st.button("Analyze & Compare", type="primary", use_container_width=True):
    if not st.session_state.inputs[0]:
        st.warning("⚠️ You must provide a Reference text in the first box to compare against.")
    else:
        st.divider()
        
        # Calculate Logic & Generate HTML
        html_data, stats_data = generate_multi_diff_html(
            st.session_state.inputs, 
            st.session_state.num_columns,
            ignore_case,
            ignore_punct
        )
        
        # Render the Advanced View
        render_multi_view(html_data, stats_data)
        
        # Download Option
        report_text = f"ANALYSIS REPORT\nFilters: Case={ignore_case}, Punct={ignore_punct}\n\n"
        for i in range(1, len(stats_data)):
            report_text += f"ACTUAL #{i}: {stats_data[i]['score']*100:.1f}% Match ({stats_data[i]['changes']} Discrepancies)\n"
        
        st.download_button("📥 Download Summary", report_text, file_name="validation_report.txt")