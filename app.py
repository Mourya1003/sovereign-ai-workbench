import hashlib
import streamlit as st
from coordinator_agent import generate_combined_report
from image_agent import (
    load_image,
    image_info,
    grayscale_image,
    rotate_image,
    download_image,
    describe_image,
    answer_image_question
)
from document_agent import (
    extract_text,
    summarize_document,
    answer_question
)
from data_agent import (
    load_data,
    dataset_info,
    missing_values,
    statistical_summary,
    generate_insights,
    answer_data_question
)
# Page configuration
st.set_page_config(
    page_title="Sovereign AI Workbench",
    page_icon="🤖",
    layout="wide"
)

def reset_workflow():
    for key in ("doc_summary", "data_summary", "image_summary"):
        st.session_state.pop(key, None)
        st.session_state.pop(key + "_hash", None)
    st.session_state.pop("combined_report", None)
    st.session_state["upload_version"] = st.session_state.get("upload_version", 0) + 1
    st.session_state["workspace"] = "Home"
    st.session_state["confirm_reset"] = False
    st.session_state["reset_done"] = True


def save_result(key, value):
    if not isinstance(value, str) or not value.strip():
        st.warning("No analysis was returned. Check your AI model and try again.")
        st.stop()
    st.session_state[key] = value.strip()
    show_progress()


def show_progress():
    count = sum(bool(st.session_state.get(a[1])) for a in agents)
    status.caption(f"Report progress · {count} of 3 agents ready")
    meter.progress(count / 3)


def track_upload(upload, key):
    if upload is None:
        return
    digest = hashlib.sha256(upload.getbuffer()).hexdigest()
    if st.session_state.get(key + "_hash") != digest:
        st.session_state[key + "_hash"] = digest
        st.session_state.pop(key, None)
        st.session_state.pop("combined_report", None)
        show_progress()
    if not upload.size:
        st.warning("This file is empty. Choose a file with content.")
        st.stop()


def navigate(page):
    st.session_state["workspace"] = page


agents = [
    ("Document Agent", "doc_summary", "PDF · TXT", "Summarize a document and ask questions about its contents."),
    ("Data Agent", "data_summary", "CSV", "Explore a dataset, check missing values and chart a column."),
    ("Image Agent", "image_summary", "PNG · JPG · JPEG", "Describe an image or ask about the values in a chart."),
]
ready = sum(bool(st.session_state.get(key)) for _, key, _, _ in agents)
st.sidebar.title("Sovereign AI")
option = st.sidebar.radio("Select a workspace",
    ["Home"] + [a[0] for a in agents] + ["Multi-Agent Workflow"], key="workspace")
st.sidebar.divider()
status = st.sidebar.empty()
meter = st.sidebar.empty()
show_progress()
version = st.session_state.get("upload_version", 0)
if st.session_state.pop("reset_done", False):
    st.success("Workflow reset. You can start a new analysis.")
if st.session_state.get("confirm_reset"):
    st.sidebar.warning("Clear all three results and the report from this tab? Download your report first.")
    st.sidebar.button("Confirm reset", on_click=reset_workflow)
    st.sidebar.button("Cancel", on_click=st.session_state.update, args=({"confirm_reset": False},))
else:
    st.sidebar.button("Reset workflow", on_click=st.session_state.update, args=({"confirm_reset": True},))
if option != "Home":
    st.sidebar.button("Back to home", on_click=navigate, args=("Home",))

if option == "Home":
    st.title("Sovereign Agentic AI Workbench")
    st.write("Start with any file. To create a combined report, run all three agents in this tab.")
    for i, (col, agent) in enumerate(zip(st.columns(3), agents), 1):
        name, key, formats, description = agent
        with col:
            with st.container(border=True):
                st.caption(f"0{i}   /   {formats}")
                st.subheader(name)
                st.write(description)
                if st.session_state.get(key):
                    st.success("Ready for report")
                else:
                    st.caption("Awaiting analysis")
                st.button("Open " + name, on_click=navigate, args=(name,), use_container_width=True)

    with st.container(border=True):
        st.subheader("Multi-Agent Workflow")
        st.progress(ready / 3)
        pending = [name for name, key, _, _ in agents if not st.session_state.get(key)]
        if pending:
            st.write(f"{ready} of 3 agents ready. Still needed: " + ", ".join(pending) + ".")
        elif st.session_state.get("combined_report"):
            st.write("Your combined report is ready to review and download.")
        else:
            st.write("All three agents are ready. Open the workflow to generate your report.")
        st.button("Open workflow", type="primary", on_click=navigate, args=("Multi-Agent Workflow",))

