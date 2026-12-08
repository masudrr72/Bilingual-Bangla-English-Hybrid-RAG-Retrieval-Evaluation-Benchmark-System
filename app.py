import os
import json
import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from src.config import (
    DATA_PROCESSED_DIR,
    REPORTS_DIR,
    PipelineConfig,
)
from src.retriever import BilingualHybridRetriever, load_chunks
from src.generator import GroundedGenerator

load_dotenv()

st.set_page_config(
    page_title="Bilingual Bangla-English Hybrid RAG Benchmark",
    page_icon="🔍",
    layout="wide",
)


@st.cache_resource(show_spinner="Loading Bilingual Embeddings & Re-Ranker Models...")
def get_retriever(chunk_strategy: str, chunk_size: int) -> BilingualHybridRetriever:
    cfg = PipelineConfig(chunk_strategy=chunk_strategy, chunk_size=chunk_size)
    chunk_file = DATA_PROCESSED_DIR / f"chunks_{cfg.chunk_strategy}_{cfg.chunk_size}.jsonl"
    chunks = load_chunks(chunk_file)
    return BilingualHybridRetriever(chunks, cfg)


def main() -> None:
    st.title("🔍 Bilingual (Bangla–English) Hybrid RAG & Evaluation System")
    st.caption(
        "Production-grade retrieval & hallucination-guarded Q&A across noisy Bangla, English, and Banglish enterprise documents."
    )

    # Sidebar Controls
    with st.sidebar:
        st.header("⚙️ Pipeline Settings")
        retrieval_mode = st.selectbox(
            "Retrieval Strategy",
            options=["hybrid_rerank", "hybrid_rrf", "dense", "bm25"],
            index=0,
            help="Compare sparse keyword search (BM25), semantic dense search, RRF fusion, and Cross-Encoder re-ranking.",
        )
        top_k = st.slider("Top-K Chunks to Retrieve", min_value=1, max_value=5, value=3)
        model_name = st.selectbox(
            "Groq Generator Model",
            options=["openai/gpt-oss-20b", "openai/gpt-oss-120b"],
            index=0,
        )

        st.divider()
        st.markdown("**Active Corpus Domains:**")
        st.markdown(
            "- 💳 BanglaPay MFS Policy\n"
            "- 📡 GrameenNet Roaming Rules\n"
            "- 🛒 DeshiMart Return & EMI\n"
            "- 🏢 TechBD HR Leave Policy\n"
            "- 🌾 KrishiBank Agri Micro-Loan"
        )

    tab_qa, tab_eval = st.tabs(["💬 Interactive Bilingual Q&A", "📊 Retrieval Ablation & Eval Metrics"])

    # --- TAB 1: Interactive Q&A ---
    with tab_qa:
        sample_queries = [
            "*247# দিয়ে ক্যাশ আউট করলে হাজারে কত টাকা চার্জ কাটে?",
            "What happens to transaction limits if a customer's KYC is unverified?",
            "Priyo number e send money korle koto taka porjonto free?",
            "কৃষিব্যাংক ডিজিটাল ক্ষুদ্রঋণের সুদের হার কত এবং জামানত লাগে কি?",
            "What is the maternity leave duration at TechBD Software Ltd.? (Unanswerable Trap)",
        ]

        selected_sample = st.selectbox(
            "Try a Sample Query (Bangla / English / Banglish / Unanswerable):",
            options=["-- Type your own question below --"] + sample_queries,
        )

        default_q = "" if selected_sample.startswith("--") else selected_sample.replace(" (Unanswerable Trap)", "")
        user_query = st.text_input("Enter your question in Bangla, English, or Banglish:", value=default_q)

        if st.button("Run Retrieval & Generate Answer", type="primary") and user_query.strip():
            retriever = get_retriever("recursive", 450)

            with st.spinner(f"Retrieving top-{top_k} passages via `{retrieval_mode}`..."):
                retrieved = retriever.retrieve(user_query, mode=retrieval_mode, top_k=top_k)

            try:
                generator = GroundedGenerator(model_name=model_name)
                with st.spinner(f"Generating cited answer via `{model_name}`..."):
                    gen_res = generator.generate(user_query, retrieved)

                st.subheader("✅ Grounded Answer")
                st.info(gen_res.answer)
                st.caption(f"Model: `{gen_res.model}` | Generation Latency: `{gen_res.latency_ms} ms` | Mode: `{retrieval_mode}`")

            except Exception as e:
                st.error(f"LLM Generation Error: {e}")

            st.subheader(f"📄 Retrieved Evidence Passages (Top-{top_k})")
            for rank, chunk in enumerate(retrieved, start=1):
                with st.expander(
                    f"Rank #{rank} | {chunk.chunk_id} ({chunk.domain}) — Score: {chunk.score:.4f}",
                    expanded=(rank == 1),
                ):
                    st.markdown(f"**Document:** {chunk.title}")
                    st.write(chunk.text)

    # --- TAB 2: Evaluation & Ablation Dashboard ---
    with tab_eval:
        ablation_csv = REPORTS_DIR / "benchmark_results.csv"
        gen_csv = REPORTS_DIR / "generation_eval.csv"

        if ablation_csv.exists() and gen_csv.exists():
            ablation_df = pd.read_csv(ablation_csv)
            gen_df = pd.read_csv(gen_csv)

            col1, col2, col3, col4 = st.columns(4)
            best_row = ablation_df.loc[ablation_df["Retrieval Pipeline"] == "hybrid_rerank"].iloc[0]
            col1.metric("Hybrid+Rerank Hit@5", f"{best_row['Hit@5']:.2%}")
            col2.metric("Hybrid+Rerank MRR", f"{best_row['MRR']:.4f}")
            col3.metric("Mean Faithfulness", f"{gen_df['faithfulness'].mean():.2f} / 5.0")
            col4.metric("Mean Answer Relevance", f"{gen_df['relevance'].mean():.2f} / 5.0")

            st.subheader("1. Retrieval Ablation Comparison (Hit@5, MRR, NDCG@5)")
            melted_df = ablation_df.melt(
                id_vars=["Retrieval Pipeline"],
                value_vars=["Hit@5", "MRR", "NDCG@5"],
                var_name="Metric",
                value_name="Score",
            )
            fig = px.bar(
                melted_df,
                x="Retrieval Pipeline",
                y="Score",
                color="Metric",
                barmode="group",
                text_auto=".3f",
                color_discrete_sequence=["#2563EB", "#10B981", "#F59E0B"],
            )
            fig.update_layout(yaxis_range=[0, 1.1], height=400)
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("2. Full Ablation Metrics & Latency Table")
            st.dataframe(ablation_df, use_container_width=True, hide_index=True)

            st.subheader("3. End-to-End 25-Query Evaluation Logs (LLM-as-a-Judge)")
            st.dataframe(
                gen_df[["eval_id", "language", "query_type", "query", "faithfulness", "relevance", "judge_reason"]],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.warning("Benchmark reports not found. Run `python -m src.evaluate` first to populate metrics.")


if __name__ == "__main__":
    main()
