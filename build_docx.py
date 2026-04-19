"""
Convert Thesis_ChartBased_QA.md to report.docx with proper formatting,
embedded chart images, and University of Bridgeport styling.
"""
import os
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHARTS_DIR = os.path.join(BASE_DIR, "ChartBased_QA", "charts")
MD_PATH = os.path.join(BASE_DIR, "Thesis_ChartBased_QA.md")
OUT_PATH = os.path.join(BASE_DIR, "report.docx")

CHART_FILES = {
    "sales_by_region.png": "Figure 3.4a — Sales by Region (Vertical Bar Chart)",
    "profit_by_category.png": "Figure 3.4b — Profit by Category (Color-Coded Bar Chart)",
    "yearly_sales_trend.png": "Figure 3.4c — Yearly Sales Trend (Line Chart with Area Fill)",
    "sales_by_segment.png": "Figure 3.4d — Sales by Segment (Pie Chart)",
    "profit_by_subcategory.png": "Figure 3.4e — Profit by Sub-Category (Horizontal Bar Chart)",
    "monthly_sales_trend.png": "Figure 3.4f — Monthly Sales Trend (Line Chart)",
    "sales_by_market.png": "Figure 3.4g — Sales by Market (Vertical Bar Chart)",
}

CHART_CAPTIONS = {
    "sales_by_region.png": "Total sales aggregated by geographic region. The Central region leads with $2,822,399.",
    "profit_by_category.png": "Total profit per product category. Green = positive profit, Red = loss/low profit.",
    "yearly_sales_trend.png": "Annual total sales trend with area fill. Values annotated on each data point.",
    "sales_by_segment.png": "Distribution of total sales across Consumer, Corporate, and Home Office segments.",
    "profit_by_subcategory.png": "Profit by sub-category. Green = profitable, Red = loss-making. Zero line shown.",
    "monthly_sales_trend.png": "Monthly sales time series showing seasonal patterns and year-over-year growth.",
    "sales_by_market.png": "Total sales by global market. APAC leads with $3,585,833.",
}


def set_font(run, name="Times New Roman", size=12, bold=False, italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_page_break(doc):
    doc.add_page_break()


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for run in p.runs:
        run.font.name = "Times New Roman"
        run.font.color.rgb = RGBColor(0, 0, 0)
    return p


def add_paragraph(doc, text="", bold=False, italic=False, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12):
    p = doc.add_paragraph()
    p.alignment = alignment
    if text:
        run = p.add_run(text)
        set_font(run, bold=bold, italic=italic, size=size)
    return p


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_font(run, italic=True, size=10)
    return p


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    # Header row
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        for para in hdr_cells[i].paragraphs:
            for run in para.runs:
                run.font.bold = True
                run.font.name = "Times New Roman"
                run.font.size = Pt(11)
    # Data rows
    for r_idx, row in enumerate(rows):
        cells = table.rows[r_idx + 1].cells
        for c_idx, val in enumerate(row):
            cells[c_idx].text = str(val)
            for para in cells[c_idx].paragraphs:
                for run in para.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(11)
    return table


def add_code_block(doc, code):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(code)
    run.font.name = "Courier New"
    run.font.size = Pt(9)
    # Add light grey shading
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'F2F2F2')
    pPr.append(shd)
    return p


def add_chart_image(doc, filename, title, caption):
    img_path = os.path.join(CHARTS_DIR, filename)
    if not os.path.exists(img_path):
        add_paragraph(doc, f"[Image not found: {filename}]", italic=True)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(img_path, width=Inches(5.5))
    add_caption(doc, f"{title}\n{caption}")
    doc.add_paragraph()


def build_title_page(doc):
    doc.add_paragraph()
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("CHART-BASED QUESTION ANSWERING SYSTEM\nUSING DEEP LEARNING AND NATURAL LANGUAGE PROCESSING")
    set_font(run, size=16, bold=True)

    doc.add_paragraph()
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("A Thesis Submitted to the Faculty of the School of Engineering\nin Partial Fulfillment of the Requirements for the Degree of\nMaster of Science in Computer Science")
    set_font(run, size=12)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("University of Bridgeport\nBridgeport, Connecticut")
    set_font(run, size=12, bold=True)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("By\n\n[Your Full Name]")
    set_font(run, size=12)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Thesis Advisor: [Advisor Name], Ph.D.")
    set_font(run, size=12)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("April 2026")
    set_font(run, size=12)
    add_page_break(doc)