# Document Agent
elif option == "Document Agent":

    st.header("📄 Document Agent")

    document = st.file_uploader(
        "Upload a document",
        type=["pdf", "txt"], key=f"pdf_{version}"
    )

    track_upload(document, "doc_summary")
    if document:
        try:
            text = extract_text(document)

            if text.strip():

                st.success("Text extracted successfully!")

                col1, col2 = st.columns(2)

                col1.metric("Total Words", len(text.split()))
                col2.metric("Total Characters", len(text))

                st.subheader("Extracted Text")

                st.text_area(
                    "Document Content",
                    text,
                    height=300
                )

                st.download_button(
                    "Download Extracted Text",
                    text,
                    file_name="extracted_text.txt",
                    mime="text/plain"
                )

                st.divider()

                # AI Summarization
                st.subheader("🤖 AI Document Summary")

                if len(text) > 6000:
                    st.info("AI uses the first 6000 characters.")

                if st.button("Generate AI Summary"):

                    with st.spinner("Generating summary..."):

                        summary = summarize_document(text)
                        save_result("doc_summary", summary)
                        st.session_state.pop("combined_report", None)

                        st.write(summary)

                st.divider()

                # AI Question Answering
                st.subheader("💬 Ask Questions About Document")

                question = st.text_input("Enter your question")

                if st.button("Get Answer"):

                    if question.strip():

                        with st.spinner("Finding answer..."):

                            answer = answer_question(text, question)

                            st.write(answer)

                    else:
                        st.warning("Please enter a question.")

            else:
                st.warning("No readable text found.")

        except Exception as e:
            st.error("Check that your PDF or TXT document opens correctly. If analysis failed, check that Ollama and your model are running.")
            with st.expander("Error details"):
                st.text(str(e))
# Data Agent
elif option == "Data Agent":

    st.header("📊 Data Agent")

    data = st.file_uploader(
        "Upload a CSV dataset",
        type=["csv"], key=f"csv_{version}"
    )

    track_upload(data, "data_summary")
    if data:

        try:
            df = load_data(data)
            if df.empty:
                st.warning("The CSV needs at least one data row below the header.")
                st.stop()

            st.success("Dataset loaded successfully!")

            # Dataset preview
            st.subheader("Dataset Preview")
            st.dataframe(df.head(10))

            # Dataset metrics
            info = dataset_info(df)

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Rows", info["Total Rows"])
            col2.metric("Total Columns", info["Total Columns"])
            col3.metric("Missing Values", info["Missing Values"])
            col4.metric("Duplicate Rows", info["Duplicate Rows"])

            # Missing values
            st.subheader("Missing Values")

            st.dataframe(
                missing_values(df).to_frame(
                    name="Missing Count"
                )
            )

            # Statistical summary
            st.subheader("Statistical Summary")

            st.dataframe(statistical_summary(df))

            # Data visualization
                        # Data visualization
            st.subheader("Data Visualization")

            numeric_columns = df.select_dtypes(
                include="number"
            ).columns.tolist()

            if numeric_columns:

                selected_column = st.selectbox(
                    "Select a numerical column",
                    numeric_columns
                )

                chart_type = st.selectbox(
                    "Select Chart Type",
                    ["Bar Chart", "Line Chart", "Area Chart"]
                )

                if chart_type == "Bar Chart":
                    st.bar_chart(df[selected_column])

                elif chart_type == "Line Chart":
                    st.line_chart(df[selected_column])

                elif chart_type == "Area Chart":
                    st.area_chart(df[selected_column])

            else:
                st.warning("No numerical columns found.")

            st.divider()

            # AI Data Insights
            st.subheader("🤖 AI Data Insights")

            if st.button("Generate AI Insights"):

                with st.spinner("AI is analyzing your dataset..."):

                    insights = generate_insights(df)
                    save_result("data_summary", insights)
                    st.session_state.pop("combined_report", None)

                    st.success("Insights generated successfully!")

                    st.write(insights)

            st.divider()

            # AI Dataset Question Answering
            st.subheader("💬 Ask Questions About Dataset")

            question = st.text_input(
                "Enter your dataset question"
            )

            if st.button("Get Data Answer"):

                if question.strip():

                    with st.spinner("Analyzing your question..."):

                        answer = answer_data_question(
                            df, question
                        )

                        st.write(answer)

                else:
                    st.warning("Please enter a question.")

        except Exception as e:
            st.error("Check that your CSV file opens correctly. If analysis failed, check that Ollama and your model are running.")
            with st.expander("Error details"):
                st.text(str(e))

