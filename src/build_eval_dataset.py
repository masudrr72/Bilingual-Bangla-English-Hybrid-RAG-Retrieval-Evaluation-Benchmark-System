import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
from typing import List, Dict
from src.config import DATA_PROCESSED_DIR, EVAL_DATASET_PATH, PipelineConfig

# 25 realistic bilingual evaluation items across 5 domains + unanswerable edge cases
RAW_EVAL_ITEMS = [
    # --- Domain 1: Fintech / MFS (doc_mfs_limits) ---
    {
        "eval_id": "Q01",
        "doc_id": "doc_mfs_limits",
        "language": "Bangla",
        "query_type": "exact_keyword",
        "query": "*247# দিয়ে ক্যাশ আউট করলে হাজারে কত টাকা চার্জ কাটে?",
        "ground_truth": "USSD (*247#) ব্যবহার করে ক্যাশ-আউট করলে সব ক্ষেত্রে হাজারে ১৮.৫০ টাকা চার্জ প্রযোজ্য হবে।",
        "match_phrase": "*247#"
    },
    {
        "eval_id": "Q02",
        "doc_id": "doc_mfs_limits",
        "language": "English",
        "query_type": "semantic_numeric",
        "query": "What is the daily and monthly Cash-In limit from an agent point?",
        "ground_truth": "Daily Cash-In limit is BDT 30,000 (max 5 times/day) and monthly limit is BDT 2,00,000 with 0% charge.",
        "match_phrase": "৩০,০০০ টাকা"
    },
    {
        "eval_id": "Q03",
        "doc_id": "doc_mfs_limits",
        "language": "Bangla",
        "query_type": "conditional_rule",
        "query": "অ্যাপ থেকে প্রিয় এজেন্ট নম্বরে ২৫,০০০ টাকার বেশি ক্যাশ-আউট করলে চার্জ কত?",
        "ground_truth": "মাসে ২৫,০০০ টাকা পর্যন্ত হাজারে ১৪.৯০ টাকা, তবে ২৫,০০০ টাকার বেশি হলে হাজারে ১৮.৫০ টাকা (1.85%) চার্জ কাটবে।",
        "match_phrase": "১৪.৯০ টাকা"
    },
    {
        "eval_id": "Q04",
        "doc_id": "doc_mfs_limits",
        "language": "Banglish",
        "query_type": "cross_lingual",
        "query": "Priyo number e send money korle koto taka porjonto free?",
        "ground_truth": "প্রতি মাসে প্রথম ৫টি প্রিয় নম্বরে মোট ৫০,০০০ টাকা পর্যন্ত সেন্ড মানি একদম ফ্রি।",
        "match_phrase": "৫০,০০০ টাকা পর্যন্ত সেন্ড মানি"
    },
    {
        "eval_id": "Q05",
        "doc_id": "doc_mfs_limits",
        "language": "English",
        "query_type": "banglish_source",
        "query": "What happens to transaction limits if a customer's KYC is unverified?",
        "ground_truth": "If KYC is not verified, the daily transaction limit is only 5,000 BDT and cash-out remains blocked until NID selfie verification is completed.",
        "match_phrase": "KYC verified na hoy"
    },

    # --- Domain 2: Telecom Roaming (doc_telecom_roaming) ---
    {
        "eval_id": "Q06",
        "doc_id": "doc_telecom_roaming",
        "language": "Bangla",
        "query_type": "semantic",
        "query": "আন্তর্জাতিক রোমিং চালু করতে কী কী কাগজপত্র বা ডিপোজিট লাগে?",
        "ground_truth": "পাসপোর্ট এনডোর্সমেন্টসহ বৈধ ডুয়াল-কারেন্সি ক্রেডিট কার্ড এবং ন্যূনতম ১০ মার্কিন ডলার (USD 10) সিকিউরিটি ডিপোজিট লাগবে।",
        "match_phrase": "USD 10"
    },
    {
        "eval_id": "Q07",
        "doc_id": "doc_telecom_roaming",
        "language": "English",
        "query_type": "numeric_bundle",
        "query": "How much does the 7-day Middle East and India roaming combo pack cost and what is included?",
        "ground_truth": "It costs 999 BDT (including VAT, SD, SC) and includes 3 GB high-speed data, 30 minutes of incoming/outgoing calls, and 20 SMS.",
        "match_phrase": "৯৯৯ টাকা"
    },
    {
        "eval_id": "Q08",
        "doc_id": "doc_telecom_roaming",
        "language": "Bangla",
        "query_type": "exact_code",
        "query": "রোমিং ডাটা শেষ হয়ে গেলে বুস্টার প্যাক কেনার USSD কোড কী?",
        "ground_truth": "পুনরায় ডাটা ব্যবহার করতে *121*505# ডায়াল করে বুস্টার প্যাক কিনতে হবে।",
        "match_phrase": "*121*505#"
    },
    {
        "eval_id": "Q09",
        "doc_id": "doc_telecom_roaming",
        "language": "Banglish",
        "query_type": "policy_condition",
        "query": "Flight cancel hole roaming pack er refund pawa jabe ki?",
        "ground_truth": "হ্যাঁ, প্যাক কেনার ২৪ ঘণ্টার মধ্যে কাস্টমার কেয়ারে (121) যোগাযোগ করলে অব্যবহৃত প্যাকের রিফান্ড পাওয়া যাবে, তবে আংশিক ব্যবহৃত প্যাকে রিফান্ড নেই।",
        "match_phrase": "২৪ ঘণ্টার মধ্যে"
    },
    {
        "eval_id": "Q10",
        "doc_id": "doc_telecom_roaming",
        "language": "English",
        "query_type": "semantic",
        "query": "Can both prepaid and postpaid users activate roaming via the mobile app?",
        "ground_truth": "Yes, both Prepaid and Postpaid customers can activate roaming from the MyGrameenNet app.",
        "match_phrase": "MyGrameenNet"
    },

    # --- Domain 3: E-Commerce Policy (doc_ecommerce_return) ---
    {
        "eval_id": "Q11",
        "doc_id": "doc_ecommerce_return",
        "language": "Bangla",
        "query_type": "exclusion_rule",
        "query": "DeshiMart-এ কোন কোন পণ্য ফেরত বা রিটার্ন করা যায় না?",
        "ground_truth": "পচনশীল খাবার (Perishable groceries), অন্তর্বাস (Innerwear), এবং সিল খোলা পারফিউম বা কসমেটিক্স ফেরতযোগ্য নয়।",
        "match_phrase": "Innerwear"
    },
    {
        "eval_id": "Q12",
        "doc_id": "doc_ecommerce_return",
        "language": "English",
        "query_type": "timeline",
        "query": "How many working days does a Debit or Credit Card refund take after QC passes?",
        "ground_truth": "Debit or Credit Card refunds take 7 to 10 working days depending on bank processing after QC passes.",
        "match_phrase": "৭ থেকে ১০ কার্যদিবস"
    },
    {
        "eval_id": "Q13",
        "doc_id": "doc_ecommerce_return",
        "language": "Bangla",
        "query_type": "numeric_rule",
        "query": "০% ইএমআই (EMI) সুবিধা পেতে সর্বনিম্ন কত টাকার পণ্য কিনতে হবে এবং ডেবিট কার্ডে কি এটি পাওয়া যাবে?",
        "ground_truth": "ন্যূনতম ৫,০০০ টাকার ইলেকট্রনিক্স ও হোম অ্যাপ্লায়েন্স পণ্যে ২৪টি পার্টনার ব্যাংকের ক্রেডিট কার্ডে ০% EMI পাওয়া যাবে; ডেবিট কার্ডে EMI প্রযোজ্য নয়।",
        "match_phrase": "ডেবিট কার্ডে EMI প্রযোজ্য নয়"
    },
    {
        "eval_id": "Q14",
        "doc_id": "doc_ecommerce_return",
        "language": "English",
        "query_type": "banglish_source",
        "query": "What should a buyer do if the delivery person does not allow open-box delivery?",
        "ground_truth": "The customer should record an unboxing video, as claims for broken or damaged items may be rejected without video proof.",
        "match_phrase": "unboxing video"
    },
    {
        "eval_id": "Q15",
        "doc_id": "doc_ecommerce_return",
        "language": "Bangla",
        "query_type": "semantic",
        "query": "ডেলিভারি পাওয়ার কত দিনের মধ্যে পণ্য রিটার্ন রিকোয়েস্ট করা যায়?",
        "ground_truth": "ডেলিভারি পাওয়ার পর থেকে ৭ দিনের (7 Calendar Days) মধ্যে রিটার্ন রিকোয়েস্ট করা যায়।",
        "match_phrase": "7 Calendar Days"
    },

    # --- Domain 4: Corporate HR Policy (doc_hr_leave_policy) ---
    {
        "eval_id": "Q16",
        "doc_id": "doc_hr_leave_policy",
        "language": "Bangla",
        "query_type": "policy_detail",
        "query": "স্থায়ী কর্মীরা বছরে কয়দিন Annual Leave এবং Casual Leave পান?",
        "ground_truth": "স্থায়ী কর্মীরা বছরে ১৪ দিন বার্ষিক ছুটি (Annual Leave) এবং ১০ দিন নৈমিত্তিক ছুটি (Casual Leave) পান।",
        "match_phrase": "১৪ দিন বার্ষিক ছুটি"
    },
    {
        "eval_id": "Q17",
        "doc_id": "doc_hr_leave_policy",
        "language": "English",
        "query_type": "conditional_rule",
        "query": "When is a medical certificate mandatory for taking sick leave?",
        "ground_truth": "Uploading a registered doctor's prescription or medical certificate to the HR portal is mandatory when taking more than 2 consecutive days of sick leave.",
        "match_phrase": "২ দিনের বেশি অসুস্থতাজনিত ছুটি"
    },
    {
        "eval_id": "Q18",
        "doc_id": "doc_hr_leave_policy",
        "language": "Banglish",
        "query_type": "schedule",
        "query": "Kon kon din Gulshan office e mandatory jete hoy r standup update kokhon dite hoy?",
        "ground_truth": "রবিবার, মঙ্গলবার ও বৃহস্পতিবার গুলশান অফিসে উপস্থিত থাকা বাধ্যতামূলক, এবং WFH দিনে সকাল ১০:০০ টার মধ্যে Slack-এ স্ট্যান্ডআপ আপডেট দিতে হবে।",
        "match_phrase": "গুলশান অফিসে"
    },
    {
        "eval_id": "Q19",
        "doc_id": "doc_hr_leave_policy",
        "language": "English",
        "query_type": "numeric_limit",
        "query": "How many days of Annual Leave can be carried forward to the next year?",
        "ground_truth": "Up to 30 days of Annual Leave can be carried forward, whereas Casual Leave cannot be carried forward.",
        "match_phrase": "৩০ দিন পর্যন্ত জমা"
    },

    # --- Domain 5: Agri-Fintech Loan (doc_agri_loan) ---
    {
        "eval_id": "Q20",
        "doc_id": "doc_agri_loan",
        "language": "Bangla",
        "query_type": "numeric_terms",
        "query": "কৃষিব্যাংক ডিজিটাল ক্ষুদ্রঋণের সর্বনিম্ন ও সর্বোচ্চ পরিমাণ এবং সুদের হার কত?",
        "ground_truth": "জামানত ছাড়াই ২০,০০০ টাকা থেকে সর্বোচ্চ ২,০০,০০০ টাকা পর্যন্ত ঋণ নেওয়া যায় এবং বার্ষিক সরল সুদের হার মাত্র ৪%।",
        "match_phrase": "Simple Interest"
    },

    {
        "eval_id": "Q21",
        "doc_id": "doc_agri_loan",
        "language": "English",
        "query_type": "eligibility",
        "query": "What are the age and document requirements to apply for the KrishiBank digital micro-loan?",
        "ground_truth": "Applicants must be aged 21 to 60 years, hold a Smart NID and a Krishok Card, and have no defaulted loans (NPL).",
        "match_phrase": "২১ থেকে ৬০"
    },
    {
        "eval_id": "Q22",
        "doc_id": "doc_agri_loan",
        "language": "Bangla",
        "query_type": "fee_rule",
        "query": "নির্ধারিত সময়ের আগে কৃষি ঋণ পরিশোধ করলে কি কোনো অতিরিক্ত ফি কাটা হয়?",
        "ground_truth": "না, নির্ধারিত সময়ের আগে ঋণ পরিশোধ করলে কোনো Early Settlement Fee কাটা হবে না।",
        "match_phrase": "Early Settlement Fee"
    },

    # --- Unanswerable / Hallucination Guardrail Queries (3 items) ---
    {
        "eval_id": "Q23",
        "doc_id": "unanswerable",
        "language": "Bangla",
        "query_type": "unanswerable",
        "query": "BanglaPay-তে আন্তর্জাতিক রেমিট্যান্স বোনাস শতকরা কত শতাংশ দেওয়া হয়?",
        "ground_truth": "UNANSWERABLE",
        "match_phrase": ""
    },
        {
        "eval_id": "Q24",
        "doc_id": "unanswerable",
        "language": "English",
        "query_type": "unanswerable",
        "query": "What is the maternity leave duration in months at TechBD Software Ltd.?",
        "ground_truth": "UNANSWERABLE",
        "match_phrase": ""
    },
    {
        "eval_id": "Q25",
        "doc_id": "unanswerable",
        "language": "Banglish",
        "query_type": "unanswerable",
        "query": "GrameenNet er Europe roaming pack er dam koto taka?",
        "ground_truth": "UNANSWERABLE",
        "match_phrase": ""
    }
]


def build_dataset() -> None:
    cfg = PipelineConfig()
    chunk_file = DATA_PROCESSED_DIR / f"chunks_{cfg.chunk_strategy}_{cfg.chunk_size}.jsonl"
    if not chunk_file.exists():
        raise FileNotFoundError(f"Chunk file missing: {chunk_file}. Run python -m src.ingestion first.")

    with open(chunk_file, "r", encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f if line.strip()]

    eval_dataset: List[Dict] = []

    for item in RAW_EVAL_ITEMS:
        if item["doc_id"] == "unanswerable":
            relevant_ids = []
        else:
            relevant_ids = [
                c["chunk_id"]
                for c in chunks
                if c["doc_id"] == item["doc_id"] and item["match_phrase"] in c["text"]
            ]
            if not relevant_ids:
                raise ValueError(f"Could not match phrase '{item['match_phrase']}' for {item['eval_id']}")

        eval_dataset.append({
            "eval_id": item["eval_id"],
            "domain_doc_id": item["doc_id"],
            "language": item["language"],
            "query_type": item["query_type"],
            "query": item["query"],
            "ground_truth": item["ground_truth"],
            "relevant_chunk_ids": relevant_ids,
        })

    EVAL_DATASET_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(EVAL_DATASET_PATH, "w", encoding="utf-8") as f:
        json.dump(eval_dataset, f, ensure_ascii=False, indent=2)

    print(f"Successfully built {len(eval_dataset)} golden evaluation questions -> {EVAL_DATASET_PATH}")


if __name__ == "__main__":
    build_dataset()
