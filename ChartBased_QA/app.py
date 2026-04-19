import os
import streamlit as st
from PIL import Image
from data_processor import load_data, clean_data
from chart_generator import generate_all_charts
from vision_pipeline import load_model, answer_question

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHARTS_DIR = os.path.join(BASE_DIR, "charts")

CHART_OPTIONS = {
    "Sales by Region": "sales_by_region.png",
    "Profit by Category": "profit_by_category.png",
    "Yearly Sales Trend": "yearly_sales_trend.png",
    "Sales by Segment": "sales_by_segment.png",
    "Profit by Sub-Category": "profit_by_subcategory.png",
    "Monthly Sales Trend": "monthly_sales_trend.png",
    "Sales by Market": "sales_by_market.png",
}


def get_model():
    if "model" not in st.session_state:
        with st.spinner("Loading AI model (first time only, ~30 seconds)..."):
            st.session_state.model, st.session_state.processor = load_model()
    return st.session_state.model, st.session_state.processor


@st.cache_data
def get_charts():
    df = load_data(os.path.join(BASE_DIR, "Data", "superstore.csv"))
    df = clean_data(df)
    generate_all_charts(df)


def main():
    st.set_page_config(page_title="ChartBased QA", page_icon="📊", layout="wide")
    st.title("📊 Chart-Based Question Answering")
    st.markdown("Ask natural language questions about any chart using deep learning.")

    # Generate Superstore charts on startup
    get_charts()

    tab1, tab2 = st.tabs(["📁 Superstore Charts", "⬆️ Upload Your Chart"])

    # ── Tab 1: Pre-built Superstore charts ──────────────────────────────────
    with tab1:
        st.markdown("Select one of the pre-built Superstore charts and ask a question.")
        col1, col2 = st.columns([1.2, 1])

        with col1:
            st.subheader("Select a Chart")
            chart_name = st.selectbox("Choose a chart:", list(CHART_OPTIONS.keys()))
            chart_path = os.path.join(CHARTS_DIR, CHART_OPTIONS[chart_name])

            if os.path.exists(chart_path):
                image = Image.open(chart_path)
                st.image(image, use_container_width=True)
            else:
                st.warning("Chart not found. Please regenerate charts.")

        with col2:
            st.subheader("Ask a Question")
            question1 = st.text_input("Type your question:", key="q1")

            if st.button("Get Answer", type="primary", key="btn1"):
                if not question1:
                    st.warning("Please enter a question.")
                elif not os.path.exists(chart_path):
                    st.error("Chart image not found.")
                else:
                    model, processor = get_model()
                    with st.spinner("Analyzing chart..."):
                        answer = answer_question(model, processor, chart_path, question1)
                    st.markdown("### Answer")
                    st.success(answer)

            st.markdown("---")
            st.markdown("**Example questions:**")
            st.markdown("- Which region has the highest sales?")
            st.markdown("- What type of chart is this?")
            st.markdown("- Which category is most profitable?")
            st.markdown("- Is the sales trend increasing or decreasing?")
            st.markdown("- What is the total sales value for the West region?")

    # ── Tab 2: Upload any external chart ────────────────────────────────────
    with tab2:
        st.markdown("Upload any chart image (PNG, JPG, JPEG) and ask a question about it.")
        col1, col2 = st.columns([1.2, 1])

        with col1:
            st.subheader("Upload a Chart")
            uploaded_file = st.file_uploader(
                "Choose a chart image",
                type=["png", "jpg", "jpeg"],
                help="Upload any bar chart, line chart, pie chart, or other visualization."
            )

            uploaded_image = None
            if uploaded_file is not None:
                uploaded_image = Image.open(uploaded_file).convert("RGB")
                st.image(uploaded_image, caption=uploaded_file.name, use_container_width=True)

        with col2:
            st.subheader("Ask a Question")
            question2 = st.text_input("Type your question about the uploaded chart:", key="q2")

            if st.button("Get Answer", type="primary", key="btn2"):
                if uploaded_file is None:
                    st.warning("Please upload a chart image first.")
                elif not question2:
                    st.warning("Please enter a question.")
                else:
                    tmp_path = os.path.join(BASE_DIR, "charts", "_uploaded_chart.png")
                    uploaded_image.save(tmp_path)

                    model, processor = get_model()
                    with st.spinner("Analyzing uploaded chart..."):
                        answer = answer_question(model, processor, tmp_path, question2, external=True)
                    st.markdown("### Answer")
                    st.success(answer)

            st.markdown("---")
            st.markdown("**Tips for best results:**")
            st.markdown("- Ask about visible elements: bars, lines, labels, titles")
            st.markdown("- Example: *What is the highest value in this chart?*")
            st.markdown("- Example: *What type of chart is this?*")
            st.markdown("- Example: *Which category has the lowest value?*")
            st.markdown("- Example: *What does the x-axis represent?*")


if __name__ == "__main__":
    main()