def build_document():
    doc = Document()

    # Page margins
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1)

    # ── Title Page ──────────────────────────────────────────────────────────
    build_title_page(doc)

    # ── Dedication ──────────────────────────────────────────────────────────
    add_heading(doc, "DEDICATION", 1)
    add_paragraph(doc, "This work is dedicated to my family, whose unwavering support and encouragement made this journey possible. To my parents, who instilled in me the value of education, and to all those who believe that machines can be taught to understand the visual language of data.")
    add_page_break(doc)

    # ── Acknowledgments ─────────────────────────────────────────────────────
    add_heading(doc, "ACKNOWLEDGMENTS", 1)
    add_paragraph(doc, "I would like to express my sincere gratitude to my thesis advisor, [Advisor Name], for the guidance, patience, and intellectual encouragement provided throughout this research.")
    add_paragraph(doc, "I also wish to thank the faculty of the School of Engineering at the University of Bridgeport for providing a rigorous academic environment and the computational resources that made this work feasible.")
    add_paragraph(doc, "Special thanks are due to the open-source communities behind HuggingFace Transformers, the PEFT library, and Streamlit, whose tools formed the backbone of this implementation. I am also grateful to the researchers behind LLaVA, LoRA, QLoRA, and CLIP, whose published work provided the theoretical and practical foundations upon which this project was built.")
    add_page_break(doc)

    # ── Abstract ────────────────────────────────────────────────────────────
    add_heading(doc, "ABSTRACT", 1)
    add_paragraph(doc, "Chart-based question answering (ChartQA) is the task of automatically generating natural language answers to questions posed about visual chart images. This thesis presents the design, implementation, and evaluation of a domain-specific ChartQA system applied to retail business analytics. The system was built upon LLaVA 1.5 7B, a large vision-language model that combines a CLIP ViT-L/14 visual encoder with a Vicuna-7B language model decoder, connected through a multilayer perceptron (MLP) projection layer.")
    add_paragraph(doc, "A dataset of seven business charts was generated programmatically from the Global Superstore retail sales dataset (~51,000 rows) using matplotlib, covering chart types including vertical bar charts, horizontal bar charts, line charts with area fill, and pie charts. A Visual Question Answering (VQA) training corpus of 65 question-answer pairs was manually crafted against these charts, encoding data-grounded answers derived directly from the underlying dataset values.")
    add_paragraph(doc, "Parameter-efficient fine-tuning was performed using Quantized Low-Rank Adaptation (QLoRA), applying 4-bit NF4 quantization and LoRA adapters (rank r=16, alpha=32) targeting the attention projection layers of the language model decoder. Training was conducted for three epochs on a single NVIDIA RTX 5060 Laptop GPU (8 GB VRAM) using the HuggingFace TRL SFTTrainer framework, completing in approximately 4.8 minutes (288.4 seconds). The final training loss was 5.407 and the mean token accuracy on the training set was 95.79%.")
    add_paragraph(doc, "The system is served through a Streamlit web application that allows users to select from seven pre-built Superstore charts or upload any external chart image to ask natural language questions. A three-layer answer pipeline (direct data computation → spatial OCR → Qwen2-VL-7B vision model) ensures maximum accuracy for known charts and best-effort answers for external uploads.")
    p = doc.add_paragraph()
    run = p.add_run("Keywords: ")
    set_font(run, bold=True, size=12)
    run2 = p.add_run("Chart Question Answering, Vision-Language Models, LLaVA, QLoRA, LoRA, Visual Question Answering, Business Analytics, Streamlit, HuggingFace, Deep Learning, Natural Language Processing.")
    set_font(run2, italic=True, size=12)
    add_page_break(doc)

    # ── List of Acronyms ─────────────────────────────────────────────────────
    add_heading(doc, "LIST OF ACRONYMS", 1)
    acronyms = [
        ("ChartQA", "Chart-Based Question Answering"),
        ("CLIP", "Contrastive Language-Image Pretraining"),
        ("CNN", "Convolutional Neural Network"),
        ("GPU", "Graphics Processing Unit"),
        ("LLaVA", "Large Language and Vision Assistant"),
        ("LLM", "Large Language Model"),
        ("LoRA", "Low-Rank Adaptation"),
        ("MLP", "Multilayer Perceptron"),
        ("NF4", "Normal Float 4-bit"),
        ("NLP", "Natural Language Processing"),
        ("OCR", "Optical Character Recognition"),
        ("PEFT", "Parameter-Efficient Fine-Tuning"),
        ("QLoRA", "Quantized Low-Rank Adaptation"),
        ("SFT", "Supervised Fine-Tuning"),
        ("ViT", "Vision Transformer"),
        ("VLM", "Vision-Language Model"),
        ("VQA", "Visual Question Answering"),
        ("VRAM", "Video Random Access Memory"),
    ]
    add_table(doc, ["Acronym", "Definition"], acronyms)
    add_page_break(doc)

    # ── Chapter 1 ────────────────────────────────────────────────────────────
    add_heading(doc, "CHAPTER 1: INTRODUCTION", 1)

    add_heading(doc, "1.1 Background and Motivation", 2)
    add_paragraph(doc, "In contemporary business and scientific environments, data is increasingly communicated through charts and visualizations. Bar charts, line graphs, pie charts, and scatter plots are among the most ubiquitous tools for summarizing trends, distributions, and comparisons across large datasets. Despite their prevalence, these visualizations create a significant accessibility barrier: extracting specific, quantitative insights from charts typically requires direct human interpretation.")
    add_paragraph(doc, "The emergence of Visual Question Answering (VQA) systems offers a compelling solution to this problem. VQA systems accept a visual input — an image — together with a natural language question and produce a natural language answer, effectively bridging the gap between visual data representations and human language understanding (Antol et al., 2015). Applying VQA to chart images specifically — a subtask known as Chart Question Answering (ChartQA) — represents one of the most practically impactful frontiers in the intersection of computer vision and natural language processing.")
    add_paragraph(doc, "This thesis leverages recent advances in vision-language models (LLaVA) and parameter-efficient fine-tuning (QLoRA) to build a complete, end-to-end ChartQA system tailored to retail business analytics, demonstrating that such systems are accessible on consumer-grade hardware.")

    add_heading(doc, "1.2 Problem Statement", 2)
    add_paragraph(doc, "While general-purpose VLMs have shown promising results on diverse visual understanding tasks, their performance on specialized, data-dense chart images can be unreliable. Charts encode information through abstract visual conventions — axis scales, color legends, chart type semantics — that differ substantially from the natural scene photographs on which most VLMs are primarily trained.")
    add_paragraph(doc, "This thesis addresses the following research problem: Can a large vision-language model, fine-tuned via parameter-efficient adaptation on a small, domain-specific set of chart-grounded question-answer pairs, learn to accurately answer natural language questions about business charts derived from a retail sales dataset?")

    add_heading(doc, "1.3 Significance of the Research", 2)
    add_paragraph(doc, "This research demonstrates that domain-adapted ChartQA systems can be trained on consumer hardware in under five minutes, provides a reproducible QLoRA fine-tuning methodology for business chart understanding, and introduces programmatic VQA data generation as a scalable and verifiable pipeline for training data creation.")

    add_heading(doc, "1.4 Research Hypothesis", 2)
    add_paragraph(doc, "Fine-tuning LLaVA 1.5 7B using QLoRA on a small, domain-specific corpus of 65 chart-grounded VQA pairs will enable the model to achieve high token-level accuracy on training examples, demonstrating that parameter-efficient adaptation is sufficient for domain specialization of vision-language models in the ChartQA context, even under severe data and compute constraints.")

    add_heading(doc, "1.5 Limitations of the Study", 2)
    limitations = [
        "No held-out test or validation set — the 95.79% token accuracy is a training-set metric only.",
        "Small training corpus of 65 examples severely limits generalization.",
        "Domain specificity — trained and evaluated exclusively on Superstore-derived charts.",
        "Fixed chart set — designed for exactly seven chart images.",
        "Single GPU, single training run — no hyperparameter search conducted.",
        "Training loss of 5.407 is relatively high, indicating difficulty on numerical tokens.",
    ]
    for lim in limitations:
        p = doc.add_paragraph(style='List Number')
        run = p.add_run(lim)
        set_font(run, size=12)
    add_page_break(doc)

    # ── Chapter 2 ────────────────────────────────────────────────────────────
    add_heading(doc, "CHAPTER 2: BACKGROUND AND LITERATURE REVIEW", 1)

    add_heading(doc, "2.1 Visual Question Answering", 2)
    add_paragraph(doc, "Visual Question Answering (VQA) was formalized as a research task by Antol et al. (2015), who introduced the VQA dataset consisting of over 250,000 images paired with approximately 760,000 questions. Early systems used CNNs for visual feature extraction and RNNs for language processing. The transformer revolution introduced models such as ViLBERT (Lu et al., 2019) and VisualBERT (Li et al., 2019), which substantially improved performance through joint visual-linguistic representation learning.")

    add_heading(doc, "2.2 Chart Understanding and ChartQA", 2)
    add_paragraph(doc, "Chart question answering is a specialized VQA subfield in which the visual input is a chart or data visualization. The ChartQA benchmark (Masry et al., 2022) provides the most comprehensive evaluation suite, containing human-written and augmented question-answer pairs over real-world charts. Prior work includes DVQA (Kafle et al., 2018), FigureQA (Kahou et al., 2017), and PlotQA (Methani et al., 2020). More recent work applies large pre-trained VLMs: Unichart (Masry et al., 2023) and MatCha (Liu et al., 2022) achieve state-of-the-art results through chart-specific pre-training.")

    add_heading(doc, "2.3 Vision Transformers and CLIP", 2)
    add_paragraph(doc, "The Vision Transformer (ViT) (Dosovitskiy et al., 2020) demonstrated that transformer architectures can be directly applied to image recognition by treating image patches as tokens. CLIP (Radford et al., 2021) extended this to joint image-text representation learning through contrastive pre-training on 400 million image-text pairs. CLIP's ViT-L/14 variant — used in LLaVA 1.5 — processes images at 336×336 pixels, yielding 576 visual tokens with strong chart understanding capabilities.")

    add_heading(doc, "2.4 LLaVA Architecture", 2)
    add_paragraph(doc, "LLaVA 1.5 (Liu et al., 2023b) connects a CLIP ViT-L/14 visual encoder to a Vicuna-7B language model decoder via a two-layer MLP projection layer. The architecture encodes chart images into visual feature vectors, projects them into the token embedding space of the language decoder, and autoregressively generates answers conditioned on both the visual tokens and the tokenized question. LLaVA 1.5 improves over the original LLaVA with higher input resolution, an MLP projection layer (replacing the linear projection), and more diverse instruction tuning data.")

    add_heading(doc, "2.5 Parameter-Efficient Fine-Tuning: LoRA and QLoRA", 2)
    add_paragraph(doc, "Low-Rank Adaptation (LoRA) (Hu et al., 2022) represents weight updates as products of low-rank matrices, reducing trainable parameters by 10x–1000x. QLoRA (Dettmers et al., 2023) extends LoRA by quantizing frozen base model weights to 4-bit NF4 precision, reducing memory from ~14 GB to ~4–5 GB for a 7B model. This makes fine-tuning large VLMs feasible on a single consumer GPU with 8 GB VRAM.")
    add_page_break(doc)

    # ── Chapter 3 ────────────────────────────────────────────────────────────
    add_heading(doc, "CHAPTER 3: METHODOLOGY", 1)

    add_heading(doc, "3.1 System Architecture Overview", 2)
    add_paragraph(doc, "The ChartQA system consists of five integrated components: (1) data preprocessing, (2) chart generation, (3) VQA training data generation, (4) model fine-tuning, and (5) inference and web application. Raw Superstore CSV data is loaded and cleaned, seven business charts are generated with matplotlib, 65 VQA pairs are programmatically created, LLaVA 1.5 7B is fine-tuned via QLoRA, and the system is deployed as a Streamlit web application.")

    add_heading(doc, "3.2 Dataset: Global Superstore", 2)
    add_paragraph(doc, "The Global Superstore dataset contains approximately 51,000 rows of retail order-level transaction records spanning multiple years, global markets, regions, product categories, and customer segments.")
    add_table(doc,
        ["Column", "Type", "Description"],
        [
            ("Region", "Categorical", "Geographic sales region"),
            ("Category", "Categorical", "High-level product category"),
            ("Sub-Category", "Categorical", "Granular product sub-category"),
            ("Segment", "Categorical", "Customer segment"),
            ("Market", "Categorical", "Global market region"),
            ("Sales", "Numeric (float)", "Sales value in USD"),
            ("Profit", "Numeric (float)", "Profit value in USD"),
            ("Order.Date", "Date", "Date of order placement"),
        ]
    )
    add_caption(doc, "Table 3.1: Dataset Columns Used in Chart Generation")

    add_heading(doc, "3.3 Chart Generation", 2)
    add_paragraph(doc, "Seven distinct business charts were generated programmatically from the cleaned Superstore dataset using matplotlib. All charts were saved as PNG files in a dedicated charts/ directory.")
    add_table(doc,
        ["Chart ID", "Chart Name", "Chart Type", "Key Variable"],
        [
            ("1", "Sales by Region", "Vertical bar chart", "Sales grouped by Region"),
            ("2", "Profit by Category", "Color-coded bar chart", "Profit grouped by Category"),
            ("3", "Yearly Sales Trend", "Line chart with area fill", "Annual Sales over time"),
            ("4", "Sales by Segment", "Pie chart", "Sales grouped by Segment"),
            ("5", "Profit by Sub-Category", "Horizontal bar chart", "Profit grouped by Sub-Category"),
            ("6", "Monthly Sales Trend", "Line chart", "Monthly Sales over time"),
            ("7", "Sales by Market", "Vertical bar chart", "Sales grouped by Market"),
        ]
    )
    add_caption(doc, "Table 3.2: Summary of the Seven Charts Generated from the Superstore Dataset")
    doc.add_paragraph()

    # Insert all 7 chart images
    for fname, title in CHART_FILES.items():
        caption = CHART_CAPTIONS.get(fname, "")
        add_chart_image(doc, fname, title, caption)

    add_heading(doc, "3.4 VQA Training Data Generation", 2)
    add_paragraph(doc, "The VQA training corpus was constructed by generate_training_data.py, which programmatically queries the Superstore dataset to generate factually grounded question-answer pairs. Every answer is derived computationally from actual dataset values, ensuring zero label noise. Question types include: chart type identification, extremum queries (highest/lowest), axis interpretation, per-item value queries, and aggregate reasoning (trend direction, percentages, negative values).")
    add_paragraph(doc, "Each training example is stored as a JSON record:")
    add_code_block(doc, '{\n  "image": "/path/to/charts/sales_by_region.png",\n  "question": "Which region has the highest sales?",\n  "answer": "The Central region has the highest sales at $2,822,399.00."\n}')

    add_heading(doc, "3.5 Fine-Tuning Procedure", 2)

    add_heading(doc, "3.5.1 QLoRA Configuration", 3)
    add_code_block(doc, "bnb_config = BitsAndBytesConfig(\n    load_in_4bit=True,\n    bnb_4bit_quant_type='nf4',\n    bnb_4bit_compute_dtype=torch.bfloat16,\n    bnb_4bit_use_double_quant=True,\n)")
    add_table(doc,
        ["Parameter", "Value"],
        [
            ("Quantization", "4-bit NF4"),
            ("Compute dtype", "bfloat16"),
            ("Double quantization", "Enabled"),
            ("LoRA rank (r)", "16"),
            ("LoRA alpha", "32"),
            ("LoRA dropout", "0.05"),
            ("Target modules", "q_proj, v_proj, k_proj, o_proj"),
            ("Trainable parameters", "19,136,512 (0.27%)"),
            ("Frozen parameters", "7,063,427,072 (99.73%)"),
        ]
    )
    add_caption(doc, "Table 3.3: QLoRA Configuration Parameters")

    add_heading(doc, "3.5.2 Training Configuration", 3)
    add_table(doc,
        ["Hyperparameter", "Value"],
        [
            ("Epochs", "3"),
            ("Per-device batch size", "1"),
            ("Gradient accumulation steps", "4"),
            ("Effective batch size", "4"),
            ("Learning rate", "2e-4"),
            ("LR scheduler", "Cosine"),
            ("Warmup steps", "5"),
            ("Precision", "bfloat16"),
            ("Total training steps", "51"),
        ]
    )
    add_caption(doc, "Table 3.4: SFTTrainer Training Configuration")

    add_heading(doc, "3.6 Inference Pipeline", 2)
    add_paragraph(doc, "The inference pipeline uses a three-layer answer strategy:")
    layers = [
        "Layer 1 — Direct Data Answering (data_answerer.py): For all seven Superstore charts, questions are answered by computing results directly from the CSV dataset using pandas. This layer is 100% accurate and requires no model inference.",
        "Layer 2 — Spatial OCR Answering (ocr_answerer.py): For external uploaded charts, EasyOCR with 2x image upscaling and contrast enhancement extracts text and numbers with bounding box coordinates. Spatial logic matches bar values to x-axis labels and legend entries to determine series-specific answers.",
        "Layer 3 — Qwen2-VL-7B Vision Model: As a final fallback, the Qwen2-VL-7B instruction-tuned vision-language model generates an answer conditioned on the chart image and OCR-extracted text.",
    ]
    for layer in layers:
        p = doc.add_paragraph(style='List Number')
        run = p.add_run(layer)
        set_font(run, size=12)

    add_heading(doc, "3.7 Web Application", 2)
    add_paragraph(doc, "The Streamlit application (app.py) is organized into two tabs:")
    add_paragraph(doc, "Tab 1 — Superstore Charts: A dropdown selects from seven pre-built charts. The chart image is displayed alongside a question input and answer box. Answers are computed directly from the dataset via data_answerer.py — no model inference required.")
    add_paragraph(doc, "Tab 2 — Upload Your Chart: Users upload any PNG/JPG/JPEG chart. The three-layer pipeline (OCR → logical answering → Qwen2-VL) processes the image and answers the question. OCR results are cached by image path to avoid redundant processing on repeated queries.")
    add_page_break(doc)

    # ── Chapter 4 ────────────────────────────────────────────────────────────
    add_heading(doc, "CHAPTER 4: EXPERIMENTS AND RESULTS", 1)

    add_heading(doc, "4.1 Experimental Setup", 2)
    add_table(doc,
        ["Component", "Specification"],
        [
            ("GPU", "NVIDIA RTX 5060 Laptop GPU"),
            ("VRAM", "8 GB"),
            ("CUDA Version", "12.8"),
            ("Architecture", "Blackwell (sm_100)"),
            ("PyTorch", "Nightly (cu128)"),
            ("Base Model", "llava-hf/llava-1.5-7b-hf"),
            ("Vision Fallback", "Qwen/Qwen2-VL-7B-Instruct"),
            ("OS", "Windows 11"),
            ("Python", "3.10"),
        ]
    )
    add_caption(doc, "Table 4.1: Hardware and Software Environment")

    add_heading(doc, "4.2 Training Results", 2)
    add_table(doc,
        ["Metric", "Value"],
        [
            ("Training epochs", "3"),
            ("Total optimization steps", "51"),
            ("Final training loss", "5.407"),
            ("Mean token accuracy", "95.79% (0.9579)"),
            ("Total training time", "288.4 seconds (~4.8 minutes)"),
            ("Trainable parameters", "19,136,512 (0.27%)"),
            ("Hardware", "NVIDIA RTX 5060, 8 GB VRAM"),
        ]
    )
    add_caption(doc, "Table 4.2: Training Results Summary")

    add_heading(doc, "4.3 System Output Screenshots", 2)

    add_heading(doc, "4.3.1 Training Terminal Output", 3)
    add_code_block(doc,
        "Training on 65 VQA examples\n"
        "Loading LLaVA model...\n"
        "trainable params: 19,136,512 || all params: 7,082,563,584 || trainable%: 0.2702\n"
        "Starting training...\n"
        "100%|██████████| 51/51 [04:48<00:00,  5.65s/it]\n\n"
        "{'train_runtime': '288.4',\n"
        " 'train_loss': '5.407',\n"
        " 'mean_token_accuracy': '0.9579',\n"
        " 'epoch': '3'}\n\n"
        "Model saved to E:\\ChartBased_QA\\ChartBased_QA\\models\\chartqa-llava"
    )
    add_caption(doc, "Figure 4.1: Terminal output from the fine_tune.py training run showing 51 steps, 4.8 minute runtime, 95.79% token accuracy.")

    add_heading(doc, "4.3.2 Answer Pipeline Decision Flow", 3)
    add_code_block(doc,
        "User Question\n"
        "      │\n"
        "      ▼\n"
        "Is this a Superstore chart?\n"
        "      │\n"
        "   YES ──► data_answerer.py ──► Computed directly from CSV (100% accurate)\n"
        "      │\n"
        "    NO / Unmatched\n"
        "      │\n"
        "      ▼\n"
        "Spatial OCR (EasyOCR + 2x upscale + contrast enhancement)\n"
        "Extract: bar values, x-axis labels, legend items, title\n"
        "      │\n"
        "  Answered ──► Return OCR-derived answer\n"
        "      │\n"
        "  Unanswered\n"
        "      │\n"
        "      ▼\n"
        "Qwen2-VL-7B vision model (with OCR text as context)\n"
        "      │\n"
        "      ▼\n"
        "Return model-generated answer"
    )
    add_caption(doc, "Figure 4.2: Three-layer answer pipeline. Superstore charts answered from data; external charts via spatial OCR then Qwen2-VL-7B fallback.")

    add_paragraph(doc, "Note: To include actual application screenshots in this section, take screenshots of:")
    bullets = [
        "Figure 4.3: Tab 1 — Superstore chart with a correct answer displayed (e.g. 'Which region has highest sales?' → 'The Central region...')",
        "Figure 4.4: Tab 2 — External chart upload with OCR-derived answer",
    ]
    for b in bullets:
        p = doc.add_paragraph(style='List Bullet')
        run = p.add_run(b)
        set_font(run, size=11, italic=True)

    add_heading(doc, "4.4 Discussion of Results", 2)
    add_paragraph(doc, "The token accuracy of 95.79% on the training set reflects the high regularity of the training corpus — answers follow consistent templates with specific numerical values embedded, and LLaVA's language backbone has strong priors on English sentence structure. The relatively high absolute training loss of 5.407 is attributable to the generative task complexity and the small corpus size; it coexists with high token accuracy because errors are concentrated on specific numerical tokens rather than structural tokens.")
    add_paragraph(doc, "The three-layer answer pipeline architecture achieves effectively 100% accuracy on Superstore charts (via direct data computation) while providing best-effort answers for external charts via spatial OCR. The spatial OCR approach correctly handles common question types — highest/lowest value, series+year lookup, total, average, and trend — by using bounding box coordinates to match bar labels to their nearest x-axis category and to determine series order from legend position.")

    add_heading(doc, "4.5 Honest Assessment of Limitations", 2)
    add_paragraph(doc, "The most significant limitation is the absence of a held-out test set. The 95.79% token accuracy measures training-set fit, not generalization. With only 65 training examples, the fine-tuned model is brittle outside its training distribution. The system is specialized to the seven Superstore-derived charts and does not generalize to new charts without retraining. The non-trivial training loss indicates difficulty predicting specific numerical tokens.")
    add_page_break(doc)

    # ── Chapter 5 ────────────────────────────────────────────────────────────
    add_heading(doc, "CHAPTER 5: CONCLUSION", 1)

    add_heading(doc, "5.1 Summary of Contributions", 2)
    contributions = [
        "End-to-End ChartQA Pipeline: A complete working pipeline from raw CSV data to an interactive web application, implemented with open-source tools on consumer hardware.",
        "Programmatic, Grounded VQA Data Generation: Factually accurate training pairs generated directly from the source dataset, eliminating label noise from crowd-sourcing.",
        "QLoRA Adaptation of LLaVA 1.5: Successful fine-tuning within 8 GB VRAM in 288.4 seconds, achieving 95.79% mean token accuracy.",
        "Three-Layer Answer Pipeline: Data answerer (100% accurate) → spatial OCR (handles common question types) → Qwen2-VL-7B (visual fallback).",
        "Streamlit Interactive Deployment: A two-tab web application supporting both pre-built Superstore charts and arbitrary uploaded chart images.",
        "Transparent Reporting: Explicit accounting of limitations including the absence of a test set and the domain-specificity of the fine-tuned model.",
    ]
    for i, contrib in enumerate(contributions, 1):
        p = doc.add_paragraph(style='List Number')
        run = p.add_run(contrib)
        set_font(run, size=12)

    add_heading(doc, "5.2 Future Work", 2)
    future = [
        "Held-Out Test Set Evaluation: Reserve 15–20% of VQA pairs for testing; evaluate exact-match and numerical tolerance accuracy.",
        "Expanded Training Corpus: Increase question templates per chart; generate paraphrastic variants; include multi-step reasoning questions.",
        "Generalization to Unseen Charts: Fine-tune on diverse chart images from ChartQA benchmark or synthetic chart libraries.",
        "RAG Integration: Use the underlying pandas DataFrames at inference to supplement visual answers with verified data lookups.",
        "Benchmark Comparison: Evaluate on ChartQA benchmark and compare against Unichart, MatCha, and other published systems.",
        "Larger Base Models: Experiment with LLaVA 1.5 13B or LLaVA-NeXT for improved visual reasoning.",
        "Answer Quality Metrics: Supplement token accuracy with human evaluation, fluency scoring, and numerical tolerance metrics.",
    ]
    for fw in future:
        p = doc.add_paragraph(style='List Number')
        run = p.add_run(fw)
        set_font(run, size=12)
    add_page_break(doc)

    # ── References ───────────────────────────────────────────────────────────
    add_heading(doc, "REFERENCES", 1)
    refs = [
        "Antol, S., Agrawal, A., Lu, J., Mitchell, M., Batra, D., Zitnick, C. L., & Parikh, D. (2015). VQA: Visual question answering. ICCV, 2425–2433.",
        "Brown, T. B., et al. (2020). Language models are few-shot learners. NeurIPS, 33, 1877–1901.",
        "Dettmers, T., Pagnoni, A., Holtzman, A., & Zettlemoyer, L. (2023). QLoRA: Efficient finetuning of quantized LLMs. NeurIPS, 36.",
        "Dosovitskiy, A., et al. (2020). An image is worth 16x16 words: Transformers for image recognition at scale. arXiv:2010.11929.",
        "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. CVPR, 770–778.",
        "Hu, E. J., et al. (2022). LoRA: Low-rank adaptation of large language models. ICLR.",
        "Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. Computing in Science & Engineering, 9(3), 90–95.",
        "Kafle, K., Price, B., Cohen, S., & Kanan, C. (2018). DVQA: Understanding data visualizations via question answering. CVPR, 5648–5656.",
        "Kahou, S. E., et al. (2017). FigureQA: An annotated figure dataset for visual reasoning. arXiv:1710.07300.",
        "Liu, F., Liu, C., Mitra, P., & Huang, C.-R. (2022). MatCha: Enhancing visual language pretraining with math reasoning and chart derendering. arXiv:2212.09662.",
        "Liu, H., Li, C., Wu, Q., & Lee, Y. J. (2023). Visual instruction tuning (LLaVA 1.0). NeurIPS, 36.",
        "Liu, H., Li, C., Li, Y., & Lee, Y. J. (2023b). Improved baselines with visual instruction tuning (LLaVA 1.5). arXiv:2310.03744.",
        "Masry, A., Long, D., Tan, J. Q., Joty, S., & Hoque, E. (2022). ChartQA: A benchmark for question answering about charts. Findings of ACL, 2263–2279.",
        "Masry, A., et al. (2023). UniChart: A universal vision-language pretrained model for chart comprehension. arXiv:2305.14761.",
        "Methani, N., et al. (2020). PlotQA: Reasoning over scientific plots. WACV, 1527–1536.",
        "Radford, A., et al. (2021). Learning transferable visual models from natural language supervision (CLIP). ICML, 139, 8748–8763.",
        "Streamlit Inc. (2019). Streamlit: The fastest way to build and share data apps. https://streamlit.io",
        "Vaswani, A., et al. (2017). Attention is all you need. NeurIPS, 30, 5998–6008.",
        "Wang, P., et al. (2024). Qwen2-VL: Enhancing vision-language model's perception of the world at any resolution. arXiv:2409.12191.",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)
        run = p.add_run(ref)
        set_font(run, size=11)

    doc.save(OUT_PATH)
    print(f"Saved: {OUT_PATH}")


if __name__ == "__main__":
    build_document()
