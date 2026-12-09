
import streamlit as st

from upload_handler import save_uploaded_files
from frontend_adapter import generate_answer
from backend.ingestion import ingest_pdf
from styles import apply_styles


# ==============================
# PAGE CONFIGURATION
# ==============================

st.set_page_config(
    page_title="AI Assistant",
    page_icon="🤖",
    layout="wide"
)

apply_styles()


# ==============================
# SESSION STATE
# ==============================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "saved_files" not in st.session_state:
    st.session_state.saved_files = []

if "document_names" not in st.session_state:
    st.session_state.document_names = []

if "upload_key" not in st.session_state:
    st.session_state.upload_key = 0

if "processing_message" not in st.session_state:
    st.session_state.processing_message = ""

if "ingestion_results" not in st.session_state:
    st.session_state.ingestion_results = []


# ==============================
# SIDEBAR
# ==============================

with st.sidebar:

    st.title("🤖 AI Assistant")
    st.caption("Document Workspace")

    st.divider()

    st.subheader("📂 Upload Documents")

    uploaded_files = st.file_uploader(
        "Upload PDF files",
        type=["pdf"],
        accept_multiple_files=True,
        key=f"uploader_{st.session_state.upload_key}"
    )

    if uploaded_files:

        st.info(f"{len(uploaded_files)} PDF(s) selected")

        if st.button(
            "Process PDFs",
            type="primary",
            use_container_width=True
        ):

            successful_files = []
            successful_names = []
            ingestion_results = []

            total_files = len(uploaded_files)

            progress_bar = st.progress(0)
            status_text = st.empty()

            for index, uploaded_file in enumerate(uploaded_files):

                status_text.info(
                    f"Processing {index + 1}/{total_files}: "
                    f"{uploaded_file.name}"
                )

                try:

                    # Save PDF locally
                    saved_paths = save_uploaded_files(
                        [uploaded_file]
                    )

                    if not saved_paths:
                        raise ValueError("PDF could not be saved")

                    # Nihal's actual ingestion pipeline
                    result = ingest_pdf(
                        uploaded_file.getvalue(),
                        uploaded_file.name
                    )

                    ingestion_results.append(result)

                    if result["status"] == "success":

                        successful_files.extend(saved_paths)

                        successful_names.append(
                            uploaded_file.name
                        )

                    else:

                        st.error(
                            f"{uploaded_file.name}: "
                            f"{result.get('message', 'Ingestion failed')}"
                        )

                except Exception as e:

                    ingestion_results.append({
                        "status": "error",
                        "document": uploaded_file.name,
                        "message": str(e)
                    })

                    st.error(
                        f"{uploaded_file.name}: {e}"
                    )

                progress_bar.progress(
                    (index + 1) / total_files
                )

            status_text.empty()

            st.session_state.ingestion_results = ingestion_results

            # Calculate successful ingestion statistics
            successful_results = [
                result
                for result in ingestion_results
                if result["status"] == "success"
            ]

            total_pages = sum(
                result["pages_processed"]
                for result in successful_results
            )

            total_chunks = sum(
                result["chunks_created"]
                for result in successful_results
            )

            if successful_files:

                st.session_state.saved_files = successful_files

                st.session_state.document_names = successful_names

                st.session_state.processing_message = (
                    f"{total_pages} pages processed | "
                    f"{total_chunks} chunks created"
                )

                # Start a new conversation
                st.session_state.messages = []

                st.success(
                    f"{len(successful_files)} of "
                    f"{total_files} PDFs processed successfully!"
                )

            else:

                st.error(
                    "No PDFs were successfully processed."
                )

    st.divider()

    # ==============================
    # AVAILABLE DOCUMENTS
    # ==============================

    st.subheader("📚 Available Documents")

    if st.session_state.saved_files:

        st.success(
            f"{len(st.session_state.saved_files)} PDFs available"
        )

        for name in st.session_state.document_names:
            st.write(f"📄 {name}")

        if st.session_state.processing_message:
            st.info(st.session_state.processing_message)

    else:
        st.caption("No documents available.")

    # ==============================
    # INGESTION DETAILS
    # ==============================

    if st.session_state.ingestion_results:

        with st.expander("Ingestion Details"):

            for result in st.session_state.ingestion_results:

                st.markdown(
                    f"**{result['document']}**"
                )

                if result["status"] == "success":

                    st.success("Ingestion successful")

                    st.write(
                        f"Pages: {result['pages_processed']}"
                    )

                    st.write(
                        f"Chunks: {result['chunks_created']}"
                    )

                else:

                    st.error(
                        result.get(
                            "message",
                            "Ingestion failed"
                        )
                    )

                st.divider()

    st.divider()

    # Clear chat
    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()

    # Remove documents from active session
    if st.button(
        "Remove All Documents",
        use_container_width=True,
        disabled=not st.session_state.saved_files
    ):

        st.session_state.saved_files = []
        st.session_state.document_names = []
        st.session_state.messages = []
        st.session_state.processing_message = ""
        st.session_state.ingestion_results = []

        st.session_state.upload_key += 1

        st.rerun()

    st.divider()

    st.caption("AI Assistant | Document Intelligence")


