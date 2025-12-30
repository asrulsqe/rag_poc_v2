"""
Streamlit Chat Application for RAG System.

A user-friendly chat interface for interacting with the RAG system.
"""

import streamlit as st
import requests
import base64
import json
import pandas as pd
from typing import Optional, List, Dict, Any
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_VERSION = "api/v1"


def get_api_url(endpoint: str) -> str:
    """Get full API URL for an endpoint."""
    return f"{API_BASE_URL}/{API_VERSION}/{endpoint}"


def check_api_health() -> Dict[str, Any]:
    """Check API health status."""
    try:
        response = requests.get(get_api_url("health"), timeout=5)
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"success": False, "message": str(e), "status": "unavailable"}


def send_rag_query(
    query: str,
    image_data: Optional[str] = None,
    chat_history: Optional[List[Dict[str, str]]] = None,
    top_k: int = 5,
    score_threshold: float = 0.0,
) -> Dict[str, Any]:
    """Send a RAG query to the API."""
    payload = {
        "query": query,
        "top_k": top_k,
        "score_threshold": score_threshold,
    }
    
    if image_data:
        payload["image_urls"] = [image_data]
    
    if chat_history:
        payload["chat_history"] = chat_history
    
    try:
        response = requests.post(
            get_api_url("rag/query"),
            json=payload,
            timeout=120,
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"success": False, "message": str(e), "response": None}


def analyze_image(prompt: str, image_data: str) -> Dict[str, Any]:
    """Analyze an image using the API."""
    payload = {
        "prompt": prompt,
        "image_urls": [image_data],
    }
    
    try:
        response = requests.post(
            get_api_url("image/analyze"),
            json=payload,
            timeout=120,
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"success": False, "message": str(e), "analysis": None}


def analyze_hazard(
    image_data: str,
    hazard_description: str = "",
    violation_description: str = "",
    sub_violation_description: str = "",
    quick_action_description: str = "",
    observation_tools_description: str = "",
    location_description: str = "",
) -> Dict[str, Any]:
    """Analyze hazard in image using the structured ExtractAndCompareHazard schema."""
    payload = {
        "image_urls": [image_data],
        "hazard_description": hazard_description or "No hazard description provided for comparison",
        "violation_description": violation_description or "No violation description provided for comparison",
        "sub_violation_description": sub_violation_description or "No sub-violation description provided for comparison",
        "quick_action_description": quick_action_description or "No quick action description provided",
        "observation_tools_description": observation_tools_description or "No observation tools description provided",
        "location_description": location_description or "No location description provided",
    }
    
    try:
        response = requests.post(
            get_api_url("hazard/analyze"),
            json=payload,
            timeout=180,  # Longer timeout for complex analysis
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"success": False, "message": str(e), "analysis": None}


def get_reference_data() -> Dict[str, Any]:
    """Get reference data for hazard analysis form."""
    try:
        response = requests.get(
            get_api_url("hazard/reference-data"),
            timeout=10,
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"violations": {}, "quick_actions": [], "observation_tools": [], "tbc": {}}


def get_tbc_labelling(
    image_data: str,
    hazard_description: str = "",
    violation_description: str = "",
    sub_violation_description: str = "",
    quick_action_description: str = "",
    observation_tools_description: str = "",
    location_description: str = "",
) -> Dict[str, Any]:
    """Get TBC labelling for a hazard image."""
    payload = {
        "image_urls": [image_data],
        "hazard_description": hazard_description or "No hazard description provided",
        "violation_description": violation_description or "No violation description provided",
        "sub_violation_description": sub_violation_description or "No sub-violation description provided",
        "quick_action_description": quick_action_description or "No quick action description provided",
        "observation_tools_description": observation_tools_description or "No observation tools description provided",
        "location_description": location_description or "No location description provided",
    }
    
    try:
        response = requests.post(
            get_api_url("hazard/tbc-label"),
            json=payload,
            timeout=180,  # Longer timeout for complex analysis
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"success": False, "message": str(e), "tbc_result": None}


def label_hazard(
    image_data: str,
    hazard_description: str = "",
    site: str = "",
) -> Dict[str, Any]:
    """Label a hazard image using the benchmark format."""
    payload = {
        "image_url": image_data,
        "hazard_description": hazard_description,
        "site": site,
    }
    
    try:
        response = requests.post(
            get_api_url("hazard/label"),
            json=payload,
            timeout=180,
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"success": False, "message": str(e)}


