import streamlit as st
import tempfile
import os

from rag_pipeline import build_rag_pipeline, ask_question


# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Resume RAG Chatbot",
    page_icon="📄",
    layout="centered"
)


# --------------------------------------------------
# Application Title
# --------------------------------------------------

st.title("📄 Resume RAG Chatbot")

st.write(
    "Upload a resume and ask questions about the candidate."
)


# --------------------------------------------------
# Session State
# --------------------------------------------------

if "index" not in st.session_state:
    st.session_state.index = None

if "chunks" not in st.session_state:
    st.session_state.chunks = None

if "messages" not in st.session_state:
    st.session_state.messages = []


# --------------------------------------------------
# Resume Upload
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload Resume",
    type=["pdf", "docx"]
)


if uploaded_file is not None:

    st.success(
        f"Uploaded: {uploaded_file.name}"
    )

    if st.button("🔍 Analyze Resume"):

        with st.spinner("Processing resume..."):

            suffix = os.path.splitext(
                uploaded_file.name
            )[1]

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=suffix
            ) as temp_file:

                temp_file.write(
                    uploaded_file.getbuffer()
                )

                temp_path = temp_file.name

            try:

                # Build RAG pipeline
                index, chunks = build_rag_pipeline(
                    temp_path
                )

                # Store pipeline
                st.session_state.index = index
                st.session_state.chunks = chunks
                st.session_state.messages = []

                st.success(
                    "✅ Resume analyzed successfully!"
                )

            except Exception as e:

                st.error(
                    f"Error processing resume: {e}"
                )

            finally:

                # Delete temporary file
                if os.path.exists(temp_path):
                    os.remove(temp_path)


# --------------------------------------------------
# Chat Section
# --------------------------------------------------

if st.session_state.index is not None:

    st.subheader("💬 Ask Questions")


    # --------------------------------------------------
    # Display Previous Messages
    # --------------------------------------------------

    for message in st.session_state.messages:

        with st.chat_message(
            message["role"]
        ):

            st.write(
                message["content"]
            )

            # Display sources for assistant messages
            if (
                message["role"] == "assistant"
                and "sources" in message
            ):

                st.markdown(
                    "### 📚 Sources"
                )

                for source in message["sources"]:

                    st.write(
                        f"📄 **{source['source']}** "
                        f"— Page {source['page']}"
                    )


    # --------------------------------------------------
    # User Question
    # --------------------------------------------------

    question = st.chat_input(
        "Ask something about the resume..."
    )


    if question:

        # --------------------------------------------------
        # Display User Question
        # --------------------------------------------------

        st.session_state.messages.append(
            {
                "role": "user",
                "content": question
            }
        )

        with st.chat_message("user"):

            st.write(question)


        # --------------------------------------------------
        # Generate Answer
        # --------------------------------------------------

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    answer, sources = ask_question(
                        question,
                        st.session_state.index,
                        st.session_state.chunks
                    )


                    # Display answer
                    st.write(answer)


                    # --------------------------------------------------
                    # Display Sources
                    # --------------------------------------------------

                    st.markdown(
                        "### 📚 Sources"
                    )

                    for source in sources:

                        st.write(
                            f"📄 **{source['source']}** "
                            f"— Page {source['page']}"
                        )


                    # --------------------------------------------------
                    # Save Assistant Message
                    # --------------------------------------------------

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        }
                    )


                except Exception as e:

                    st.error(
                        f"Error generating answer: {e}"
                    )