# ==============================
# MAIN INTERFACE
# ==============================

st.title("AI Assistant")

st.caption(
    "Upload documents, explore information "
    "and ask intelligent questions."
)


# ==============================
# DASHBOARD METRICS
# ==============================

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Available PDFs",
        len(st.session_state.saved_files)
    )

with col2:

    question_metric = st.empty()

    question_metric.metric(
        "Questions Asked",
        sum(
            msg["role"] == "user"
            for msg in st.session_state.messages
        )
    )

st.divider()


# ==============================
# WELCOME SCREEN
# ==============================

selected_question = None

welcome = st.empty()

if not st.session_state.messages:

    with welcome.container():

        st.markdown(
            "## How can I help you today?"
        )

        if not st.session_state.saved_files:

            st.info(
                "Upload and process PDF documents "
                "using the sidebar to get started."
            )

        else:

            st.write(
                "Ask your own question or select "
                "one of the suggestions below."
            )

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "📄 Summarize Documents",
                    use_container_width=True
                ):

                    selected_question = (
                        "Summarize the uploaded documents."
                    )

                if st.button(
                    "🔍 Compare Documents",
                    use_container_width=True
                ):

                    selected_question = (
                        "Compare the uploaded documents."
                    )

            with col2:

                if st.button(
                    "💡 Extract Key Findings",
                    use_container_width=True
                ):

                    selected_question = (
                        "What are the key findings "
                        "in the uploaded documents?"
                    )

                if st.button(
                    "📋 Important Points",
                    use_container_width=True
                ):

                    selected_question = (
                        "List the most important points "
                        "from the uploaded documents."
                    )


# ==============================
# DISPLAY CHAT HISTORY
# ==============================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==============================
# CHAT INPUT
# ==============================

user_input = st.chat_input(
    "Ask a question about your documents...",
    disabled=not st.session_state.saved_files
)

prompt = selected_question or user_input


# ==============================
# ANSWER GENERATION
# ==============================

if prompt and st.session_state.saved_files:

    welcome.empty()

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # Update question count
    question_metric.metric(
        "Questions Asked",
        sum(
            msg["role"] == "user"
            for msg in st.session_state.messages
        )
    )

    # Display user message
    with st.chat_message("user"):

        st.markdown(prompt)

    # Generate assistant response
    with st.chat_message("assistant"):

        try:

            with st.spinner("Analyzing documents..."):

                response = generate_answer(
                    prompt,
                    st.session_state.saved_files
                )

            st.markdown(response)

        except Exception as e:

            response = (
                "Unable to generate an answer. "
                "Please try again."
            )

            st.error(response)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })
