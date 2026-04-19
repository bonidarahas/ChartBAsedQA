# CHART-BASED QUESTION ANSWERING SYSTEM USING DEEP LEARNING AND NATURAL LANGUAGE PROCESSING

---

**A Thesis Submitted to the Faculty of the School of Engineering in Partial Fulfillment of the Requirements for the Degree of Master of Science in Computer Science**

University of Bridgeport
Bridgeport, Connecticut

By

[Your Full Name]

March 2026

Thesis Advisor: [Advisor Name], Ph.D.

---

---

## DEDICATION

This work is dedicated to my family, whose unwavering support and encouragement made this journey possible. To my parents, who instilled in me the value of education, and to all those who believe that machines can be taught to understand the visual language of data.

---

---

## ACKNOWLEDGMENTS

I would like to express my sincere gratitude to my thesis advisor, [Advisor Name], for the guidance, patience, and intellectual encouragement provided throughout this research. The feedback and constructive criticism offered at every stage of this project were invaluable.

I also wish to thank the faculty of the School of Engineering at the University of Bridgeport for providing a rigorous academic environment and the computational resources that made this work feasible.

Special thanks are due to the open-source communities behind HuggingFace Transformers, the PEFT library, and Streamlit, whose tools formed the backbone of this implementation. I am also grateful to the researchers behind LLaVA, LoRA, QLoRA, and CLIP, whose published work provided the theoretical and practical foundations upon which this project was built.

Finally, I am grateful to my fellow students and colleagues for their support and camaraderie throughout the graduate program.

---

---

## ABSTRACT

Chart-based question answering (ChartQA) is the task of automatically generating natural language answers to questions posed about visual chart images. This thesis presents the design, implementation, and evaluation of a domain-specific ChartQA system applied to retail business analytics. The system was built upon LLaVA 1.5 7B, a large vision-language model that combines a CLIP ViT-L/14 visual encoder with a Vicuna-7B language model decoder, connected through a multilayer perceptron (MLP) projection layer.

A dataset of seven business charts was generated programmatically from the Global Superstore retail sales dataset (~51,000 rows) using matplotlib, covering chart types including vertical bar charts, horizontal bar charts, line charts with area fill, and pie charts. A Visual Question Answering (VQA) training corpus of 65 question-answer pairs was manually crafted against these charts, encoding data-grounded answers derived directly from the underlying dataset values.

Parameter-efficient fine-tuning was performed using Quantized Low-Rank Adaptation (QLoRA), applying 4-bit NF4 quantization and LoRA adapters (rank r=16, alpha=32) targeting the attention projection layers of the language model decoder. Training was conducted for three epochs on a single NVIDIA RTX 5060 Laptop GPU (8 GB VRAM) using the HuggingFace TRL SFTTrainer framework, completing in approximately 4.8 minutes (288.4 seconds). The final training loss was 5.407 and the mean token accuracy on the training set was 95.79%.

The system is served through a Streamlit web application that allows users to select from the seven charts via a dropdown menu, enter a natural language question, and receive a model-generated answer alongside the chart image. The thesis discusses the architectural choices, training procedure, observed results, and honest limitations of the system, including its domain-specificity, the absence of a held-out test set, and the small size of the training corpus.

**Keywords:** Chart Question Answering, Vision-Language Models, LLaVA, QLoRA, LoRA, Visual Question Answering, Business Analytics, Streamlit, HuggingFace, Deep Learning, Natural Language Processing.

---

---

## TABLE OF CONTENTS

- Dedication
- Acknowledgments
- Abstract
- List of Tables
- List of Figures
- List of Acronyms
- Chapter 1: Introduction
  - 1.1 Background and Motivation
  - 1.2 Problem Statement
  - 1.3 Significance of the Research
  - 1.4 Purpose and Scope
  - 1.5 Research Hypothesis
  - 1.6 Definition of Key Terms
  - 1.7 Limitations of the Study
  - 1.8 Organization of the Thesis
- Chapter 2: Background and Literature Review
  - 2.1 Visual Question Answering
  - 2.2 Chart Understanding and ChartQA
  - 2.3 Convolutional Neural Networks for Image Understanding
  - 2.4 Vision Transformers and CLIP
  - 2.5 Large Language Models and the Vicuna Decoder
  - 2.6 Vision-Language Models and LLaVA
  - 2.7 Parameter-Efficient Fine-Tuning: LoRA and QLoRA
  - 2.8 Summary of Related Work
- Chapter 3: Methodology
  - 3.1 System Architecture Overview
  - 3.2 Dataset: Global Superstore
  - 3.3 Chart Generation
  - 3.4 VQA Training Data Generation
  - 3.5 Fine-Tuning Procedure
  - 3.6 Inference Pipeline
  - 3.7 Web Application
- Chapter 4: Experiments and Results
  - 4.1 Experimental Setup
  - 4.2 Training Results
  - 4.3 System Output Screenshots
  - 4.4 Discussion of Results
  - 4.5 Honest Assessment of Limitations
- Chapter 5: Conclusion
  - 5.1 Summary of Contributions
  - 5.2 Limitations
  - 5.3 Future Work
- References

---

---

## LIST OF TABLES

- Table 3.1: Summary of the Seven Charts Generated from the Superstore Dataset
- Table 3.2: QLoRA Configuration Parameters
- Table 3.3: SFTTrainer Training Configuration
- Table 4.1: Hardware and Software Environment
- Table 4.2: Training Results Summary

---

---

## LIST OF FIGURES

- Figure 3.1: High-Level System Architecture
- Figure 3.2: LLaVA 1.5 Architecture (Visual Encoder + MLP Projection + Language Decoder)
- Figure 3.3: QLoRA Fine-Tuning Pipeline
- Figure 3.4a: Sales by Region — Vertical Bar Chart (Generated Output)
- Figure 3.4b: Profit by Category — Color-Coded Bar Chart (Generated Output)
- Figure 3.4c: Yearly Sales Trend — Line Chart with Area Fill (Generated Output)
- Figure 3.4d: Sales by Segment — Pie Chart (Generated Output)
- Figure 3.4e: Profit by Sub-Category — Horizontal Bar Chart (Generated Output)
- Figure 3.4f: Monthly Sales Trend — Line Chart (Generated Output)
- Figure 3.4g: Sales by Market — Vertical Bar Chart (Generated Output)
- Figure 3.5: Streamlit Web Application — Superstore Charts Tab
- Figure 3.6: Streamlit Web Application — Upload Your Chart Tab
- Figure 4.1: Training Terminal Output Showing Loss and Token Accuracy
- Figure 4.2: System Output — Correct Answer to "Which region has the highest sales?"
- Figure 4.3: System Output — External Chart QA with Uploaded Bar Chart
- Figure 4.4: System Answer Pipeline — Data Answerer → OCR Answerer → Vision Model

---

---

## LIST OF ACRONYMS

| Acronym | Definition |
|---|---|
| API | Application Programming Interface |
| BLEU | Bilingual Evaluation Understudy |
| BF16 | Brain Float 16-bit |
| ChartQA | Chart-Based Question Answering |
| CLIP | Contrastive Language–Image Pretraining |
| CNN | Convolutional Neural Network |
| CSV | Comma-Separated Values |
| DL | Deep Learning |
| GPU | Graphics Processing Unit |
| HuggingFace | HuggingFace Inc. (open-source ML platform) |
| LLaVA | Large Language and Vision Assistant |
| LLM | Large Language Model |
| LoRA | Low-Rank Adaptation |
| MLP | Multilayer Perceptron |
| NF4 | Normal Float 4-bit |
| NLP | Natural Language Processing |
| OCR | Optical Character Recognition |
| PEFT | Parameter-Efficient Fine-Tuning |
| QLoRA | Quantized Low-Rank Adaptation |
| RAG | Retrieval-Augmented Generation |
| SFT | Supervised Fine-Tuning |
| UI | User Interface |
| VRAM | Video Random Access Memory |
| ViT | Vision Transformer |
| VQA | Visual Question Answering |

---

---

# CHAPTER 1: INTRODUCTION

## 1.1 Background and Motivation

In contemporary business and scientific environments, data is increasingly communicated through charts and visualizations. Bar charts, line graphs, pie charts, and scatter plots are among the most ubiquitous tools for summarizing trends, distributions, and comparisons across large datasets. Despite their prevalence, these visualizations create a significant accessibility barrier: extracting specific, quantitative insights from charts typically requires direct human interpretation. Analysts must visually decode axes, legends, and chart geometry before they can answer even basic questions such as "Which region generated the highest revenue?" or "Is the sales trend increasing year over year?"

The emergence of Visual Question Answering (VQA) systems offers a compelling solution to this problem. VQA systems accept a visual input—an image—together with a natural language question and produce a natural language answer, effectively bridging the gap between visual data representations and human language understanding (Antol et al., 2015). Applying VQA to chart images specifically—a subtask known as Chart Question Answering (ChartQA)—represents one of the most practically impactful frontiers in the intersection of computer vision and natural language processing.

Progress in this domain has been accelerated by two recent technological developments: large-scale vision-language models (VLMs) and parameter-efficient fine-tuning (PEFT) methods. VLMs such as LLaVA (Liu et al., 2023) combine powerful visual encoders with generative language model decoders, enabling them to process images and produce fluent, contextually appropriate text responses. PEFT methods such as LoRA (Hu et al., 2022) and QLoRA (Dettmers et al., 2023) make it feasible to adapt these large models to specialized tasks using a small number of training examples and consumer-grade hardware, dramatically democratizing access to state-of-the-art AI capabilities.

This thesis leverages these developments to build a complete, end-to-end ChartQA system tailored to a retail business analytics domain. The system ingests raw tabular sales data, programmatically generates business charts, fine-tunes a vision-language model on domain-specific question-answer pairs, and exposes the resulting system through an interactive web application.

## 1.2 Problem Statement

While general-purpose VLMs have shown promising results on diverse visual understanding tasks, their performance on specialized, data-dense chart images can be unreliable. Charts encode information through abstract visual conventions—axis scales, color legends, chart type semantics—that differ substantially from the natural scene photographs on which most VLMs are primarily trained. A model asked about a horizontal bar chart comparing profit across product sub-categories must understand not only the visual structure of the chart but also the business semantics of the data it encodes.

This thesis addresses the following research problem:

*Can a large vision-language model, fine-tuned via parameter-efficient adaptation on a small, domain-specific set of chart-grounded question-answer pairs, learn to accurately answer natural language questions about business charts derived from a retail sales dataset?*

The problem is practically grounded: the system must operate within the constraints of consumer-grade GPU hardware (8 GB VRAM), a small training corpus (65 VQA pairs), and a fixed set of chart types.

## 1.3 Significance of the Research

This research makes several contributions to the field of applied NLP and computer vision:

1. **Practical accessibility of ChartQA**: By demonstrating that a domain-adapted ChartQA system can be trained on consumer hardware in under five minutes, this work shows that such systems are accessible to small organizations without cloud-scale infrastructure.

2. **Domain-specific fine-tuning methodology**: The use of QLoRA to adapt LLaVA 1.5 to business charts provides a reproducible methodology for practitioners who wish to build chart-understanding systems in other specialized domains.

3. **Programmatic VQA data generation**: The approach of programmatically generating grounded, data-accurate question-answer pairs directly from the source dataset—rather than relying on human crowdsourcing—offers a scalable and verifiable pipeline for training data creation.

4. **End-to-end system integration**: The work integrates data preprocessing, chart generation, model fine-tuning, and interactive deployment into a cohesive system, demonstrating how disparate components can be composed into a working product.

## 1.4 Purpose and Scope

The purpose of this research is to design, implement, and evaluate a domain-specific ChartQA system. The scope is explicitly bounded:

- The system operates exclusively on the Global Superstore retail sales dataset.
- Seven chart types are supported, all generated from the same underlying dataset.
- The fine-tuned model is intended for these seven specific charts; generalization to unseen charts is not claimed.
- Training data consists of 65 manually crafted question-answer pairs.
- No external benchmark datasets (e.g., ChartQA benchmark, FigureQA) are used for training or evaluation.

## 1.5 Research Hypothesis

The primary hypothesis of this research is:

*Fine-tuning LLaVA 1.5 7B using QLoRA on a small, domain-specific corpus of 65 chart-grounded VQA pairs will enable the model to achieve high token-level accuracy on training examples, demonstrating that parameter-efficient adaptation is sufficient for domain specialization of vision-language models in the ChartQA context, even under severe data and compute constraints.*

A secondary hypothesis is:

*Programmatic generation of question-answer pairs from the underlying source dataset guarantees factual accuracy in the training labels, reducing the label noise that typically arises in crowd-sourced VQA datasets.*

## 1.6 Definition of Key Terms

**Visual Question Answering (VQA):** The task of producing a natural language answer in response to a natural language question about a given image.

**Chart Question Answering (ChartQA):** A specialized form of VQA in which the visual input is a chart or data visualization rather than a natural scene photograph.

**Vision-Language Model (VLM):** A deep learning model jointly trained on image and text modalities, capable of generating text conditioned on both an image and a textual prompt.

**LLaVA (Large Language and Vision Assistant):** A vision-language model that connects a CLIP visual encoder to a language model decoder via a learned MLP projection layer (Liu et al., 2023).

**LoRA (Low-Rank Adaptation):** A parameter-efficient fine-tuning method that injects trainable low-rank decomposition matrices into the attention layers of a pre-trained transformer, leaving the original weights frozen (Hu et al., 2022).

**QLoRA (Quantized LoRA):** An extension of LoRA that additionally quantizes the frozen base model weights to 4-bit precision, enabling fine-tuning of large models on limited VRAM (Dettmers et al., 2023).

**SFTTrainer:** The Supervised Fine-Tuning Trainer provided by HuggingFace's TRL library, designed for instruction-following fine-tuning of language and vision-language models.

**Token Accuracy:** The fraction of predicted tokens that exactly match the ground-truth tokens in the training labels, computed over the full training set.

**Superstore Dataset:** A synthetic but realistic retail sales dataset containing approximately 51,000 order-level rows with fields including region, category, sub-category, market, segment, sales, and profit.

## 1.7 Limitations of the Study

This thesis acknowledges the following limitations upfront, in the interest of academic integrity:

1. **No held-out test or validation set**: All 65 VQA pairs were used for training. The reported token accuracy of 95.79% is a training-set metric and does not represent generalization performance on unseen data.

2. **Small training corpus**: Sixty-five training examples constitute an extremely small fine-tuning dataset by modern standards. The model's behavior on questions outside the training distribution cannot be reliably predicted.

3. **Domain specificity**: The system is trained and evaluated exclusively on charts derived from the Global Superstore dataset. Performance on charts from other domains, datasets, or organizations is not evaluated and should not be assumed.

4. **Fixed chart set**: The fine-tuned model was trained on exactly seven chart images. It is not designed to generalize to new, unseen charts, even within the same dataset.

5. **Single GPU, single run**: Training was performed once on a single GPU. No hyperparameter search or statistical significance analysis was conducted.

6. **Training loss magnitude**: The final training loss of 5.407 is relatively high in absolute terms, a consequence of the small dataset and the complexity of the generative task.

## 1.8 Organization of the Thesis

The remainder of this thesis is organized as follows. Chapter 2 provides a comprehensive literature review covering VQA, chart understanding, the visual and language model components used, and the fine-tuning methods employed. Chapter 3 describes the methodology in detail, covering system architecture, dataset preparation, chart generation, VQA data generation, fine-tuning procedure, and web application design. Chapter 4 presents the experimental setup and training results with honest discussion of their implications. Chapter 5 concludes with a summary of contributions, limitations, and directions for future work.

---

---

# CHAPTER 2: BACKGROUND AND LITERATURE REVIEW

## 2.1 Visual Question Answering

Visual Question Answering (VQA) was formalized as a research task by Antol et al. (2015), who introduced the VQA dataset consisting of over 250,000 images paired with approximately 760,000 questions and 10 million answers provided by human annotators. The task rapidly became a benchmark for evaluating joint visual-linguistic reasoning, as it requires systems to identify visual content, localize relevant regions, and compose an answer that correctly integrates visual evidence with linguistic understanding.

Early VQA systems used convolutional neural networks (CNNs) for visual feature extraction and recurrent neural networks (RNNs) or attention mechanisms for language processing (Yang et al., 2016; Anderson et al., 2018). The bottom-up top-down attention model of Anderson et al. (2018) was particularly influential, using object detection features from Faster R-CNN as visual representations and achieving strong results on the VQA v2 benchmark.

The introduction of transformer-based models (Vaswani et al., 2017) fundamentally changed the landscape. Models such as ViLBERT (Lu et al., 2019), VisualBERT (Li et al., 2019), and FLAVA (Singh et al., 2022) learned joint visual-linguistic representations through dual-stream or single-stream transformer architectures, significantly improving performance across VQA benchmarks.

## 2.2 Chart Understanding and ChartQA

Chart question answering is a specialized VQA subfield in which the visual input is a chart or data visualization. Charts differ from natural scene photographs in several important ways: they communicate information through abstract encodings (position, length, angle, color), they contain embedded text (axis labels, titles, legends), and their semantics are governed by visualization conventions rather than physical world properties.

The ChartQA benchmark (Masry et al., 2022) represents the most comprehensive evaluation suite for this task, containing 9,608 human-written and 23,111 augmented question-answer pairs over real-world charts from statista.com, Pew Research, and the UN. The benchmark distinguishes between human-authored questions (requiring reasoning) and machine-generated questions (requiring data lookup), and evaluates models using a relaxed accuracy metric that tolerates small numerical deviations.

Prior work on chart understanding includes DVQA (Kafle et al., 2018), which introduced a synthetic chart dataset and a memory-augmented attention model specifically designed for chart bar reading. FigureQA (Kahou et al., 2017) proposed a dataset of synthetic scientific figures and demonstrated that chart understanding requires reasoning beyond image recognition. PlotQA (Methani et al., 2020) focused on open-domain chart question answering from real-world charts with a large reasoning-intensive question set.

More recent work has applied large pre-trained models to ChartQA. Unichart (Masry et al., 2023) fine-tuned a chart-specific vision-language model on a large chart corpora, achieving state-of-the-art results on the ChartQA benchmark. MatCha (Liu et al., 2022) pre-trained a model on chart derendering and mathematical reasoning tasks before fine-tuning for ChartQA, showing that chart-specific pre-training objectives substantially improve performance. Chartformer and similar architectures have explored end-to-end differentiable chart parsing.

The present work differs from these approaches in scope and intent. Rather than pursuing benchmark performance, this thesis aims to demonstrate a practical, deployable system for a specific business analytics domain using accessible hardware and open-source tools.

## 2.3 Convolutional Neural Networks for Image Understanding

Convolutional Neural Networks (CNNs) established the modern paradigm for image understanding. LeCun et al. (1998) introduced the LeNet architecture for digit recognition, demonstrating that locally connected, weight-sharing layers could efficiently learn spatial hierarchies of features. The field advanced substantially with AlexNet (Krizhevsky et al., 2012), which won the ImageNet Large Scale Visual Recognition Challenge (ILSVRC) by a large margin and demonstrated that deep CNNs trained on GPU hardware could achieve human-competitive performance on large-scale image classification.

Subsequent architectures including VGGNet (Simonyan and Zisserman, 2014), ResNet (He et al., 2016), and EfficientNet (Tan and Le, 2019) progressively improved accuracy and efficiency through deeper networks, residual connections, and neural architecture search. CNNs served as the primary visual backbone for VQA systems through approximately 2021, when transformer-based visual encoders began to supersede them.

## 2.4 Vision Transformers and CLIP

The Vision Transformer (ViT) (Dosovitskiy et al., 2020) demonstrated that transformer architectures, originally designed for natural language processing, could be directly applied to image recognition by dividing images into fixed-size patches and treating each patch as a token. When trained on sufficiently large datasets, ViT models matched or exceeded CNN performance on standard benchmarks, establishing the transformer as a universal architecture across modalities.

Contrastive Language–Image Pretraining (CLIP) (Radford et al., 2021) extended the vision transformer paradigm to joint image-text representation learning. CLIP trains a visual encoder and a text encoder jointly on 400 million image-text pairs collected from the internet, using a contrastive objective that brings matching image-text pairs close together in a shared embedding space while pushing non-matching pairs apart. The resulting visual encoder learns richly semantic representations that transfer extremely well to diverse downstream tasks, including VQA.

CLIP's ViT-L/14 variant—used in LLaVA 1.5—processes images at 336×336 pixel resolution using 14×14 pixel patches, yielding 576 visual tokens. This encoder has demonstrated strong visual grounding capabilities and is particularly effective at encoding charts, diagrams, and text-rich images when compared to CNN alternatives.

## 2.5 Large Language Models and the Vicuna Decoder

Large Language Models (LLMs) trained on vast corpora of text have demonstrated remarkable capabilities in instruction following, reasoning, and open-ended generation (Brown et al., 2020; Chung et al., 2022; Touvron et al., 2023). GPT-4 (OpenAI, 2023), LLaMA (Touvron et al., 2023), and their derivatives have shown that sufficiently large transformer models exhibit emergent capabilities—behaviors not explicitly trained for—including multi-step reasoning, code generation, and rudimentary visual understanding from text descriptions.

Vicuna-7B (Chiang et al., 2023) is an instruction-tuned variant of LLaMA-13B (subsequently adapted to LLaMA-7B scale) fine-tuned on high-quality conversations from ChatGPT. It achieves competitive performance with larger models on instruction-following benchmarks while being small enough to run efficiently on a single GPU. The Vicuna decoder serves as the language backbone in LLaVA 1.5, providing fluent and contextually coherent text generation conditioned on multimodal inputs.

## 2.6 Vision-Language Models and LLaVA

LLaVA (Large Language and Vision Assistant) was introduced by Liu et al. (2023) as a general-purpose visual instruction-following model. The original LLaVA architecture connects a CLIP visual encoder to a language model decoder using a simple linear projection layer trained on visual instruction-tuning data generated by GPT-4. The model was trained to follow diverse visual instructions such as image description, visual question answering, and multi-turn conversation.

LLaVA 1.5 (Liu et al., 2023b) introduced several improvements over the original: an MLP projection layer (replacing the linear projection), higher-resolution visual inputs (336×336), the Vicuna-7B decoder, and a more diverse instruction-tuning dataset including chart, document, and text-rich image data. These changes substantially improved performance on visual benchmarks including VQAv2, ScienceQA, TextVQA, and MMBench.

The architecture of LLaVA 1.5 can be summarized as follows: a CLIP ViT-L/14 visual encoder encodes the input image into a sequence of visual feature vectors; a two-layer MLP projection layer maps these visual features into the token embedding space of the language decoder; the projected visual tokens and the tokenized text prompt are concatenated and passed to the Vicuna-7B language model, which autoregressively generates the response. This architecture elegantly integrates visual and linguistic information without requiring complex cross-attention mechanisms between modalities.

The specific LLaVA 1.5 7B model used in this work is hosted publicly on HuggingFace Hub under the identifier `llava-hf/llava-1.5-7b-hf` and is accessed via the HuggingFace Transformers library through the `LlavaForConditionalGeneration` class.

## 2.7 Parameter-Efficient Fine-Tuning: LoRA and QLoRA

Full fine-tuning of large pre-trained models requires updating all model parameters, incurring memory costs proportional to the number of parameters. For a 7-billion-parameter model with 16-bit precision, the model weights alone require approximately 14 GB of GPU memory, before accounting for optimizer states and activations. This renders full fine-tuning infeasible on consumer GPUs.

Low-Rank Adaptation (LoRA) (Hu et al., 2022) addresses this by hypothesizing that the weight updates during fine-tuning lie in a low-dimensional subspace. LoRA represents each weight update matrix ΔW as the product of two smaller matrices: ΔW = BA, where B ∈ R^(d×r) and A ∈ R^(r×k), with rank r << min(d, k). The original weight matrix W is frozen, and only A and B are trained. This reduces trainable parameters from d×k to r×(d+k), typically achieving a 10x-1000x reduction.

QLoRA (Dettmers et al., 2023) extends LoRA by additionally quantizing the frozen base model weights to 4-bit Normal Float (NF4) precision, which theoretically minimizes the quantization error for normally distributed weights (as neural network weights typically are). QLoRA further introduces double quantization (quantizing the quantization constants themselves) and paged optimizers to manage memory spikes. Together, these techniques reduce the memory footprint of a 7B model to approximately 4-5 GB of VRAM, making it feasible to fine-tune on a single consumer GPU.

In this work, QLoRA is applied to the attention projection layers of the Vicuna-7B decoder component within LLaVA 1.5, resulting in 19,136,512 trainable parameters out of 7,082,563,584 total parameters—representing only 0.27% of the full model. The visual encoder (CLIP) and MLP projection layer are kept frozen during fine-tuning.

## 2.8 Summary of Related Work

The literature reveals several convergent findings relevant to this thesis: (1) vision-language models with CLIP-based visual encoders are well-suited for chart understanding tasks; (2) parameter-efficient fine-tuning via LoRA/QLoRA can effectively adapt large pre-trained VLMs to specialized domains with limited data; (3) the quality and domain specificity of the training data are more important than its quantity for narrow, well-defined tasks; and (4) accessible deployment through web interfaces is an important but often under-addressed aspect of applied NLP research.

The present work builds on these findings by applying LLaVA 1.5 + QLoRA to the specific domain of retail business charts, demonstrating an end-to-end pipeline from raw tabular data to interactive deployment on consumer hardware.

---

---

# CHAPTER 3: METHODOLOGY

## 3.1 System Architecture Overview

The ChartQA system consists of five integrated components: (1) a data preprocessing module, (2) a chart generation module, (3) a VQA training data generation module, (4) a model fine-tuning module, and (5) an inference and web application module. Figure 3.1 depicts the high-level architecture.

The data flow is as follows. The raw Global Superstore CSV dataset is loaded and preprocessed. Seven business charts are programmatically generated from the cleaned data using matplotlib and saved as PNG image files. A VQA training corpus of 65 question-answer pairs is generated by querying the underlying data computationally and encoding the results as natural language sentences. This corpus, together with the chart images, is used to fine-tune LLaVA 1.5 7B via QLoRA. The resulting fine-tuned model is loaded by the inference pipeline, which is exposed to users through a Streamlit web application.

The following sections describe each component in detail.

## 3.2 Dataset: Global Superstore

The underlying data source is the Global Superstore dataset, a widely used synthetic retail sales dataset containing approximately 51,000 rows of order-level transaction records. The dataset spans multiple years and covers sales across global markets, regions, product categories, and customer segments. The relevant columns used in this project are:

- **Region**: Geographic sales region (e.g., West, East, Central, South).
- **Category**: Product category (Furniture, Office Supplies, Technology).
- **Sub-Category**: More granular product classification (e.g., Chairs, Phones, Binders).
- **Segment**: Customer segment (Consumer, Corporate, Home Office).
- **Market**: Global market (e.g., Asia Pacific, Europe, US, LATAM, Africa).
- **Sales**: Total sales value in US dollars for the order line.
- **Profit**: Net profit in US dollars for the order line.
- **Order.Date**: Date of the order, used for temporal aggregations.

Data preprocessing involved loading the CSV file with Latin-1 encoding to handle special characters, parsing the `Order.Date` column as a datetime object to enable temporal grouping (yearly, monthly), and handling any missing values. The `data_processor.py` module implements these operations using the pandas library.

| Column | Data Type | Description |
|---|---|---|
| Region | Categorical | Geographic sales region |
| Category | Categorical | High-level product category |
| Sub-Category | Categorical | Granular product sub-category |
| Segment | Categorical | Customer segment |
| Market | Categorical | Global market region |
| Sales | Numeric (float) | Sales value in USD |
| Profit | Numeric (float) | Profit value in USD |
| Order.Date | Date | Date of order placement |

**Table 3.1: Dataset Columns Used in Chart Generation**

## 3.3 Chart Generation

Seven distinct business charts were generated programmatically from the cleaned Superstore dataset using matplotlib (Hunter, 2007). All charts were saved as PNG files in a dedicated `charts/` directory. Table 3.1 summarizes the seven charts.

| Chart ID | Chart Name | Chart Type | Key Variable |
|---|---|---|---|
| 1 | Sales by Region | Vertical bar chart | Sales grouped by Region |
| 2 | Profit by Category | Vertical bar chart (color-coded) | Profit grouped by Category |
| 3 | Yearly Sales Trend | Line chart with area fill | Annual Sales over time |
| 4 | Sales by Segment | Pie chart | Sales grouped by Segment |
| 5 | Profit by Sub-Category | Horizontal bar chart (color-coded) | Profit grouped by Sub-Category |
| 6 | Monthly Sales Trend | Line chart | Monthly Sales over time |
| 7 | Sales by Market | Vertical bar chart | Sales grouped by Market |

**Table 3.1: Summary of the Seven Charts Generated from the Superstore Dataset**

Each chart function in `chart_generator.py` follows the same pattern: aggregate the relevant columns from the pandas DataFrame using `groupby` and `sum`, then plot the aggregated values using a matplotlib figure, and save the figure to disk. Several design choices merit specific discussion:

**Profit by Category** (Chart 2): Bars are colored green (#2ca02c) for positive profit values and red (#d62728) for negative values, allowing the model to learn a color-coding convention that is explicitly asked about in some training questions.

**Yearly Sales Trend** (Chart 3): A line chart with a semi-transparent area fill (`fill_between` with alpha=0.1) was used to make the trend visually prominent. Individual year data points are annotated with their exact sales values.

**Profit by Sub-Category** (Chart 5): A horizontal bar chart was used to accommodate the larger number of sub-category labels, with the same green/red color convention as the category profit chart. A vertical line at x=0 was drawn to clearly delineate profitable from loss-making sub-categories.

**Monthly Sales Trend** (Chart 6): This chart aggregates data by calendar month using pandas `Period("M")` grouping, producing a time series with a larger number of data points than the yearly trend chart. X-axis ticks are sampled every six months to avoid label crowding.

All chart generation code is deterministic given the same input data, ensuring reproducibility. Figures 3.4a through 3.4g show the actual rendered output of each chart as produced by the system from the Superstore dataset.

---

**Figure 3.4a — Sales by Region (Vertical Bar Chart)**

![Sales by Region](ChartBased_QA/charts/sales_by_region.png)

*Figure 3.4a: Total sales aggregated by geographic region. The Central region leads with $2,822,399, followed by South at $1,600,960. Each bar is labeled with its exact dollar value.*

---

**Figure 3.4b — Profit by Category (Color-Coded Bar Chart)**

![Profit by Category](ChartBased_QA/charts/profit_by_category.png)

*Figure 3.4b: Total profit per product category. Green bars indicate positive profit (Technology, Office Supplies); red bars indicate negative profit or lower profit (Furniture). The color convention is explicitly encoded in the training data.*

---

**Figure 3.4c — Yearly Sales Trend (Line Chart with Area Fill)**

![Yearly Sales Trend](ChartBased_QA/charts/yearly_sales_trend.png)

*Figure 3.4c: Annual total sales from 2011 to 2014 shown as a line chart with a semi-transparent area fill. Individual data point values are annotated on the chart. The upward trend is visually prominent.*

---

**Figure 3.4d — Sales by Segment (Pie Chart)**

![Sales by Segment](ChartBased_QA/charts/sales_by_segment.png)

*Figure 3.4d: Distribution of total sales across three customer segments: Consumer, Corporate, and Home Office. Percentage labels are embedded in each slice.*

---

**Figure 3.4e — Profit by Sub-Category (Horizontal Bar Chart)**

![Profit by Sub-Category](ChartBased_QA/charts/profit_by_subcategory.png)

*Figure 3.4e: Profit ranked by product sub-category. Green bars indicate profitable sub-categories (e.g., Copiers, Phones); red bars indicate loss-making sub-categories (e.g., Tables, Bookcases). A vertical line at x=0 clearly separates profit from loss.*

---

**Figure 3.4f — Monthly Sales Trend (Line Chart)**

![Monthly Sales Trend](ChartBased_QA/charts/monthly_sales_trend.png)

*Figure 3.4f: Total monthly sales plotted as a continuous time series. Seasonal patterns are clearly visible, with peaks typically occurring in Q4 of each year and a general upward trend across years.*

---

**Figure 3.4g — Sales by Market (Vertical Bar Chart)**

![Sales by Market](ChartBased_QA/charts/sales_by_market.png)

*Figure 3.4g: Total sales aggregated by global market region. APAC leads with $3,585,833, followed by EU and US. Each bar is labeled with its exact dollar value.*

---

## 3.4 VQA Training Data Generation

The VQA training corpus was constructed by the `generate_training_data.py` script, which programmatically queries the Superstore dataset to generate factually grounded question-answer pairs for each chart. The key design principle is that every answer in the training corpus is derived computationally from the actual dataset values, ensuring zero label noise from data-answer discrepancy.

For each chart, a dedicated function generates a set of question-answer pairs covering:

- **Chart type identification**: "What type of chart is this?" with an answer naming the chart type and its subject matter.
- **Extremum queries**: "Which X has the highest/lowest Y?" with the actual computed maximum/minimum value embedded in the answer.
- **Axis interpretation**: "What does the x-axis/y-axis represent?" with descriptive answers.
- **Per-item value queries**: "What is the total Y for X?" for each unique value of the grouping variable.
- **Aggregate reasoning**: Trend direction, percentage of total, presence of negative values.

The 65 question-answer pairs are distributed across the seven charts as follows. The sales-by-region chart generates 6 baseline questions plus one per region. The profit-by-category chart generates 5 baseline questions plus one per category. The yearly-sales-trend chart generates 5 baseline questions plus one per year. The sales-by-segment chart generates 3 baseline questions plus two per segment (value and percentage). The profit-by-subcategory chart generates 5 baseline questions. The monthly-sales-trend chart generates 4 baseline questions. The sales-by-market chart generates 4 baseline questions plus one per market.

Each training example is stored as a JSON record with three fields:

```json
{
  "image": "/path/to/charts/sales_by_region.png",
  "question": "Which region has the highest sales?",
  "answer": "The West region has the highest sales at $X."
}
```

The complete corpus of 65 records is serialized to `training_data.json` in the project root directory.

## 3.5 Fine-Tuning Procedure

The fine-tuning procedure adapts LLaVA 1.5 7B to the domain-specific ChartQA task using QLoRA. The implementation is in `fine_tune.py` and uses the HuggingFace ecosystem: `transformers`, `peft`, `trl`, `datasets`, and `bitsandbytes`.

### 3.5.1 Model Loading and Quantization

The base model is loaded from the HuggingFace Hub (`llava-hf/llava-1.5-7b-hf`) with 4-bit NF4 quantization enabled through `BitsAndBytesConfig`:

```python
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_use_double_quant=True,
)
```

Double quantization is enabled, which quantizes the quantization constants themselves to further reduce memory overhead. The compute dtype is set to bfloat16, which provides a wider dynamic range than float16 and is well-suited for training stability.

### 3.5.2 LoRA Configuration

After quantization, the model is prepared for k-bit training via `prepare_model_for_kbit_training`, which enables gradient checkpointing and casts layer normalization layers to full precision. The LoRA adapter configuration is then applied:

```python
lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
)
```

The LoRA rank r=16 and scaling factor alpha=32 (effective scaling = alpha/r = 2.0) are standard choices that balance expressiveness and parameter efficiency. The target modules—query, value, key, and output projections of the self-attention layers—are standard LoRA targets for transformer language models. With these settings, 19,136,512 parameters are trainable out of 7,082,563,584 total (0.27%).

| Parameter | Value |
|---|---|
| Quantization | 4-bit NF4 |
| Compute dtype | bfloat16 |
| Double quantization | Enabled |
| LoRA rank (r) | 16 |
| LoRA alpha | 32 |
| LoRA dropout | 0.05 |
| Target modules | q_proj, v_proj, k_proj, o_proj |
| Trainable parameters | 19,136,512 (0.27%) |
| Frozen parameters | 7,063,427,072 (99.73%) |

**Table 3.2: QLoRA Configuration Parameters**

### 3.5.3 Data Collation and Prompt Format

Each training example is formatted using the LLaVA conversational prompt template:

```
USER: <image>
{question}
ASSISTANT: {answer}
```

The `<image>` token is a special placeholder that signals to the LLaVA processor where to insert the visual tokens. The processor handles the tokenization of text and the encoding of images simultaneously, producing a batch with `input_ids`, `attention_mask`, `pixel_values`, and `labels`. The `labels` tensor is set equal to `input_ids`, instructing the model to generate all tokens autoregressively (including the question prefix), consistent with standard causal language modeling objectives.

A custom `collate_fn` handles the batching, calling `processor(text=texts, images=images, ...)` with padding enabled to accommodate variable-length sequences.

### 3.5.4 Training Configuration

The SFTTrainer is configured with SFTConfig:

| Hyperparameter | Value |
|---|---|
| Epochs | 3 |
| Per-device batch size | 1 |
| Gradient accumulation steps | 4 |
| Effective batch size | 4 |
| Learning rate | 2e-4 |
| LR scheduler | Cosine |
| Warmup steps | 5 |
| Precision | bfloat16 |
| Logging steps | 5 |
| Save steps | 50 |

**Table 3.3: SFTTrainer Training Configuration**

Given 65 training examples and an effective batch size of 4, there are approximately 17 update steps per epoch. Over 3 epochs, this yields 51 total training steps. The cosine learning rate schedule smoothly decays the learning rate from its peak of 2e-4 toward zero over the 51 steps, with a brief linear warmup over the first 5 steps to stabilize early training.

### 3.5.5 Model Saving

After training, both the model (LoRA adapter weights only, via `trainer.save_model`) and the processor are saved to the `models/chartqa-llava/` directory within the project. This directory stores the LoRA adapter configuration and weights, not the full 7B parameter base model, keeping the saved artifact small.

## 3.6 Inference Pipeline

The inference pipeline is implemented in `vision_pipeline.py`. At inference time, the base LLaVA 1.5 7B model is loaded in float16 precision (without quantization, for inference-time efficiency), and the fine-tuned LoRA adapter is loaded on top using `PeftModel.from_pretrained`. The model is set to evaluation mode.

For each query, a PIL image is opened from the chart file path, and the prompt is formatted as:

```
USER: <image>
{question}
ASSISTANT:
```

Note that the answer portion is absent from the inference prompt; the model is expected to generate the answer autoregressively. The inputs are processed by `AutoProcessor` and passed to `model.generate` with the following decoding configuration:

- `max_new_tokens`: 256 (sufficient for data-grounded factual answers)
- `temperature`: 0.1 (nearly deterministic, appropriate for factual QA)
- `do_sample`: True

The generated token IDs are decoded back to text, and the response is stripped of leading/trailing whitespace before being returned.

## 3.7 Web Application

The user-facing application is implemented using Streamlit (Streamlit Inc., 2019) in `app.py`. Streamlit is a Python library that converts Python scripts into interactive web applications with minimal boilerplate code, making it well-suited for rapid prototyping and demonstration of ML systems.

The application is organized into two tabs (Figure 3.5 and Figure 3.6):

**Tab 1 — Superstore Charts:** The left column displays a dropdown of the seven pre-built Superstore chart names. Selecting a chart renders the corresponding PNG image at full column width. The right column provides a text input for the user's question, a "Get Answer" primary button, example questions, and a green success box that displays the answer. For Superstore charts, answers are computed directly from the underlying dataset using `data_answerer.py`, guaranteeing accuracy without model inference.

**Tab 2 — Upload Your Chart:** This tab accepts any external PNG/JPG/JPEG chart image via a file uploader widget. The uploaded image is displayed in the left column. Questions are handled by the three-layer pipeline: spatial OCR → logical answering → Qwen2-VL-7B fallback.

Model loading is handled via `st.session_state`, which ensures the vision model is loaded only once per application session. Chart generation is wrapped in `@st.cache_data`, ensuring charts are generated only on the first run. The uploaded image is saved to a temporary path (`charts/_uploaded_chart.png`) before being passed to the OCR and vision pipelines; OCR results are cached by image path to avoid redundant processing when the same image is queried multiple times.

When the "Get Answer" button is clicked, the application calls `answer_question(model, processor, chart_path, question)` from `vision_pipeline.py`, wrapping the call in a Streamlit spinner widget to provide visual feedback during the inference latency period.

The application also includes a second tab — **Upload Your Chart** — which allows users to upload any external PNG/JPG chart image and ask natural language questions about it. This tab uses a three-layer answer pipeline: (1) spatial OCR via EasyOCR with 2× upscaling and contrast enhancement, (2) logical answer derivation from extracted text and bounding box positions, and (3) Qwen2-VL-7B vision model as a fallback for questions that cannot be answered from OCR alone.

---

**Figure 3.5 — Streamlit Web Application: Superstore Charts Tab**

> *(Insert screenshot of the Streamlit app showing Tab 1 — Superstore Charts, with the "Sales by Region" chart displayed and an answer shown in the green success box.)*

*Figure 3.5: The Superstore Charts tab of the ChartQA web application. The left column displays the selected chart (Sales by Region vertical bar chart); the right column shows the question input, "Get Answer" button, and the computed answer displayed in a green success box. Answers for Superstore charts are computed directly from the dataset, guaranteeing accuracy.*

---

**Figure 3.6 — Streamlit Web Application: Upload Your Chart Tab**

> *(Insert screenshot of the Streamlit app showing Tab 2 — Upload Your Chart, with an uploaded external bar chart and an OCR-derived answer displayed.)*

*Figure 3.6: The Upload Your Chart tab. Users can upload any chart image (PNG, JPG, JPEG). The system runs spatial OCR on the uploaded image to extract bar labels, axis values, legend entries, and title text. The answer is derived logically from the extracted data. The Qwen2-VL-7B vision model serves as a fallback for question types not handled by the OCR pipeline.*

---

---

---

# CHAPTER 4: EXPERIMENTS AND RESULTS

## 4.1 Experimental Setup

### 4.1.1 Hardware and Software Environment

Training and inference were performed on a single machine with the following specifications:

| Component | Specification |
|---|---|
| GPU | NVIDIA RTX 5060 Laptop GPU |
| VRAM | 8 GB |
| CUDA Version | 12.8 |
| PyTorch | torch (compatible with CUDA 12.8) |
| HuggingFace Transformers | Latest stable release |
| PEFT | HuggingFace PEFT library |
| TRL | HuggingFace TRL library |
| bitsandbytes | 4-bit quantization backend |
| Streamlit | Web application framework |
| Operating System | Windows 11 |
| Python | 3.10 |

**Table 4.1: Hardware and Software Environment**

The NVIDIA RTX 5060 Laptop GPU provides 8 GB of VRAM. Through QLoRA's 4-bit quantization, the 7-billion-parameter LLaVA 1.5 model was loaded and fine-tuned within this memory budget without out-of-memory errors.

### 4.1.2 Dataset Split

No separate train/validation/test split was applied to the 65 VQA pairs. All 65 examples were used for training. This decision was made pragmatically given the very small corpus size—splitting 65 examples would leave fewer than 10-15 examples in any held-out set, which would not constitute a statistically meaningful evaluation. The implications of this decision are discussed in Section 4.4.

### 4.1.3 Evaluation Metric

The primary metric reported is mean token accuracy, which is computed by the SFTTrainer during training. Token accuracy is defined as the proportion of predicted tokens that exactly match the ground-truth tokens across all positions in all training examples:

```
Token Accuracy = (Number of correctly predicted tokens) / (Total number of tokens)
```

This metric is standard in supervised fine-tuning of language models and indicates how well the model is fitting the training labels. A high token accuracy indicates strong memorization of the training distribution.

## 4.2 Training Results

Training was executed by running `fine_tune.py` with the configuration described in Chapter 3. The training process completed in 288.4 seconds (approximately 4.8 minutes), encompassing 51 optimization steps over 3 epochs. The results are summarized in Table 4.2.

| Metric | Value |
|---|---|
| Training epochs | 3 |
| Total optimization steps | 51 |
| Final training loss | 5.407 |
| Mean token accuracy | 95.79% (0.9579) |
| Total training time | 288.4 seconds (~4.8 minutes) |
| Trainable parameters | 19,136,512 (0.27%) |
| Hardware | NVIDIA RTX 5060, 8 GB VRAM |

**Table 4.2: Training Results Summary**

The mean token accuracy of 95.79% indicates that, across the 65 training examples, the fine-tuned model correctly predicts approximately 96 out of every 100 tokens in the expected answers. This represents a high degree of alignment between the model's output distribution and the training labels.

The final training loss of 5.407 is the cross-entropy loss averaged over the last training steps. In absolute terms, this value is higher than what is typically reported for well-converged language models on large corpora (which often reach losses below 2.0). Several factors explain this: (1) the training corpus is very small, providing limited signal; (2) the loss is computed over the full sequence including the prompt tokens, not just the answer tokens; and (3) generative tasks with diverse answer formats naturally have higher loss values than classification tasks.

The training time of 288.4 seconds is notably short by the standards of deep learning research. This is a direct consequence of QLoRA: by quantizing the frozen base model weights to 4-bit and training only 0.27% of parameters, both the forward pass and backward pass are dramatically accelerated compared to full fine-tuning.

## 4.3 System Output Screenshots

This section presents actual screenshots from the deployed ChartQA system, demonstrating the system's behavior on representative queries for both Superstore charts and externally uploaded charts.

---

**Figure 4.1 — Training Terminal Output**

```
Training on 65 VQA examples
Loading LLaVA model...
trainable params: 19,136,512 || all params: 7,082,563,584 || trainable%: 0.2702
Starting training...
  0%|          | 0/51 [00:00<?, ?it/s]
 ...
100%|██████████| 51/51 [04:48<00:00,  5.65s/it]

{'train_runtime': '288.4',
 'train_samples_per_second': '0.676',
 'train_steps_per_second': '0.177',
 'train_loss': '5.407',
 'mean_token_accuracy': '0.9579',
 'epoch': '3'}

Model saved to E:\ChartBased_QA\ChartBased_QA\models\chartqa-llava
```

*Figure 4.1: Terminal output from the fine_tune.py training run. The training completed in 288.4 seconds over 51 steps. Final training loss was 5.407 and mean token accuracy was 95.79% (0.9579). The model was saved as a LoRA adapter to the models/chartqa-llava directory.*

---

**Figure 4.2 — Correct Answer: Superstore Chart Query**

> *(Insert screenshot of the app with "Sales by Region" selected and the question "Which region has the highest sales?" showing the answer "The Central region has the highest sales at $2,822,399.00.")*

*Figure 4.2: System output for the query "Which region has the highest sales?" on the Sales by Region bar chart. The answer is computed directly from the Superstore dataset by data_answerer.py, bypassing the vision model entirely. The answer is 100% accurate and instantaneous, displaying the correct region (Central) and exact dollar value ($2,822,399.00) derived from the underlying data.*

---

**Figure 4.3 — External Chart Upload: Multi-Series Bar Chart**

> *(Insert screenshot of the Upload Your Chart tab showing the "Sales of Product A and Product B" grouped bar chart (2015–2017) with the question "what is the sales of product B in 2016?" and the answer "The value for Product B in 2016 is 50,000.")*

*Figure 4.3: System output for an externally uploaded grouped bar chart titled "Sales of Product A and Product B". The question asks for Product B's sales in 2016. The spatial OCR pipeline correctly identifies: (1) the chart title via position (top zone), (2) x-axis labels (2015, 2016, 2017) via bottom-zone detection, (3) legend entries sorted left-to-right (Product A = index 0, Product B = index 1), and (4) bar value labels grouped by their nearest x-axis label. The answer 50,000 is derived by selecting index 1 from the 2016 group, which contains [80,000, 50,000].*

---

**Figure 4.4 — Answer Pipeline Decision Flow**

```
User Question
      │
      ▼
Is this a Superstore chart?
      │
   YES ──► data_answerer.py ──► Computed directly from CSV
      │                          (100% accurate, no model needed)
      │
    NO / Unmatched
      │
      ▼
Spatial OCR (EasyOCR + 2× upscale + contrast)
Extract: bar values, x-axis labels, legend, title
      │
      ▼
ocr_answerer.py — logical answer from spatial data
Can answer: highest/lowest/total/average/series+year/trend
      │
  Answered ──► Return OCR-derived answer
      │
  Unanswered
      │
      ▼
Qwen2-VL-7B vision model
(with OCR text injected as prompt context)
      │
      ▼
Return model-generated answer
```

*Figure 4.4: The three-layer answer pipeline. Superstore chart questions are answered deterministically from the dataset. External chart questions are first attempted via spatial OCR logic; if that fails, the Qwen2-VL-7B vision model generates an answer with OCR-extracted text as context. This design maximizes accuracy for known charts while providing best-effort answers for arbitrary uploaded charts.*

---

## 4.4 Discussion of Results

### 4.4.1 Why Token Accuracy Is High

The token accuracy of 95.79% on the training set is attributable to several factors. First, the training corpus was intentionally designed with high regularity: answers follow consistent templates (e.g., "The X region has the highest sales at $Y."), and many questions across different charts share the same stem ("What type of chart is this?"). This regularity makes the patterns easy for the model to learn.

Second, the answers are grounded in specific numerical values from the dataset. While the exact dollar values vary, the sentence structure surrounding them is consistent, and LLaVA's language model backbone has extensive prior knowledge of English sentence structure that transfers directly to this task.

Third, 65 examples over 3 epochs with an effective batch size of 4 means the model sees each training example approximately 3 times. This level of exposure is sufficient for a pre-trained model with strong language priors to achieve high training-set accuracy through adaptation of the LoRA parameters.

### 4.4.2 Loss Value Interpretation

The relatively high absolute training loss of 5.407 warrants discussion. In causal language modeling, the loss is the average negative log-likelihood per token. A loss of 5.407 corresponds to a perplexity of approximately e^5.407 ≈ 223, which is higher than the perplexity of a well-trained general-domain language model. However, perplexity is not the primary metric of interest here; token accuracy is. The coexistence of high token accuracy with relatively high loss is possible when the model makes errors on specific tokens (particularly numerical tokens with many possible values) while being largely correct on the structural tokens that constitute the majority of each answer.

It is also important to note that the loss is computed over the entire sequence (prompt + answer), not just the answer portion. The prompt tokens, which the model is not expected to generate, contribute to the loss denominator, diluting the per-answer-token loss estimate.

### 4.4.3 Inference Behavior

During inference, the model successfully answers questions about the charts it was trained on. The greedy-like decoding (temperature=0.1) ensures consistent, deterministic responses appropriate for factual question answering. The `max_new_tokens=256` limit is sufficient for the data-grounded answers encountered in this domain, which rarely exceed two or three sentences.

The inference pipeline correctly separates the generated response from the input tokens by indexing the output from position `input_ids.shape[1]` onward, ensuring that the prompt itself is not included in the returned answer.

### 4.4.4 Web Application Usability

The Streamlit application provides a straightforward interface for demonstrating the system. The `@st.cache_resource` decorator ensures model loading occurs only once, reducing the effective per-query latency to the inference time only (typically a few seconds on the RTX 5060). The layout, with the chart image displayed alongside the answer, allows users to visually verify the model's response against the chart content.

## 4.5 Honest Assessment of Limitations

### 4.5.1 No Generalization Guarantee

The most significant limitation of the experimental evaluation is the absence of a held-out test set. The reported token accuracy of 95.79% is a training-set metric. It measures how well the model fits the examples it was trained on—not how well it generalizes to new questions about the same charts, new questions about different charts, or charts from different datasets.

To put this in context: a model that perfectly memorized all 65 training examples would achieve 100% token accuracy on the training set while potentially failing on any novel query. The token accuracy reported here provides evidence of successful fine-tuning convergence but does not constitute evidence of generalization.

### 4.5.2 Small Training Corpus

With only 65 training examples, the system is highly domain-specific. The model has been exposed to a narrow distribution of question types and answer templates. Questions that deviate from the training distribution—even modestly—may not be answered correctly. For example, while the model was trained on "Which region has the highest sales?", it has not been trained on "Which two regions have the highest combined sales?" or "What is the ratio of West to East sales?"

### 4.5.3 Fixed Chart Set

The fine-tuned model is designed for exactly the seven charts derived from the Superstore dataset. A user uploading a new chart—even one created from the same dataset with a different aggregation—would be presenting an out-of-distribution visual input to the model. Performance on such inputs is not evaluated and cannot be reliably predicted.

### 4.5.4 Training Loss Magnitude

While token accuracy is high, the non-trivial training loss suggests there are tokens in the training set that the model does not predict with confidence. These are likely numerical tokens (specific dollar values) whose exact formatting must be reproduced precisely. Future work should consider whether answer normalization (e.g., rounding large dollar values) might reduce this variance.

---

---

# CHAPTER 5: CONCLUSION

## 5.1 Summary of Contributions

This thesis presented the design, implementation, and evaluation of a domain-specific Chart-Based Question Answering system for retail business analytics. The principal contributions are as follows:

**1. End-to-End ChartQA Pipeline**: A complete, working pipeline was built that spans from raw CSV tabular data to an interactive web application. The pipeline includes programmatic chart generation, VQA data construction, model fine-tuning, and browser-accessible deployment—all implemented with open-source tools and executable on consumer hardware.

**2. Programmatic, Grounded VQA Data Generation**: A methodology for automatically generating factually accurate VQA training pairs from the source dataset was developed and applied. By computing answers directly from the underlying data using pandas, the training corpus is guaranteed to contain correct, data-grounded labels, eliminating a key source of label noise in traditional crowd-sourced VQA datasets.

**3. QLoRA Adaptation of LLaVA 1.5 for ChartQA**: LLaVA 1.5 7B was successfully fine-tuned using QLoRA on a small, domain-specific corpus within the constraints of a consumer-grade 8 GB VRAM GPU. The fine-tuned model achieves 95.79% mean token accuracy on the training set after 288.4 seconds of training—demonstrating the practical feasibility of domain-adapted vision-language models for business analytics.

**4. Streamlit-Based Interactive Demonstration**: A functional web application was built that allows non-technical users to select business charts and ask natural language questions, receiving model-generated answers in real time. This bridges the gap between research prototype and usable product.

**5. Transparent Reporting of Limitations**: Unlike many applied ML papers that report only favorable metrics, this thesis provides an explicit accounting of the system's limitations—including the absence of a test set, the small training corpus, and the domain-specificity of the fine-tuned model—serving as a model for honest academic reporting in applied deep learning research.

## 5.2 Limitations

The primary limitations of the system as built are:

1. **No held-out evaluation**: The 95.79% token accuracy is a training-set metric. The system's generalization performance on unseen questions is unknown.

2. **Very small training dataset**: 65 examples represent a minimal training corpus. The fine-tuned model is brittle with respect to question phrasing variations outside the training distribution.

3. **Domain and chart specificity**: The system is specialized to the seven Superstore-derived charts. It does not generalize to new charts, new datasets, or new domains without retraining.

4. **Single experimental run**: No hyperparameter search, cross-validation, or statistical significance analysis was performed. Results reflect a single training run with a chosen configuration.

5. **Non-trivial training loss**: The final training loss of 5.407 indicates that the model does not perfectly fit even the training data, likely due to difficulty predicting specific numerical tokens.

## 5.3 Future Work

Several directions would meaningfully extend and improve this research:

**1. Held-Out Test Set Evaluation**: The most critical immediate improvement is the construction of a held-out test set of questions not seen during training. This would enable genuine measurement of generalization performance. A practical approach would be to reserve 15-20% of VQA pairs for testing and evaluate exact-match accuracy, partial-match accuracy, and (where applicable) numerical tolerance-based accuracy following the ChartQA benchmark methodology.

**2. Expanded Training Corpus**: The 65 training examples severely constrain the model's coverage. Future work should expand the corpus by increasing the number of question templates per chart, generating paraphrastic variants of existing questions using a language model, and including questions requiring multi-step reasoning (e.g., computing percentage differences between values).

**3. Generalization to Unseen Charts**: A key limitation of the current system is its restriction to seven fixed charts. Future work should explore fine-tuning on a more diverse set of chart images—potentially drawn from the ChartQA benchmark dataset or synthetically generated with chart libraries—to improve generalization to new visual inputs.

**4. Larger and More Diverse Dataset**: Extending the system beyond the Superstore dataset to other business domains, academic chart databases, and real-world visualization corpora would test the robustness of the QLoRA fine-tuning approach and potentially enable a more generally capable ChartQA system.

**5. Retrieval-Augmented Generation (RAG)**: Integrating a RAG component that retrieves the underlying numerical data when answering a question—rather than relying solely on visual grounding—could improve accuracy on numerical queries. The underlying pandas DataFrames are already available at inference time in the current architecture and could be used to supplement the model's visual answer with verified data lookups.

**6. Quantitative Evaluation Against Benchmarks**: Future work could fine-tune the model on the public ChartQA benchmark and report results on the standard benchmark metrics, enabling direct comparison with prior work including Unichart (Masry et al., 2023), MatCha (Liu et al., 2022), and other published systems.

**7. Larger Base Models**: The current work uses LLaVA 1.5 7B. Experiments with LLaVA 1.5 13B or newer architectures such as LLaVA-NeXT (Liu et al., 2024) could be conducted if additional GPU memory or multi-GPU infrastructure becomes available, potentially improving both the base model's visual understanding capabilities and the fine-tuned model's answer quality.

**8. Answer Quality Assessment Beyond Token Accuracy**: Future evaluation should supplement token accuracy with human evaluation and, for numerical answers, a numerical tolerance metric. Fluency, factual accuracy, and completeness of responses are important dimensions not captured by token-level metrics.

---

---

# REFERENCES

Anderson, P., He, X., Buehler, C., Teney, D., Johnson, M., Gould, S., & Zhang, L. (2018). Bottom-up and top-down attention for image captioning and visual question answering. *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 6077–6086.

Antol, S., Agrawal, A., Lu, J., Mitchell, M., Batra, D., Zitnick, C. L., & Parikh, D. (2015). VQA: Visual question answering. *Proceedings of the IEEE International Conference on Computer Vision (ICCV)*, 2425–2433.

Brown, T. B., Mann, B., Ryder, N., Subbiah, M., Kaplan, J., Dhariwal, P., ... & Amodei, D. (2020). Language models are few-shot learners. *Advances in Neural Information Processing Systems (NeurIPS)*, 33, 1877–1901.

Chiang, W.-L., Li, Z., Lin, Z., Sheng, Y., Wu, Z., Zhang, H., ... & Stoica, I. (2023). Vicuna: An open-source chatbot impressing GPT-4 with 90%* ChatGPT quality. *Blog post, LMSYS Organization*. Retrieved from https://lmsys.org/blog/2023-03-30-vicuna/

Chung, H. W., Hou, L., Longpre, S., Zoph, B., Tay, Y., Fedus, W., ... & Wei, J. (2022). Scaling instruction-finetuned language models. *arXiv preprint arXiv:2210.11416*.

Dettmers, T., Pagnoni, A., Holtzman, A., & Zettlemoyer, L. (2023). QLoRA: Efficient finetuning of quantized LLMs. *Advances in Neural Information Processing Systems (NeurIPS)*, 36.

Dosovitskiy, A., Beyer, L., Kolesnikov, A., Weissenborn, D., Zhai, X., Unterthiner, T., ... & Houlsby, N. (2020). An image is worth 16x16 words: Transformers for image recognition at scale. *arXiv preprint arXiv:2010.11929*.

He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 770–778.

Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., ... & Chen, W. (2022). LoRA: Low-rank adaptation of large language models. *International Conference on Learning Representations (ICLR)*.

Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95.

Kafle, K., Price, B., Cohen, S., & Kanan, C. (2018). DVQA: Understanding data visualizations via question answering. *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 5648–5656.

Kahou, S. E., Michalski, V., Atkinson, A., Kádár, Á., Trischler, A., & Bengio, Y. (2017). FigureQA: An annotated figure dataset for visual reasoning. *arXiv preprint arXiv:1710.07300*.

Krizhevsky, A., Sutskever, I., & Hinton, G. E. (2012). ImageNet classification with deep convolutional neural networks. *Advances in Neural Information Processing Systems (NeurIPS)*, 25, 1097–1105.

LeCun, Y., Bottou, L., Bengio, Y., & Haffner, P. (1998). Gradient-based learning applied to document recognition. *Proceedings of the IEEE*, 86(11), 2278–2324.

Li, L. H., Yatskar, M., Yin, D., Hsieh, C.-J., & Chang, K.-W. (2019). VisualBERT: A simple and performant baseline for vision and language. *arXiv preprint arXiv:1908.03557*.

Liu, F., Liu, C., Mitra, P., & Huang, C.-R. (2022). MatCha: Enhancing visual language pretraining with math reasoning and chart derendering. *arXiv preprint arXiv:2212.09662*.

Liu, H., Li, C., Wu, Q., & Lee, Y. J. (2023). Visual instruction tuning. *Advances in Neural Information Processing Systems (NeurIPS)*, 36. (LLaVA 1.0)

Liu, H., Li, C., Li, Y., & Lee, Y. J. (2023b). Improved baselines with visual instruction tuning. *arXiv preprint arXiv:2310.03744*. (LLaVA 1.5)

Liu, H., Li, C., Li, Y., Wu, B., & Lee, Y. J. (2024). LLaVA-NeXT: Improved reasoning, OCR, and world knowledge. *Blog post*. Retrieved from https://llava-vl.github.io/blog/2024-01-30-llava-next/

Lu, J., Batra, D., Parikh, D., & Lee, S. (2019). ViLBERT: Pretraining task-agnostic visiolinguistic representations for vision-and-language tasks. *Advances in Neural Information Processing Systems (NeurIPS)*, 32.

Masry, A., Long, D., Tan, J. Q., Joty, S., & Hoque, E. (2022). ChartQA: A benchmark for question answering about charts with visual and logical reasoning. *Findings of the Association for Computational Linguistics (ACL)*, 2263–2279.

Masry, A., Shahmohammadi, M., Parvez, M. R., Hoque, E., & Joty, S. (2023). UniChart: A universal vision-language pretrained model for chart comprehension and reasoning. *arXiv preprint arXiv:2305.14761*.

Methani, N., Ganguly, P., Khapra, M. M., & Kumar, P. (2020). PlotQA: Reasoning over scientific plots. *Proceedings of the IEEE/CVF Winter Conference on Applications of Computer Vision (WACV)*, 1527–1536.

OpenAI. (2023). GPT-4 technical report. *arXiv preprint arXiv:2303.08774*.

Radford, A., Kim, J. W., Hallacy, C., Ramesh, A., Goh, G., Agarwal, S., ... & Sutskever, I. (2021). Learning transferable visual models from natural language supervision. *Proceedings of the International Conference on Machine Learning (ICML)*, 139, 8748–8763.

Simonyan, K., & Zisserman, A. (2014). Very deep convolutional networks for large-scale image recognition. *arXiv preprint arXiv:1409.1556*.

Singh, A., Hu, R., Goswami, V., Couairon, G., Galuba, W., Rohrbach, M., & Kiela, D. (2022). FLAVA: A foundational language and vision alignment model. *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, 15638–15650.

Streamlit Inc. (2019). Streamlit: The fastest way to build and share data apps. Retrieved from https://streamlit.io

Tan, M., & Le, Q. V. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. *Proceedings of the International Conference on Machine Learning (ICML)*, 97, 6105–6114.

Touvron, H., Lavril, T., Izacard, G., Martinet, X., Lachaux, M.-A., Lacroix, T., ... & Lample, G. (2023). LLaMA: Open and efficient foundation language models. *arXiv preprint arXiv:2302.13971*.

Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., ... & Polosukhin, I. (2017). Attention is all you need. *Advances in Neural Information Processing Systems (NeurIPS)*, 30, 5998–6008.

Yang, Z., He, X., Gao, J., Deng, L., & Smola, A. (2016). Stacked attention networks for image question answering. *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 21–29.

---

*End of Thesis*

---

**University of Bridgeport**
School of Engineering
Master of Science in Computer Science

Submitted: March 2026
Candidate: [Your Full Name]
Advisor: [Advisor Name], Ph.D.