def batch_label_hazards(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Batch label hazard images."""
    payload = {"items": items}
    
    try:
        response = requests.post(
            get_api_url("hazard/label/batch"),
            json=payload,
            timeout=600,  # Longer timeout for batch processing
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"success": False, "message": str(e)}


def upload_document(content: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Upload a document to the vector database."""
    payload = {
        "content": content,
        "metadata": metadata or {},
    }
    
    try:
        response = requests.post(
            get_api_url("documents"),
            json=payload,
            timeout=30,
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"success": False, "message": str(e)}


def get_documents(limit: int = 100, offset: int = 0) -> Dict[str, Any]:
    """Get documents from the vector database."""
    try:
        response = requests.get(
            get_api_url("documents"),
            params={"limit": limit, "offset": offset},
            timeout=30,
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"success": False, "message": str(e), "documents": []}


def image_to_base64(uploaded_file) -> str:
    """Convert uploaded file to base64 data URL."""
    bytes_data = uploaded_file.getvalue()
    base64_data = base64.b64encode(bytes_data).decode()
    mime_type = uploaded_file.type or "image/jpeg"
    return f"data:{mime_type};base64,{base64_data}"


# Page configuration
st.set_page_config(
    page_title="RAG Chat System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .stChat {
        border-radius: 10px;
    }
    .status-healthy {
        color: green;
        font-weight: bold;
    }
    .status-unhealthy {
        color: red;
        font-weight: bold;
    }
    .context-document {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
    .score-badge {
        background-color: #4CAF50;
        color: white;
        padding: 2px 8px;
        border-radius: 10px;
        font-size: 0.8em;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "context_documents" not in st.session_state:
    st.session_state.context_documents = []

# Sidebar
with st.sidebar:
    st.title("⚙️ Settings")
    
    # API Settings
    st.subheader("API Configuration")
    api_url = st.text_input(
        "API Base URL",
        value=API_BASE_URL,
        help="Base URL of the RAG API"
    )
    
    # Check API health
    if st.button("Check API Health"):
        with st.spinner("Checking API health..."):
            health = check_api_health()
            if health.get("success"):
                st.success(f"✅ API is {health.get('status', 'healthy')}")
                if health.get("components"):
                    for component, status in health["components"].items():
                        st.text(f"  • {component}: {status}")
            else:
                st.error(f"❌ API unavailable: {health.get('message')}")
    
    st.divider()
    
    # RAG Settings
    st.subheader("RAG Settings")
    top_k = st.slider(
        "Number of Documents",
        min_value=1,
        max_value=20,
        value=5,
        help="Number of documents to retrieve"
    )
    
    score_threshold = st.slider(
        "Score Threshold",
        min_value=0.0,
        max_value=1.0,
        value=0.0,
        step=0.05,
        help="Minimum similarity score"
    )
    
    st.divider()
    
    # Clear Chat
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.session_state.chat_history = []
        st.session_state.context_documents = []
        st.rerun()

# Main content
st.title("🤖 RAG Chat System")
st.markdown("Chat with an AI assistant powered by Retrieval-Augmented Generation")

# Create tabs for different functionalities
tab_chat, tab_hazard, tab_labeling, tab_docs = st.tabs(["💬 Chat", "⚠️ Hazard Analysis", "🏷️ Hazard Labeling", "📄 Documents"])

with tab_chat:
    # Create two columns for chat and context
    col1, col2 = st.columns([2, 1])

    with col1:
        # Image Upload in chat area
        uploaded_image = st.file_uploader(
            "📷 Upload an image for analysis",
            type=["png", "jpg", "jpeg", "gif", "webp"],
            help="Upload an image to include in your query",
            key="chat_image_upload"
        )
        
        if uploaded_image:
            st.image(uploaded_image, caption="Uploaded Image", use_container_width=True)
        
        st.divider()
        
        # Display chat messages
        chat_container = st.container()
        
        with chat_container:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
                    
                    # Show image if attached
                    if message.get("image"):
                        st.image(message["image"], caption="Attached Image", width=200)
                    
                    # Show image analysis if available
                    if message.get("image_analysis"):
                        with st.expander("📷 Image Analysis"):
                            st.markdown(message["image_analysis"])

        # Chat input
        if prompt := st.chat_input("Ask me anything..."):
            # Prepare image data if uploaded
            image_data = None
            if uploaded_image:
                image_data = image_to_base64(uploaded_image)
            
            # Add user message to chat
            user_message = {
                "role": "user",
                "content": prompt,
                "image": uploaded_image if uploaded_image else None,
            }
            st.session_state.messages.append(user_message)
            
            # Display user message
            with st.chat_message("user"):
                st.markdown(prompt)
                if uploaded_image:
                    st.image(uploaded_image, caption="Attached Image", width=200)
            
            # Get AI response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    # Prepare chat history for API
                    api_chat_history = [
                        {"role": msg["role"], "content": msg["content"]}
                        for msg in st.session_state.chat_history
                    ]
                    
                    # Send query to API
                    result = send_rag_query(
                        query=prompt,
                        image_data=image_data,
                        chat_history=api_chat_history,
                        top_k=top_k,
                        score_threshold=score_threshold,
                    )
                    
                    if result.get("success"):
                        response_text = result.get("response", "No response generated.")
                        st.markdown(response_text)
                        
                        # Show image analysis if available
                        image_analysis = result.get("image_analysis")
                        if image_analysis:
                            with st.expander("📷 Image Analysis"):
                                st.markdown(image_analysis)
                        
                        # Store context documents
                        st.session_state.context_documents = result.get("context_documents", [])
                        
                        # Add assistant message
                        assistant_message = {
                            "role": "assistant",
                            "content": response_text,
                            "image_analysis": image_analysis,
                        }
                        st.session_state.messages.append(assistant_message)
                        
                        # Update chat history
                        st.session_state.chat_history.append(
                            {"role": "user", "content": prompt}
                        )
                        st.session_state.chat_history.append(
                            {"role": "assistant", "content": response_text}
                        )
                    else:
                        error_msg = f"Error: {result.get('message', 'Unknown error')}"
                        st.error(error_msg)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": error_msg,
                        })

    with col2:
        st.subheader("📚 Retrieved Context")
        
        if st.session_state.context_documents:
            for i, doc in enumerate(st.session_state.context_documents, 1):
                with st.expander(f"Document {i} (Score: {doc.get('score', 0):.2f})"):
                    st.markdown(f"**ID:** `{doc['id'][:8]}...`")
                    st.markdown(f"**Content:**\n{doc['content']}")
                    if doc.get("metadata"):
                        st.markdown(f"**Metadata:** `{doc['metadata']}`")
        else:
            st.info("Context documents will appear here after your first query.")
        
        st.divider()
        
        # Quick actions
        st.subheader("⚡ Quick Actions")
        
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("📷 Analyze Image Only"):
                if uploaded_image:
                    with st.spinner("Analyzing image..."):
                        image_data = image_to_base64(uploaded_image)
                        result = analyze_image(
                            "Describe this image in detail.",
                            image_data
                        )
                        if result.get("success"):
                            st.success("Analysis complete!")
                            st.markdown(result.get("analysis", "No analysis"))
                        else:
                            st.error(f"Failed: {result.get('message')}")
                else:
                    st.warning("Please upload an image first")
        
        with col_b:
            if st.button("🔍 Test Search"):
                with st.spinner("Testing search..."):
                    result = send_rag_query(
                        query="What is this about?",
                        top_k=3,
                    )
                    if result.get("success"):
                        docs = result.get("context_documents", [])
                        st.success(f"Found {len(docs)} documents")
                    else:
                        st.error("Search failed")

# Hazard Analysis Tab
with tab_hazard:
    st.subheader("⚠️ Safety Hazard Analysis")
    st.markdown("""
    Analyze safety hazards in images using the **ExtractAndCompareHazard** schema.
    The system will extract visual information and compare it with your provided descriptions.
    """)
    
    # Add refresh button for reference data
    col_refresh, col_status = st.columns([1, 3])
    with col_refresh:
        if st.button("🔄 Refresh Data", help="Reload reference data from backend"):
            st.session_state.reference_data = get_reference_data()
            st.rerun()
    
    # Initialize or load reference data
    if "reference_data" not in st.session_state or not st.session_state.reference_data.get("violations"):
        st.session_state.reference_data = get_reference_data()
    
    reference_data = st.session_state.reference_data
    
    # Show status
    with col_status:
        if reference_data.get("violations"):
            st.success(f"✅ Loaded {len(reference_data.get('violations', {}))} violation types, {len(reference_data.get('tbc', {}))} TBC categories")
        else:
            st.error("❌ Failed to load reference data. Make sure backend is running and click 'Refresh Data'")
    
    # Create two columns for form and results
    hazard_col1, hazard_col2 = st.columns([1, 1])
    
    with hazard_col1:
        st.markdown("### � Description Inputs")
        st.markdown("*Fill in the descriptions to compare with the image. Leave empty to skip comparison.*")
        
        hazard_desc = st.text_area(
            "Hazard Description",
            placeholder="e.g., Operator berdiri dekat bucket excavator aktif.",
            help="Describe the hazard visible in the image",
            key="hazard_desc"
        )
        
        # Violation selection with reference data
        violation_options = list(reference_data.get("violations", {}).keys())
        violation_desc = st.selectbox(
            "Violation Type",
            options=[""] + violation_options,
            help="Select the type of violation from the reference data",
            key="violation_desc"
        )
        
        # Sub-violation selection based on selected violation
        sub_violation_options = []
        if violation_desc and violation_desc in reference_data.get("violations", {}):
            sub_violation_options = reference_data["violations"][violation_desc]
        
        sub_violation_desc = st.selectbox(
            "Sub-Violation",
            options=[""] + sub_violation_options,
            help="Select the sub-violation based on the selected violation type",
            key="sub_violation_desc"
        )
        
        # Quick Action selection
        quick_action_options = reference_data.get("quick_actions", [])
        quick_action_desc = st.selectbox(
            "Quick Action",
            options=[""] + quick_action_options,
            help="Select the recommended quick action",
            key="quick_action_desc"
        )
        
        # Observation Tools selection
        observation_tools_options = reference_data.get("observation_tools", [])
        observation_tools_desc = st.selectbox(
            "Observation Tools",
            options=[""] + observation_tools_options,
            help="Select the observation tool used",
            key="observation_tools_desc"
        )
        
        # TBC (To Be Concerned) Category selection
        st.markdown("---")
        st.markdown("#### 🎯 TBC (To Be Concerned) Categorization")
        tbc_data = reference_data.get("tbc", {})
        tbc_topic_options = list(tbc_data.keys())
        tbc_topic = st.selectbox(
            "TBC Topic",
            options=[""] + tbc_topic_options,
            help="Select the TBC (To Be Concerned) topic category",
            key="tbc_topic"
        )
        
        # TBC Description based on selected topic
        tbc_description_options = []
        if tbc_topic and tbc_topic in tbc_data:
            tbc_description_options = tbc_data[tbc_topic]
        
        tbc_description = st.selectbox(
            "TBC Description",
            options=[""] + tbc_description_options,
            help="Select the specific TBC description for this safety concern",
            key="tbc_description"
        )
        
        st.markdown("---")
        
        location_desc = st.text_input(
            "Location Description",
            placeholder="e.g., Pit EFG, Front Dumping",
            help="Describe the location where the hazard was observed",
            key="location_desc"
        )
        
        # Analyze buttons
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            analyze_btn = st.button("🔍 Analyze Hazard", type="primary", use_container_width=True)
        with col_btn2:
            tbc_label_btn = st.button("🎯 Get TBC Label", type="secondary", use_container_width=True)
    
    with hazard_col2:
        st.markdown("### 📷 Image Upload & Results")
        
        # Image upload in right column
        hazard_image = st.file_uploader(
            "Upload an image for hazard analysis",
            type=["png", "jpg", "jpeg", "gif", "webp"],
            key="hazard_image_upload",
            help="Upload an image to analyze for safety hazards"
        )
        
        if hazard_image:
            st.image(hazard_image, caption="Uploaded Image", use_container_width=True)
        
        st.markdown("---")
        st.markdown("### 📊 Analysis Results")
        
        if analyze_btn:
            if not hazard_image:
                st.error("Please upload an image first!")
            else:
                with st.spinner("Analyzing hazard... This may take a moment."):
                    image_data = image_to_base64(hazard_image)
                    result = analyze_hazard(
                        image_data=image_data,
                        hazard_description=hazard_desc,
                        violation_description=violation_desc,
                        sub_violation_description=sub_violation_desc,
                        quick_action_description=quick_action_desc,
                        observation_tools_description=observation_tools_desc,
                        location_description=location_desc,
                    )
                    
                    if result.get("success"):
                        st.success("✅ Hazard analysis completed!")
                        
                        analysis = result.get("analysis")
                        if analysis:
                            # Store analysis in session state
                            st.session_state.hazard_analysis_result = analysis
                            
                            # Display Image Properties
                            with st.expander("📷 Image Properties", expanded=True):
                                img_props = analysis.get("image_properties", {})
                                col_a, col_b = st.columns(2)
                                with col_a:
                                    st.metric("Scale", img_props.get("scale", "N/A"))
                                    st.metric("Lighting", img_props.get("lighting", "N/A"))
                                with col_b:
                                    st.metric("Source", img_props.get("source", "N/A"))
                                    st.metric("Quality", img_props.get("image_quality", "N/A"))
                            
                            # Display Initial Interpretation
                            with st.expander("🔍 Initial Interpretation", expanded=True):
                                interp = analysis.get("initial_interpretation", {})
                                st.markdown(f"**Summary:** {interp.get('brief_summary', 'N/A')}")
                                st.markdown(f"**Risk Category:** `{interp.get('estimated_risk_category', 'N/A').upper()}`")
                                
                                if interp.get("main_hazard_potentials"):
                                    st.markdown("**Main Hazard Potentials:**")
                                    for h in interp.get("main_hazard_potentials", []):
                                        st.markdown(f"- {h}")
                            
                            # Display Comparison Results
                            with st.expander("📊 Comparison Results", expanded=True):
                                comp = analysis.get("comparison_result", {})
                                
                                # Description Check
                                desc_check = comp.get("description_check", {})
                                st.markdown("#### Description Check")
                                st.markdown(f"**Match Score:** `{desc_check.get('overall_match_score', 'N/A')}`")
                                st.markdown(f"**Reasoning:** {desc_check.get('reasoning', 'N/A')}")
                                
                                # Violation Check
                                viol_check = comp.get("violation_check", {})
                                st.markdown("#### Violation Check")
                                st.markdown(f"**Match Score:** `{viol_check.get('overall_match_score', 'N/A')}`")
                                suggestions = viol_check.get("suggestions", {})
                                if suggestions:
                                    st.markdown(f"**Suggested Violation:** {suggestions.get('violation_text', 'N/A')}")
                                    st.markdown(f"**Suggested Sub-Violation:** {suggestions.get('sub_violation_text', 'N/A')}")
                                
                                # Quick Action Check
                                qa_check = comp.get("quick_action_check", {})
                                st.markdown("#### Quick Action Check")
                                st.markdown(f"**Match Score:** `{qa_check.get('overall_match_score', 'N/A')}`")
                                st.markdown(f"**Suggested Action:** {qa_check.get('suggestions', 'N/A')}")
                                
                                # Observation Tools Check
                                obs_check = comp.get("observation_tools_check", {})
                                st.markdown("#### Observation Tools Check")
                                st.markdown(f"**Match Score:** `{obs_check.get('overall_match_score', 'N/A')}`")
                                st.markdown(f"**Suggested Tool:** {obs_check.get('suggestions', 'N/A')}")
                                
                                # Location Description Check
                                loc_check = comp.get("location_description_check", {})
                                st.markdown("#### Location Description Check")
                                st.markdown(f"**Match Score:** `{loc_check.get('overall_match_score', 'N/A')}`")
                                st.markdown(f"**Reasoning:** {loc_check.get('reasoning', 'N/A')}")
                            
                            # Display Analysis Results (Scores)
                            with st.expander("📈 Analysis Scores", expanded=False):
                                analysis_result = analysis.get("analysis_result", {})
                                final_score = analysis_result.get("final_score", 0)
                                
                                st.metric("Final Score", f"{final_score}/100")
                                
                                # Field Consistency
                                field_cons = analysis_result.get("field_consistency_analysis", {})
                                if field_cons:
                                    overall = field_cons.get("overall_score", {})
                                    st.markdown(f"**Field Consistency Score:** {overall.get('total', 'N/A')}/100")
                                
                                # Image Relevance
                                img_rel = analysis_result.get("image_relevance_analysis", {})
                                if img_rel:
                                    overall = img_rel.get("overall_score", {})
                                    st.markdown(f"**Image Relevance Score:** {overall.get('total', 'N/A')}/100")
                                
                                # Description Completeness
                                desc_comp = analysis_result.get("description_completeness_analysis", {})
                                if desc_comp:
                                    overall = desc_comp.get("overall_score", {})
                                    st.markdown(f"**Description Completeness Score:** {overall.get('total', 'N/A')}/100")
                            
                            # Display People & PPE
                            with st.expander("👷 People & PPE", expanded=False):
                                people = analysis.get("people_ppe", {})
                                st.metric("Person Count", people.get("person_count", 0))
                                
                                if people.get("activities"):
                                    st.markdown("**Activities:**")
                                    for a in people.get("activities", []):
                                        st.markdown(f"- {a}")
                                
                                ppe = people.get("ppe_equipment", {})
                                if ppe:
                                    st.markdown("**PPE Equipment:**")
                                    for ppe_name, ppe_data in ppe.items():
                                        if isinstance(ppe_data, dict):
                                            detected = "✅" if ppe_data.get("detected") else "❌"
                                            worn = "✅" if ppe_data.get("properly_worn") else "❌"
                                            st.markdown(f"- **{ppe_name.replace('_', ' ').title()}**: Detected {detected}, Worn {worn}")
                            
                            # Display Vehicles
                            with st.expander("🚗 Vehicles", expanded=False):
                                vehicles = analysis.get("vehicles", [])
                                if vehicles:
                                    for i, v in enumerate(vehicles, 1):
                                        st.markdown(f"**Vehicle {i}:** {v.get('type', 'Unknown')}")
                                        st.markdown(f"- Position: {v.get('position', 'N/A')}")
                                        st.markdown(f"- Status: {v.get('operation_status', 'N/A')}")
                                else:
                                    st.info("No vehicles detected")
                            
                            # Download full JSON
                            st.download_button(
                                "📥 Download Full Analysis (JSON)",
                                data=json.dumps(analysis, indent=2, ensure_ascii=False),
                                file_name="hazard_analysis.json",
                                mime="application/json",
                            )
                        else:
                            st.warning("Analysis completed but no structured data returned.")
                            if result.get("raw_response"):
                                with st.expander("Raw Response"):
                                    st.code(result.get("raw_response"))
                    else:
                        st.error(f"❌ Analysis failed: {result.get('message')}")
                        if result.get("raw_response"):
                            with st.expander("Raw Response (for debugging)"):
                                st.code(result.get("raw_response"))
        
        # Handle TBC Labelling button
        elif tbc_label_btn:
            if not hazard_image:
                st.error("Please upload an image first!")
            else:
                with st.spinner("Getting TBC label... This may take a moment."):
                    image_data = image_to_base64(hazard_image)
                    result = get_tbc_labelling(
                        image_data=image_data,
                        hazard_description=hazard_desc,
                        violation_description=violation_desc,
                        sub_violation_description=sub_violation_desc,
                        quick_action_description=quick_action_desc,
                        observation_tools_description=observation_tools_desc,
                        location_description=location_desc,
                    )
                    
                    if result.get("success"):
                        st.success("✅ TBC labelling completed!")
                        
                        tbc_result = result.get("tbc_result")
                        extraction_summary = result.get("extraction_summary", {})
                        
                        if tbc_result:
                            # Display TBC Result
                            with st.expander("🎯 TBC Labelling Result", expanded=True):
                                topic = tbc_result.get("topic")
                                description = tbc_result.get("description")
                                reasoning = tbc_result.get("reasoning", "")
                                
                                if topic and description:
                                    st.markdown(f"### 📌 Topic")
                                    st.info(topic)
                                    
                                    st.markdown(f"### 📝 Description")
                                    st.info(description)
                                    
                                    st.markdown(f"### 💭 Reasoning")
                                    st.markdown(reasoning)
                                else:
                                    st.warning("No matching TBC category found for this hazard.")
                                    st.markdown(f"**Reasoning:** {reasoning}")
                            
                            # Display Extraction Summary
                            if extraction_summary:
                                with st.expander("🔍 Extraction Summary", expanded=False):
                                    st.markdown(f"**Brief Summary:** {extraction_summary.get('brief_summary', 'N/A')}")
                                    
                                    hazards = extraction_summary.get('main_hazard_potentials', [])
                                    if hazards:
                                        st.markdown("**Main Hazard Potentials:**")
                                        for h in hazards:
                                            st.markdown(f"- {h}")
                                    
                                    st.markdown(f"**Risk Category:** `{extraction_summary.get('estimated_risk_category', 'N/A').upper()}`")
                            
                            # Store in session state
                            st.session_state.tbc_labelling_result = result
                            
                            # Download TBC result
                            st.download_button(
                                "📥 Download TBC Result (JSON)",
                                data=json.dumps(result, indent=2, ensure_ascii=False),
                                file_name="tbc_labelling_result.json",
                                mime="application/json",
                            )
                        else:
                            st.warning("TBC labelling completed but no structured data returned.")
                            if result.get("raw_response"):
                                with st.expander("Raw Response"):
                                    st.code(result.get("raw_response"))
                    else:
                        st.error(f"❌ TBC labelling failed: {result.get('message')}")
                        if result.get("raw_response"):
                            with st.expander("Raw Response (for debugging)"):
                                st.code(result.get("raw_response"))
        
        # Show previous analysis if available
        elif "hazard_analysis_result" in st.session_state:
            st.info("Previous analysis result is displayed. Upload a new image and click 'Analyze Hazard' to run a new analysis.")

# Hazard Labeling Tab (Benchmark Format)
with tab_labeling:
    st.subheader("🏷️ Hazard Labeling")
    st.markdown("""
    Generate hazard labels in **benchmark format** matching the CSV output structure.
    
    Output format:
    ```json
    {
        "topic": "TBC Category",
        "description": "Sub-description",
        "reasoning": "Explanation..."
    }
    ```
    """)
    
    labeling_col1, labeling_col2 = st.columns([1, 1])
    
    with labeling_col1:
        st.markdown("### 📷 Single Image Labeling")
        
        labeling_image = st.file_uploader(
            "Upload hazard image",
            type=["png", "jpg", "jpeg", "gif", "webp"],
            key="labeling_image_upload"
        )
        
        labeling_site = st.text_input(
            "Site Name (optional)",
            placeholder="e.g., MARINE, PIT-A",
            key="labeling_site"
        )
        
        labeling_description = st.text_area(
            "Hazard Description (optional)",
            placeholder="Enter hazard description for context...",
            height=100,
            key="labeling_description"
        )
        
        if labeling_image:
            st.image(labeling_image, caption="Uploaded Image", use_container_width=True)
        
        if st.button("🏷️ Generate Label", disabled=not labeling_image, key="generate_label_btn"):
            with st.spinner("Analyzing image and generating label..."):
                image_data = image_to_base64(labeling_image)
                result = label_hazard(
                    image_data=image_data,
                    hazard_description=labeling_description,
                    site=labeling_site,
                )
                
                if result.get("success"):
                    st.success("✅ Label generated successfully!")
                    
                    # Store result in session state
                    st.session_state.labeling_result = result
                else:
                    st.error(f"❌ Failed: {result.get('message')}")
                    if result.get("raw_response"):
                        with st.expander("Raw Response"):
                            st.code(result.get("raw_response"))
    
    with labeling_col2:
        st.markdown("### 📊 Labeling Result")
        
        if "labeling_result" in st.session_state:
            result = st.session_state.labeling_result
            
            # Display Label Result
            label = result.get("result_markdown_openai", {})
            if label:
                st.markdown("#### 🏷️ Generated Label")
                st.json(label)
                
                # Display as formatted text
                st.markdown(f"""
                **Topic:** {label.get('topic', 'N/A')}  
                **Description:** {label.get('description', 'N/A')}  
                **Reasoning:** {label.get('reasoning', 'N/A')}
                """)
                
                # Download button for label
                st.download_button(
                    "📥 Download Label (JSON)",
                    data=json.dumps(label, indent=2, ensure_ascii=False),
                    file_name="hazard_label.json",
                    mime="application/json",
                    key="download_label"
                )
            
            # Display Extraction Result
            extraction = result.get("extraction_result", {})
            if extraction:
                with st.expander("📋 Full Extraction Result"):
                    st.json(extraction)
                    
                    # Download button for extraction
                    st.download_button(
                        "📥 Download Extraction (JSON)",
                        data=json.dumps(extraction, indent=2, ensure_ascii=False),
                        file_name="hazard_extraction.json",
                        mime="application/json",
                        key="download_extraction"
                    )
        else:
            st.info("Upload an image and click 'Generate Label' to see results here.")
    
    st.divider()
    
    # Batch Processing Section
    st.markdown("### 📁 Batch Processing")
    st.markdown("Upload a CSV file with image URLs to process multiple hazards at once.")
    
    batch_file = st.file_uploader(
        "Upload CSV file",
        type=["csv"],
        help="CSV should have columns: Image URL, Hazard Description (optional), Site (optional)",
        key="batch_csv_upload"
    )
    
    if batch_file:
        try:
            df = pd.read_csv(batch_file)
            st.write(f"Loaded {len(df)} rows")
            st.dataframe(df.head(10))
            
            # Column mapping
            st.markdown("#### Column Mapping")
            col_map1, col_map2, col_map3 = st.columns(3)
            
            with col_map1:
                image_col = st.selectbox(
                    "Image URL Column",
                    options=df.columns.tolist(),
                    key="batch_image_col"
                )
            
            with col_map2:
                desc_col = st.selectbox(
                    "Description Column (optional)",
                    options=["(None)"] + df.columns.tolist(),
                    key="batch_desc_col"
                )
            
            with col_map3:
                site_col = st.selectbox(
                    "Site Column (optional)",
                    options=["(None)"] + df.columns.tolist(),
                    key="batch_site_col"
                )
            
            # Process limit
            max_rows = st.slider(
                "Max rows to process",
                min_value=1,
                max_value=min(100, len(df)),
                value=min(10, len(df)),
                key="batch_max_rows"
            )
            
            if st.button("🚀 Process Batch", key="process_batch_btn"):
                with st.spinner(f"Processing {max_rows} images..."):
                    items = []
                    for idx, row in df.head(max_rows).iterrows():
                        item = {
                            "image_url": row[image_col],
                        }
                        if desc_col != "(None)" and desc_col in df.columns:
                            item["hazard_description"] = row.get(desc_col, "")
                        if site_col != "(None)" and site_col in df.columns:
                            item["site"] = row.get(site_col, "")
                        items.append(item)
                    
                    result = batch_label_hazards(items)
                    
                    if result.get("success"):
                        st.success(f"✅ Processed {result.get('total_processed', 0)} items: {result.get('successful', 0)} successful, {result.get('failed', 0)} failed")
                        
                        # Store results
                        st.session_state.batch_results = result.get("results", [])
                        
                        # Create results DataFrame
                        results_df = pd.DataFrame(result.get("results", []))
                        st.dataframe(results_df)
                        
                        # Download results
                        csv_data = results_df.to_csv(index=False)
                        st.download_button(
                            "📥 Download Results (CSV)",
                            data=csv_data,
                            file_name="hazard_labeling_results.csv",
                            mime="text/csv",
                            key="download_batch_results"
                        )
                    else:
                        st.error(f"❌ Batch processing failed: {result.get('message')}")
                        
        except Exception as e:
            st.error(f"Error reading CSV: {e}")

# Documents Tab
with tab_docs:
    st.subheader("📄 Document Management")
    st.markdown("Manage documents in the vector database for RAG retrieval.")
    
    # Create two columns for add and view
    doc_col1, doc_col2 = st.columns([1, 1])
    
    with doc_col1:
        st.markdown("### ➕ Add Document")
        
        doc_content = st.text_area(
            "Document Content",
            height=200,
            placeholder="Enter document content...",
            key="doc_content_input"
        )
        doc_source = st.text_input(
            "Source (optional)", 
            placeholder="e.g., manual, wikipedia, safety-report",
            key="doc_source_input"
        )
        
        col_add, col_clear = st.columns(2)
        with col_add:
            if st.button("📤 Add Document", disabled=not doc_content, use_container_width=True):
                with st.spinner("Adding document..."):
                    metadata = {"source": doc_source} if doc_source else {}
                    result = upload_document(doc_content, metadata)
                    if result.get("success"):
                        st.success(f"✅ Document added: {result.get('document_ids', [''])[0][:8]}...")
                        st.balloons()
                    else:
                        st.error(f"❌ Failed: {result.get('message')}")
        
        with col_clear:
            if st.button("🗑️ Clear Form", use_container_width=True):
                st.rerun()
        
        st.divider()
        
        # Bulk upload section
        st.markdown("### 📁 Bulk Upload")
        uploaded_file = st.file_uploader(
            "Upload a text file",
            type=["txt", "md"],
            help="Upload a text or markdown file to add as a document"
        )
        
        if uploaded_file:
            file_content = uploaded_file.read().decode("utf-8")
            st.text_area("Preview", file_content[:500] + "..." if len(file_content) > 500 else file_content, height=100, disabled=True)
            
            if st.button("📤 Upload File Content"):
                with st.spinner("Uploading file content..."):
                    metadata = {"source": uploaded_file.name, "type": "file_upload"}
                    result = upload_document(file_content, metadata)
                    if result.get("success"):
                        st.success(f"✅ File content added: {result.get('document_ids', [''])[0][:8]}...")
                    else:
                        st.error(f"❌ Failed: {result.get('message')}")
    
    with doc_col2:
        st.markdown("### 📚 View Documents")
        
        # Document count and refresh
        col_refresh, col_count = st.columns([1, 2])
        with col_refresh:
            refresh_docs = st.button("🔄 Refresh", use_container_width=True)
        
        # Load documents on refresh or first load
        if refresh_docs or "loaded_documents" not in st.session_state:
            with st.spinner("Loading documents..."):
                result = get_documents(limit=50)
                if result.get("success"):
                    st.session_state.loaded_documents = result.get("documents", [])
                    st.session_state.total_documents = result.get("total", 0)
                else:
                    st.session_state.loaded_documents = []
                    st.session_state.total_documents = 0
                    st.error(f"❌ Failed: {result.get('message')}")
        
        with col_count:
            st.metric("Total Documents", st.session_state.get("total_documents", 0))
        
        # Display documents
        docs = st.session_state.get("loaded_documents", [])
        if docs:
            for doc in docs:
                with st.expander(f"📄 {doc['id'][:12]}..."):
                    st.markdown(f"**Full ID:** `{doc['id']}`")
                    st.markdown(f"**Content:**")
                    st.text(doc['content'][:500] + "..." if len(doc['content']) > 500 else doc['content'])
                    if doc.get("metadata"):
                        st.markdown(f"**Metadata:** `{doc['metadata']}`")
                    
                    # Delete button for each document
                    if st.button(f"🗑️ Delete", key=f"delete_{doc['id']}"):
                        with st.spinner("Deleting..."):
                            try:
                                response = requests.delete(f"{API_BASE_URL}/documents/{doc['id']}")
                                if response.status_code == 200:
                                    st.success("Document deleted!")
                                    st.rerun()
                                else:
                                    st.error("Failed to delete document")
                            except Exception as e:
                                st.error(f"Error: {e}")
        else:
            st.info("No documents found. Add some documents to get started!")
        
        st.divider()
        
        # Search documents
        st.markdown("### 🔍 Search Documents")
        search_query = st.text_input("Search query", placeholder="Enter search terms...")
        search_top_k = st.slider("Number of results", min_value=1, max_value=20, value=5, key="doc_search_top_k")
        
        if st.button("🔍 Search", disabled=not search_query):
            with st.spinner("Searching..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/search",
                        json={"query": search_query, "top_k": search_top_k}
                    )
                    if response.status_code == 200:
                        results = response.json()
                        if results.get("success"):
                            search_docs = results.get("documents", [])
                            st.success(f"Found {len(search_docs)} documents")
                            for i, doc in enumerate(search_docs, 1):
                                with st.expander(f"Result {i} (Score: {doc.get('score', 0):.3f})"):
                                    st.markdown(f"**ID:** `{doc['id'][:12]}...`")
                                    st.text(doc['content'])
                        else:
                            st.warning("No results found")
                    else:
                        st.error("Search failed")
                except Exception as e:
                    st.error(f"Error: {e}")

# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        RAG Chat System | Powered by LangGraph & FastAPI
    </div>
    """,
    unsafe_allow_html=True
)