# Image Agent
elif option == "Image Agent":

    st.header("🖼️ Image Agent")

    uploaded_image = st.file_uploader(
        "Upload an image",
        type=["png", "jpg", "jpeg"], key=f"png_{version}"
    )

    track_upload(uploaded_image, "image_summary")
    if uploaded_image:

        try:
            image = load_image(uploaded_image)

            st.success("Image uploaded successfully!")

            # Image information
            info = image_info(image)

            st.subheader("Image Information")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Width", info["Width"])
            col2.metric("Height", info["Height"])
            col3.metric("Format", info["Format"])
            col4.metric("Mode", info["Mode"])

            # Image operations
            operation = st.selectbox(
                "Select Image Operation",
                ["Original", "Grayscale", "Rotate"]
            )

            processed_image = image.copy()

            if operation == "Grayscale":

                processed_image = grayscale_image(image)

            elif operation == "Rotate":

                angle = st.slider(
                    "Select Rotation Angle",
                    0, 360, 90
                )

                processed_image = rotate_image(image, angle)

            # Display images
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Original Image")
                st.image(image, width=350)

            with col2:
                st.subheader("Processed Image")
                st.image(processed_image, width=350)

            # Download processed image
            st.download_button(
                label="Download Processed Image",
                data=download_image(processed_image),
                file_name="processed_image.png",
                mime="image/png"
            )

            st.divider()

            # AI Image Description
            st.subheader("🤖 AI Image Analysis")

            if st.button("Analyze Image"):

                with st.spinner("AI is analyzing the image..."):

                    description = describe_image(image)
                    save_result("image_summary", description)
                    st.session_state.pop("combined_report", None)

                    st.success("Image analyzed successfully!")

                    st.write(description)

            st.divider()

            # AI Image Question Answering
            st.subheader("💬 Ask Questions About Image")

            image_question = st.text_input(
                "Enter your image question"
            )

            if st.button("Get Image Answer"):

                if image_question.strip():

                    with st.spinner("Analyzing your question..."):

                        answer = answer_image_question(
                            image,
                            image_question
                        )

                        st.write(answer)

                else:
                    st.warning("Please enter a question.")

        except Exception as e:
            st.error("Check that your PNG or JPEG image opens correctly. If analysis failed, check that Ollama and your model are running.")
            with st.expander("Error details"):
                st.text(str(e))
    
# Multi-Agent Workflow
elif option == "Multi-Agent Workflow":

    st.header("🧠 Multi-Agent Workflow")

    st.write("Combine outputs from all three AI agents.")

    document = st.session_state.get("doc_summary", "")
    data = st.session_state.get("data_summary", "")
    image = st.session_state.get("image_summary", "")

    st.subheader("Agent Status")

    if document:
        st.success("Document Agent Ready")
    else:
        st.warning("Document Agent Pending")

    if data:
        st.success("Data Agent Ready")
    else:
        st.warning("Data Agent Pending")

    if image:
        st.success("Image Agent Ready")
    else:
        st.warning("Image Agent Pending")

    if st.button("Generate Combined Report"):

        if document and data and image:

            st.session_state.pop("combined_report", None)
            try:
                with st.spinner("Generating combined report..."):
                    result = generate_combined_report(document, data, image)
                if result and result.strip():
                    st.session_state["combined_report"] = result
                else:
                    st.warning("The AI returned an empty report. Please try again.")
            except Exception as error:
                st.error(f"Could not generate the report. {error}")

        else:
            st.warning("Complete all three agents first.")

    if "combined_report" in st.session_state:

        st.subheader("Final AI Report")

        report = st.session_state["combined_report"]

        st.markdown(report)

        st.download_button(
            "Download Report",
            report,
            "combined_report.txt",
            "text/plain"
        )

  